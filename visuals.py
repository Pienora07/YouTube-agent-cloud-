"""Step 4: Pexels se free stock videos download karna."""
from pathlib import Path
import requests
import config

API = "https://api.pexels.com/videos/search"


def _download(url: str, path: Path):
    with requests.get(url, stream=True, timeout=60) as r:
        r.raise_for_status()
        with open(path, "wb") as f:
            for chunk in r.iter_content(1 << 20):
                f.write(chunk)


def fetch_clip(query: str, path: Path) -> Path:
    headers = {"Authorization": config.PEXELS_API_KEY}
    params = {"query": query, "per_page": 5, "orientation": "landscape"}
    r = requests.get(API, headers=headers, params=params, timeout=30)
    r.raise_for_status()
    videos = r.json().get("videos", [])
    if not videos:
        # kuch na mile to aam sa fallback
        params["query"] = "abstract background"
        r = requests.get(API, headers=headers, params=params, timeout=30)
        r.raise_for_status()
        videos = r.json().get("videos", [])
    if not videos:
        raise RuntimeError(f"'{query}' ke liye koi video nahi mila")

    # sab se munasib HD file chuno (1920 wide ke qareeb)
    files = [f for f in videos[0]["video_files"] if f.get("file_type") == "video/mp4"]
    files.sort(key=lambda f: abs((f.get("width") or 0) - config.VIDEO_W))
    _download(files[0]["link"], path)
    return path


def fetch_all(scenes: list[dict], workdir: Path) -> list[Path]:
    vid_dir = workdir / "clips"
    vid_dir.mkdir(parents=True, exist_ok=True)
    out = []
    for i, scene in enumerate(scenes):
        p = vid_dir / f"scene_{i:03d}.mp4"
        fetch_clip(scene["visual_query"], p)
        out.append(p)
        print(f"  video clip mili: scene {i + 1}/{len(scenes)} ({scene['visual_query']})")
    return out
