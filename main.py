"""YouTube Agent: idea se upload tak.

Istemal:
  python main.py topics                     # queue mein kon se topics hain
  python main.py next                       # queue ka agla topic: video banao (upload nahi)
  python main.py make "Topic yahan"         # apna topic: video banao (upload nahi)
  python main.py upload output/<folder>     # review ke baad upload karo (private)
  python main.py auto                       # agla topic banao + review ka sawal + upload
  python main.py ideas                      # Claude se naye topic ideas
"""
import argparse
import json
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import config
import topics as tq
from ideas import generate_ideas
from scriptgen import generate_script, load_script


def slug(text: str) -> str:
    s = re.sub(r"[^\w\-]+", "_", text, flags=re.UNICODE).strip("_")
    return s[:40] or "video"


def cmd_ideas(_):
    for i, idea in enumerate(generate_ideas(), 1):
        print(f"\n{i}. {idea['title']}\n   hook: {idea['hook']}\n   kyun: {idea['why']}")


def cmd_topics(_):
    items = tq.load()
    if not items:
        print(f"{config.TOPICS_FILE} khali ya maujood nahi.")
    for i, t in enumerate(items, 1):
        print(f"{i}. [{t.get('status', 'pending')}] {t['topic']}")


def _make(topic: str, keyword: str = "", script_file: str = "") -> Path:
    # in imports yahan hain taake `ideas`/`topics` commands ko numpy/ffmpeg ki zaroorat na ho
    from voice import make_voiceovers
    from visuals import fetch_all
    from assemble import build_video
    from thumbnail import make_thumbnail

    workdir = config.OUTPUT_DIR / slug(topic)
    workdir.mkdir(parents=True, exist_ok=True)

    if script_file and Path(script_file).exists():
        print(f"1/5 pehle se likhi script istemal ho rahi hai: {script_file}")
        meta = load_script(script_file)
    else:
        print("1/5 script likh raha hoon (Claude API)...")
        meta = generate_script(topic, keyword)
    (workdir / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")

    print("2/5 awaaz bana raha hoon...")
    audio = make_voiceovers(meta["scenes"], workdir)

    print("3/5 video clips la raha hoon...")
    clips = fetch_all(meta["scenes"], workdir)

    print("4/5 2D character aur video bana raha hoon (thora waqt lagta hai)...")
    video = build_video(meta["scenes"], clips, audio, workdir / "final.mp4", workdir)

    print("5/5 thumbnail bana raha hoon...")
    make_thumbnail(meta.get("thumbnail_text", meta["title"][:20]), workdir / "thumbnail.jpg")

    print(f"\nTayyar! Pehle dekh lo: {video}")
    todo = meta.get("creator_todo", [])
    if todo:
        print("\nUpload se pehle ye cheezein khud jodo (video mein asli value ke liye):")
        for t in todo:
            print(f"  - {t}")
    print(f"\nPhir: python main.py upload {workdir}")
    return workdir


def cmd_make(args) -> Path:
    return _make(args.topic, getattr(args, "keyword", ""), getattr(args, "script", ""))


def _next_item():
    item = tq.next_topic()
    if not item:
        print("Queue mein koi pending topic nahi. topics.json mein naye topics daalo.")
        return None
    print(f"Agla topic: {item['topic']}")
    return item


def cmd_next(_):
    item = _next_item()
    if item:
        _make(item["topic"], item.get("keyword", ""), item.get("script_file", ""))
        tq.mark(item["topic"], "made")


def cmd_upload(args):
    from uploader import upload

    workdir = Path(args.folder)
    meta_path = workdir / "meta.json"
    video_path = workdir / "final.mp4"
    if not meta_path.exists() or not video_path.exists():
        raise FileNotFoundError(f"'{workdir}' mein meta.json ya final.mp4 nahi mili.")
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    url = upload(video_path, meta, workdir / "thumbnail.jpg")
    print(f"\nUpload ho gayi (private): {url}\nYouTube Studio mein dekh kar public karo.")


def cmd_auto(_):
    item = _next_item()
    if not item:
        return
    workdir = _make(item["topic"], item.get("keyword", ""), item.get("script_file", ""))
    tq.mark(item["topic"], "made")
    if input("\nVideo dekh li aur creator_todo jod diya? Upload karoon? (y/n): ").strip().lower() == "y":
        cmd_upload(argparse.Namespace(folder=str(workdir)))
        tq.mark(item["topic"], "uploaded")


def main():
    p = argparse.ArgumentParser(description="YouTube Agent")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("ideas").set_defaults(fn=cmd_ideas)
    sub.add_parser("topics").set_defaults(fn=cmd_topics)
    sub.add_parser("next").set_defaults(fn=cmd_next)
    sub.add_parser("auto").set_defaults(fn=cmd_auto)
    m = sub.add_parser("make")
    m.add_argument("topic")
    m.add_argument("--keyword", default="")
    m.add_argument("--script", default="")
    m.set_defaults(fn=cmd_make)
    u = sub.add_parser("upload"); u.add_argument("folder"); u.set_defaults(fn=cmd_upload)
    args = p.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
