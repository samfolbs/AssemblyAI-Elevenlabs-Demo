"""
utils/sentiment_analyzer.py
"""
import json
import logging
import re
from collections import Counter
from typing import List, Tuple

logger = logging.getLogger(__name__)

_VALID = {"frustrated", "excited", "neutral"}


class SentimentAnalyzer:

    def __init__(self, openai_client):
        self.client = openai_client
        self.model  = "gpt-3.5-turbo"

    #  public 

    def get_trend_sentiment(
        self,
        full_transcript: List[dict],
        window: int = 5,
    ) -> Tuple[List[dict], str]:
        """
        Analyse the last `window` customer messages in one API call,
        return an updated transcript (system prompt amended with guidance)
        and the dominant sentiment string.
        """
        try:
            # Strip any previous guidance block from system prompt
            base = re.sub(
                r"\n\n━+ SENTIMENT GUIDANCE ━+.*",
                "",
                full_transcript[0]["content"],
                flags=re.DOTALL,
            )

            user_msgs = [m["content"] for m in full_transcript if m.get("role") == "user"]
            sentiment = self._dominant(user_msgs[-window:]) if user_msgs else "neutral"

            updated = full_transcript.copy()
            updated[0] = dict(updated[0])
            updated[0]["content"] = base + self._guidance_block(sentiment)

            return updated, sentiment

        except Exception as e:
            logger.error("Sentiment update failed: %s", e)
            return full_transcript, "neutral"

    #  private 

    def _dominant(self, messages: List[str]) -> str:
        if not messages:
            return "neutral"
        sentiments = self._batch(messages)
        counts = Counter(sentiments)
        # frustration takes priority when tied
        if counts.get("frustrated", 0) >= counts.get("excited", 0) and counts.get("frustrated", 0) > 0:
            return "frustrated"
        if counts.get("excited", 0) > 0:
            return "excited"
        return "neutral"

    def _batch(self, messages: List[str]) -> List[str]:
        if len(messages) == 1:
            return [self._single(messages[0])]
        try:
            numbered = "\n".join(f"{i+1}. {m}" for i, m in enumerate(messages))
            resp = self.client.chat.completions.create(
                model=self.model,
                messages=[{
                    "role": "user",
                    "content": (
                        "Classify each message as frustrated, excited, or neutral.\n\n"
                        f"{numbered}\n\n"
                        "Reply with ONLY a JSON array, e.g. [\"neutral\",\"frustrated\"]"
                    ),
                }],
                temperature=0,
                max_tokens=60,
            )
            raw = resp.choices[0].message.content.strip()
            parsed = json.loads(raw)
            return [s.lower() if s.lower() in _VALID else "neutral" for s in parsed]
        except Exception as e:
            logger.warning("Batch sentiment failed (%s), falling back", e)
            return [self._single(m) for m in messages]

    def _single(self, text: str) -> str:
        try:
            resp = self.client.chat.completions.create(
                model=self.model,
                messages=[{
                    "role": "user",
                    "content": (
                        f'Classify: "{text}"\n'
                        "Reply with only one word: frustrated, excited, or neutral."
                    ),
                }],
                temperature=0,
                max_tokens=5,
            )
            s = resp.choices[0].message.content.strip().lower()
            return s if s in _VALID else "neutral"
        except Exception:
            return "neutral"

    @staticmethod
    def _guidance_block(sentiment: str) -> str:
        if sentiment == "frustrated":
            return (
                "\n\n━━━ SENTIMENT GUIDANCE ━━━\n"
                "The customer sounds frustrated. Skip pleasantries. "
                "Acknowledge their frustration briefly ('I'm sorry for the trouble'), "
                "then move directly to fixing the problem. "
                "Be calm, efficient, and solution-focused."
            )
        if sentiment == "excited":
            return (
                "\n\n━━━ SENTIMENT GUIDANCE ━━━\n"
                "The customer sounds excited or celebratory. "
                "Match their warm energy. Ask about the occasion. "
                "Offer to note it as a special event on the reservation."
            )
        return ""   # neutral — no extra block needed
