"""Step 3: Har scene ki narration ko awaaz mein badalna (edge-tts, free + gTTS fallback)."""
import asyncio
import subprocess
from pathlib import Path

import edge_tts
import config


async def _synth(text: str, path: Path):
    await edge_tts.Communicate(text, config.VOICE).save(str(path))


def _gtts_fallback(text: str, path: Path):
    from gtts import gTTS

    lang = config.VOICE.split("-", 1)[0].lower() if "-" in config.VOICE else "ur"
    if lang not in ("ur", "en", "hi"):
        lang = "ur"
    gTTS(text=text, lang=lang).save(str(path))


def _silent_mp3(path: Path, seconds: float = 1.0):
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono",
            "-t", str(seconds), "-c:a", "libmp3lame", "-q:a", "4", str(path),
        ],
        check=True,
    )


async def _make_all(scenes: list[dict], audio_dir: Path) -> list[Path]:
    paths = []
    total = len(scenes)
    for i, scene in enumerate(scenes):
        p = audio_dir / f"scene_{i:03d}.mp3"
        text = str(scene.get("narration", "")).strip()
        if not text:
            _silent_mp3(p)
            paths.append(p)
            print(f"  awaaz tayyar (khamosh): scene {i + 1}/{total}")
            continue

        last_err: Exception | None = None
        for attempt in range(1, 5):  # cloud IPs par kabhi kabhi pehli koshish nakam hoti hai
            try:
                await _synth(text, p)
                if not p.exists() or p.stat().st_size == 0:
                    raise RuntimeError("edge-tts ne khali audio file banayi")
                last_err = None
                break
            except Exception as e:  # noqa: BLE001
                last_err = e
                if attempt < 4:
                    print(f"  awaaz mein masla ({e}), dobara koshish {attempt}/3...")
                    await asyncio.sleep(3 * attempt)

        if last_err is not None:
            print(f"  edge-tts nakam ({last_err}), gTTS fallback chala raha hoon...")
            try:
                _gtts_fallback(text, p)
                if not p.exists() or p.stat().st_size == 0:
                    raise RuntimeError("gTTS ne khali audio file banayi")
            except Exception as fb_err:  # noqa: BLE001
                raise RuntimeError(
                    f"Awaaz nahi ban saki (scene {i + 1}): edge-tts={last_err}; gTTS={fb_err}"
                ) from fb_err

        paths.append(p)
        print(f"  awaaz tayyar: scene {i + 1}/{total}")
    return paths


def make_voiceovers(scenes: list[dict], workdir: Path) -> list[Path]:
    audio_dir = workdir / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)
    return asyncio.run(_make_all(scenes, audio_dir))
