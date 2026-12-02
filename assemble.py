"""Step 5: 2D character bolta hai, side par stock clips ek panel mein andar/bahar aati hain.

Har scene ek chhoti video bannati hai (frames Pillow se, encoding ffmpeg se), phir sab jor di jati hain.
Character aur panel har scene mein side badalte hain.
"""
import math
import subprocess
import tempfile
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import character
import config

TAIL = 0.35        # har scene ke aakhir mein khamoshi (seconds)
SLIDE_IN = 0.45
SLIDE_OUT = 0.35

PALETTES = [
    ((20, 33, 61), (38, 78, 128)),
    ((38, 24, 66), (96, 56, 148)),
    ((12, 58, 70), (30, 124, 124)),
    ((60, 28, 36), (136, 64, 74)),
    ((18, 52, 40), (44, 114, 74)),
]


def _run(cmd):
    r = subprocess.run(cmd, capture_output=True)
    if r.returncode != 0:
        raise RuntimeError(f"ffmpeg nakam: {r.stderr.decode(errors='ignore')[-500:]}")


def _envelope(audio_path: Path, fps: int):
    """Awaaz ki shiddat har frame ke liye (0..1) taake muh khule band ho."""
    with tempfile.TemporaryDirectory() as td:
        wav = Path(td) / "a.wav"
        _run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(audio_path),
              "-ac", "1", "-ar", "16000", str(wav)])
        with wave.open(str(wav)) as w:
            sr = w.getframerate()
            raw = w.readframes(w.getnframes())
    x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    if len(x) == 0 or sr <= 0:
        return np.zeros(max(1, fps), dtype=np.float32), 1.0
    dur = len(x) / sr
    n = max(1, int(math.ceil(dur * fps)))
    spf = sr / fps
    rms = np.zeros(n, dtype=np.float32)
    for i in range(n):
        seg = x[int(i * spf):int((i + 1) * spf)]
        if len(seg):
            rms[i] = float(np.sqrt(np.mean(seg ** 2)))
    ref = max(float(np.percentile(rms, 90)), 1e-5)
    env = np.clip(rms / ref, 0, 1.0)
    env[env < 0.12] = 0.0
    out = np.zeros_like(env)
    prev = 0.0
    for i, v in enumerate(env):
        prev = v if v > prev else prev * 0.55 + v * 0.45   # jaldi khulay, aahista band ho
        out[i] = prev
    return np.clip(out, 0, 1), dur


def _background(w, h, palette):
    top, bot = palette
    t = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
    arr = (np.array(top, dtype=np.float32) * (1 - t) + np.array(bot, dtype=np.float32) * t)
    arr = np.repeat(arr, w, axis=1).astype(np.uint8)
    img = Image.fromarray(arr, "RGB").convert("RGBA")
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    d.ellipse([-int(w * .1), int(h * .55), int(w * .3), int(h * 1.2)], fill=(255, 255, 255, 18))
    d.ellipse([int(w * .7), -int(h * .3), int(w * 1.1), int(h * .35)], fill=(255, 255, 255, 14))
    return Image.alpha_composite(img, ov).convert("RGB")


