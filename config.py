import os
from dotenv import load_dotenv

load_dotenv()

DISCORD_BOT_TOKEN = os.getenv("DISCORD_BOT_TOKEN", "")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

BOT_NAME = os.getenv("BOT_NAME", "Airi")

ALLOWED_CHANNEL_IDS = [
    int(x.strip()) for x in os.getenv("ALLOWED_CHANNEL_IDS", "").split(",")
    if x.strip().isdigit()
]

DAILY_LIMIT = int(os.getenv("DAILY_LIMIT", "150"))
GLOBAL_COOLDOWN = int(os.getenv("GLOBAL_COOLDOWN", "15"))
USER_COOLDOWN = int(os.getenv("USER_COOLDOWN", "35"))
MAX_THREAD_REPLIES = int(os.getenv("MAX_THREAD_REPLIES", "5"))
EMOJI_RATE = float(os.getenv("EMOJI_RATE", "0.12"))

DB_PATH = "/root/chatv1/data/agent.db"
LOG_PATH = "/root/chatv1/logs/agent.log"
