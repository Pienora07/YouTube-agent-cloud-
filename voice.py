"""Step 3: Har scene ki narration ko awaaz mein badalna (edge-tts, free)."""
import asyncio
import time
from pathlib import Path
import edge_tts
import config


async def _synth(text: str, path: Path):
    await edge_tts.Communicate(text, config.VOICE).save(str(path))


def make_voiceovers(scenes: list[dict], workdir: Path) -> list[Path]:
    audio_dir = workdir / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)
    paths = []
    for i, scene in enumerate(scenes):
        p = audio_dir / f"scene_{i:03d}.mp3"
        for attempt in range(1, 5):  # cloud IPs par kabhi kabhi pehli koshish nakam hoti hai
            try:
                asyncio.run(_synth(scene["narration"], p))
                break
            except Exception as e:  # noqa: BLE001
                if attempt == 4:
                    raise RuntimeError(f"Awaaz nahi ban saki (scene {i + 1}): {e}") from e
                print(f"  awaaz mein masla ({e}), dobara koshish {attempt}/3...")
                time.sleep(3 * attempt)
        paths.append(p)
        print(f"  awaaz tayyar: scene {i + 1}/{len(scenes)}")
    return paths
