#!/usr/bin/env python3
"""
One Image: A Friendly Robot Trying to Bake Bread

A toaster-headed clay robot proudly presents its sourdough volcano:
half burnt and smoking, half raw dough sliding down the side.
It is completely convinced it nailed it. That is the joke -- *trying*.

Pure Python standard library only. Draws a 1024x1024 PNG into
$MAKEFUN_OUTPUT_DIR (or the current directory if unset).
"""

import math
import os
import random
import struct
import zlib

W = H = 1024
random.seed(20261220)

# ---------------------------------------------------------------- canvas
buf = bytearray(W * H * 3)


def _blend(x, y, color, alpha=1.0):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if alpha >= 1.0:
            buf[i], buf[i + 1], buf[i + 2] = color
        elif alpha > 0:
            a = alpha
            buf[i] = int(buf[i] * (1 - a) + color[0] * a)
            buf[i + 1] = int(buf[i + 1] * (1 - a) + color[1] * a)
            buf[i + 2] = int(buf[i + 2] * (1 - a) + color[2] * a)


def fill_rect(x0, y0, x1, y1, color, alpha=1.0):
    x0, y0 = max(0, int(x0)), max(0, int(y0))
    x1, y1 = min(W - 1, int(x1)), min(H - 1, int(y1))
    if alpha >= 1.0:
        row = bytes(color) * (x1 - x0 + 1)
        for y in range(y0, y1 + 1):
            i = (y * W + x0) * 3
            buf[i:i + len(row)] = row
    else:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                _blend(x, y, color, alpha)


def ellipse(cx, cy, rx, ry, color, alpha=1.0):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        if not (0 <= y < H):
            continue
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        fill_rect(cx - dx, y, cx + dx, y, color, alpha)


def rounded_rect(x0, y0, x1, y1, r, color, alpha=1.0):
    for y in range(int(y0), int(y1) + 1):
        if not (0 <= y < H):
            continue
        # horizontal inset from the corner arcs
        if y < y0 + r:
            dy = (y0 + r) - y
            inset = r - math.sqrt(max(0.0, r * r - dy * dy))
        elif y > y1 - r:
            dy = y - (y1 - r)
            inset = r - math.sqrt(max(0.0, r * r - dy * dy))
        else:
            inset = 0
        fill_rect(x0 + inset, y, x1 - inset, y, color, alpha)


def polygon(points, color, alpha=1.0):
    ys = [p[1] for p in points]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        if not (0 <= y < H):
            continue
        nodes = []
        n = len(points)
        for i in range(n):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            fill_rect(nodes[i], y, nodes[i + 1], y, color, alpha)


def thick_line(x1, y1, x2, y2, width, color, alpha=1.0):
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1) / 3))
    r = width / 2
    for s in range(steps + 1):
        t = s / steps
        ellipse(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, r, r, color, alpha)


def polyline(points, width, color, alpha=1.0):
    for a, b in zip(points, points[1:]):
        thick_line(a[0], a[1], b[0], b[1], width, color, alpha)


def arc(cx, cy, r, a0, a1, width, color, alpha=1.0):
    steps = max(8, int(abs(a1 - a0) * r / 3))
    pts = [(cx + r * math.cos(a0 + (a1 - a0) * s / steps),
            cy + r * math.sin(a0 + (a1 - a0) * s / steps))
           for s in range(steps + 1)]
    polyline(pts, width, color, alpha)


def speckle(cx, cy, rx, ry, color, count, alpha=0.5, rmax=5):
    for _ in range(count):
        a = random.uniform(0, 2 * math.pi)
        d = math.sqrt(random.random())
        r = random.uniform(1.5, rmax)
        ellipse(cx + rx * d * math.cos(a), cy + ry * d * math.sin(a),
                r, r * 0.7, color, alpha)


# ---------------------------------------------------------------- palette
CREAM = (246, 222, 178)
WALL_D = (232, 190, 128)
FLOOR = (146, 94, 58)
FLOOR_D = (122, 76, 46)
INK = (74, 48, 36)          # warm clay outline
CLAY = (238, 220, 194)      # robot body
CLAY_D = (214, 192, 160)
SILVER = (196, 202, 206)
SILVER_L = (228, 233, 235)
SILVER_D = (140, 150, 156)
APRON = (72, 116, 156)
APRON_D = (56, 94, 130)
FLOUR = (252, 248, 238)
RED = (204, 62, 52)
PINK = (244, 168, 152)
WOOD = (168, 112, 66)
WOOD_D = (132, 84, 48)
BREAD = (196, 132, 70)
BREAD_L = (222, 166, 96)
BURNT = (52, 36, 30)
BURNT_L = (92, 58, 40)
EMBER = (232, 110, 44)
DOUGH = (242, 216, 172)
SMOKE = (205, 205, 205)
GOLD = (250, 196, 72)

