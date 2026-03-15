"""
config/config.py
"""
import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    # API Keys 
    ASSEMBLYAI_API_KEY: str = os.getenv("ASSEMBLYAI_API_KEY", "")
    OPENAI_API_KEY:     str = os.getenv("OPENAI_API_KEY", "")
    ELEVENLABS_API_KEY: str = os.getenv("ELEVENLABS_API_KEY", "")

    # Audio 
    AUDIO_CHANNELS: int = 1
    AUDIO_RATE:     int = 24_000   
    SAMPLE_RATE:    int = 16_000  

    END_UTTERANCE_SILENCE_THRESHOLD: int = 700

    WORD_BOOST: list = [
        "zero", "one", "two", "three", "four", "five", "six", "seven",
        "eight", "nine", "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen",
        "PM", "AM", "o'clock", "morning", "afternoon", "evening", "night",
        "reservation", "book", "table", "party", "people", "person",
        "tomorrow", "today", "tonight",
        "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday",
        "cancel", "modify", "change", "check", "takeout", "order", "menu",
        "Samfolbs",
    ]

 
    ECHO_SIMILARITY_THRESHOLD: float = 0.90

    DUPLICATE_DETECTION_WINDOW: float = 2.0

    MAX_TRANSCRIPT_LENGTH: int = 40  

    #  OpenAI 
    OPENAI_MODEL: str = "gpt-3.5-turbo"

    
    OPENAI_TEMPERATURE_NEUTRAL:    float = 0.4
    OPENAI_TEMPERATURE_FRUSTRATED: float = 0.3

    OPENAI_MAX_TOKENS: int = 220

    #  Sentiment 
    SENTIMENT_WINDOW: int = 5

    SENTIMENT_CHECK_FREQUENCY: int = 5

    # ElevenLabs 
    ELEVENLABS_VOICE_ID:      str = "21m00Tcm4TlvDq8ikWAM"
    ELEVENLABS_MODEL_ID:      str = "eleven_turbo_v2_5"
    ELEVENLABS_OUTPUT_FORMAT: str = "pcm_24000"

    POST_SPEECH_DRAIN_SECS:  float = 0.15   
    MIC_REENABLE_DELAY_SECS: float = 0.20   

    #  Logging 
    LOG_FILE:  str = "restaurant_ai.log"
    LOG_LEVEL: str = "INFO"

    @classmethod
    def validate_api_keys(cls) -> None:
        missing = [
            k for k in ("ASSEMBLYAI_API_KEY", "OPENAI_API_KEY", "ELEVENLABS_API_KEY")
            if not getattr(cls, k)
        ]
        if missing:
            raise RuntimeError(f"Missing API keys: {', '.join(missing)}")
