"""Draws the 240x240 screen. Ultracode and max get an animated ring, the rest a still."""
import colorsys
import math

from PIL import Image, ImageDraw, ImageFont

W = H = 240
SHIFT_UP = 14               # the bezel hides more at the bottom than at the top
BLACK, WHITE = (0, 0, 0), (255, 255, 255)
GREEN, YELLOW, ORANGE, RED = (57, 255, 20), (255, 214, 0), (255, 140, 0), (255, 48, 48)
PURPLE, CYAN, GREY = (176, 88, 255), (0, 229, 255), (120, 120, 120)
DIM = (18, 64, 12)
TRACK = (52, 26, 84)
EFFORT = {"low": RED, "medium": YELLOW, "high": ORANGE, "xhigh": CYAN, "ultracode": PURPLE, "max": PURPLE}

FRAMES = 16
SPARKS, TAIL, TAIL_STEP = 8, 14, 3.0
X0, X1, Y0, Y1, R = 7, W - 7, 3, 211, 10      # ring; its top edge sits under the bezel
PULSE = 48

BOLD = ["segoeuib.ttf", "arialbd.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf"]
REGULAR = ["segoeui.ttf", "arial.ttf", "/System/Library/Fonts/Supplemental/Arial.ttf",
           "DejaVuSans.ttf", "LiberationSans-Regular.ttf"]


def font(size, bold=False):
    for name in BOLD if bold else REGULAR:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default(size)


def fit(text, start, smallest):
    """Largest bold font that fits the text between the margins."""
    for size in range(start, smallest, -2):
        f = font(size, bold=True)
        if f.getlength(text) <= W - 28:
            return f
    return font(smallest, bold=True)


def model_name(model):
    """claude-haiku-4-5-20251001 -> HAIKU 4.5"""
    family, *rest = str(model).replace("claude-", "").split("-")
    version = ".".join(p for p in rest if p.isdigit() and len(p) <= 2)
    return f"{family} {version}".strip().upper() or "?"


def short(n):
    return f"{n/1e6:.1f}M" if n >= 1e6 else f"{n/1000:.0f}k" if n >= 1000 else str(int(n))


def mix(a, b, t):
    t = max(0.0, min(1.0, t))
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def rainbow(h):
    return tuple(int(c * 255) for c in colorsys.hsv_to_rgb(h % 1.0, 1.0, 1.0))


# --- Ring --------------------------------------------------------------------

_LH, _LV, _ARC = X1 - X0 - 2 * R, Y1 - Y0 - 2 * R, math.pi * R / 2
_PATH = [                    # clockwise: (length, start or centre, direction or start angle)
    (_LH, (X0 + R, Y0), (1, 0)), (_ARC, (X1 - R, Y0 + R), -90),
    (_LV, (X1, Y0 + R), (0, 1)), (_ARC, (X1 - R, Y1 - R), 0),
    (_LH, (X1 - R, Y1), (-1, 0)), (_ARC, (X0 + R, Y1 - R), 90),
    (_LV, (X0, Y1 - R), (0, -1)), (_ARC, (X0 + R, Y0 + R), 180)]
_LENGTH = sum(p[0] for p in _PATH)


def ring_point(s):
    s %= _LENGTH
    for length, (x, y), d in _PATH:
        if s <= length:
            if isinstance(d, tuple):
                return x + d[0] * s, y + d[1] * s
            a = math.radians(d) + s / R
            return x + R * math.cos(a), y + R * math.sin(a)
        s -= length
    return X0 + R, Y0


def ring(phase, is_max):
    img = Image.new("RGB", (W * 2, H * 2), BLACK)      # drawn at 2x for smooth edges
    d = ImageDraw.Draw(img)

    def dot(x, y, r, color):
        d.ellipse([(x - r) * 2, (y - r) * 2, (x + r) * 2, (y + r) * 2], fill=color)

    d.rounded_rectangle([X0 * 2, Y0 * 2, X1 * 2, Y1 * 2], R * 2, outline=TRACK, width=4)
    for k in range(SPARKS):
        # Colours repeat every two sparks, so moving two places per loop closes it.
        color = rainbow((k + 2 * phase) / SPARKS) if is_max else (CYAN if k % 2 else PURPLE)
        s = (k + 2 * phase) * _LENGTH / SPARKS
        x, y = ring_point(s)
        dot(x, y, 4.6, mix(BLACK, color, 0.28))
        for j in range(TAIL, 0, -1):
            f = 1 - j / (TAIL + 1)
            dot(*ring_point(s - j * TAIL_STEP), 0.8 + 2.6 * f, mix(BLACK, color, 0.12 + 0.88 * f ** 1.6))
        dot(x, y, 3.4, color)
        dot(x, y, 1.8, mix(color, WHITE, 0.7))
    # Fewer colours: smaller GIF.
    return img.resize((W, H), Image.LANCZOS).point(lambda v: v - v % 8)


