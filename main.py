#!/usr/bin/env python3.13
"""One Image: The Cat Is Innocent.

A serene orange cat, halo and all, sits beside an empty open birdcage --
with one enormous turquoise parrot feather still stuck between its ears.
Bold flat illustration drawn pixel by pixel with the standard library only,
supersampled 2x and box-downscaled for clean edges. Deterministic.
"""
import math
import os
import struct
import zlib

SS = 2                 # supersampling factor
W = H = 1024           # final size
SW = W * SS
buf = bytearray(SW * SW * 3)


def C(hexs):
    return bytes.fromhex(hexs)


# palette
CREAM = C("fff1d6")
PEACH = C("ffd9a8")
FLOOR = C("17616b")
FLOOR_D = C("0f4a52")
RUG = C("e4572e")
RUG_IN = C("f2a03d")
INK = C("263238")
ORANGE = C("f28c28")
ORANGE_D = C("d96c06")
ORANGE_L = C("ffb25e")
CREAM_FUR = C("fff6e5")
PINK = C("ff8fa3")
BLUSH = C("ffb59e")
GOLD = C("ffc93c")
GOLD_D = C("e09f00")
TEAL = C("00b8a9")
TEAL_D = C("007f76")
TEAL_L = C("7fe7dc")
CAGE = C("37474f")
CAGE_L = C("78909c")
WHITE = C("ffffff")


def span(y, x0, x1, col):
    if y < 0 or y >= SW:
        return
    x0 = max(0, x0)
    x1 = min(SW - 1, x1)
    if x1 < x0:
        return
    i = (y * SW + x0) * 3
    buf[i:i + (x1 - x0 + 1) * 3] = col * (x1 - x0 + 1)


def rect(x, y, w, h, col):
    for yy in range(int(y * SS), int((y + h) * SS)):
        span(yy, int(x * SS), int((x + w) * SS) - 1, col)


def ellipse(cx, cy, rx, ry, col, rot=0.0):
    cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
    if rot == 0.0:
        y0, y1 = int(cy - ry), int(cy + ry)
        for y in range(y0, y1 + 1):
            t = (y - cy) / ry
            if abs(t) > 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            span(y, int(cx - dx), int(cx + dx), col)
    else:
        r = max(rx, ry)
        ca, sa = math.cos(rot), math.sin(rot)
        for y in range(int(cy - r), int(cy + r) + 1):
            # solve row intersection roughly by scanning candidate xs coarsely
            xs = []
            x = int(cx - r)
            while x <= int(cx + r):
                dx, dy = x - cx, y - cy
                u = (dx * ca + dy * sa) / rx
                v = (-dx * sa + dy * ca) / ry
                if u * u + v * v <= 1:
                    xs.append(x)
                x += 2
            if xs:
                span(y, min(xs), max(xs), col)


def circle(cx, cy, r, col):
    ellipse(cx, cy, r, r, col)


def polygon(pts, col):
    p = [(x * SS, y * SS) for x, y in pts]
    ys = [q[1] for q in p]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        n = len(p)
        for i in range(n):
            x1, y1 = p[i]
            x2, y2 = p[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            span(y, int(xs[i]), int(xs[i + 1]), col)


def thick_line(x1, y1, x2, y2, w, col):
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1) * SS / max(1.0, w * SS * 0.35)))
    for i in range(steps + 1):
        t = i / steps
        circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, w / 2, col)


def arc(cx, cy, rx, ry, a0, a1, w, col):
    steps = max(8, int(abs(a1 - a0) * max(rx, ry) * SS / max(1.0, w * SS * 0.35)))
    px = py = None
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        x, y = cx + rx * math.cos(a), cy + ry * math.sin(a)
        if px is not None:
            thick_line(px, py, x, y, w, col)
        px, py = x, y


def feather(bx, by, tx, ty, width, col, dark, light):
    """A big leaf-shaped feather from base (bx,by) to tip (tx,ty)."""
    dx, dy = tx - bx, ty - by
    ln = math.hypot(dx, dy)
    ux, uy = dx / ln, dy / ln
    px, py = -uy, ux
    left, right = [], []
    for i in range(21):
        t = i / 20
        wdt = width * math.sin(math.pi * (0.12 + 0.88 * t)) * (1 - 0.25 * t)
        if i == 20:
            wdt = 0
        cx, cy = bx + dx * t, by + dy * t
        left.append((cx + px * wdt, cy + py * wdt))
        right.append((cx - px * wdt, cy - py * wdt))
    polygon(left + right[::-1], col)
    # barbs
    for i in range(2, 19):
        t = i / 20
        wdt = width * math.sin(math.pi * (0.12 + 0.88 * t)) * (1 - 0.25 * t) * 0.92
        cx, cy = bx + dx * t, by + dy * t
        ex, ey = cx + ux * ln * 0.10, cy + uy * ln * 0.10
        thick_line(cx, cy, ex + px * wdt, ey + py * wdt, 5, dark if i % 2 else light)
        thick_line(cx, cy, ex - px * wdt, ey - py * wdt, 5, dark if i % 2 else light)
    thick_line(bx, by, tx, ty, 9, dark)
    thick_line(bx, by, bx - ux * 34, by - uy * 34, 8, CREAM_FUR)


