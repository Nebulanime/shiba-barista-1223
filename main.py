#!/usr/bin/env python3
"""Shiba Barista Latte Art Sprint.

A deterministic, text-free editorial illustration rendered with Pillow.
The scene is drawn at twice its final size (2048x2048) and downsampled
to a crisp 1024x1024 PNG with a bold silhouette that reads at thumbnail
size: a chubby orange-and-cream Shiba Inu barista in a teal apron and
cap, standing on a step stool, pouring a thin stream of milk from a
steel pitcher into a large cup whose rosetta latte art faces the viewer.
"""

import glob
import math
import os
import random
import sys
import tempfile
import zipfile

try:
    from PIL import Image, ImageDraw, ImageFilter
except ImportError:  # pragma: no cover - exercised only without Pillow
    _here = os.path.dirname(os.path.abspath(__file__))
    _wheels = sorted(glob.glob(os.path.join(_here, "vendor", "pillow-*.whl")))
    if not _wheels:
        raise
    _target = tempfile.mkdtemp(prefix="pillow-vendor-")
    with zipfile.ZipFile(_wheels[-1]) as _zf:
        _zf.extractall(_target)
    sys.path.insert(0, _target)
    from PIL import Image, ImageDraw, ImageFilter

S = 2                      # supersample factor: draw 2048, ship 1024
SIZE = 1024                # logical canvas size
SEED = 20261223

# Warm cafe palette: cream, teal, coffee brown, Shiba orange.
CREAM = (250, 238, 214)
CREAM_D = (238, 216, 178)
WALL_TOP = (252, 231, 196)
WALL_BOT = (222, 168, 116)
TEAL = (24, 128, 124)
TEAL_D = (16, 92, 94)
TEAL_L = (64, 170, 160)
ORANGE = (232, 138, 58)
ORANGE_D = (196, 102, 38)
ORANGE_L = (246, 170, 92)
FUR_CREAM = (255, 242, 220)
PINK = (244, 150, 150)
INK = (58, 36, 26)
COFFEE = (110, 62, 34)
COFFEE_D = (82, 44, 24)
MILK = (255, 250, 238)
WOOD = (150, 96, 56)
WOOD_D = (116, 70, 40)
STEEL = (196, 204, 208)
STEEL_D = (132, 144, 152)
GOLD = (255, 196, 92)


def X(v):
    return v * S


def box(x0, y0, x1, y1):
    return [X(x0), X(y0), X(x1), X(y1)]


def pts(seq):
    return [(X(x), X(y)) for x, y in seq]


def ell(d, b, fill=None, outline=None, width=1):
    d.ellipse(box(*b), fill=fill, outline=outline, width=max(1, int(X(width))))


def rrect(d, b, radius, fill=None, outline=None, width=1):
    d.rounded_rectangle(box(*b), radius=X(radius), fill=fill,
                        outline=outline, width=max(1, int(X(width))))


def poly(d, seq, fill=None, outline=None, width=1):
    d.polygon(pts(seq), fill=fill, outline=outline, width=max(1, int(X(width))))


def line(d, seq, fill, width=3):
    d.line(pts(seq), fill=fill, width=max(1, int(X(width))), joint="curve")


def arc(d, b, start, end, fill, width=3):
    d.arc(box(*b), start, end, fill=fill, width=max(1, int(X(width))))


def bezier(p0, p1, p2, p3, n=40):
    out = []
    for i in range(n + 1):
        t = i / n
        u = 1.0 - t
        out.append((
            u ** 3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t ** 3 * p3[0],
            u ** 3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t ** 3 * p3[1],
        ))
    return out


def quad(p0, p1, p2, n=24):
    out = []
    for i in range(n + 1):
        t = i / n
        u = 1.0 - t
        out.append((u * u * p0[0] + 2 * u * t * p1[0] + t * t * p2[0],
                    u * u * p0[1] + 2 * u * t * p1[1] + t * t * p2[1]))
    return out


