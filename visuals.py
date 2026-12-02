"""Step 4: Pexels se free stock videos download karna."""
from pathlib import Path
import time
import requests
import config

API = "https://api.pexels.com/videos/search"


def _download(url: str, path: Path):
    tmp = path.with_suffix(".tmp")
    for attempt in range(1, 4):
        try:
            with requests.get(
                url,
                stream=True,
                timeout=60,
                headers={"User-Agent": "YouTubeAgent/1.0"},
            ) as r:
                r.raise_for_status()
                with open(tmp, "wb") as f:
                    for chunk in r.iter_content(1 << 20):
                        if chunk:
                            f.write(chunk)
            if not tmp.exists() or tmp.stat().st_size == 0:
                raise RuntimeError("Khali video file download hui")
            tmp.replace(path)
            return
        except Exception:  # noqa: BLE001
            if tmp.exists():
                tmp.unlink(missing_ok=True)
            if attempt == 3:
                raise
            time.sleep(2 * attempt)


def _pick_mp4(videos: list[dict]) -> str | None:
    candidates = []
    for v in videos:
        for f in v.get("video_files", []):
            if f.get("file_type") == "video/mp4" and f.get("link"):
                candidates.append(f)
    if not candidates:
        return None
    candidates.sort(key=lambda f: abs((f.get("width") or 0) - config.VIDEO_W))
    return candidates[0]["link"]


def fetch_clip(query: str, path: Path) -> Path:
    if not config.PEXELS_API_KEY:
        raise RuntimeError("PEXELS_API_KEY khali hai. .env ya GitHub Secrets mein add karo.")

    headers = {
        "Authorization": config.PEXELS_API_KEY,
        "User-Agent": "YouTubeAgent/1.0",
    }
    search_queries = [q for q in (query.strip(), "abstract background", "technology") if q]

    link = None
    for q in search_queries:
        params = {"query": q, "per_page": 5, "orientation": "landscape"}
        r = requests.get(API, headers=headers, params=params, timeout=30)
        r.raise_for_status()
        videos = r.json().get("videos", [])
        link = _pick_mp4(videos)
        if link:
            break

    if not link:
        raise RuntimeError(f"'{query}' ke liye koi MP4 video nahi mila")

    _download(link, path)
    return path


def fetch_all(scenes: list[dict], workdir: Path) -> list[Path]:
    vid_dir = workdir / "clips"
    vid_dir.mkdir(parents=True, exist_ok=True)
    out = []
    for i, scene in enumerate(scenes):
        p = vid_dir / f"scene_{i:03d}.mp4"
        q = scene.get("visual_query", "abstract background")
        fetch_clip(q, p)
        out.append(p)
        print(f"  video clip mili: scene {i + 1}/{len(scenes)} ({q})")
    return out