def _panel_frames(clip_path, pw, ph, fps, n):
    cmd = ["ffmpeg", "-loglevel", "error", "-stream_loop", "-1", "-i", str(clip_path), "-an",
           "-vf", f"fps={fps},scale={pw}:{ph}:force_original_aspect_ratio=increase,crop={pw}:{ph}",
           "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    size = pw * ph * 3
    try:
        while True:
            buf = proc.stdout.read(size)
            if len(buf) < size:
                return
            yield Image.frombuffer("RGB", (pw, ph), buf, "raw", "RGB", 0, 1)
    finally:
        if proc.stdout:
            proc.stdout.close()
        if proc.poll() is None:
            proc.kill()
        proc.wait()


def _ease_out(t):
    return 1 - (1 - t) ** 3


def _ease_in(t):
    return t ** 3


def _label_image(text, h, max_w=None):
    tmp = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    font_size = max(14, int(h * 0.043))
    padx, pady = int(h * 0.03), int(h * 0.014)
    while font_size > 12:
        f = character.font(font_size)
        bb = tmp.textbbox((0, 0), text, font=f)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        if max_w is None or tw + 2 * padx <= max_w:
            break
        font_size -= 2
    img = Image.new("RGBA", (tw + 2 * padx, th + 2 * pady + 6), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, img.width - 1, img.height - 1], radius=img.height // 2, fill=(10, 14, 28, 225))
    d.text((padx - bb[0], pady - bb[1]), text, font=f, fill=(255, 214, 10))
    return img


def _render_scene(idx, scene, clip_path, audio_path, seg_path):
    W, H, fps = config.VIDEO_W, config.VIDEO_H, config.FPS
    env, dur = _envelope(audio_path, fps)
    n = int(math.ceil((dur + TAIL) * fps))

    char_on_left = idx % 2 == 0
    bg = _background(W, H, PALETTES[idx % len(PALETTES)])

    # character ki jagah
    char_h = int(H * 0.98)
    ref = character.render(0, False, char_h)
    cw = ref.width
    cx = int(W * 0.02) if char_on_left else W - cw - int(W * 0.02)
    cy = H - char_h + int(H * 0.08)

    # panel (stock clip) ki jagah
    B = max(4, int(H * 0.008))                      # safed border
    pw = int(W * 0.50)
    ph = int(pw * 9 / 16)
    tw, th = pw + 2 * B, ph + 2 * B
    px = W - tw - int(W * 0.04) if char_on_left else int(W * 0.04)
    py = int(H * 0.13)
    radius = int(H * 0.03)

    border = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    ImageDraw.Draw(border).rounded_rectangle([0, 0, tw - 1, th - 1], radius=radius + B, fill=(255, 255, 255, 255))
    mask = Image.new("L", (pw, ph), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, pw - 1, ph - 1], radius=radius, fill=255)

    SH = int(H * 0.03)
    shadow = Image.new("RGBA", (tw + 2 * SH, th + 2 * SH), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle([SH, SH, SH + tw, SH + th], radius=radius, fill=(0, 0, 0, 120))
    shadow = shadow.filter(ImageFilter.GaussianBlur(SH / 2))

    label = _label_image(scene["on_screen_text"], H, max_w=tw) if scene.get("on_screen_text") else None

    frames = _panel_frames(clip_path, pw, ph, fps, n)
    last = Image.new("RGB", (pw, ph), (30, 30, 40))

    with tempfile.TemporaryFile() as log:
        cmd = ["ffmpeg", "-y", "-loglevel", "error",
               "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
               "-i", str(audio_path), "-filter_complex", "[1:a]apad[a]",
               "-map", "0:v", "-map", "[a]",
               "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p",
               "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-ac", "2",
               "-t", f"{n / fps:.3f}", str(seg_path)]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=log)

        off_x = W + SH if not char_on_left else -(tw + SH)   # panel kis taraf se aaye
        blink_period = int(fps * 3.7)
        try:
            for f in range(n):
                t = f / fps
                fr = next(frames, None)
                if fr is not None:
                    last = fr
                base = bg.copy()

                # panel andar aaye, aakhir mein bahar jaye
                if t < SLIDE_IN:
                    k = _ease_out(t / SLIDE_IN)
                elif t > (n / fps) - SLIDE_OUT:
                    k = 1 - _ease_in(min(1, (t - ((n / fps) - SLIDE_OUT)) / SLIDE_OUT))
                else:
                    k = 1.0
                x = int(off_x + (px - off_x) * k)

                card = border.copy()
                card.paste(last, (B, B), mask)
                base.paste(shadow, (x - SH, py - SH + int(H * 0.012)), shadow)
                base.paste(card, (x, py), card)
                if label is not None:
                    base.paste(label, (x + (tw - label.width) // 2, py + th + int(H * 0.025)), label)

                # character
                level = int(round(float(env[f]) * 5)) if f < len(env) else 0
                blink = (f % blink_period) in range(0, 4)
                img = character.render(level, blink, char_h)
                bob = int(math.sin(2 * math.pi * t * 0.8) * H * 0.006 + (level / 5) * H * 0.006)
                base.paste(img, (cx, cy + bob), img)

                proc.stdin.write(base.tobytes())
        except BrokenPipeError:
            pass
        finally:
            try:
                proc.stdin.close()
            except Exception:  # noqa: BLE001
                pass
            proc.wait()
            frames.close()
        if proc.returncode != 0:
            log.seek(0)
            raise RuntimeError(f"ffmpeg nakam: {log.read().decode(errors='ignore')[-500:]}")


def build_video(scenes, clip_paths, audio_paths, out_path: Path, workdir: Path) -> Path:
    if not scenes:
        raise ValueError("Scenes khali hain, video nahi ban sakti.")
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    seg_dir = Path(workdir) / "segments"
    seg_dir.mkdir(parents=True, exist_ok=True)
    segs = []
    total = len(scenes)
    for i, (scene, clip, audio) in enumerate(zip(scenes, clip_paths, audio_paths)):
        seg = seg_dir / f"seg_{i:03d}.mp4"
        _render_scene(i, scene, clip, audio, seg)
        segs.append(seg)
        print(f"  scene {i + 1}/{total} tayyar")

    lst = seg_dir / "list.txt"
    entries = "".join(f"file '{p.name.replace(chr(39), chr(39) + chr(92) + chr(39) + chr(39))}'\n" for p in segs)
    lst.write_text(entries, encoding="utf-8")
    _run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0",
          "-i", str(lst), "-c", "copy", "-movflags", "+faststart", str(out_path)])
    return out_path