def rot_ellipse(cx, cy, rx, ry, ang_deg, n=36):
    a = math.radians(ang_deg)
    ca, sa = math.cos(a), math.sin(a)
    return [(cx + rx * math.cos(t) * ca - ry * math.sin(t) * sa,
             cy + rx * math.cos(t) * sa + ry * math.sin(t) * ca)
            for t in (2 * math.pi * i / n for i in range(n))]


def leaf(d, cx, cy, length, width, ang_deg, fill):
    """A pointed petal/leaf shape centred at (cx, cy), tip toward ang."""
    a = math.radians(ang_deg)
    ux, uy = math.cos(a), math.sin(a)
    px, py = -uy, ux
    tip = (cx + ux * length / 2, cy + uy * length / 2)
    base = (cx - ux * length / 2, cy - uy * length / 2)
    side1 = (cx + px * width / 2, cy + py * width / 2)
    side2 = (cx - px * width / 2, cy - py * width / 2)
    shape = quad(base, side1, tip, 14) + quad(tip, side2, base, 14)
    poly(d, shape, fill=fill)


def bean(d, cx, cy, ang, scale=1.0):
    poly(d, rot_ellipse(cx, cy, 17 * scale, 12 * scale, ang), fill=COFFEE)
    a = math.radians(ang)
    ux, uy = math.cos(a), math.sin(a)
    crease = quad((cx - ux * 13 * scale, cy - uy * 13 * scale),
                  (cx - uy * 4 * scale, cy + ux * 4 * scale),
                  (cx + ux * 13 * scale, cy + uy * 13 * scale), 12)
    line(d, crease, COFFEE_D, 3 * scale)


def vertical_gradient(top, bottom):
    small = Image.new("RGB", (1, 256))
    for i in range(256):
        t = i / 255.0
        small.putpixel((0, i), tuple(int(top[c] + (bottom[c] - top[c]) * t)
                                     for c in range(3)))
    return small.resize((SIZE * S, SIZE * S)).convert("RGBA")


def soft_layer():
    return Image.new("RGBA", (SIZE * S, SIZE * S), (0, 0, 0, 0))


# ---------------------------------------------------------------- scene

