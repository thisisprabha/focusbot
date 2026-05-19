"""Environment config for FocusBot."""
import os
from dotenv import load_dotenv

load_dotenv()

DISCORD_TOKEN = os.getenv("DISCORD_TOKEN", "")
DISCORD_GUILD_ID = os.getenv("DISCORD_GUILD_ID", "")
GITHUB_WEBHOOK_SECRET = os.getenv("GITHUB_WEBHOOK_SECRET", "top_secret_change_me")
DATABASE_PATH = os.getenv("DATABASE_PATH", "focusbot.db")
FOCUS_DURATION_MIN = int(os.getenv("FOCUS_DURATION_MIN", "25"))

if not DISCORD_TOKEN:
    raise RuntimeError("DISCORD_TOKEN not set. Add it to .env")
