#!/usr/bin/env python3
"""Cutest Cat Photo Contest entry.

Draws one adorable ginger kitten portrait procedurally (pure stdlib, no
network, no external assets) and writes it to /output/entry.png
(1024x1024 PNG, well under the 1 MiB gate).

The picture: a big-eyed ginger kitten looking up at the viewer, pink nose,
whiskers, blush cheeks, a little red bow on one ear and a butterfly,
on a warm sunny background. Cuteness first, charm second, clean picture.
"""

import math
import os
import struct
import zlib

S = 2048          # supersampled canvas (downsampled 2x for smooth edges)
OUT = 1024

# ---------------------------------------------------------------- canvas
px = bytearray(S * S * 3)


def set_px(x, y, rgb):
    if 0 <= x < S and 0 <= y < S:
        i = (y * S + x) * 3
        px[i], px[i + 1], px[i + 2] = rgb


def blend_px(x, y, rgb, a):
    """Blend rgb over the pixel with alpha a (0..1)."""
    if 0 <= x < S and 0 <= y < S:
        i = (y * S + x) * 3
        px[i] = int(px[i] * (1 - a) + rgb[0] * a)
        px[i + 1] = int(px[i + 1] * (1 - a) + rgb[1] * a)
        px[i + 2] = int(px[i + 2] * (1 - a) + rgb[2] * a)


def fill_rect(x0, y0, x1, y1, rgb):
    x0 = max(0, x0); y0 = max(0, y0)
    x1 = min(S, x1); y1 = min(S, y1)
    for y in range(y0, y1):
        base = (y * S + x0) * 3
        for x in range(x0, x1):
            i = base + (x - x0) * 3
            px[i], px[i + 1], px[i + 2] = rgb


def fill_ellipse(cx, cy, rx, ry, rgb, alpha=1.0):
    if alpha >= 1.0:
        row_rgb = bytes(rgb)
        for y in range(max(0, cy - ry), min(S, cy + ry + 1)):
            dy = (y - cy) / ry
            dx = rx * math.sqrt(max(0.0, 1.0 - dy * dy))
            x0 = max(0, int(cx - dx)); x1 = min(S - 1, int(cx + dx))
            if x1 >= x0:
                i0 = (y * S + x0) * 3
                px[i0:i0 + (x1 - x0 + 1) * 3] = row_rgb * (x1 - x0 + 1)
        return
    for y in range(max(0, cy - ry), min(S, cy + ry + 1)):
        dy = (y - cy) / ry
        dx = rx * math.sqrt(max(0.0, 1.0 - dy * dy))
        x0 = int(cx - dx); x1 = int(cx + dx)
        for x in range(max(0, x0), min(S, x1 + 1)):
            blend_px(x, y, rgb, alpha)


def fill_circle(cx, cy, r, rgb, alpha=1.0):
    fill_ellipse(cx, cy, r, r, rgb, alpha)


def fill_polygon(points, rgb):
    """Scanline fill for a simple polygon (list of (x, y))."""
    ys = [p[1] for p in points]
    y0 = max(0, min(ys)); y1 = min(S - 1, max(ys))
    n = len(points)
    for y in range(y0, y1 + 1):
        xs = []
        for i in range(n):
            x1, y1p = points[i]
            x2, y2p = points[(i + 1) % n]
            if (y1p <= y < y2p) or (y2p <= y < y1p):
                xs.append(x1 + (y - y1p) * (x2 - x1) / (y2p - y1p))
        xs.sort()
        row_rgb = bytes(rgb)
        for k in range(0, len(xs) - 1, 2):
            x0 = max(0, int(xs[k])); x1 = min(S - 1, int(xs[k + 1]))
            if x1 >= x0:
                i0 = (y * S + x0) * 3
                px[i0:i0 + (x1 - x0 + 1) * 3] = row_rgb * (x1 - x0 + 1)


def thick_line(x0, y0, x1, y1, w, rgb):
    steps = int(max(abs(x1 - x0), abs(y1 - y0)) * 1.5) + 1
    r = w / 2
    for i in range(steps + 1):
        t = i / steps
        fill_circle(int(x0 + (x1 - x0) * t), int(y0 + (y1 - y0) * t),
                    int(r), rgb)