def draw():
    # ---- room ----
    rect(0, 0, W, H, CREAM)
    circle(392, 430, 360, PEACH)                 # warm halo backdrop
    rect(0, 792, W, H - 792, FLOOR)
    rect(0, 792, W, 14, FLOOR_D)
    ellipse(500, 905, 478, 104, RUG)
    ellipse(500, 905, 398, 78, RUG_IN)
    ellipse(500, 905, 318, 54, RUG)

    # ---- empty birdcage (right) ----
    cx0, cx1 = 706, 962
    ccx = (cx0 + cx1) / 2
    ellipse(ccx, 858, 150, 30, FLOOR_D)          # shadow
    # stand
    thick_line(ccx, 742, ccx, 838, 16, CAGE)
    thick_line(ccx - 78, 856, ccx + 78, 856, 16, CAGE)
    thick_line(ccx, 820, ccx - 70, 856, 13, CAGE)
    thick_line(ccx, 820, ccx + 70, 856, 13, CAGE)
    # dome + body outline (filled pale, then bars)
    polygon([(cx0, 742), (cx0, 330)] +
            [(ccx + 128 * math.cos(math.pi - math.pi * i / 16),
              330 - 168 * math.sin(math.pi * i / 16)) for i in range(17)] +
            [(cx1, 742)], C("e8f4f2"))
    for i in range(9):                            # vertical bars
        x = cx0 + 16 + i * (cx1 - cx0 - 32) / 8
        top = 330 - 150 * math.sqrt(max(0.0, 1 - ((x - ccx) / 128) ** 2))
        thick_line(x, top + 8, x, 742, 9, CAGE_L)
    for y in (330, 470, 610):                     # hoops
        thick_line(cx0, y, cx1, y, 11, CAGE)
    arc(ccx, 330, 128, 168, math.pi, 2 * math.pi, 14, CAGE)
    thick_line(cx0, 330, cx0, 742, 15, CAGE)
    thick_line(cx1, 330, cx1, 742, 15, CAGE)
    rect(cx0 - 14, 724, cx1 - cx0 + 28, 34, CAGE)   # tray
    rect(cx0 - 14, 724, cx1 - cx0 + 28, 10, CAGE_L)
    circle(ccx, 138, 17, CAGE)                    # hanging ring
    circle(ccx, 138, 8, CREAM)
    # empty perch + swing, conspicuously birdless
    thick_line(cx0 + 34, 548, cx1 - 34, 548, 15, C("a9743f"))
    thick_line(ccx - 42, 350, ccx - 42, 452, 6, CAGE)
    thick_line(ccx + 42, 350, ccx + 42, 452, 6, CAGE)
    thick_line(ccx - 58, 458, ccx + 58, 458, 13, C("a9743f"))
    # door swung wide open (toward the cat)
    polygon([(cx0 + 6, 470), (cx0 - 96, 512), (cx0 - 96, 668), (cx0 + 6, 624)], C("dff0ec"))
    for t in (0.25, 0.5, 0.75):
        thick_line(cx0 + 6 - 102 * t, 470 + 42 * t, cx0 + 6 - 102 * t, 624 + 44 * t, 7, CAGE_L)
    thick_line(cx0 + 6, 470, cx0 - 96, 512, 12, CAGE)
    thick_line(cx0 - 96, 512, cx0 - 96, 668, 12, CAGE)
    thick_line(cx0 - 96, 668, cx0 + 6, 624, 12, CAGE)
    thick_line(cx0 + 6, 624, cx0 + 6, 470, 12, CAGE)
    circle(cx0 - 82, 590, 11, GOLD_D)             # latch knob

    # ---- the cat (large, left of centre) ----
    ellipse(372, 918, 272, 42, C("c94a22"))       # shadow on rug
    # body
    ellipse(372, 716, 238, 226, ORANGE)
    ellipse(372, 760, 148, 168, CREAM_FUR)        # belly
    ellipse(168, 812, 92, 104, ORANGE)            # haunches
    ellipse(576, 812, 92, 104, ORANGE)
    arc(168, 812, 92, 104, math.radians(100), math.radians(250), 10, ORANGE_D)
    arc(576, 812, 92, 104, math.radians(-70), math.radians(80), 10, ORANGE_D)
    # front legs, paws placed neatly side by side: a picture of innocence
    for lx in (306, 438):
        ellipse(lx, 812, 52, 128, ORANGE_L)
        ellipse(lx, 922, 64, 34, CREAM_FUR)
        thick_line(lx - 20, 904, lx - 20, 928, 7, ORANGE_D)
        thick_line(lx + 20, 904, lx + 20, 928, 7, ORANGE_D)
    # tail tip peeking out, wrapped tight around the left haunch
    arc(168, 812, 104, 112, math.radians(55), math.radians(205), 40, ORANGE_D)
    arc(168, 812, 104, 112, math.radians(55), math.radians(205), 26, ORANGE)

    # ears
    polygon([(196, 300), (176, 96), (352, 196)], ORANGE)
    polygon([(548, 300), (568, 96), (392, 196)], ORANGE)
    polygon([(222, 268), (212, 148), (316, 208)], PINK)
    polygon([(522, 268), (532, 148), (428, 208)], PINK)

    # THE clue: one huge parrot feather stuck between the ears,
    # leaning accusingly toward the empty cage
    feather(492, 238, 648, 40, 58, TEAL, TEAL_D, TEAL_L)

    # head
    circle(372, 424, 238, ORANGE)
    # forehead + cheek stripes
    for sx, sy, ex, ey in ((300, 216, 292, 282), (372, 202, 372, 272),
                           (444, 216, 452, 282), (150, 470, 216, 488),
                           (594, 470, 528, 488), (158, 540, 220, 540),
                           (586, 540, 524, 540)):
        thick_line(sx, sy, ex, ey, 20, ORANGE_D)
    # tilted halo, protesting too much
    for dy, wdt, col in ((0, 26, GOLD), (-8, 11, C("ffe08a"))):
        pts = []
        for i in range(97):
            a = 2 * math.pi * i / 96
            pts.append((238 + 118 * math.cos(a) * math.cos(-0.22)
                        - 30 * math.sin(a) * math.sin(-0.22),
                        118 + dy + 118 * math.cos(a) * math.sin(-0.22)
                        + 30 * math.sin(a) * math.cos(-0.22)))
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            thick_line(x1, y1, x2, y2, wdt, col)

    # muzzle
    ellipse(372, 548, 128, 92, CREAM_FUR)
    polygon([(340, 500), (404, 500), (372, 540)], PINK)   # nose
    arc(340, 540, 34, 30, math.radians(15), math.radians(150), 10, INK)
    arc(404, 540, 34, 30, math.radians(30), math.radians(165), 10, INK)
    # whiskers
    for x1, y1, x2, y2 in ((268, 530, 120, 500), (264, 566, 122, 578),
                           (476, 530, 624, 500), (480, 566, 622, 578)):
        thick_line(x1, y1, x2, y2, 8, INK)
    # blush
    ellipse(212, 540, 46, 26, BLUSH)
    ellipse(532, 540, 46, 26, BLUSH)
    # serenely closed eyes + raised innocent brows
    arc(262, 428, 58, 44, math.radians(18), math.radians(162), 16, INK)
    arc(482, 428, 58, 44, math.radians(18), math.radians(162), 16, INK)
    arc(262, 356, 44, 30, math.radians(200), math.radians(340), 11, ORANGE_D)
    arc(482, 356, 44, 30, math.radians(200), math.radians(340), 11, ORANGE_D)
    # one tiny feather stuck to the whiskers, for good measure
    feather(560, 612, 640, 560, 20, TEAL, TEAL_D, TEAL_L)


def png_bytes():
    # box downscale SS x SS -> 1
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        row0 = (y * SS) * SW * 3
        row1 = (y * SS + 1) * SW * 3
        for x in range(W):
            i0 = row0 + x * SS * 3
            i1 = row1 + x * SS * 3
            for ch in range(3):
                raw.append((buf[i0 + ch] + buf[i0 + 3 + ch] +
                            buf[i1 + ch] + buf[i1 + 3 + ch] + 2) // 4)

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
            chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
            chunk(b"IEND", b""))


def main():
    draw()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(png_bytes())


if __name__ == "__main__":
    main()