def draw_cafe(img, d, rng):
    # Wall panelling + floor for depth.
    for x in range(0, SIZE + 1, 128):
        line(d, [(x, 0), (x, 880)], (214, 160, 110, 90), 2)
    poly(d, [(0, 880), (1024, 880), (1024, 1024), (0, 1024)], fill=(128, 82, 50))
    for i, y in enumerate(range(896, 1024, 26)):
        line(d, [(0, y), (1024, y)], (104, 64, 38), 3)
    for x in range(-200, 1200, 170):
        line(d, [(x, 880), (x + 90, 1024)], (104, 64, 38), 3)

    # Arched window, upper left, with warm daylight.
    rrect(d, (56, 108, 292, 428), 90, fill=(255, 244, 205))
    rrect(d, (56, 108, 292, 428), 90, outline=TEAL_D, width=10)
    line(d, [(174, 118), (174, 424)], TEAL_D, 7)
    line(d, [(62, 272), (286, 272)], TEAL_D, 7)
    ell(d, (96, 150, 168, 222), fill=(255, 214, 120))          # sun disc
    poly(d, [(70, 400), (150, 320), (225, 400)], fill=(168, 196, 150))
    poly(d, [(160, 400), (235, 335), (285, 400)], fill=(140, 176, 132))
    # Blank striped awning over the window.
    for i in range(6):
        x0 = 48 + i * 42
        poly(d, [(x0, 108), (x0 + 42, 108), (x0 + 36, 150), (x0 + 6, 150)],
             fill=TEAL if i % 2 == 0 else CREAM)

    # Shelf of blank cups, upper right.
    for shelf_y in (212, 322):
        rrect(d, (724, shelf_y, 978, shelf_y + 16), 6, fill=WOOD_D)
        for i in range(4):
            cx = 762 + i * 58
            col = [CREAM, TEAL_L, (240, 180, 130), CREAM][i]
            poly(d, [(cx - 20, shelf_y - 34), (cx + 20, shelf_y - 34),
                     (cx + 15, shelf_y), (cx - 15, shelf_y)], fill=col)
            arc(d, (cx + 12, shelf_y - 30, cx + 34, shelf_y - 6), -70, 80, col, 6)
    # Hanging plant beside the shelf.
    line(d, [(700, 60), (700, 150)], WOOD_D, 4)
    poly(d, [(668, 150), (732, 150), (716, 200), (684, 200)], fill=(196, 110, 70))
    for ang in (-150, -110, -70, -30, 10):
        leaf(d, 700 + 34 * math.cos(math.radians(ang)),
             148 + 26 * math.sin(math.radians(ang)), 62, 24, ang, (96, 158, 96))

    # Espresso machine, back left (blank: no labels, no digits).
    rrect(d, (58, 470, 268, 712), 18, fill=STEEL)
    rrect(d, (58, 470, 268, 712), 18, outline=STEEL_D, width=5)
    rrect(d, (58, 470, 268, 528), 18, fill=TEAL_D)
    for i in range(3):                                          # cups warming on top
        cx = 98 + i * 62
        poly(d, [(cx - 19, 438), (cx + 19, 438), (cx + 14, 470), (cx - 14, 470)],
             fill=CREAM)
    ell(d, (84, 548, 140, 604), fill=CREAM, outline=STEEL_D, width=5)   # blank gauge
    line(d, [(112, 576), (128, 560)], INK, 5)
    ell(d, (196, 556, 228, 588), fill=TEAL)                     # knob
    rrect(d, (128, 606, 198, 636), 8, fill=STEEL_D)             # group head
    line(d, [(190, 622), (252, 648)], INK, 13)                  # portafilter handle
    line(d, [(163, 636), (163, 668)], COFFEE, 6)                # espresso trickle
    poly(d, [(140, 668), (188, 668), (182, 700), (146, 700)], fill=CREAM)
    rrect(d, (72, 700, 254, 716), 6, fill=STEEL_D)              # drip tray

    # Bunting across the top.
    for row, (y0, sag) in enumerate(((36, 64), (86, 52))):
        rope = quad((-20, y0), (512, y0 + sag * 2), (1044, y0), 48)
        line(d, rope, WOOD_D, 3)
        cols = [TEAL, GOLD, (232, 120, 96), CREAM, TEAL_L]
        for i in range(11):
            t = 0.05 + 0.9 * i / 10
            x = -20 + 1064 * t
            y = (1 - t) ** 2 * y0 + 2 * (1 - t) * t * (y0 + sag * 2) + t * t * y0
            poly(d, [(x - 24, y), (x + 24, y), (x, y + 46)],
                 fill=cols[(i + row * 2) % len(cols)])

    # Edison bulbs with a soft glow layer, kept clear of ears and cap.
    glow = soft_layer()
    gd = ImageDraw.Draw(glow)
    for cx, cy in ((252, 96), (512, 66), (772, 96)):
        ell(gd, (cx - 68, cy - 68, cx + 68, cy + 68), fill=(255, 196, 92, 90))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(X(22))))
    for cx, cy in ((252, 96), (512, 66), (772, 96)):
        line(d, [(cx, 0), (cx, cy - 34)], INK, 4)
        rrect(d, (cx - 11, cy - 40, cx + 11, cy - 16), 5, fill=INK)
        ell(d, (cx - 26, cy - 20, cx + 26, cy + 44), fill=(255, 222, 150))
        arc(d, (cx - 13, cy - 4, cx + 13, cy + 32), 200, 520, (255, 160, 60), 4)


