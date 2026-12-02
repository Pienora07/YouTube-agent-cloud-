"""Step 6: Thumbnail: rang-birangi background, bara text aur wohi 2D character (muh khula, hairaan)."""
from pathlib import Path

from PIL import Image, ImageDraw

import character


def _wrap(text: str, max_chars: int = 12):
    words, lines, cur = text.upper().split(), [], ""
    for w in words:
        if cur and len(cur) + 1 + len(w) > max_chars:
            lines.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    if cur:
        lines.append(cur)
    return lines or [text.upper()]


def make_thumbnail(text: str, out_path: Path) -> Path:
    W, H = 1280, 720
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    text = (text or "YOUTUBE GUIDE").strip()

    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    top, bot = (24, 30, 80), (150, 40, 90)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=tuple(int(top[i] * (1 - t) + bot[i] * t) for i in range(3)))

    # character daayen taraf, bara
    ch = int(H * 1.12)
    pic = character.render(5, False, ch)
    img.paste(pic, (W - pic.width + 40, H - ch + 90), pic)

    # text baayen taraf
    lines = _wrap(text)
    size = 150
    while size > 50:
        f = character.font(size)
        widest = max((lambda b: b[2] - b[0])(d.textbbox((0, 0), ln, font=f)) for ln in lines)
        if widest <= W * 0.56 and size * 1.15 * len(lines) <= H * 0.8:
            break
        size -= 6
    f = character.font(size)
    y = (H - int(size * 1.15) * len(lines)) // 2
    for ln in lines:
        d.text((50, y), ln, font=f, fill=(255, 221, 0), stroke_width=max(6, size // 14), stroke_fill=(0, 0, 0))
        y += int(size * 1.15)

    img.save(out_path, format="JPEG", quality=92)
    return out_path