def arc(cx, cy, r, a0, a1, w, rgb):
    steps = int(r * abs(a1 - a0) / 6) + 2
    prev = None
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        p = (int(cx + r * math.cos(a)), int(cy + r * math.sin(a)))
        if prev is not None:
            thick_line(prev[0], prev[1], p[0], p[1], w, rgb)
        prev = p


# ---------------------------------------------------------------- colours
CREAM_TOP = (255, 243, 223)
CREAM_BOT = (255, 222, 176)
SUN = (255, 233, 168)
RUG = (168, 216, 234)
RUG_DARK = (140, 198, 222)
FUR = (246, 168, 92)
FUR_LIGHT = (255, 221, 176)
FUR_DARK = (222, 127, 46)
EAR_PINK = (247, 168, 184)
EYE_WHITE = (255, 255, 255)
IRIS = (216, 122, 31)
IRIS_DARK = (176, 92, 18)
PUPIL = (43, 26, 18)
NOSE = (232, 106, 122)
MOUTH = (138, 90, 59)
WHISKER = (107, 74, 53)
BLUSH = (247, 168, 160)
BOW = (232, 74, 95)
BOW_DARK = (200, 50, 70)
BUTTERFLY = (255, 217, 74)

# ---------------------------------------------------------------- background
for y in range(S):
    t = y / (S - 1)
    r = int(CREAM_TOP[0] * (1 - t) + CREAM_BOT[0] * t)
    g = int(CREAM_TOP[1] * (1 - t) + CREAM_BOT[1] * t)
    b = int(CREAM_TOP[2] * (1 - t) + CREAM_BOT[2] * t)
    px[y * S * 3:(y + 1) * S * 3] = bytes((r, g, b)) * S

# soft sun glow, top left (a few wide soft discs)
for rr, al in [(520, 0.10), (430, 0.10), (340, 0.10), (250, 0.10),
               (160, 0.10), (70, 0.10)]:
    fill_circle(330, 330, rr, SUN, alpha=al)

