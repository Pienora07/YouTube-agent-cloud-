"""Saari settings yahan hain. Values .env file ya environment variables se aati hain."""
import os
from pathlib import Path

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")
PEXELS_API_KEY = os.environ.get("PEXELS_API_KEY", "")

# Claude model jo script aur ideas likhega
CLAUDE_MODEL = os.environ.get("CLAUDE_MODEL", "claude-sonnet-5-5")

# Channel ki settings
NICHE = os.environ.get(
    "CHANNEL_NICHE",
    "Pakistan mein online earning, freelancing aur AI tools, beginners ke liye asaan Urdu videos",
)
# Narration Urdu script mein hoti hai (taake Urdu awaaz sahi bole).
# Title, description aur tags Roman Urdu + English keywords mein hote hain (log yahi search karte hain).
LANGUAGE = os.environ.get("VIDEO_LANGUAGE", "Urdu")
VOICE = os.environ.get("TTS_VOICE", "ur-PK-AsadNeural")  # edge-tts ki awaaz (free)
# Angrezi ke liye: en-US-GuyNeural ya en-US-JennyNeural

# Computer sust ho to .env mein VIDEO_WIDTH=1280 VIDEO_HEIGHT=720 kar do (tez banti hai)
VIDEO_W = int(os.environ.get("VIDEO_WIDTH", "1920"))
VIDEO_H = int(os.environ.get("VIDEO_HEIGHT", "1080"))
FPS = int(os.environ.get("VIDEO_FPS", "24"))
TARGET_MINUTES = int(os.environ.get("TARGET_MINUTES", "5"))

# Upload hamesha pehle private hota hai, tum khud dekh kar public karo
DEFAULT_PRIVACY = "private"

OUTPUT_DIR = Path(os.environ.get("OUTPUT_DIR", "output"))
OUTPUT_DIR.mkdir(exist_ok=True)

# Topics ki queue (har hafte naye viral topics yahan add karo)
TOPICS_FILE = Path(os.environ.get("TOPICS_FILE", "topics.json"))
