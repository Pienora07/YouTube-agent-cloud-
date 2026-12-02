"""Unit and integration tests for YouTube Agent pipeline."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import config  # noqa: E402
import ideas  # noqa: E402
import main as cli  # noqa: E402
import scriptgen  # noqa: E402
import topics  # noqa: E402


def _has_module(name: str) -> bool:
    try:
        __import__(name)
        return True
    except ImportError:
        return False


class TestConfigAndTopics(unittest.TestCase):
    def test_empty_env_strings_fall_back_to_defaults(self):
        with mock.patch.dict(os.environ, {"VIDEO_WIDTH": "", "VIDEO_FPS": "  "}):
            self.assertEqual(config._env_int("VIDEO_WIDTH", 1280), 1280)
            self.assertEqual(config._env_int("VIDEO_FPS", 24), 24)
            self.assertEqual(config._env("VIDEO_WIDTH", "fallback"), "fallback")

    def test_topics_queue_load_next_mark(self):
        with tempfile.TemporaryDirectory() as td:
            tf = Path(td) / "topics.json"
            sample = [
                {"topic": "First", "status": "made"},
                {"topic": "Second", "status": "pending"},
            ]
            with mock.patch.object(config, "TOPICS_FILE", tf):
                topics.save(sample)
                self.assertEqual(len(topics.load()), 2)
                nxt = topics.next_topic()
                self.assertIsNotNone(nxt)
                self.assertEqual(nxt["topic"], "Second")
                topics.mark("Second", "made")
                self.assertIsNone(topics.next_topic())

    def test_repo_topics_and_seed_script_are_valid(self):
        items = json.loads((ROOT / "topics.json").read_text(encoding="utf-8"))
        self.assertGreater(len(items), 0)
        seed = scriptgen.load_script(str(ROOT / "script_online_earning_roadmap.json"))
        self.assertIn("title", seed)
        self.assertGreater(len(seed["scenes"]), 0)


class TestIdeasAndScriptGen(unittest.TestCase):
    def test_extract_json_handles_markdown_fences_and_prose(self):
        raw = "Here are your ideas:\n```json\n[{\"title\": \"Test\", \"hook\": \"Hi\", \"why\": \"Good\"}]\n```\nNotes: [ignore]"
        parsed = ideas._extract_json(raw)
        self.assertIsInstance(parsed, list)
        self.assertEqual(parsed[0]["title"], "Test")

    def test_extract_json_raises_clear_error_when_missing(self):
        with self.assertRaises(ValueError):
            ideas._extract_json("No json here at all")

    def test_generate_ideas_requires_api_key(self):
        with mock.patch.object(config, "ANTHROPIC_API_KEY", ""):
            with self.assertRaises(RuntimeError):
                ideas.generate_ideas()

    def test_validate_script_cleans_and_defaults(self):
        data = {
            "title": "My Video",
            "scenes": [
                {"narration": "   ", "visual_query": "skip"},
                {"narration": "Salam Pakistan", "visual_query": "", "on_screen_text": "Intro"},
            ],
        }
        cleaned = scriptgen._validate_script(data)
        self.assertEqual(len(cleaned["scenes"]), 1)
        self.assertEqual(cleaned["scenes"][0]["visual_query"], "person working laptop")
        self.assertEqual(cleaned["thumbnail_text"], "My Video")


class TestSlugAndWorkflowFiles(unittest.TestCase):
    def test_slug_sanitizes_quotes_and_spaces(self):
        s = cli.slug("Don't fall for scams: 2026!")
        self.assertNotIn("'", s)
        self.assertTrue(len(s) <= 40)

    def test_required_repo_files_exist_and_non_empty(self):
        for rel in (
            ".env.example",
            ".gitignore",
            ".github/workflows/make_video.yml",
            "make_video.yml",
            "requirements.txt",
        ):
            p = ROOT / rel
            self.assertTrue(p.exists(), f"Missing {rel}")
            self.assertGreater(p.stat().st_size, 0, f"Empty {rel}")
        wf = (ROOT / ".github/workflows/make_video.yml").read_text(encoding="utf-8")
        self.assertIn('python-version: "3.12"', wf)
        self.assertIn("fonts-dejavu-core", wf)
        self.assertIn("VIDEO_CREATED", wf)


@unittest.skipUnless(_has_module("requests"), "requests not installed")
class TestVisuals(unittest.TestCase):
    def test_pick_mp4_prefers_nearest_width(self):
        import visuals

        videos = [
            {"video_files": [{"file_type": "video/webm", "width": 1280, "link": "https://x/1.webm"}]},
            {
                "video_files": [
                    {"file_type": "video/mp4", "width": 640, "link": "https://x/sd.mp4"},
                    {"file_type": "video/mp4", "width": 1280, "link": "https://x/hd.mp4"},
                ]
            },
        ]
        with mock.patch.object(config, "VIDEO_W", 1280):
            self.assertEqual(visuals._pick_mp4(videos), "https://x/hd.mp4")


@unittest.skipUnless(_has_module("PIL") and _has_module("numpy"), "Pillow/numpy not installed")
class TestCharacterThumbnailAndAssemble(unittest.TestCase):
    def test_character_thumbnail_and_video_build(self):
        import assemble
        import character
        import thumbnail

        img = character.render(3, True, 400)
        self.assertEqual(img.height, 400)

        with tempfile.TemporaryDirectory() as td:
            td_path = Path(td)
            thumb_path = td_path / "thumb.jpg"
            thumbnail.make_thumbnail("ONLINE EARNING", thumb_path)
            self.assertTrue(thumb_path.exists() and thumb_path.stat().st_size > 1000)

            clip_path = td_path / "clip.mp4"
            audio_path = td_path / "audio.mp3"
            out_path = td_path / "final.mp4"

            subprocess.run(
                [
                    "ffmpeg", "-y", "-loglevel", "error",
                    "-f", "lavfi", "-i", "color=c=blue:s=320x180:d=1",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", str(clip_path),
                ],
                check=True,
            )
            subprocess.run(
                [
                    "ffmpeg", "-y", "-loglevel", "error",
                    "-f", "lavfi", "-i", "sine=frequency=440:duration=0.8",
                    "-c:a", "libmp3lame", str(audio_path),
                ],
                check=True,
            )

            with mock.patch.object(config, "VIDEO_W", 320), mock.patch.object(config, "VIDEO_H", 180), mock.patch.object(config, "FPS", 12):
                scenes = [{"narration": "test", "visual_query": "blue", "on_screen_text": "Test Label"}]
                assemble.build_video(scenes, [clip_path], [audio_path], out_path, td_path)
            self.assertTrue(out_path.exists() and out_path.stat().st_size > 1000)


class TestVoice(unittest.TestCase):
    def test_voice_empty_narration_and_gtts_fallback(self):
        fake_edge_tts = type("edge_tts", (), {})

        class FailingComm:
            def __init__(self, text, voice):
                pass

            async def save(self, out):
                raise RuntimeError("403 from cloud IP")

        fake_edge_tts.Communicate = FailingComm

        fake_gtts_mod = type("gtts", (), {})

        class FakeGTTS:
            def __init__(self, text, lang):
                self.text = text
                self.lang = lang

            def save(self, out):
                Path(out).write_bytes(b"ID3fake-mp3-data")

        fake_gtts_mod.gTTS = FakeGTTS

        with mock.patch.dict(sys.modules, {"edge_tts": fake_edge_tts, "gtts": fake_gtts_mod}):
            import importlib
            import voice
            importlib.reload(voice)

            with tempfile.TemporaryDirectory() as td:
                td_path = Path(td)
                with mock.patch("asyncio.sleep", new=mock.AsyncMock()):
                    out = voice.make_voiceovers(
                        [{"narration": "   "}, {"narration": "سلام پاکستان"}],
                        td_path,
                    )
                self.assertEqual(len(out), 2)
                self.assertTrue(all(p.exists() and p.stat().st_size > 0 for p in out))


if __name__ == "__main__":
    unittest.main()