# --- Screen ------------------------------------------------------------------

def paste_bar(img, pct, color, phase):
    """Context bar at (14, 180). phase None = no light pulse."""
    w, h = W - 28, 22
    size = (w + 1, h + 1)
    off, on = Image.new("RGB", size, DIM), Image.new("RGB", size, color)
    if phase is not None:
        centre = -PULSE + (w + 2 * PULSE) * phase
        d_off, d_on = ImageDraw.Draw(off), ImageDraw.Draw(on)
        for x in range(w + 1):
            dist = abs(x + 0.5 - centre)
            glow = round(math.cos(math.pi * dist / (2 * PULSE)) ** 2 * 10) / 10 if dist < PULSE else 0
            if glow:
                d_off.line([(x, 0), (x, h)], fill=mix(DIM, GREEN, 0.21 * glow))
                d_on.line([(x, 0), (x, h)], fill=mix(color, WHITE, 0.6 * glow))

    def mask(width):
        m = Image.new("L", size, 0)
        ImageDraw.Draw(m).rounded_rectangle([0, 0, width, h], 11, fill=255)
        return m

    if int(w * pct) > 22:
        off.paste(on, (0, 0), mask(int(w * pct)))
    img.paste(off, (14, 180), mask(w))


def rainbow_text(img, xy, text, f, phase):
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).text(xy, text, font=f, fill=255)
    x0, y0, x1, y1 = mask.getbbox()
    grad = Image.new("RGB", (W, H), BLACK)
    d = ImageDraw.Draw(grad)
    for x in range(x0, x1 + 1):
        d.line([(x, y0), (x, y1)], fill=rainbow((x - x0) / (x1 - x0) * 2 - phase))
    img.paste(grad, (0, 0), mask)


def frame(m, phase=None):
    effort = str(m["effort"]).lower()
    img = Image.new("RGB", (W, H), BLACK) if phase is None else ring(phase, effort == "max")
    d = ImageDraw.Draw(img)
    pct = min(m["ctx"] / m["window"], 1.0)
    level = GREEN if pct < 0.60 else ORANGE if pct < 0.85 else RED

    name = model_name(m["model"])
    d.text((14, 6), name, font=fit(name, 42, 24), fill=GREEN)
    f = fit(effort.upper(), 62, 30)
    at = (14, 50 + (62 - f.size) // 2)
    if effort == "max":
        rainbow_text(img, at, effort.upper(), f, phase or 0)
    else:
        d.text(at, effort.upper(), font=f, fill=EFFORT.get(effort, GREEN))
    d.line([(14, 126), (W - 14, 126)], fill=DIM, width=2)
    d.text((14, 142), f"{short(m['ctx'])}/{short(m['window'])}", font=font(22), fill=GREEN)
    d.text((W - 14, 134), f"{pct*100:.0f}%", font=font(40, True), fill=level, anchor="ra")
    paste_bar(img, pct, level, phase)
    d.text((14, 210), f"{short(m['total'])} tok", font=font(26, True), fill=GREEN)
    usd = "US$ ?" if m["usd"] is None else f"US$ {m['usd']:.0f}"
    d.text((W - 14, 216), usd, font=font(18), fill=GREY, anchor="ra")

    out = Image.new("RGB", (W, H), BLACK)
    out.paste(img, (0, -SHIFT_UP))
    return out


def render(m):
    """List of frames: one for a still picture, 16 for a perfect loop."""
    if str(m["effort"]).lower() not in ("ultracode", "max"):
        return [frame(m)]
    frames = [frame(m, i / FRAMES) for i in range(FRAMES)]
    # save_gif takes the palette from the first frame: start the loop at the richest one.
    k = max(range(FRAMES), key=lambda i: len(frames[i].getcolors(1 << 20) or []))
    return frames[k:] + frames[:k]


def save_gif(frames, path, ms=80):
    # The device cannot decode interlaced GIFs, and a shared palette avoids flicker.
    base = frames[0].convert("P", palette=Image.ADAPTIVE, colors=256)
    extra = {}
    if len(frames) > 1:
        rest = [f.quantize(palette=base, dither=Image.NONE) for f in frames[1:]]
        extra = dict(save_all=True, append_images=rest, duration=ms, loop=0, disposal=1)
    base.save(path, "GIF", optimize=False, interlace=False, **extra)
