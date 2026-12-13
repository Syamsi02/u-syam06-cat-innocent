#!/usr/bin/env python3
"""One Image: The Cat Is Innocent.

Paints a single 1024x1024 PNG with the Python standard library only:
an orange cat sitting prim and blameless, halo tilted, eyes closed,
at the end of a trail of teal paint pawprints that leads straight
from a toppled paint can to its own paint-dipped paw.
"""
import math
import os
import struct
import zlib

S = 2                      # supersample factor, downsampled for anti-aliasing
W = H = 1024 * S
px = bytearray(W * H * 3)


def put(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(c)


def blend(x, y, c, a):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        for k in range(3):
            px[i + k] = int(px[i + k] * (1 - a) + c[k] * a)


def rect(x0, y0, x1, y1, c):
    x0, y0, x1, y1 = (int(v * S) for v in (x0, y0, x1, y1))
    row = bytes(c) * (x1 - x0)
    for y in range(max(0, y0), min(H, y1)):
        i = (y * W + x0) * 3
        px[i:i + len(row)] = row


def ellipse(cx, cy, rx, ry, c, rot=0.0):
    cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
    cr, sr = math.cos(rot), math.sin(rot)
    ext = int(math.hypot(rx, ry)) + 2
    for y in range(int(cy) - ext, int(cy) + ext + 1):
        for x in range(int(cx) - ext, int(cx) + ext + 1):
            dx, dy = x - cx, y - cy
            u = (dx * cr + dy * sr) / rx
            v = (-dx * sr + dy * cr) / ry
            if u * u + v * v <= 1.0:
                put(x, y, c)


def ring(cx, cy, rx, ry, width, c, rot=0.0):
    cx, cy, rx, ry, width = cx * S, cy * S, rx * S, ry * S, width * S
    cr, sr = math.cos(rot), math.sin(rot)
    ext = int(math.hypot(rx, ry) + width) + 2
    for y in range(int(cy) - ext, int(cy) + ext + 1):
        for x in range(int(cx) - ext, int(cx) + ext + 1):
            dx, dy = x - cx, y - cy
            u = (dx * cr + dy * sr) / rx
            v = (-dx * sr + dy * cr) / ry
            d = math.sqrt(u * u + v * v)
            if abs(d - 1.0) * min(rx, ry) <= width / 2:
                put(x, y, c)


def poly(points, c):
    pts = [(x * S, y * S) for x, y in points]
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        nodes = []
        for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for a, b in zip(nodes[::2], nodes[1::2]):
            for x in range(int(a), int(b) + 1):
                put(x, y, c)


def line(x1, y1, x2, y2, width, c):
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1) * S))
    for i in range(steps + 1):
        t = i / steps
        ellipse(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, width / 2, width / 2, c)


def arc(cx, cy, r, a0, a1, width, c):
    steps = max(8, int(abs(a1 - a0) * r * S / 2))
    prev = None
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        p = (cx + r * math.cos(a), cy + r * math.sin(a))
        if prev:
            line(prev[0], prev[1], p[0], p[1], width, c)
        prev = p


def pawprint(cx, cy, size, angle, c):
    """One paint pawprint: main pad plus four toes, rotated to heading."""
    ca, sa = math.cos(angle), math.sin(angle)

    def place(dx, dy, rx, ry):
        ellipse(cx + dx * ca - dy * sa, cy + dx * sa + dy * ca,
                rx, ry, c, rot=angle)

    place(0, size * 0.18, size * 0.52, size * 0.42)
    for dx, dy in ((-0.55, -0.38), (-0.20, -0.58), (0.20, -0.58), (0.55, -0.38)):
        place(dx * size, dy * size, size * 0.20, size * 0.27)


# palette
CREAM = (250, 238, 214)
WALL = (246, 226, 190)
FLOOR = (196, 138, 92)
FLOOR_D = (172, 116, 74)
RUG = (178, 74, 66)
RUG_D = (150, 58, 52)
ORANGE = (240, 140, 52)
ORANGE_D = (214, 108, 34)
BELLY = (255, 232, 196)
PINK = (244, 150, 150)
INK = (74, 48, 38)
TEAL = (18, 168, 168)
TEAL_D = (12, 132, 140)
GOLD = (250, 196, 60)
SILVER = (176, 182, 190)
SILVER_D = (128, 136, 148)