def draw_shiba(img, d):
    # Small curled tail tucked behind the body's left side; the body
    # (drawn next) occludes its right half, so it never merges with
    # the left arm or paw in front.
    arc(d, (228, 628, 368, 768), 60, 430, ORANGE, 38)
    arc(d, (228, 628, 368, 768), 60, 430, ORANGE_D, 5)
    arc(d, (246, 646, 350, 750), 110, 255, FUR_CREAM, 17)
    arc(d, (262, 662, 334, 734), 80, 400, ORANGE_L, 22)

    # Body: chubby orange oval with a shaded right side and lit left.
    ell(d, (308, 500, 696, 876), fill=ORANGE)
    shade = soft_layer()
    sd = ImageDraw.Draw(shade)
    ell(sd, (500, 500, 696, 876), fill=(160, 76, 26, 120))
    ell(sd, (308, 500, 500, 876), fill=(255, 200, 130, 70))
    mask = Image.new("L", (SIZE * S, SIZE * S), 0)
    ImageDraw.Draw(mask).ellipse(box(308, 500, 696, 876), fill=255)
    img.paste(Image.alpha_composite(img.crop((0, 0, SIZE * S, SIZE * S)), shade),
              (0, 0), mask)
    ell(d, (392, 600, 612, 868), fill=FUR_CREAM)                # cream belly
    ell(d, (428, 508, 576, 610), fill=FUR_CREAM)                # cream chest

    # Teal apron: bib below the cream chest, straps, wide skirt so its
    # edges stay visible beside the (smaller, lower) cup, waist ties.
    poly(d, [(404, 588), (600, 588), (652, 862), (352, 862)], fill=TEAL)
    poly(d, [(404, 588), (468, 588), (436, 862), (352, 862)], fill=TEAL_L)
    poly(d, [(558, 588), (600, 588), (652, 862), (600, 862)], fill=TEAL_D)
    line(d, [(432, 592), (454, 514)], TEAL_D, 20)              # neck straps
    line(d, [(572, 592), (550, 514)], TEAL_D, 20)
    line(d, [(378, 722), (626, 722)], TEAL_D, 8)                # waist seam
    poly(d, [(368, 700), (296, 736), (360, 762)], fill=TEAL_D)  # tie bow, left
    poly(d, [(636, 700), (708, 736), (644, 762)], fill=TEAL_D)  # tie bow, right
    ell(d, (497, 597, 527, 627), fill=GOLD)                     # blank bib button

    # Ears: short upright triangles, darker backs, pink inners.
    poly(d, [(330, 288), (312, 124), (462, 184)], fill=ORANGE_D)
    poly(d, [(674, 288), (692, 124), (542, 184)], fill=ORANGE_D)
    poly(d, [(344, 260), (334, 156), (436, 198)], fill=ORANGE)
    poly(d, [(660, 260), (670, 156), (568, 198)], fill=ORANGE)
    poly(d, [(356, 238), (350, 176), (412, 206)], fill=PINK)
    poly(d, [(648, 238), (654, 176), (592, 206)], fill=PINK)

    # Head: big and round, cheek fluff, cream muzzle.
    ell(d, (286, 168, 718, 566), fill=ORANGE)
    poly(d, [(300, 400), (252, 470), (316, 500)], fill=ORANGE)  # cheek tufts
    poly(d, [(704, 400), (752, 470), (688, 500)], fill=ORANGE)
    ell(d, (286, 168, 470, 566), fill=(246, 170, 92))           # lit side wash
    ell(d, (286, 168, 718, 566), outline=ORANGE_D, width=3)
    ell(d, (318, 438, 434, 528), fill=FUR_CREAM)                # cream cheeks
    ell(d, (570, 438, 686, 528), fill=FUR_CREAM)
    ell(d, (380, 414, 624, 562), fill=FUR_CREAM)                # muzzle
    ell(d, (332, 480, 388, 514), fill=(246, 168, 150))          # blush
    ell(d, (616, 480, 672, 514), fill=(246, 168, 150))

    # Teal barista cap with a clean visor, worn between the ears:
    # one smooth dome, no button or knob floating above it.
    poly(d, quad((372, 252), (502, 104), (632, 252), 30) + [(632, 252), (372, 252)],
         fill=TEAL)
    poly(d, quad((372, 252), (442, 152), (502, 142), 16) +
         quad((502, 142), (432, 196), (400, 252), 16), fill=TEAL_L)
    ell(d, (356, 230, 648, 284), fill=TEAL_D)                    # visor brim
    ell(d, (356, 230, 648, 270), fill=TEAL)

    # Face: pupils dropped to the bottom of each eye, gaze down at
    # the rosetta (never at the viewer), focused brows, tongue out.
    for cx in (424, 580):
        ell(d, (cx - 26, 354, cx + 26, 420), fill=(255, 252, 246),
            outline=ORANGE_D, width=4)
        ell(d, (cx - 15, 382, cx + 15, 418), fill=INK)         # pupil, low
        ell(d, (cx - 6, 388, cx + 5, 399), fill=(255, 255, 255))
        arc(d, (cx - 32, 342, cx + 32, 404), 190, 350, ORANGE_D, 7)   # lid line
    line(d, [(388, 332), (452, 346)], ORANGE_D, 11)             # brows, angled in
    line(d, [(616, 332), (552, 346)], ORANGE_D, 11)
    ell(d, (468, 452, 536, 500), fill=INK)                       # nose
    ell(d, (484, 460, 510, 478), fill=(120, 96, 88))
    arc(d, (452, 486, 502, 530), 20, 160, INK, 6)               # mouth
    arc(d, (502, 486, 552, 530), 20, 160, INK, 6)
    rrect(d, (480, 512, 524, 566), 20, fill=(240, 120, 140))    # tongue, concentrating
    line(d, [(502, 524), (502, 552)], (214, 92, 114), 5)

    # Arms: left reaches in to the saucer (clear of the tail behind
    # it); right passes behind the pitcher to grip its handle, so
    # only the shoulder run and the paw outside the pitcher show.
    line(d, bezier((374, 624), (334, 688), (338, 740), (362, 788)), ORANGE, 54)
    line(d, bezier((648, 610), (762, 582), (852, 562), (894, 544)), ORANGE, 56)
    line(d, bezier((648, 610), (762, 582), (852, 562), (894, 544)), ORANGE_L, 18)