# ---------------------------------------------------------------- background
for y in range(H):
    if y < 760:  # wall gradient
        t = y / 760
        c = tuple(int(CREAM[i] * (1 - t) + WALL_D[i] * t) for i in range(3))
    else:        # floor gradient
        t = (y - 760) / 264
        c = tuple(int(FLOOR[i] * (1 - t) + FLOOR_D[i] * t) for i in range(3))
    fill_rect(0, y, W - 1, y, c)

# floor planks
for x in range(-200, W + 200, 170):
    thick_line(x, 760, x - 90, H, 5, FLOOR_D, 0.55)
fill_rect(0, 754, W - 1, 764, WOOD_D)

# shelf with jars (kept quiet, top-left)
fill_rect(48, 196, 430, 214, WOOD_D)
fill_rect(48, 196, 430, 204, WOOD)
for jx, jw, jh, jc in [(78, 74, 96, (226, 208, 176)), (172, 60, 78, (214, 190, 152)),
                       (252, 84, 104, (196, 120, 84)), (356, 56, 70, (150, 172, 120))]:
    rounded_rect(jx, 196 - jh, jx + jw, 196, 14, jc)
    rounded_rect(jx + 8, 196 - jh - 14, jx + jw - 8, 196 - jh + 4, 8, WOOD_D)
# little plant on the shelf
ellipse(384, 108, 34, 26, (110, 156, 92))
ellipse(362, 122, 24, 18, (128, 172, 104))
ellipse(406, 122, 24, 18, (96, 142, 84))

# framed heart, top-right
rounded_rect(806, 84, 934, 224, 12, WOOD_D)
rounded_rect(822, 100, 918, 208, 8, (250, 240, 218))
ellipse(852, 142, 20, 20, RED)
ellipse(888, 142, 20, 20, RED)
polygon([(834, 150), (906, 150), (870, 196)], RED)

# soft rug of light under the scene
ellipse(512, 920, 470, 92, (255, 226, 170), 0.35)

# ---------------------------------------------------------------- table
ellipse(764, 946, 250, 34, (0, 0, 0), 0.18)          # shadow
polygon([(566, 700), (982, 700), (958, 748), (590, 748)], WOOD_D)
polygon([(556, 678), (992, 678), (982, 706), (566, 706)], WOOD)
for lx in (612, 918):
    polygon([(lx, 748), (lx + 34, 748), (lx + 26, 946), (lx - 4, 946)], WOOD_D)
speckle(774, 694, 200, 12, FLOUR, 60, 0.5, 4)          # flour on table

# bread board
ellipse(770, 684, 196, 34, WOOD_D)
ellipse(770, 674, 196, 34, (186, 134, 82))
ellipse(770, 670, 168, 26, (202, 152, 96))

# ---------------------------------------------------------------- the bread volcano
# dome silhouette: a plump, slightly lopsided loaf (superellipse-ish top)
def loaf_point(a):
    wob = 1 + 0.025 * math.sin(a * 7)         # handmade wobble
    x = 770 + 178 * wob * math.copysign(abs(math.cos(a)) ** 0.82, math.cos(a))
    y = 672 - 188 * wob * (math.sin(a) ** 0.78)
    return (x, y)


dome = [loaf_point(math.pi * i / 48) for i in range(49)]
polygon(dome + [(948, 672), (592, 672)], INK)
dome = [(770 + (x - 770) * 0.97, 672 + (y - 672) * 0.97) for x, y in dome]
polygon(dome + [(942, 672), (598, 672)], BREAD)
# golden shading on the right flank
ellipse(862, 600, 76, 68, BREAD_L, 0.8)
ellipse(770, 672, 172, 20, BREAD_L, 0.35)
# scored slashes on the golden side
for pts in [[(838, 548), (884, 572)], [(824, 596), (876, 618)]]:
    polyline(pts, 9, (160, 96, 48), 0.75)

# burnt half (left), with a wavy, blistered edge
burnt = [loaf_point(math.pi / 2 + (math.pi / 2) * i / 24) for i in range(25)]
burnt = [(770 + (x - 770) * 0.97, 672 + (y - 672) * 0.97) for x, y in burnt]
# dome top -> down the left side -> along the base -> up the wavy middle edge
burnt += [(762, 672), (744, 632), (776, 592), (748, 548)]
polygon(burnt, BURNT)
for bx, by, br in [(752, 556, 26), (764, 604, 30), (750, 646, 26), (700, 512, 30)]:
    ellipse(bx, by, br, br * 0.85, BURNT)
