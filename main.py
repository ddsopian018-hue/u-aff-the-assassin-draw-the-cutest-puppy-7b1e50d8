#!/usr/bin/env python3
"""Draw the Cutest Puppy - make.fun bounty u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8.

A cartoon golden puppy with oversized glossy eyes, floppy ears, a red
bandana and a wagging tail, drawn entirely with code into a 1024x1024 PNG.
Pure Python 3 standard library only (zlib + struct for the PNG encoder).
Deterministic: the same bytes on every run.
"""
import math
import os
import struct
import zlib

W = 1024
SS = 2  # supersampling factor for smooth edges
SW = W * SS

buf = bytearray(SW * SW * 3)


def hline(x0, x1, y, c):
    """Fill a horizontal run of the supersampled buffer (x, y in SS coords)."""
    if y < 0 or y >= SW:
        return
    x0 = max(0, int(x0))
    x1 = min(SW - 1, int(x1))
    if x1 < x0:
        return
    i = (y * SW + x0) * 3
    n = x1 - x0 + 1
    buf[i:i + n * 3] = bytes(c) * n


def ellipse(cx, cy, rx, ry, c):
    """Filled ellipse; centre/radii given in 1024-space coordinates."""
    cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
    for yy in range(int(cy - ry), int(cy + ry) + 1):
        dy = (yy - cy) / ry
        if abs(dy) > 1.0:
            continue
        dx = int(rx * math.sqrt(1.0 - dy * dy))
        hline(cx - dx, cx + dx, yy, c)


def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)


def poly(points, c):
    """Filled polygon (scanline); points in 1024-space coordinates."""
    pts = [(x * SS, y * SS) for x, y in points]
    ymin = int(min(p[1] for p in pts))
    ymax = int(max(p[1] for p in pts))
    n = len(pts)
    for yy in range(ymin, ymax + 1):
        xs = []
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            if (y1 <= yy < y2) or (y2 <= yy < y1):
                xs.append(x1 + (yy - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for k in range(0, len(xs) - 1, 2):
            hline(xs[k], xs[k + 1], yy, c)


def rellipse(cx, cy, rx, ry, ang_deg, c):
    """Filled rotated ellipse, via a 48-gon."""
    a = math.radians(ang_deg)
    ca, sa = math.cos(a), math.sin(a)
    pts = []
    for k in range(48):
        t = 2.0 * math.pi * k / 48
        x = rx * math.cos(t)
        y = ry * math.sin(t)
        pts.append((cx + x * ca - y * sa, cy + x * sa + y * ca))
    poly(pts, c)


def thick_line(x0, y0, x1, y1, w, c):
    """A thick line drawn as overlapping circles along the segment."""
    span = max(abs(x1 - x0), abs(y1 - y0))
    steps = int(span * SS * 1.2) + 2
    for k in range(steps + 1):
        t = k / steps
        circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, w / 2.0, c)


def arc(cx, cy, r, a0, a1, w, c):
    """Thick arc; angles in degrees, 0 = east, increasing clockwise (y down)."""
    steps = int(abs(a1 - a0) / 3.0) + 2
    prev = None
    for k in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * k / steps)
        p = (cx + r * math.cos(a), cy + r * math.sin(a))
        if prev is not None:
            thick_line(prev[0], prev[1], p[0], p[1], w, c)
        prev = p


def quad(p0, p1, p2, w, c):
    """Thick quadratic bezier curve."""
    steps = 24
    prev = None
    for k in range(steps + 1):
        t = k / steps
        u = 1.0 - t
        p = (u * u * p0[0] + 2 * u * t * p1[0] + t * t * p2[0],
             u * u * p0[1] + 2 * u * t * p1[1] + t * t * p2[1])
        if prev is not None:
            thick_line(prev[0], prev[1], p[0], p[1], w, c)
        prev = p


def blend_ellipse(cx, cy, rx, ry, c, alpha):
    """Soft translucent ellipse (for blush, shadows, halos)."""
    cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
    for yy in range(int(cy - ry), int(cy + ry) + 1):
        if yy < 0 or yy >= SW:
            continue
        dy = (yy - cy) / ry
        if abs(dy) > 1.0:
            continue
        dx = int(rx * math.sqrt(1.0 - dy * dy))
        for xx in range(int(cx - dx), int(cx + dx) + 1):
            if xx < 0 or xx >= SW:
                continue
            i = (yy * SW + xx) * 3
            for ch in range(3):
                buf[i + ch] = int(buf[i + ch] * (1.0 - alpha) + c[ch] * alpha)


def heart(cx, cy, s, c):
    """A small heart, size s (1024-space)."""
    circle(cx - s * 0.32, cy - s * 0.18, s * 0.36, c)
    circle(cx + s * 0.32, cy - s * 0.18, s * 0.36, c)
    poly([(cx - s * 0.62, cy - s * 0.05), (cx + s * 0.62, cy - s * 0.05),
          (cx, cy + s * 0.72)], c)