def draw_counter_and_stool(img, d):
    # Step stool under the short barista, visible below the counter slab.
    shadow = soft_layer()
    ImageDraw.Draw(shadow).ellipse(box(330, 950, 690, 1006), fill=(40, 20, 10, 110))
    img.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(X(12))))
    for x0, x1 in ((392, 424), (580, 612)):
        poly(d, [(x0, 884), (x1, 884), (x1 + 16, 986), (x0 - 16, 986)], fill=WOOD_D)
    line(d, [(386, 946), (622, 946)], WOOD_D, 12)               # rung
    rrect(d, (356, 856, 652, 892), 12, fill=WOOD)               # seat
    rrect(d, (356, 856, 652, 874), 10, fill=(178, 122, 74))
    # Feet planted on the seat.
    ell(d, (396, 826, 492, 872), fill=FUR_CREAM)
    ell(d, (516, 826, 612, 872), fill=FUR_CREAM)
    for cx in (424, 452, 544, 572):
        line(d, [(cx, 838), (cx, 860)], ORANGE_D, 5)            # toe lines

    # Counter: warm wood slab on two supports, open in the middle.
    poly(d, [(24, 792), (1000, 792), (1024, 840), (0, 840)], fill=(176, 120, 72))
    poly(d, [(0, 840), (1024, 840), (1024, 874), (0, 874)], fill=WOOD)
    line(d, [(0, 856), (1024, 856)], WOOD_D, 4)
    for i in range(9):
        x = 70 + i * 112
        line(d, [(x, 800), (x + 58, 800)], (150, 98, 58), 4)    # grain ticks
    # Plain tapered wooden table legs on a clean floor (no blocks).
    for x0, x1 in ((58, 94), (930, 966)):
        poly(d, [(x0, 874), (x1, 874), (x1 + 8, 998), (x0 - 8, 998)], fill=WOOD_D)
        poly(d, [(x0, 874), (x0 + 12, 874), (x0 + 4, 998), (x0 - 8, 998)],
             fill=WOOD)
        rrect(d, (x0 - 12, 990, x1 + 12, 1004), 6, fill=WOOD_D)  # foot pad