speckle(676, 580, 62, 72, BURNT_L, 90, 0.7, 7)
speckle(676, 580, 58, 66, (20, 14, 12), 70, 0.7, 6)
# glowing ember cracks on the burnt side
for pts in [[(668, 534), (686, 560), (676, 586)], [(632, 588), (652, 606)],
            [(706, 516), (702, 544)]]:
    polyline(pts, 5, EMBER, 0.85)
    polyline(pts, 2, GOLD, 0.85)

# raw dough erupting over the top and sliding down the right side:
# overlapping rounded blobs and drips, so it reads as goo, not a sheet
DOUGH_D = (216, 184, 140)
# a gooey sheet over the top-right, its lower edge sagging unevenly
sheet = [(742, 514), (764, 478), (812, 462), (862, 476), (900, 512),
         (916, 560), (908, 618), (892, 664), (866, 664), (862, 592),
         (844, 628), (824, 588), (806, 640), (788, 580), (768, 606),
         (754, 556)]
polygon(sheet, DOUGH_D)
sheet = [(x, y - 6) for x, y in sheet]
polygon(sheet, DOUGH)
# round off the sheet's corners with same-colour blobs
for bx, by, br in [(764, 486, 30), (812, 470, 34), (862, 484, 32),
                    (900, 520, 28), (888, 646, 20), (806, 622, 18),
                    (768, 590, 16)]:
    ellipse(bx, by, br, br * 0.8, DOUGH)
# one long, bulbous drip reaching the board, one short stub
thick_line(888, 600, 892, 656, 34, DOUGH_D)
thick_line(888, 596, 892, 652, 26, DOUGH)
ellipse(892, 660, 20, 14, DOUGH)
thick_line(820, 576, 816, 622, 24, DOUGH)
ellipse(816, 628, 15, 11, DOUGH)
# shading streaks so it reads as wet dough, not cloth
for pts in [[(796, 492), (790, 548)], [(852, 500), (858, 566)],
            [(892, 540), (894, 610)]]:
    polyline(pts, 7, DOUGH_D, 0.55)
ellipse(820, 480, 52, 22, FLOUR, 0.5)                   # pale highlight
ellipse(892, 678, 30, 10, DOUGH)                        # puddle where it lands
# a bubble about to pop
ellipse(858, 512, 17, 17, (255, 246, 224), 0.75)
ellipse(852, 505, 6, 6, (255, 255, 255), 0.9)

# smoke curl
smoke_pts = []
for i in range(41):
    t = i / 40
    smoke_pts.append((712 + 44 * math.sin(t * 5.2) - 26 * t, 478 - 196 * t))
for i, (sx, sy) in enumerate(smoke_pts):
    r = 7 + 17 * (i / len(smoke_pts))
    ellipse(sx, sy, r, r * 0.82, SMOKE, 0.34)

# pride sparkles around the masterpiece
for sx, sy, sr in [(590, 420, 20), (962, 452, 16), (918, 330, 13), (636, 300, 12)]:
    polygon([(sx, sy - sr), (sx + sr * 0.28, sy - sr * 0.28), (sx + sr, sy),
             (sx + sr * 0.28, sy + sr * 0.28), (sx, sy + sr),
             (sx - sr * 0.28, sy + sr * 0.28), (sx - sr, sy),
             (sx - sr * 0.28, sy - sr * 0.28)], GOLD)

# ---------------------------------------------------------------- robot
ellipse(318, 950, 216, 36, (0, 0, 0), 0.20)             # shadow

# legs and feet
for lx in (252, 356):
    rounded_rect(lx, 812, lx + 62, 912, 24, CLAY_D)
    ellipse(lx + 31, 922, 56, 30, CLAY)
    ellipse(lx + 31, 930, 56, 22, CLAY_D, 0.6)
    speckle(lx + 31, 916, 42, 16, FLOUR, 26, 0.65, 4)

# left arm: hand on hip (drawn behind body)
thick_line(214, 610, 138, 700, 58, INK)
thick_line(214, 610, 138, 700, 46, CLAY)
thick_line(138, 700, 226, 748, 58, INK)
thick_line(138, 700, 226, 748, 46, CLAY)
ellipse(238, 748, 34, 30, CLAY)
arc(238, 748, 34, -0.4, 1.8, 6, INK, 0.55)

# body
polygon([(196, 560), (448, 560), (472, 846), (172, 846)], INK)
polygon([(204, 568), (440, 568), (462, 838), (182, 838)], CLAY)
ellipse(322, 640, 118, 92, (246, 232, 206), 0.7)        # belly light

# apron
polygon([(238, 576), (406, 576), (436, 838), (208, 838)], APRON_D)
polygon([(246, 584), (398, 584), (426, 830), (218, 830)], APRON)
thick_line(262, 584, 252, 540, 16, APRON)               # straps
thick_line(382, 584, 392, 540, 16, APRON)
fill_rect(246, 584, 398, 606, APRON_D)                  # waistband shadow
speckle(322, 716, 92, 112, FLOUR, 130, 0.4, 5)
# flour handprint on the apron
for fx, fy, fl in [(290, 694, 50), (311, 680, 60), (334, 678, 60),
                   (355, 688, 52)]:
    thick_line(fx, fy + fl, fx, fy, 18, FLOUR, 0.85)
