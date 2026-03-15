"""
core/restaurant_ai.py — RestaurantAI voice agent
"""
import json
import logging
import re
import time
import threading
from datetime import datetime
from typing import Dict, List, Optional

import pyaudio
import assemblyai as aai
from assemblyai.streaming.v3 import (
    BeginEvent,
    StreamingClient,
    StreamingClientOptions,
    StreamingError,
    StreamingEvents,
    StreamingParameters,
    TerminationEvent,
    TurnEvent,
)
from elevenlabs import ElevenLabs
from openai import OpenAI

from config import Config
from models import CallAnalytics
from services import ReservationService, OrderService, CustomerService
from utils.sentiment_analyzer import SentimentAnalyzer
from utils.prompt_builder import PromptBuilder
from core.function_tools import FUNCTION_TOOLS

logger = logging.getLogger(__name__)

_STOP_RE = re.compile(
    r"\b(goodbye|bye|end call|hang up|that'?s all|no thank you that'?s all)\b",
    re.IGNORECASE,
)


class RestaurantAI:
    """Samfolbs Restaurant voice assistant."""

    # Construction

    def __init__(self) -> None:
        Config.validate_api_keys()

        aai.settings.api_key = Config.ASSEMBLYAI_API_KEY
        self.openai     = OpenAI(api_key=Config.OPENAI_API_KEY)
        self.elevenlabs = ElevenLabs(api_key=Config.ELEVENLABS_API_KEY)

        self.pa = pyaudio.PyAudio()
        self.audio_player = self.pa.open(
            format=pyaudio.paInt16,
            channels=Config.AUDIO_CHANNELS,
            rate=Config.AUDIO_RATE,
            output=True,
        )
        #  lock ONLY guards write() calls, never sleeps
        self._audio_lock = threading.Lock()

        # Voice-state flags (all reads/writes on the transcription thread)
        self.is_speaking:       bool = False
        self.microphone_muted:  bool = False
        self.is_processing:     bool = False
        self._stopped:          bool = False

        self.streaming_client: Optional[StreamingClient] = None
        self.call_start_time:  Optional[datetime]         = None

        # Duplicate-detection
        self._last_text:      str            = ""
        self._last_text_time: Optional[float] = None

        # Domain services
        self.reservation_service = ReservationService()
        self.order_service        = OrderService()
        self.customer_service     = CustomerService()

        # Sentiment
        self.sentiment_analyzer = SentimentAnalyzer(self.openai)
        self.current_sentiment  = "neutral"
        self.sentiment_history: List[Dict] = []

        # Conversation memory
        self.full_transcript: List[Dict] = [
            {"role": "system", "content": PromptBuilder.build_system_prompt()}
        ]
        self.current_customer = None
        self.call_analytics   = CallAnalytics()

        logger.info("RestaurantAI ready")

    # System-prompt helpers

    def _inject_customer_context(self) -> None:
        if not self.current_customer:
            return
        try:
            base = re.sub(
                r"\n\nCURRENT CUSTOMER:.*", "",
                self.full_transcript[0]["content"],
                flags=re.DOTALL,
            )
            ctx = (
                f"\n\nCURRENT CUSTOMER:\n"
                f"Name: {self.current_customer.name}\n"
                f"Visits: {self.current_customer.visit_count}\n"
            )
            if self.current_customer.vip_status:
                ctx += "VIP: yes — valued returning customer.\n"
            self.full_transcript[0]["content"] = base + ctx
        except Exception as e:
            logger.error("Customer context error: %s", e)

    # Function-call dispatcher

    def _dispatch(self, name: str, args: Dict) -> str:
        logger.info("Function call: %s  args=%s", name, args)
        try:
            if name == "create_reservation":
                avail = self.reservation_service.check_availability(
                    args.get("date"), args.get("time"), args.get("party_size")
                )
                if not avail.get("available"):
                    return json.dumps({"success": False, "message": avail.get("reason")})
                res = self.reservation_service.create_reservation(args, self.current_sentiment)
                self.current_customer = self.customer_service.update_customer_profile(args)
                self._inject_customer_context()
                self.call_analytics.reservations_made += 1
                return json.dumps({
                    "success": True,
                    "reservation_id": res.id,
                    "details": {
                        "name": res.name, "date": res.date, "time": res.time,
                        "party_size": res.party_size, "deposit_required": res.deposit_required,
                    },
                })

            if name == "create_takeout_order":
                order = self.order_service.create_order(args, self.current_sentiment)
                self.call_analytics.takeout_orders += 1
                return json.dumps({
                    "success": True, "order_id": order.id,
                    "pickup_time": order.pickup_time, "total": order.grand_total,
                    "expedited": order.expedited,
                })

            if name == "check_availability":
                return json.dumps(self.reservation_service.check_availability(
                    args.get("date"), args.get("time"), args.get("party_size")
                ))

            if name == "cancel_reservation":
                result = self.reservation_service.cancel_reservation(
                    args.get("reservation_id"), args.get("phone"), args.get("reason")
                )
                if result.get("success"):
                    self.call_analytics.cancelled_reservations += 1
                return json.dumps(result)

            if name == "modify_reservation":
                result = self.reservation_service.modify_reservation(
                    args.get("reservation_id"), args.get("phone"),
                    args.get("new_date"), args.get("new_time"), args.get("new_party_size")
                )
                if result.get("success"):
                    self.call_analytics.modified_reservations += 1
                return json.dumps(result)

            if name == "lookup_reservation":
                return json.dumps(self.reservation_service.lookup_reservation(
                    args.get("reservation_id"), args.get("phone"),
                    args.get("name"), args.get("date")
                ))

            if name == "get_wait_time":
                return json.dumps(self.reservation_service.get_wait_time(
                    args.get("party_size"), args.get("time")
                ))

            if name == "calculate_bill":
                return json.dumps(self.order_service.calculate_bill(
                    args.get("items"), args.get("tip_percentage", 0)
                ))

            if name == "get_item_details":
                return json.dumps(self.order_service.get_item_details(args.get("item_name")))

            if name == "get_daily_specials":
                return json.dumps(self.order_service.get_daily_specials(args.get("meal_time", "all")))

            if name == "add_special_request":
                return json.dumps(self.reservation_service.add_special_request(
                    args.get("reservation_id"), args.get("request_type"), args.get("details")
                ))

            if name == "check_order_status":
                return json.dumps(self.order_service.check_order_status(
                    args.get("order_id"), args.get("phone")
                ))

            if name == "search_menu":
                return json.dumps(self.order_service.search_menu(
                    args.get("query"), args.get("vegetarian"), args.get("vegan"),
                    args.get("no_spicy"), args.get("popular_only"), args.get("exclude_allergens")
                ))

            return json.dumps({"error": f"Unknown function: {name}"})

        except Exception as e:
            logger.error("Function error %s: %s", name, e)
            return json.dumps({"error": str(e)})

    # AI response
    def _respond(self, user_text: str) -> None:
        """Build GPT reply (with optional tool calls) and speak it."""
        if self.is_processing:
            return
        self.is_processing = True
        try:
            self.full_transcript.append({"role": "user", "content": user_text})

            # keep system message; only trim history tail
            system_msg = self.full_transcript[0]
            history    = self.full_transcript[1:]
            if len(history) > Config.MAX_TRANSCRIPT_LENGTH:
                history = history[-Config.MAX_TRANSCRIPT_LENGTH:]
            self.full_transcript = [system_msg] + history

            temp = (
                Config.OPENAI_TEMPERATURE_FRUSTRATED
                if self.current_sentiment == "frustrated"
                else Config.OPENAI_TEMPERATURE_NEUTRAL
            )

            resp = self.openai.chat.completions.create(
                model=Config.OPENAI_MODEL,
                messages=self.full_transcript,
                tools=FUNCTION_TOOLS,
                tool_choice="auto",
                max_tokens=Config.OPENAI_MAX_TOKENS,
                temperature=temp,
            )

            msg        = resp.choices[0].message
            tool_calls = msg.tool_calls

            if tool_calls:
                self.full_transcript.append(msg)
                for tc in tool_calls:
                    try:
                        result = self._dispatch(tc.function.name, json.loads(tc.function.arguments))
                        self.full_transcript.append({
                            "tool_call_id": tc.id,
                            "role": "tool",
                            "name": tc.function.name,
                            "content": result,
                        })
                    except Exception as e:
                        logger.error("Tool call error: %s", e)

                followup = self.openai.chat.completions.create(
                    model=Config.OPENAI_MODEL,
                    messages=self.full_transcript,
                    max_tokens=Config.OPENAI_MAX_TOKENS,
                    temperature=temp,
                )
                ai_text = followup.choices[0].message.content
            else:
                ai_text = msg.content

            self._speak(ai_text or "I'm sorry — could you say that again?")

        except Exception as e:
            logger.error("OpenAI error: %s", e)
            self._speak("Sorry about that — could you repeat what you said?")
        finally:
            self.is_processing = False

    # TTS / audio

    def _speak(self, text: str) -> None:
        """Synthesise and play TTS audio, then re-enable the microphone."""
        if not text:
            return

        self.microphone_muted = True
        self.is_speaking      = True

        # Record assistant turn before playback so transcript stays in sync even if audio fails
        self.full_transcript.append({"role": "assistant", "content": text})

        emoji = "😤" if self.current_sentiment == "frustrated" else (
                "🎉" if self.current_sentiment == "excited" else "🤖")
        print(f"\n{emoji} AI: {text}\n")

        try:
            audio_stream = self.elevenlabs.text_to_speech.stream(
                voice_id=Config.ELEVENLABS_VOICE_ID,
                model_id=Config.ELEVENLABS_MODEL_ID,
                text=text,
                output_format=Config.ELEVENLABS_OUTPUT_FORMAT,
            )
            # lock only around write(); never sleep inside lock
            for chunk in audio_stream:
                if chunk:
                    with self._audio_lock:
                        self.audio_player.write(chunk)

        except Exception as e:
            logger.error("ElevenLabs error: %s", e)
            print(f"  [audio failed]")

        finally:
            # Short drain so hardware buffer flushes
            time.sleep(Config.POST_SPEECH_DRAIN_SECS)
            self.is_speaking = False
            # Brief cooldown before accepting mic input again
            time.sleep(Config.MIC_REENABLE_DELAY_SECS)
            self.microphone_muted = False
            logger.debug("Mic re-enabled")

    # AssemblyAI streaming

    def _start_transcription(self) -> None:
        self.call_start_time = datetime.now()

        # Single-argument callbacks — the event IS the first argument
        def on_begin(event: BeginEvent) -> None:
            logger.info("AssemblyAI session: %s", event.id)
            print("✅  Ready — go ahead and speak!\n")
            self.call_analytics.total_calls += 1

        def on_turn(event: TurnEvent) -> None:
            try:
                if not event.end_of_turn:
                    return

                # Ignore while AI is playing audio
                if self.is_speaking or self.microphone_muted:
                    return

                text = event.transcript.strip()
                if not text:
                    return

                # 2-second duplicate window (was 10 s)
                now = time.time()
                if (
                    self._last_text == text
                    and self._last_text_time is not None
                    and now - self._last_text_time < Config.DUPLICATE_DETECTION_WINDOW
                ):
                    logger.debug("Duplicate ignored: %s", text)
                    return

                # Tighter echo filter — only for utterances ≥5 words
                words = text.lower().split()
                if len(words) >= 5:
                    for msg in reversed(self.full_transcript):
                        if msg.get("role") == "assistant":
                            ai_words = set(msg["content"].lower().split())
                            overlap  = sum(1 for w in words if w in ai_words) / len(words)
                            if overlap > Config.ECHO_SIMILARITY_THRESHOLD:
                                logger.warning("Echo filtered: %s", text)
                                return
                            break

                self._last_text      = text
                self._last_text_time = now

                print(f"🎤  You: {text}")
                logger.info("User: %s", text)

                # Goodbye?
                if _STOP_RE.search(text):
                    self._speak("Thank you for calling Samfolbs Restaurant! Have a great day!")
                    self._stop()
                    return

                # Sentiment check (every N turns to limit latency)
                user_count = sum(1 for m in self.full_transcript if m.get("role") == "user")
                if user_count % Config.SENTIMENT_CHECK_FREQUENCY == 0 or user_count <= 2:
                    prev = self.current_sentiment
                    self.full_transcript, self.current_sentiment = (
                        self.sentiment_analyzer.get_trend_sentiment(
                            self.full_transcript, window=Config.SENTIMENT_WINDOW
                        )
                    )
                    if self.current_sentiment != prev:
                        logger.info("Sentiment: %s → %s", prev, self.current_sentiment)

                # Returning-customer recognition via phone number
                m = re.search(r"\b\d{3}[.\- ]?\d{3}[.\- ]?\d{4}\b", text)
                if m:
                    customer = self.customer_service.recognize_customer(m.group(0))
                    if customer:
                        self.current_customer = customer
                        self._inject_customer_context()

                self._respond(text)

            except Exception as e:
                logger.error("on_turn error: %s", e, exc_info=True)

        def on_error(error: StreamingError) -> None:
            logger.warning("AssemblyAI error: %s", error)

        def on_terminated(event: TerminationEvent) -> None:
            logger.info("Session ended — %.1f s audio processed", event.audio_duration_seconds)

        self.streaming_client = StreamingClient(
            StreamingClientOptions(
                api_key=Config.ASSEMBLYAI_API_KEY,
                api_host="streaming.assemblyai.com",
            )
        )
        self.streaming_client.on(StreamingEvents.Begin,       on_begin)
        self.streaming_client.on(StreamingEvents.Turn,        on_turn)
        self.streaming_client.on(StreamingEvents.Error,       on_error)
        self.streaming_client.on(StreamingEvents.Termination, on_terminated)

        self.streaming_client.connect(
            StreamingParameters(
                sample_rate=Config.SAMPLE_RATE,
                format_turns=True,
                end_utterance_silence_threshold=Config.END_UTTERANCE_SILENCE_THRESHOLD,
                word_boost=Config.WORD_BOOST,
            )
        )

        print("  Listening…  (say 'goodbye' to end the call)\n")
        mic = aai.extras.MicrophoneStream(sample_rate=Config.SAMPLE_RATE)
        self.streaming_client.stream(mic)

    # Lifecycle

    def _stop(self) -> None:
        if self._stopped:
            return
        self._stopped = True
        try:
            if self.streaming_client:
                self.streaming_client.disconnect(terminate=True)
                self.streaming_client = None
            if self.call_start_time:
                duration = (datetime.now() - self.call_start_time).total_seconds()
                self.call_analytics.avg_call_duration = duration
                logger.info("Call duration: %.1f s", duration)
        except Exception as e:
            logger.error("Stop error: %s", e)

    def _cleanup(self) -> None:
        logger.info("Cleaning up…")
        self._stop()
        try:
            if self.audio_player:
                self.audio_player.stop_stream()
                self.audio_player.close()
            if self.pa:
                self.pa.terminate()
            logger.info("Analytics: %s", json.dumps(self.call_analytics.to_dict()))
        except Exception as e:
            logger.error("Cleanup error: %s", e)

    def run(self) -> None:
        try:
            self._speak("Hello! Welcome to Samfolbs Restaurant. How can I help you today?")
            self._start_transcription()
        except KeyboardInterrupt:
            logger.info("Interrupted by user")
        except Exception as e:
            logger.error("Run error: %s", e, exc_info=True)
        finally:
            self._cleanup()
