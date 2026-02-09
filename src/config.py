import os
from dataclasses import dataclass

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    bot_token: str
    gemini_api_key: str
    gemini_model: str
    db_path: str
    max_history_messages: int


def load_settings() -> Settings:
    load_dotenv()

    bot_token = os.getenv("BOT_TOKEN", "").strip()
    gemini_api_key = os.getenv("GEMINI_API_KEY", "").strip()
    gemini_model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash").strip()
    db_path = os.getenv("DB_PATH", "bot.db").strip()
    max_history_messages = int(os.getenv("MAX_HISTORY_MESSAGES", "20"))

    if not bot_token:
        raise RuntimeError("BOT_TOKEN is missing")
    if not gemini_api_key:
        raise RuntimeError("GEMINI_API_KEY is missing")

    return Settings(
        bot_token=bot_token,
        gemini_api_key=gemini_api_key,
        gemini_model=gemini_model,
        db_path=db_path,
        max_history_messages=max_history_messages,
    )