def draw_cup_and_pitcher(img, d):
    # Soft shadow under the saucer.
    shadow = soft_layer()
    ImageDraw.Draw(shadow).ellipse(box(336, 796, 692, 846), fill=(60, 32, 14, 120))
    img.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(X(10))))

    # Saucer and foreground cup (teal ceramic, cream rim), a little
    # smaller and lower than before so the apron bib and skirt show
    # above and beside it while the rosetta stays large and clear.
    ell(d, (336, 772, 688, 836), fill=CREAM_D)
    ell(d, (350, 778, 674, 830), fill=CREAM)
    arc(d, (604, 688, 708, 800), -78, 86, TEAL_D, 28)           # handle
    arc(d, (604, 688, 708, 800), -78, 86, TEAL, 16)
    poly(d, [(388, 700), (636, 700), (612, 800), (412, 800)], fill=TEAL)
    poly(d, [(388, 700), (462, 700), (448, 800), (412, 800)], fill=TEAL_L)
    poly(d, [(562, 700), (636, 700), (612, 800), (562, 800)], fill=TEAL_D)
    ell(d, (412, 782, 612, 808), fill=TEAL_D)                   # foot shadow band
    ell(d, (380, 632, 644, 752), fill=CREAM)                     # rim
    ell(d, (396, 646, 628, 738), fill=COFFEE)                    # coffee surface
    ell(d, (396, 646, 540, 738), fill=(128, 76, 42))             # lit half
    ell(d, (396, 646, 628, 738), outline=COFFEE_D, width=4)

    # Rosetta latte art: white leaves fanning from a central stem.
    cx, cy = 512, 692
    for dy, length, width in ((-30, 112, 27), (-14, 148, 32), (4, 172, 35),
                              (22, 148, 32), (36, 108, 27)):
        leaf(d, cx - length * 0.30, cy + dy, length * 0.72, width, 168, MILK)
        leaf(d, cx + length * 0.30, cy + dy, length * 0.72, width, 12, MILK)
    line(d, bezier((cx, cy - 42), (cx - 5, cy - 14), (cx + 5, cy + 16),
                   (cx, cy + 44)), MILK, 8)
    leaf(d, cx, cy - 40, 40, 27, -90, MILK)                     # heart at the top
    ell(d, (cx - 8, cy + 38, cx + 8, cy + 52), fill=MILK)       # stem dot

    # Thin stream of milk: it starts exactly at the pitcher spout
    # tip (drawn over it below) and lands in the middle of the
    # rosetta, on its stem.
    stream = bezier((692, 552), (626, 588), (558, 634), (514, 686), 36)
    for i in range(len(stream) - 1):
        w = 8 - 4.5 * i / (len(stream) - 1)
        line(d, [stream[i], stream[i + 1]], MILK, w)
    ell(d, (500, 678, 528, 694), fill=MILK)                     # landing ripple
    arc(d, (488, 672, 540, 700), 0, 360, (255, 240, 210), 4)

    # Steel pitcher tilted toward the cup, pointed spout at the
    # stream's origin. Nothing sits inside the pitcher but milk.
    poly(d, [(726, 512), (856, 470), (884, 606), (756, 648)], fill=STEEL)
    poly(d, [(726, 512), (786, 492), (800, 634), (756, 648)], fill=(226, 232, 234))
    poly(d, [(830, 478), (856, 470), (884, 606), (852, 614)], fill=STEEL_D)
    poly(d, [(732, 506), (688, 544), (696, 564), (746, 556)], fill=STEEL,
         outline=STEEL_D, width=4)                              # spout, tip low-left
    ell(d, (720, 492, 862, 540), fill=STEEL_D)                   # open top
    ell(d, (734, 500, 848, 534), fill=MILK)                      # milk inside
    arc(d, (842, 488, 944, 624), -80, 96, STEEL_D, 18)           # handle

    # Pouring paw OUTSIDE the pitcher, wrapped around the handle:
    # orange paw with a cream underside, handle emerging top and
    # bottom, finger grooves over the grip.
    ell(d, (870, 500, 946, 586), fill=ORANGE, outline=ORANGE_D, width=5)
    ell(d, (884, 542, 934, 584), fill=FUR_CREAM)                # cream underside
    for i in range(3):
        arc(d, (882 + i * 20, 510, 910 + i * 20, 562), 300, 95, ORANGE_D, 5)

    # Left paw steadying the saucer: orange top, cream toes.
    ell(d, (326, 764, 402, 824), fill=ORANGE, outline=ORANGE_D, width=4)
    ell(d, (338, 792, 392, 822), fill=FUR_CREAM)
    for i in range(3):
        arc(d, (340 + i * 20, 772, 368 + i * 20, 814), 300, 90, ORANGE_D, 5)