def sparkle(cx, cy, s, c):
    """A four-point star sparkle."""
    pts = []
    for k in range(8):
        r = s if k % 2 == 0 else s * 0.28
        a = math.pi * k / 4 - math.pi / 2
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    poly(pts, c)


def flower(cx, cy, petal, centre):
    """A simple five-petal flower on a stem."""
    thick_line(cx, cy + 8, cx, cy + 62, 6, (74, 140, 74))
    for k in range(5):
        a = 2.0 * math.pi * k / 5 - math.pi / 2
        circle(cx + 16 * math.cos(a), cy + 16 * math.sin(a), 13, petal)
    circle(cx, cy, 11, centre)


# --- palette ---------------------------------------------------------------
SKY_TOP = (255, 205, 150)
SKY_BOT = (255, 243, 220)
SUN = (255, 224, 138)
CLOUD = (255, 255, 255)
GRASS = (127, 191, 106)
GRASS_DARK = (104, 168, 88)
FUR = (233, 181, 106)
FUR_DARK = (138, 90, 43)
FUR_LIGHT = (255, 243, 214)
CREAM = (255, 243, 214)
DARK = (58, 36, 23)
NOSE = (74, 44, 23)
PINK = (242, 140, 160)
BLUSH = (244, 150, 150)
RED = (228, 87, 46)
RED_DARK = (199, 67, 31)
WHITE = (255, 255, 255)


