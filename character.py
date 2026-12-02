"""2D cartoon character jo bolta hai.
Muh awaaz ke hisaab se khulta hai (6 levels), aankhen jhapakti hain, sir halka sa hilta hai.
Sirf Pillow se bana hai, koi bahari image ya license nahi chahiye.
"""
from functools import lru_cache

from PIL import Image, ImageDraw, ImageFont

BASE_W, BASE_H = 600, 800
SS = 2  # supersampling, taake kinaray smooth hon

SKIN = (242, 194, 155)
SKIN_D = (222, 166, 128)
HAIR = (34, 28, 28)
KURTA = (238, 238, 230)
WAISTCOAT = (44, 62, 80)
GLASS = (30, 30, 36)
MOUTH = (110, 28, 40)
TONGUE = (226, 110, 120)
WHITE = (255, 255, 255)

_FONT_CANDIDATES = [
    "DejaVuSans-Bold.ttf",
    "arialbd.ttf",
    "Arial Bold.ttf",
    "/Library/Fonts/Arial Bold.ttf",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/ubuntu/Ubuntu-B.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
]


def font(size: int):
    for name in _FONT_CANDIDATES:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


def _draw(mouth: float, blink: bool) -> Image.Image:
    img = Image.new("RGBA", (BASE_W * SS, BASE_H * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    def S(*v):
        return [int(x * SS) for x in v]

    def P(*pts):
        return [(int(x * SS), int(y * SS)) for x, y in pts]

    lw = lambda n: max(1, int(n * SS))  # noqa: E731

    # gardan aur kurta
    d.rectangle(S(262, 470, 338, 570), fill=SKIN_D)
    d.rounded_rectangle(S(95, 545, 505, 880), radius=lw(90), fill=KURTA)
    d.polygon(P((262, 548), (338, 548), (300, 620)), fill=SKIN_D)
    # waistcoat
    d.polygon(P((125, 575), (252, 560), (232, 800), (118, 800)), fill=WAISTCOAT)
    d.polygon(P((475, 575), (348, 560), (368, 800), (482, 800)), fill=WAISTCOAT)

    # kaan aur sir
    d.ellipse(S(136, 340, 178, 425), fill=SKIN)
    d.ellipse(S(422, 340, 464, 425), fill=SKIN)
    d.ellipse(S(150, 170, 450, 520), fill=SKIN)

    # baal
    d.pieslice(S(144, 158, 456, 432), 180, 360, fill=HAIR)
    d.ellipse(S(186, 236, 414, 352), fill=SKIN)

    # aankhen
    for cx in (235, 365):
        if blink:
            d.arc(S(cx - 28, 352, cx + 28, 380), 0, 180, fill=GLASS, width=lw(6))
        else:
            d.ellipse(S(cx - 28, 332, cx + 28, 392), fill=WHITE)
            d.ellipse(S(cx - 13, 351, cx + 13, 381), fill=(40, 30, 26))
            d.ellipse(S(cx + 1, 355, cx + 10, 364), fill=WHITE)
        # chashma
        d.ellipse(S(cx - 44, 320, cx + 44, 404), outline=GLASS, width=lw(6))
    d.line(S(279, 356, 321, 356), fill=GLASS, width=lw(6))

    # bhwain (munh khulay to zara upar)
    rise = mouth * 9
    d.line(S(203, 312 - rise, 263, 306 - rise), fill=HAIR, width=lw(11))
    d.line(S(337, 306 - rise, 397, 312 - rise), fill=HAIR, width=lw(11))

    # naak
    d.ellipse(S(287, 414, 313, 434), fill=(226, 170, 132))

    # munh
    cy = 466
    if mouth < 0.08:
        d.arc(S(262, 440, 338, 492), 25, 155, fill=MOUTH, width=lw(7))
    else:
        w = 70 + 22 * mouth
        h = 8 + 46 * mouth
        d.ellipse(S(300 - w / 2, cy, 300 + w / 2, cy + h), fill=MOUTH)
        if mouth > 0.3:
            d.rounded_rectangle(
                S(300 - w / 2 + 12, cy + 3, 300 + w / 2 - 12, cy + 3 + min(15, h * 0.28)),
                radius=lw(4), fill=WHITE,
            )
            d.ellipse(S(300 - 20, cy + h * 0.58, 300 + 20, cy + h - 3), fill=TONGUE)

    # moonchhein
    d.ellipse(S(250, 438, 301, 462), fill=HAIR)
    d.ellipse(S(299, 438, 350, 462), fill=HAIR)

    return img


@lru_cache(maxsize=64)
def render(level: int, blink: bool, height: int) -> Image.Image:
    """level 0..5 = muh kitna khula. Dobara istemal ke liye cache hota hai."""
    level = max(0, min(5, int(level)))
    big = _draw(level / 5.0, bool(blink))
    width = int(BASE_W * height / BASE_H)
    resample = getattr(Image, "Resampling", Image).LANCZOS
    return big.resize((width, height), resample)
