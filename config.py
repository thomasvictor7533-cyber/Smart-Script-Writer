"""
Configuration loader for the Smart Script Writer bot.
Reads all secrets/settings from environment variables (.env file).
"""
import os
from dotenv import load_dotenv

load_dotenv()

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")

# Which AI provider to use: "anthropic" or "openai"
AI_PROVIDER = os.getenv("AI_PROVIDER", "anthropic").lower()

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
ANTHROPIC_MODEL = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-6")

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o")

# Max tokens for generated scripts
MAX_TOKENS = int(os.getenv("MAX_TOKENS", "1500"))


def validate_config():
    """Raise a clear error if required settings are missing."""
    missing = []
    if not TELEGRAM_BOT_TOKEN:
        missing.append("TELEGRAM_BOT_TOKEN")

    if AI_PROVIDER == "anthropic" and not ANTHROPIC_API_KEY:
        missing.append("ANTHROPIC_API_KEY")
    elif AI_PROVIDER == "openai" and not OPENAI_API_KEY:
        missing.append("OPENAI_API_KEY")
    elif AI_PROVIDER not in ("anthropic", "openai"):
        missing.append("AI_PROVIDER (must be 'anthropic' or 'openai')")

    if missing:
        raise EnvironmentError(
            f"Missing required config: {', '.join(missing)}. "
            f"Copy .env.example to .env and fill in your values."
        )
