"""Check karta hai ke sab kuch tayyar hai ya nahi, aur kya theek karna hai.
Chalao: python doctor.py
"""
import argparse
import importlib
import os
import shutil
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

parser = argparse.ArgumentParser(add_help=False)
parser.add_argument("--ci", action="store_true")
args, _ = parser.parse_known_args()
IS_CI = args.ci or os.environ.get("CI", "").lower() == "true" or os.environ.get("GITHUB_ACTIONS", "").lower() == "true"

problems = []


def ok(msg):
    print(f"  [OK]   {msg}")


def bad(msg, fix):
    print(f"  [FIX]  {msg}")
    print(f"         -> {fix}")
    problems.append(msg)


print("Python:")
if sys.version_info >= (3, 10):
    ok(f"Python {sys.version.split()[0]}")
else:
    bad("Python purana hai", "Python 3.10 ya naya install karo")

print("\nProgram:")
if shutil.which("ffmpeg"):
    ok("ffmpeg mila")
else:
    bad("ffmpeg nahi mila", "https://ffmpeg.org se install karo (Ubuntu: 'sudo apt-get install ffmpeg')")

print("\nPackages:")
needed = {
    "anthropic": "anthropic",
    "dotenv": "python-dotenv",
    "edge_tts": "edge-tts",
    "gtts": "gTTS",
    "requests": "requests",
    "numpy": "numpy",
    "PIL": "pillow",
    "googleapiclient": "google-api-python-client",
    "google_auth_oauthlib": "google-auth-oauthlib",
}
for mod, pkg in needed.items():
    try:
        importlib.import_module(mod)
        ok(pkg)
    except ImportError:
        bad(f"{pkg} install nahi", "pip install -r requirements.txt")

print("\nFonts:")
try:
    import character
    f = character.font(24)
    ok(f"Font tayyar ({getattr(f, 'path', 'default')})")
except Exception as e:  # noqa: BLE001
    print(f"  [INFO] Font check skip ({e})")

print("\nKeys (.env / Secrets):")
if Path(".env").exists():
    ok(".env mil gayi")
elif IS_CI:
    ok("CI mode: environment variables / GitHub Secrets istemal ho rahe hain")
else:
    bad(".env nahi mili", ".env.example ko copy kar ke .env naam do")

if os.environ.get("PEXELS_API_KEY", "").strip() not in ("", "your_key_here", "your_pexels_api_key_here"):
    ok("PEXELS_API_KEY")
else:
    bad("PEXELS_API_KEY khali hai", "https://www.pexels.com/api/ se free key lo aur .env / GitHub Secrets mein daalo")

if os.environ.get("ANTHROPIC_API_KEY", "").strip() not in ("", "your_key_here", "your_anthropic_api_key_here"):
    ok("ANTHROPIC_API_KEY")
else:
    print("  [INFO] ANTHROPIC_API_KEY khali hai. Pehle se likhi script wale topics phir bhi chalein ge,"
          "\n         lekin naye topics ki script khud banane ke liye ye key chahiye.")

if not IS_CI:
    print("\nUpload (optional, sirf upload ke waqt chahiye):")
    if Path("client_secret.json").exists():
        ok("client_secret.json mili")
    else:
        print("  [INFO] client_secret.json nahi mili. Upload se pehle Google Cloud se bana kar rakho (README dekho).")

print("\nTopics:")
try:
    import topics as tq
    items = tq.load()
    pending = [t for t in items if t.get("status", "pending") == "pending"]
    ok(f"{len(items)} topics, {len(pending)} pending")
except Exception as e:  # noqa: BLE001
    bad(f"topics.json mein masla: {e}", "topics.json ko theek karo")

print()
if problems:
    print(f"{len(problems)} cheezein theek karni hain (upar [FIX] dekho).")
    sys.exit(1)
print("Sab tayyar hai! Ab chalao: python main.py next")