def scene():
    # room: wall, floor, baseboard, rug
    rect(0, 0, 1024, 770, WALL)
    rect(0, 770, 1024, 1024, FLOOR)
    for x in range(0, 1024, 128):
        rect(x, 770, x + 4, 1024, FLOOR_D)
    rect(0, 758, 1024, 772, (255, 248, 230))
    ellipse(660, 905, 330, 92, RUG)
    ellipse(660, 905, 285, 74, RUG_D)
    ellipse(660, 905, 240, 58, RUG)

    # paint can knocked on its side, mouth toward the cat, paint pouring out
    rect(64, 792, 208, 884, SILVER)
    rect(104, 792, 148, 884, TEAL)                   # label band
    ellipse(64, 838, 16, 46, SILVER_D)               # closed base
    ellipse(208, 838, 20, 46, SILVER_D)              # open mouth rim
    ellipse(208, 838, 13, 37, TEAL_D)                # paint inside
    line(76, 806, 196, 806, 9, (222, 228, 236))      # highlight
    line(214, 866, 238, 896, 15, TEAL)               # pouring stream
    # spilled puddle crawling away from the can
    ellipse(272, 900, 104, 30, TEAL)
    ellipse(340, 914, 58, 19, TEAL)
    ellipse(226, 888, 42, 15, TEAL_D)
    for x, y, r in ((392, 892, 9), (416, 918, 7), (368, 934, 6), (300, 940, 7)):
        ellipse(x, y, r, r * 0.6, TEAL)              # splatter

    # the evidence: pawprint trail across the rug, straight to the cat
    trail = [(424, 910), (484, 948), (542, 914), (600, 950), (656, 916)]
    for i, (x, y) in enumerate(trail):
        pawprint(x, y, 36, -0.30 + (0.22 if i % 2 else -0.08), TEAL)

    # body, sitting very upright and proper
    ellipse(660, 668, 196, 238, ORANGE)
    ellipse(660, 712, 118, 168, BELLY)
    # haunches
    ellipse(512, 820, 78, 96, ORANGE)
    ellipse(808, 820, 78, 96, ORANGE)
    # front legs pressed neatly together
    ellipse(622, 786, 40, 128, ORANGE)
    ellipse(700, 786, 40, 128, ORANGE)
    line(661, 700, 661, 884, 7, ORANGE_D)
    # paws: one clean, one dipped in teal paint
    ellipse(622, 906, 46, 26, BELLY)
    ellipse(700, 906, 46, 26, TEAL)
    for dx in (-18, 0, 18):
        line(622 + dx, 892, 622 + dx, 906, 5, ORANGE_D)
        line(700 + dx, 892, 700 + dx, 906, 5, TEAL_D)
    # tail curling out on the right, tip flicking up, stripes near the tip
    pts = [(824, 806), (884, 848), (900, 904), (872, 946), (820, 952)]
    for a, b in zip(pts, pts[1:]):
        line(a[0], a[1], b[0], b[1], 48, ORANGE)
    line(896, 886, 866, 892, 15, ORANGE_D)
    line(884, 928, 856, 920, 15, ORANGE_D)

    # head
    poly([(548, 356), (566, 218), (656, 300)], ORANGE)   # left ear
    poly([(772, 356), (754, 218), (664, 300)], ORANGE)   # right ear
    poly([(566, 332), (578, 252), (632, 302)], PINK)
    poly([(754, 332), (742, 252), (688, 302)], PINK)
    ellipse(660, 420, 162, 146, ORANGE)
    ellipse(660, 478, 104, 78, BELLY)                    # muzzle
    # forehead stripes
    for dx, dy in ((-52, 0), (0, -12), (52, 0)):
        line(660 + dx, 292 + dy, 660 + dx, 336 + dy, 13, ORANGE_D)
    # cheek stripes
    line(512, 440, 556, 452, 11, ORANGE_D)
    line(808, 440, 764, 452, 11, ORANGE_D)
    # eyes closed in serene innocence
    arc(590, 420, 34, 0.15 * math.pi, 0.85 * math.pi, 11, INK)
    arc(730, 420, 34, 0.15 * math.pi, 0.85 * math.pi, 11, INK)
    # raised brows, far too innocent
    arc(590, 392, 36, 1.15 * math.pi, 1.85 * math.pi, 8, ORANGE_D)
    arc(730, 392, 36, 1.15 * math.pi, 1.85 * math.pi, 8, ORANGE_D)
    # nose and tiny smug mouth
    poly([(644, 472), (676, 472), (660, 490)], PINK)
    arc(643, 488, 17, 0.1 * math.pi, 0.95 * math.pi, 7, INK)
    arc(677, 488, 17, 0.05 * math.pi, 0.9 * math.pi, 7, INK)
    # whiskers
    for dy, tilt in ((-16, -14), (0, 0), (16, 14)):
        line(596, 478 + dy, 486, 478 + dy + tilt, 6, (255, 250, 238))
        line(724, 478 + dy, 834, 478 + dy + tilt, 6, (255, 250, 238))
    # one small teal pawprint stamped on the cheek
    pawprint(762, 500, 17, 0.5, TEAL)

    # halo, tilted at a guilty angle
    ring(652, 226, 104, 30, 17, GOLD, rot=-0.16)
    ring(652, 226, 104, 30, 6, (255, 226, 130), rot=-0.16)


def write_png(path):
    scene()
    # box-downsample S x S blocks for anti-aliasing
    out = bytearray()
    for y in range(1024):
        out.append(0)
        for x in range(1024):
            r = g = b = 0
            for dy in range(S):
                base = ((y * S + dy) * W + x * S) * 3
                for dx in range(S):
                    i = base + dx * 3
                    r += px[i]; g += px[i + 1]; b += px[i + 2]
            n = S * S
            out += bytes((r // n, g // n, b // n))

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(out), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


if __name__ == "__main__":
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    write_png(os.path.join(out_dir, "entry.png"))
