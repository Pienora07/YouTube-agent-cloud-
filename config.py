"""Saari settings yahan hain. Values .env file ya environment variables se aati hain."""
import os
from pathlib import Path

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

def _env(key: str, default: str) -> str:
    val = os.environ.get(key, "").strip()
    return val if val else default


def _env_int(key: str, default: int) -> int:
    val = os.environ.get(key, "").strip()
    return int(val) if val else default


ANTHROPIC_API_KEY = _env("ANTHROPIC_API_KEY", "")
PEXELS_API_KEY = _env("PEXELS_API_KEY", "")

# Claude model jo script aur ideas likhega
CLAUDE_MODEL = _env("CLAUDE_MODEL", "claude-sonnet-5-5")

# Channel ki settings
NICHE = _env(
    "CHANNEL_NICHE",
    "Pakistan mein online earning, freelancing aur AI tools, beginners ke liye asaan Urdu videos",
)
# Narration Urdu script mein hoti hai (taake Urdu awaaz sahi bole).
# Title, description aur tags Roman Urdu + English keywords mein hote hain (log yahi search karte hain).
LANGUAGE = _env("VIDEO_LANGUAGE", "Urdu")
VOICE = _env("TTS_VOICE", "ur-PK-AsadNeural")  # edge-tts ki awaaz (free)
# Angrezi ke liye: en-US-GuyNeural ya en-US-JennyNeural

# Computer sust ho to .env mein VIDEO_WIDTH=1280 VIDEO_HEIGHT=720 kar do (tez banti hai)
VIDEO_W = _env_int("VIDEO_WIDTH", 1920)
VIDEO_H = _env_int("VIDEO_HEIGHT", 1080)
FPS = _env_int("VIDEO_FPS", 24)
TARGET_MINUTES = _env_int("TARGET_MINUTES", 5)

# Upload hamesha pehle private hota hai, tum khud dekh kar public karo
DEFAULT_PRIVACY = "private"

OUTPUT_DIR = Path(_env("OUTPUT_DIR", "output"))
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Topics ki queue (har hafte naye viral topics yahan add karo)
TOPICS_FILE = Path(_env("TOPICS_FILE", "topics.json"))