def draw_counter_props(img, d, rng):
    # Croissant on a plate, left of the cup.
    shadow = soft_layer()
    ImageDraw.Draw(shadow).ellipse(box(84, 796, 308, 838), fill=(60, 32, 14, 100))
    img.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(X(8))))
    ell(d, (80, 762, 312, 828), fill=CREAM_D)
    ell(d, (96, 768, 296, 820), fill=CREAM)
    for cx, cy, rx, ry, ang in ((132, 778, 34, 22, -32), (172, 762, 42, 28, -14),
                                (218, 762, 42, 28, 14), (258, 778, 34, 22, 32)):
        poly(d, rot_ellipse(cx, cy, rx, ry, ang), fill=(214, 142, 70))
        poly(d, rot_ellipse(cx - 6, cy - 8, rx * 0.55, ry * 0.5, ang),
             fill=(240, 182, 104))
    for x in (150, 196, 242):
        arc(d, (x - 16, 742, x + 16, 796), 250, 470, (176, 104, 48), 5)

    # Scattered coffee beans and a small blank jar, right side.
    for cx, cy, ang in ((792, 812, 24), (838, 796, -18), (884, 818, 40),
                        (928, 800, -30), (856, 830, 8), (756, 832, -42)):
        bean(d, cx, cy, ang)
    rrect(d, (884, 664, 968, 792), 16, fill=(240, 226, 198))
    rrect(d, (884, 664, 968, 792), 16, outline=WOOD_D, width=5)
    rrect(d, (878, 640, 974, 672), 12, fill=WOOD)               # blank lid
    for _ in range(26):
        bx = rng.uniform(898, 954)
        by = rng.uniform(692, 776)
        bean(d, bx, by, rng.uniform(0, 180), scale=0.72)
    rrect(d, (884, 664, 968, 792), 16, outline=WOOD_D, width=5)

    # Two thin, short steam wisps just above the cup only; their
    # tips stop below the chin, so no blur ever crosses the muzzle
    # or face.
    steam = soft_layer()
    sd = ImageDraw.Draw(steam)
    for x0, phase in ((446, 0.0), (578, 1.9)):
        curl = [(x0 + 13 * math.sin(phase + t * 4.2), 624 - t * 56)
                for t in (i / 32 for i in range(33))]
        sd.line(pts(curl), fill=(255, 252, 244, 92), width=int(X(7)), joint="curve")
    img.alpha_composite(steam.filter(ImageFilter.GaussianBlur(X(5))))


