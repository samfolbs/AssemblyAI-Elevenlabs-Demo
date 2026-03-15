"""
main.py — Samfolbs Restaurant AI
Entry point: load env, validate keys, run.
"""
import os
import sys
from dotenv import load_dotenv

load_dotenv()

from utils.logger import setup_logger
from config import Config
from core.restaurant_ai import RestaurantAI

logger = setup_logger()


def main() -> int:
    if not os.path.exists(".env"):
        print(
            "\n  .env file not found.\n"
            "    Copy .env.example → .env and fill in API keys.\n"
        )
        return 1

    try:
        Config.validate_api_keys()
    except RuntimeError as e:
        print(f"\n  {e}")
        print(
            "\n  Required variables:\n"
            "    ASSEMBLYAI_API_KEY=...\n"
            "    OPENAI_API_KEY=...\n"
            "    ELEVENLABS_API_KEY=...\n"
        )
        return 1

    try:
        RestaurantAI().run()
        return 0
    except KeyboardInterrupt:
        print("\n\nShutting down. Goodbye!")
        return 0
    except Exception as e:
        logger.error("Fatal error: %s", e, exc_info=True)
        print(f"\n  Fatal error: {e}\n    See {Config.LOG_FILE} for details.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