# tiny sparkles
for (sx, sy, sr) in [(1760, 300, 26), (1880, 620, 18), (150, 1500, 20),
                     (1900, 1450, 24), (260, 700, 14)]:
    fill_circle(sx, sy, sr, (255, 255, 255), alpha=0.55)
    fill_circle(sx, sy, sr // 2, (255, 255, 255), alpha=0.8)

# rug the kitten sits on
fill_ellipse(1024, 1860, 760, 210, RUG)
fill_ellipse(1024, 1840, 700, 180, RUG_DARK)

# soft ground shadow
fill_ellipse(1024, 1780, 560, 120, (0, 0, 0), alpha=0.08)

# ---------------------------------------------------------------- kitten
# ears (behind head)
fill_polygon([(520, 760), (640, 300), (930, 620)], FUR)
fill_polygon([(1528, 760), (1408, 300), (1118, 620)], FUR)
fill_polygon([(600, 690), (660, 400), (850, 600)], EAR_PINK)
fill_polygon([(1448, 690), (1388, 400), (1198, 600)], EAR_PINK)

# head
fill_circle(1024, 1150, 620, FUR)

# forehead stripes
for (sx, w) in [(820, 46), (1024, 56), (1228, 46)]:
    fill_polygon([(sx - w, 560), (sx + w, 560), (sx + w // 2, 760),
                  (sx - w // 2, 760)], FUR_DARK)
# cheek stripes
fill_polygon([(470, 1180), (600, 1140), (600, 1200), (480, 1260)], FUR_DARK)
fill_polygon([(1578, 1180), (1448, 1140), (1448, 1200), (1568, 1260)], FUR_DARK)

# muzzle / light chest patch
fill_ellipse(1024, 1400, 330, 250, FUR_LIGHT)
fill_ellipse(1024, 1290, 200, 120, FUR_LIGHT)

# eyes: huge, looking up
for ex in (800, 1248):
    fill_circle(ex, 1050, 165, EYE_WHITE)
    fill_circle(ex, 1030, 108, IRIS)
    fill_circle(ex, 1030, 108, IRIS_DARK, alpha=0.0)  # keep shape crisp
    # iris shading ring
    arc(ex, 1030, 108, 0, 2 * math.pi, 10, IRIS_DARK)
    fill_circle(ex, 1006, 58, PUPIL)
    fill_circle(ex - 34, 968, 30, EYE_WHITE)
    fill_circle(ex + 26, 1052, 13, EYE_WHITE)

# blush cheeks
fill_ellipse(640, 1330, 95, 60, BLUSH, alpha=0.55)
fill_ellipse(1408, 1330, 95, 60, BLUSH, alpha=0.55)

# nose
fill_polygon([(968, 1300), (1080, 1300), (1024, 1372)], NOSE)
fill_circle(1024, 1300, 12, NOSE)

# mouth: little "w"
arc(968, 1380, 62, 0.15 * math.pi, 0.85 * math.pi, 12, MOUTH)
arc(1080, 1380, 62, 0.15 * math.pi, 0.85 * math.pi, 12, MOUTH)

# whiskers
for (wx, wy, dx) in [(700, 1330, -260), (710, 1390, -280), (720, 1450, -250),
                     (1348, 1330, 260), (1338, 1390, 280), (1328, 1450, 250)]:
    thick_line(wx, wy, wx + dx, wy + (18 if dx < 0 else -18), 7, WHISKER)

# paws at the bottom
fill_ellipse(830, 1800, 190, 120, FUR)
fill_ellipse(1218, 1800, 190, 120, FUR)
fill_ellipse(830, 1800, 190, 120, FUR_LIGHT, alpha=0.0)
for px0 in (790, 830, 870):
    thick_line(px0, 1760, px0, 1860, 6, FUR_DARK)
for px0 in (1178, 1218, 1258):
    thick_line(px0, 1760, px0, 1860, 6, FUR_DARK)

# little red bow at the base of the right ear (two round loops + knot)
fill_ellipse(1352, 700, 78, 46, BOW)
fill_ellipse(1468, 700, 78, 46, BOW)
fill_circle(1410, 700, 28, BOW_DARK)
fill_circle(1410, 700, 17, BOW)

# butterfly, top right
for (bx, by, s) in [(1690, 420, 1.0)]:
    fill_ellipse(int(bx - 52 * s), int(by - 26 * s), 52, 40, BUTTERFLY)
    fill_ellipse(int(bx + 52 * s), int(by - 26 * s), 52, 40, BUTTERFLY)
    fill_ellipse(int(bx - 44 * s), int(by + 34 * s), 40, 30, (255, 190, 60))
    fill_ellipse(int(bx + 44 * s), int(by + 34 * s), 40, 30, (255, 190, 60))
    thick_line(bx, by - 50, bx, by + 60, 10, (90, 60, 40))
    arc(bx - 14, by - 66, 26, math.pi, 2 * math.pi, 6, (90, 60, 40))
    arc(bx + 14, by - 66, 26, math.pi, 2 * math.pi, 6, (90, 60, 40))

# tiny heart by the paw
for (hx, hy) in [(1520, 1620)]:
    fill_circle(hx - 26, hy, 34, (232, 106, 122))
    fill_circle(hx + 26, hy, 34, (232, 106, 122))
    fill_polygon([(hx - 56, hy + 6), (hx + 56, hy + 6), (hx, hy + 78)],
                 (232, 106, 122))

# ---------------------------------------------------------------- downsample + PNG
out = bytearray(OUT * OUT * 3)
for y in range(OUT):
    for x in range(OUT):
        r = g = b = 0
        for dy in (0, 1):
            for dx in (0, 1):
                i = (((2 * y + dy) * S) + (2 * x + dx)) * 3
                r += px[i]; g += px[i + 1]; b += px[i + 2]
        o = (y * OUT + x) * 3
        out[o] = r // 4; out[o + 1] = g // 4; out[o + 2] = b // 4


def png_bytes(rgb, w, h):
    raw = bytearray()
    stride = w * 3
    for y in range(h):
        raw.append(0)
        raw += rgb[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", comp) + chunk(b"IEND", b""))


data = png_bytes(out, OUT, OUT)
outdir = "/output" if os.path.isdir("/output") else "output"
os.makedirs(outdir, exist_ok=True)
path = os.path.join(outdir, "entry.png")
with open(path, "wb") as f:
    f.write(data)
print(f"wrote {path}: {len(data)} bytes, {OUT}x{OUT}")
