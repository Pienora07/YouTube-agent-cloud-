"""Check karta hai ke sab kuch tayyar hai ya nahi, aur kya theek karna hai.
Chalao: python doctor.py
"""
import importlib
import os
import shutil
import sys
from pathlib import Path

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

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
    bad("ffmpeg nahi mila", "https://ffmpeg.org se install karo (Windows: 'winget install ffmpeg')")

print("\nPackages:")
needed = {
    "anthropic": "anthropic",
    "dotenv": "python-dotenv",
    "edge_tts": "edge-tts",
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

print("\nKeys (.env file):")
if Path(".env").exists():
    ok(".env mil gayi")
else:
    bad(".env nahi mili", ".env.example ko copy kar ke .env naam do")

if os.environ.get("PEXELS_API_KEY", "").strip() not in ("", "your_key_here"):
    ok("PEXELS_API_KEY")
else:
    bad("PEXELS_API_KEY khali hai", "https://www.pexels.com/api/ se free key lo aur .env mein daalo")

if os.environ.get("ANTHROPIC_API_KEY", "").strip() not in ("", "your_key_here"):
    ok("ANTHROPIC_API_KEY")
else:
    print("  [INFO] ANTHROPIC_API_KEY khali hai. Pehle se likhi script wale topics phir bhi chalein ge,"
          "\n         lekin naye topics ki script khud banane ke liye ye key chahiye.")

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