def draw_details(img, d):
    """Polish pass: crema ring, paw print, stitching, shine, fur light."""
    # Golden crema ring hugging the coffee surface, rosetta pops harder.
    arc(d, (404, 652, 620, 732), 0, 360, (196, 132, 76), 7)
    arc(d, (416, 660, 608, 724), 0, 360, (222, 164, 102), 4)
    # Tiny milk dots scattered on the crema like a barista's flourish.
    for cx, cy in ((428, 682), (596, 682), (440, 716), (584, 716), (512, 656)):
        ell(d, (cx - 6, cy - 4, cx + 6, cy + 4), fill=MILK)

    # Cream paw print printed on the cup front (decoration, never text).
    ell(d, (492, 764, 532, 790), fill=CREAM)
    for cx, cy in ((482, 756), (502, 748), (522, 748), (542, 756)):
        ell(d, (cx - 8, cy - 10, cx + 8, cy + 10), fill=CREAM)

    # Dashed stitching along the apron bib's top edge, above the cup.
    for x in range(424, 588, 26):
        line(d, [(x, 602), (x + 13, 602)], CREAM, 4)

    # Pitcher shine: a bright vertical streak and a rim glint.
    line(d, bezier((766, 522), (782, 566), (788, 602), (792, 632)),
         (255, 255, 255), 10)
    arc(d, (736, 498, 848, 532), 190, 320, (255, 255, 255), 6)

    # Fur light: soft strokes on the forehead, cheeks and tail curl.
    for x0, y0, x1, y1 in ((420, 300, 448, 330), (470, 288, 492, 318),
                           (330, 430, 362, 452), (642, 452, 674, 430)):
        line(d, quad((x0, y0), ((x0 + x1) / 2, y0 - 8), (x1, y1), 10),
             ORANGE_L, 7)
    arc(d, (250, 650, 332, 734), 140, 300, (255, 252, 244), 7)


def finish(img, rng):
    # Seeded paper grain.
    grain = soft_layer()
    gd = ImageDraw.Draw(grain)
    for _ in range(6500):
        x = rng.uniform(0, SIZE)
        y = rng.uniform(0, SIZE)
        tone = rng.choice(((255, 246, 226, 26), (90, 54, 30, 22)))
        gd.ellipse(box(x, y, x + rng.uniform(1, 2.4), y + rng.uniform(1, 2.4)),
                   fill=tone)
    img.alpha_composite(grain)

    # Gentle radial vignette, blurred so no ring ever shows.
    small = Image.new("L", (128, 128), 0)
    px = small.load()
    for j in range(128):
        for i in range(128):
            dist = math.hypot(i - 63.5, j - 63.5) / 90.0
            px[i, j] = int(74 * max(0.0, dist - 0.55) ** 1.6 / 0.45 ** 1.6) \
                if dist > 0.55 else 0
    alpha = small.resize((SIZE * S, SIZE * S), Image.BILINEAR) \
        .filter(ImageFilter.GaussianBlur(X(60)))
    dark = Image.new("RGBA", (SIZE * S, SIZE * S), (46, 26, 16, 255))
    dark.putalpha(alpha)
    img.alpha_composite(dark)

    return img.convert("RGB").resize((SIZE, SIZE), Image.LANCZOS)


def render():
    rng = random.Random(SEED)
    img = vertical_gradient(WALL_TOP, WALL_BOT)
    d = ImageDraw.Draw(img, "RGBA")
    draw_cafe(img, d, rng)
    draw_shiba(img, d)
    draw_counter_and_stool(img, d)
    draw_cup_and_pitcher(img, d)
    draw_details(img, d)
    draw_counter_props(img, d, rng)
    return finish(img, rng)


def main():
    out = os.environ.get("OUTPUT_PATH", "/output/entry.png")
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    img = render()
    img.save(out, "PNG", optimize=True)
    if os.path.getsize(out) > 1024 * 1024:                     # stay under 1 MiB
        img.quantize(colors=256, method=Image.MEDIANCUT).save(out, "PNG",
                                                              optimize=True)


if __name__ == "__main__":
    main()