thick_line(362, 736, 382, 712, 17, FLOUR, 0.85)          # thumb
ellipse(322, 744, 42, 42, FLOUR, 0.85)

# right arm: stretched out, presenting the bread
thick_line(438, 614, 548, 580, 58, INK)
thick_line(438, 614, 548, 580, 46, CLAY)
ellipse(566, 576, 38, 34, INK)                           # mitten hand
ellipse(566, 576, 32, 28, CLAY)
ellipse(592, 552, 15, 13, INK)                           # thumb
ellipse(592, 552, 11, 9, CLAY)
arc(574, 576, 24, -0.9, 0.9, 5, INK, 0.45)
speckle(500, 590, 62, 22, FLOUR, 36, 0.6, 4)

# neck
fill_rect(288, 516, 356, 572, CLAY_D)

# toaster head
rounded_rect(150, 268, 494, 540, 74, INK)
rounded_rect(160, 278, 484, 530, 66, SILVER)
rounded_rect(160, 278, 484, 392, 66, SILVER_L, 0.75)     # top sheen
fill_rect(160, 452, 484, 530, SILVER_D, 0.35)            # lower shade
rounded_rect(160, 500, 484, 530, 30, SILVER_D, 0.5)
# toast slots on top, with crumbs
for sx in (222, 342):
    rounded_rect(sx, 286, sx + 92, 312, 13, (58, 48, 44))
    rounded_rect(sx + 8, 292, sx + 84, 306, 8, (34, 28, 26))
speckle(322, 300, 130, 12, (196, 150, 92), 40, 0.9, 4)
# side dial and red lever
ellipse(486, 404, 20, 20, SILVER_D)
ellipse(486, 404, 11, 11, INK)
thick_line(160, 452, 112, 452, 20, SILVER_D)
ellipse(104, 452, 24, 17, RED)
ellipse(96, 444, 9, 6, (240, 120, 108))

# face: dial eyes, closed in bliss; big proud smile
for ex in (252, 392):
    ellipse(ex, 402, 46, 46, INK)
    ellipse(ex, 402, 40, 40, FLOUR)
    arc(ex, 410, 24, math.pi * 1.08, math.pi * 1.92, 11, INK)   # happy closed eye
ellipse(196, 462, 26, 16, PINK, 0.8)                     # cheeks
ellipse(448, 462, 26, 16, PINK, 0.8)
arc(322, 438, 52, math.pi * 0.12, math.pi * 0.88, 13, INK)      # smile
ellipse(322, 486, 20, 9, (176, 84, 76), 0.85)            # tongue hint
speckle(322, 352, 140, 30, FLOUR, 46, 0.5, 4)            # flour dust on head
speckle(322, 700, 150, 150, FLOUR, 60, 0.3, 4)

# flour footprints / dust on the floor
speckle(430, 930, 300, 34, FLOUR, 150, 0.4, 5)
speckle(770, 760, 190, 16, FLOUR, 70, 0.35, 4)

# clay texture: faint fingerprints and grain over everything
for _ in range(2600):
    x, y = random.uniform(0, W), random.uniform(0, H)
    c = (255, 250, 240) if random.random() < 0.5 else (90, 60, 40)
    ellipse(x, y, random.uniform(1, 3), random.uniform(1, 2), c, 0.06)

# gentle vignette
for y in range(H):
    for x in (0, W - 1):
        pass
for i in range(90):
    a = 0.10 * (1 - i / 90)
    fill_rect(i, 0, i, H - 1, (70, 40, 20), a)
    fill_rect(W - 1 - i, 0, W - 1 - i, H - 1, (70, 40, 20), a)
    fill_rect(0, i, W - 1, i, (70, 40, 20), a * 0.7)
    fill_rect(0, H - 1 - i, W - 1, H - 1 - i, (70, 40, 20), a)

# ---------------------------------------------------------------- write PNG
def chunk(tag, data):
    return (struct.pack(">I", len(data)) + tag + data
            + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))


raw = b"".join(b"\x00" + bytes(buf[y * W * 3:(y + 1) * W * 3]) for y in range(H))
png = (b"\x89PNG\r\n\x1a\n"
       + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
       + chunk(b"IDAT", zlib.compress(raw, 9))
       + chunk(b"IEND", b""))

out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "."
os.makedirs(out_dir, exist_ok=True)
out_path = os.path.join(out_dir, "robot-baking-bread.png")
with open(out_path, "wb") as f:
    f.write(png)
print(out_path)