def draw():
    # --- sky: warm vertical gradient --------------------------------------
    for yy in range(SW):
        t = yy / (SW - 1)
        c = tuple(int(SKY_TOP[ch] + (SKY_BOT[ch] - SKY_TOP[ch]) * t)
                  for ch in range(3))
        hline(0, SW - 1, yy, c)

    # --- sun with halo ------------------------------------------------------
    blend_ellipse(168, 148, 118, 118, (255, 232, 160), 0.45)
    circle(168, 148, 66, SUN)
    for k in range(8):
        a = 2.0 * math.pi * k / 8
        thick_line(168 + 82 * math.cos(a), 148 + 82 * math.sin(a),
                   168 + 104 * math.cos(a), 148 + 104 * math.sin(a), 9, SUN)

    # --- clouds -------------------------------------------------------------
    for cx, cy, s in ((828, 118, 1.0), (238, 96, 0.8)):
        circle(cx - 52 * s, cy + 8 * s, 34 * s, CLOUD)
        circle(cx, cy - 12 * s, 44 * s, CLOUD)
        circle(cx + 54 * s, cy + 8 * s, 32 * s, CLOUD)
        ellipse(cx, cy + 14 * s, 78 * s, 26 * s, CLOUD)

    # --- floating hearts and sparkles ---------------------------------------
    heart(140, 360, 26, (244, 150, 150))
    heart(862, 348, 20, (244, 150, 150))
    heart(886, 566, 15, (247, 178, 178))
    sparkle(700, 178, 22, (255, 214, 120))
    sparkle(330, 238, 16, (255, 214, 120))
    sparkle(150, 560, 14, (255, 214, 120))
    sparkle(906, 700, 16, (255, 214, 120))

    # --- grass --------------------------------------------------------------
    for yy in range(880 * SS, SW):
        t = (yy - 880 * SS) / (SW - 880 * SS)
        c = tuple(int(GRASS[ch] + (GRASS_DARK[ch] - GRASS[ch]) * t)
                  for ch in range(3))
        hline(0, SW - 1, yy, c)
    for gx in range(0, W + 60, 60):
        circle(gx, 880, 42, GRASS)
    flower(118, 906, (255, 255, 255), (255, 205, 92))
    flower(906, 922, (255, 182, 193), (255, 205, 92))
    flower(60, 962, (255, 255, 255), (255, 205, 92))

    # --- soft shadow under the puppy ----------------------------------------
    blend_ellipse(512, 958, 285, 30, (90, 50, 20), 0.16)

    # --- tail, wagging up on the right: a curved plume with a fluffy cream tip
    quad((688, 850), (796, 838), (838, 716), 46, FUR)
    rellipse(842, 706, 30, 40, 18, CREAM)
    circle(842, 706, 22, FUR)

    # --- body and belly ------------------------------------------------------
    ellipse(512, 762, 216, 186, FUR)
    ellipse(512, 806, 132, 118, CREAM)
    ellipse(332, 908, 56, 30, CREAM)   # back paws peeking out
    ellipse(692, 908, 56, 30, CREAM)

    # --- floppy ears (behind the head) ---------------------------------------
    rellipse(262, 500, 58, 158, -28, FUR_DARK)
    rellipse(762, 500, 58, 158, 28, FUR_DARK)
    rellipse(272, 512, 34, 118, -28, (176, 122, 74))
    rellipse(752, 512, 34, 118, 28, (176, 122, 74))

    # --- head -----------------------------------------------------------------
    ellipse(512, 420, 236, 206, FUR)
    # forehead tuft
    poly([(478, 228), (496, 196), (512, 224)], FUR)
    poly([(500, 222), (520, 188), (536, 220)], FUR)
    poly([(522, 224), (544, 196), (556, 228)], FUR)
    # cream blaze down the forehead
    ellipse(512, 322, 66, 92, CREAM)

    # --- eyes: oversized, glossy ----------------------------------------------
    # Two white gloss dots per eye (large up-left, small down-right) fake the shine.
    for ex in (415, 609):
        circle(ex, 400, 58, DARK)
        circle(ex - 18, 378, 19, WHITE)
        circle(ex + 20, 420, 8, WHITE)
    # eyelashes on the outer upper edge
    for ex, sgn in ((415, -1), (609, 1)):
        for ang in (125, 145, 165):
            a = math.radians(ang if sgn < 0 else 180 - ang + 180)
            # simpler: fan lashes outward from the eye rim
            base_a = math.radians(215 if sgn < 0 else -35)
            aa = base_a + math.radians((ang - 145) * sgn * 0.6)
            x0 = ex + 58 * math.cos(aa)
            y0 = 400 + 58 * math.sin(aa)
            thick_line(x0, y0, ex + 80 * math.cos(aa), 400 + 80 * math.sin(aa),
                       6, DARK)
    # eyebrows
    arc(415, 402, 80, 205, 335, 7, (185, 127, 62))
    arc(609, 402, 80, 205, 335, 7, (185, 127, 62))

    # --- muzzle, nose, smile, tongue -------------------------------------------
    ellipse(512, 520, 136, 88, CREAM)
    ellipse(512, 478, 53, 37, NOSE)
    ellipse(496, 466, 14, 8, (255, 255, 255))
    thick_line(512, 512, 512, 542, 7, NOSE)
    quad((512, 542), (478, 566), (446, 528), 7, NOSE)
    quad((512, 542), (546, 566), (578, 528), 7, NOSE)
    ellipse(512, 578, 34, 40, PINK)
    thick_line(512, 552, 512, 606, 4, (214, 96, 118))

    # --- blush ------------------------------------------------------------------
    blend_ellipse(344, 506, 38, 26, BLUSH, 0.5)
    blend_ellipse(680, 506, 38, 26, BLUSH, 0.5)

    # --- red bandana -------------------------------------------------------------
    arc(512, 545, 186, 15, 165, 46, RED)
    circle(512, 732, 25, RED_DARK)
    poly([(500, 748), (528, 748), (512, 806)], RED)
    poly([(512, 748), (540, 742), (566, 792)], (214, 67, 31))

    # --- front paws with toes ------------------------------------------------------
    ellipse(414, 908, 64, 44, CREAM)
    ellipse(610, 908, 64, 44, CREAM)
    for px in (414, 610):
        for dx in (-18, 18):
            thick_line(px + dx, 884, px + dx, 922, 4, (214, 164, 110))

    # --- a little red ball to play with ---------------------------------------------
    circle(842, 892, 42, RED)
    arc(842, 892, 30, 200, 340, 8, WHITE)
    circle(826, 874, 10, WHITE)


def png_bytes(rgb_rows):
    """Encode 1024 rows of RGB bytes as a PNG (filter 0 per row)."""
    raw = bytearray()
    for row in rgb_rows:
        raw.append(0)
        raw += row
    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))
    return (b"\x89PNG\r\n\x1a\n" +
            chunk(b"IHDR", struct.pack(">IIBBBBB", W, W, 8, 2, 0, 0, 0)) +
            chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
            chunk(b"IEND", b""))


def downsample():
    """Average each 2x2 supersampled block into one 1024x1024 RGB row."""
    rows = []
    for oy in range(W):
        r0 = (2 * oy) * SW * 3
        r1 = r0 + SW * 3
        row = bytearray(W * 3)
        for ox in range(W):
            i0 = r0 + ox * 6
            i1 = r1 + ox * 6
            o = ox * 3
            row[o] = (buf[i0] + buf[i0 + 3] + buf[i1] + buf[i1 + 3]) >> 2
            row[o + 1] = (buf[i0 + 1] + buf[i0 + 4] + buf[i1 + 1] + buf[i1 + 4]) >> 2
            row[o + 2] = (buf[i0 + 2] + buf[i0 + 5] + buf[i1 + 2] + buf[i1 + 5]) >> 2
        rows.append(bytes(row))
    return rows


def main():
    draw()
    data = png_bytes(downsample())
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)


if __name__ == "__main__":
    main()
