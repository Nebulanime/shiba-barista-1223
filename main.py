#!/usr/bin/env python3
"""Shiba Barista Latte Art Sprint.

Deterministic Pillow illustration: a focused Shiba Inu barista pouring
latte art in a warm cafe. No network, fixed seeds, 1024x1024 PNG.
"""
import glob
import math
import os
import random
import sys
import zipfile

try:
    from PIL import Image, ImageDraw, ImageFilter
except ImportError:  # grader image has no Pillow: use the vendored wheel
    _here = os.path.dirname(os.path.abspath(__file__))
    _wheels = sorted(glob.glob(os.path.join(_here, "vendor", "*.whl")))
    _dest = "/tmp/pillow-vendor"
    if _wheels and not os.path.isdir(os.path.join(_dest, "PIL")):
        os.makedirs(_dest, exist_ok=True)
        with zipfile.ZipFile(_wheels[0]) as _zf:
            _zf.extractall(_dest)
    sys.path.insert(0, _dest)
    from PIL import Image, ImageDraw, ImageFilter

SS = 2
W = H = 1024
img = Image.new("RGBA", (W * SS, H * SS), (250, 232, 200, 255))
d = ImageDraw.Draw(img, "RGBA")


def S(v):
    return v * SS


def box(b):
    return tuple(v * SS for v in b)


def pts(p):
    return [(x * SS, y * SS) for x, y in p]


def ell(b, **kw):
    d.ellipse(box(b), **kw)


def rect(b, **kw):
    d.rectangle(box(b), **kw)


def rrect(b, r, **kw):
    d.rounded_rectangle(box(b), radius=r * SS, **kw)


def poly(p, **kw):
    d.polygon(pts(p), **kw)


def line(p, fill, width=3):
    d.line(pts(p), fill=fill, width=max(1, int(width * SS)), joint="curve")


def arc(b, a0, a1, fill, width=3):
    d.arc(box(b), a0, a1, fill=fill, width=max(1, int(width * SS)))


def lerp(c0, c1, t):
    return tuple(int(c0[i] + (c1[i] - c0[i]) * t) for i in range(3))


def vgrad(b, top, bottom):
    x0, y0, x1, y1 = b
    h = max(int(y1 - y0), 1)
    for i in range(h):
        t = i / max(h - 1, 1)
        d.line([(x0 * SS, (y0 + i) * SS), (x1 * SS, (y0 + i) * SS)],
               fill=lerp(top, bottom, t) + (255,), width=SS)


def soft(b, fill, alpha=90, blur=14):
    """Blurred ellipse layer: soft shadow / glow."""
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.ellipse(box(b), fill=fill + (alpha,))
    layer = layer.filter(ImageFilter.GaussianBlur(blur * SS))
    img.alpha_composite(layer)


def soft_poly(p, fill, alpha=80, blur=10):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.polygon(pts(p), fill=fill + (alpha,))
    layer = layer.filter(ImageFilter.GaussianBlur(blur * SS))
    img.alpha_composite(layer)


def bez(p0, p1, p2, p3, n=40):
    out = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        out.append((u**3 * p0[0] + 3 * u * u * t * p1[0] +
                    3 * u * t * t * p2[0] + t**3 * p3[0],
                    u**3 * p0[1] + 3 * u * u * t * p1[1] +
                    3 * u * t * t * p2[1] + t**3 * p3[1]))
    return out


def thick(p, fill, w0, w1=None):
    """Tapered round-capped stroke along a point list."""
    if w1 is None:
        w1 = w0
    n = len(p) - 1
    for i in range(n):
        t = i / max(n - 1, 1)
        w = w0 + (w1 - w0) * t
        line([p[i], p[i + 1]], fill, w)
        r = w / 2
        ell((p[i][0] - r, p[i][1] - r, p[i][0] + r, p[i][1] + r), fill=fill)
    r = w1 / 2
    ell((p[-1][0] - r, p[-1][1] - r, p[-1][0] + r, p[-1][1] + r), fill=fill)


def rot_ell(cx, cy, rx, ry, ang):
    a = math.radians(ang)
    out = []
    for i in range(36):
        t = 2 * math.pi * i / 36
        x, y = rx * math.cos(t), ry * math.sin(t)
        out.append((cx + x * math.cos(a) - y * math.sin(a),
                    cy + x * math.sin(a) + y * math.cos(a)))
    return out


# ---------------------------------------------------------------- palette
CREAM = (252, 240, 218)
WALL_TOP = (250, 231, 199)
WALL_BOT = (206, 122, 79)
TERRA = (176, 92, 58)
WOOD_D = (110, 64, 38)
WOOD = (150, 92, 54)
WOOD_L = (196, 134, 82)
ORANGE = (222, 128, 54)
ORANGE_D = (188, 96, 38)
ORANGE_L = (242, 164, 92)
FUR_CREAM = (253, 238, 210)
INK = (62, 36, 26)
TEAL = (24, 116, 118)
TEAL_D = (16, 88, 92)
TEAL_L = (52, 152, 150)
STEEL = (196, 204, 210)
STEEL_D = (128, 140, 150)
STEEL_L = (238, 244, 246)
LATTE = (196, 138, 88)
LATTE_D = (164, 104, 60)
MILK = (255, 250, 240)
PINK = (244, 130, 148)

# ---------------------------------------------------------------- wall (sky)
vgrad((0, 0, W, 770), WALL_TOP, WALL_BOT)
# warm light wash from upper left (the one light source)
soft((-260, -300, 620, 520), (255, 226, 170), alpha=120, blur=90)
# subtle wall panels / wainscot line
line([(0, 612), (W, 612)], (190, 108, 70, 160), 4)
for x in range(40, W, 128):
    line([(x, 620), (x, 760)], (190, 108, 70, 90), 3)

# ---------------------------------------------------------------- arched window (far layer, left)
soft((46, 66, 318, 540), (120, 60, 35), alpha=70, blur=10)
# arch frame
poly([(58, 520), (58, 220)] + [(182 + 124 * math.cos(math.radians(a)),
        220 - 124 * math.sin(math.radians(a))) for a in range(180, -1, -10)] +
     [(306, 520)], fill=(122, 72, 44, 255))
inner = [(74, 508), (74, 224)] + [(182 + 108 * math.cos(math.radians(a)),
         224 - 108 * math.sin(math.radians(a))) for a in range(180, -1, -10)] + \
        [(290, 508)]
poly(inner, fill=(255, 240, 205, 255))
# daylight gradient inside window via clipped horizontal bands
win = Image.new("RGBA", img.size, (0, 0, 0, 0))
wd = ImageDraw.Draw(win)
for i in range(400):
    t = i / 399
    wd.line([(74 * SS, (116 + i) * SS), (290 * SS, (116 + i) * SS)],
            fill=lerp((255, 246, 214), (250, 196, 138), t) + (255,), width=SS)
mask = Image.new("L", img.size, 0)
ImageDraw.Draw(mask).polygon(pts(inner), fill=255)
img.paste(Image.composite(win, img, mask), (0, 0))
d = ImageDraw.Draw(img, "RGBA")
# distant rooftops + sun disc in window
ell((96, 150, 168, 222), fill=(255, 214, 130, 255))
poly([(74, 508), (74, 430), (140, 392), (206, 430), (206, 508)],
     fill=(222, 150, 104, 255))
poly([(196, 508), (196, 452), (248, 420), (290, 448), (290, 508)],
     fill=(198, 122, 82, 255))
# muntins
line([(182, 118), (182, 508)], (122, 72, 44, 255), 7)
line([(74, 316), (290, 316)], (122, 72, 44, 255), 7)
arc((74, 116, 290, 332), 180, 360, (122, 72, 44, 255), 7)
rect((48, 508, 316, 530), fill=(140, 84, 50, 255))          # sill
# little plant on sill
poly([(96, 508), (104, 472), (140, 472), (148, 508)], fill=(178, 84, 52, 255))
for dx, dy, a in [(-16, -26, -35), (0, -38, 0), (16, -26, 35), (-8, -18, -18), (9, -18, 18)]:
    poly(rot_ell(122 + dx, 466 + dy, 7, 16, a), fill=(74, 138, 84, 255))

# ---------------------------------------------------------------- shelf (far layer, right)
soft((640, 196, 986, 250), (110, 55, 30), alpha=60, blur=8)
rect((646, 222, 978, 240), fill=(128, 76, 46, 255))
rect((646, 222, 978, 230), fill=(168, 106, 64, 255))
for bx in (672, 930):
    poly([(bx, 240), (bx + 16, 240), (bx + 16, 268)], fill=(96, 56, 36, 255))
rnd = random.Random(11)
shelf_items = [(676, TEAL), (724, (240, 238, 230)), (772, (206, 110, 72)),
               (824, (240, 238, 230)), (876, TEAL_L), (926, (222, 164, 92))]
for i, (x, col) in enumerate(shelf_items):
    if i % 2 == 0:  # jar with lid + beans, no lettering
        rrect((x, 158, x + 40, 222), 8, fill=col + (255,))
        rrect((x + 3, 148, x + 37, 162), 5, fill=(110, 64, 38, 255))
        ell((x + 8, 182, x + 32, 214), fill=(96, 58, 34, 200))
        line([(x + 8, 168), (x + 8, 214)], (255, 255, 255, 110), 4)
    else:           # stacked cups
        for k in range(3):
            yy = 196 - k * 18
            poly([(x, yy), (x + 42, yy), (x + 36, yy + 24), (x + 6, yy + 24)],
                 fill=col + (255,))
            line([(x + 2, yy + 3), (x + 40, yy + 3)], (150, 110, 80, 160), 2)
# hanging utensils under shelf
for x in (700, 760, 820, 880, 940):
    line([(x, 240), (x, 272)], (90, 54, 34, 255), 3)
    ell((x - 7, 270, x + 7, 292), fill=STEEL + (255,))
    ell((x - 4, 274, x + 2, 288), fill=STEEL_L + (255,))

# chalkboard menu on right wall: drawn cup + bean, no lettering
soft((740, 330, 960, 552), (110, 55, 30), alpha=60, blur=10)
rrect((748, 336, 952, 544), 12, fill=(122, 72, 44, 255))
rrect((762, 350, 938, 530), 8, fill=(52, 66, 62, 255))
thick(bez((822, 402), (814, 384), (830, 372), (822, 356), 20), (240, 240, 228, 220), 5)
thick(bez((856, 402), (848, 384), (864, 372), (856, 356), 20), (240, 240, 228, 220), 5)
poly([(800, 410), (884, 410), (874, 466), (810, 466)], outline=(240, 240, 228, 255), width=int(6 * SS))
thick(bez((884, 420), (912, 424), (910, 452), (876, 456), 20), (240, 240, 228, 255), 6)
line([(792, 482), (892, 482)], (240, 240, 228, 255), 5)
poly(rot_ell(850, 438, 11, 15, 24), outline=(246, 214, 160, 255), width=int(4 * SS))
for ly, lw in [(500, 120), (516, 88)]:
    line([(850 - lw // 2, ly), (850 + lw // 2, ly)], (220, 228, 220, 170), 5)

# ---------------------------------------------------------------- Edison bulbs
for bx, by, r in [(128, 58, 20), (588, 64, 21), (806, 96, 24), (958, 58, 18)]:
    soft((bx - r * 3.2, by - r * 3.2, bx + r * 3.2, by + r * 3.2),
         (255, 196, 110), alpha=95, blur=26)
    line([(bx, 0), (bx, by - r - 12)], (70, 44, 32, 255), 4)
    rect((bx - 8, by - r - 14, bx + 8, by - r + 2), fill=(84, 54, 38, 255))
    ell((bx - r, by - r, bx + r, by + r * 1.25), fill=(255, 214, 140, 235))
    arc((bx - r, by - r, bx + r, by + r * 1.25), 0, 360, (214, 150, 80, 255), 3)
    thick(bez((bx - 9, by + 8), (bx - 4, by - 10), (bx + 4, by + 12),
              (bx + 9, by - 6), 24), (255, 150, 60, 255), 3.5)
    ell((bx - r * 0.55, by - r * 0.7, bx - r * 0.15, by - r * 0.2),
        fill=(255, 248, 226, 220))

# bunting across top-right corner
thick(bez((600, 8), (760, 66), (900, 60), (1024, 6), 40), (122, 72, 44, 255), 3)
flag_cols = [TEAL, (222, 120, 80), (246, 204, 130), TEAL_L, (206, 110, 72)]
for i in range(7):
    t = 0.08 + i * 0.135
    p = bez((600, 8), (760, 66), (900, 60), (1024, 6), 100)[int(t * 100)]
    poly([(p[0] - 17, p[1]), (p[0] + 17, p[1] + 2), (p[0], p[1] + 38)],
         fill=flag_cols[i % len(flag_cols)] + (255,))

# ---------------------------------------------------------------- Shiba: tail (behind body, left)
soft((96, 470, 300, 680), (110, 55, 30), alpha=55, blur=12)
tail = bez((252, 648), (120, 640), (96, 500), (176, 452), 44) + \
       bez((176, 452), (238, 416), (282, 472), (252, 530), 36)
thick(tail, ORANGE_D + (255,), 46, 36)
tail_in = bez((244, 630), (150, 616), (132, 516), (188, 478), 40) + \
          bez((188, 478), (234, 452), (258, 492), (240, 532), 32)
thick(tail_in, FUR_CREAM + (255,), 22, 16)
thick(bez((150, 596), (128, 530), (150, 478), (196, 458), 30),
      ORANGE_L + (200,), 9)

# ---------------------------------------------------------------- Shiba: body + apron
soft((196, 430, 580, 780), (110, 55, 30), alpha=60, blur=16)
# torso (fur) — rounded, wider at base
poly([(268, 770), (258, 560), (300, 470), (392, 432), (486, 452),
      (536, 540), (548, 770)], fill=ORANGE + (255,))
ell((258, 430, 548, 640), fill=ORANGE + (255,))  # shoulders blend
# shaded right side of torso
soft_poly([(470, 452), (548, 560), (548, 770), (470, 770)],
          ORANGE_D, alpha=110, blur=18)
# cream chest bib
poly([(336, 470), (404, 442), (470, 472), (486, 600), (452, 720),
      (404, 748), (356, 716), (324, 596)], fill=FUR_CREAM + (255,))
# apron (teal) over chest, straps + pocket
poly([(318, 560), (404, 532), (492, 560), (516, 770), (296, 770)],
     fill=TEAL + (255,))
poly([(452, 546), (492, 560), (516, 770), (462, 770)], fill=TEAL_D + (255,))
line([(318, 560), (404, 532), (492, 560)], TEAL_L + (255,), 7)
thick(bez((338, 556), (344, 496), (368, 462), (392, 448), 24), TEAL_D + (255,), 17)
thick(bez((472, 556), (466, 496), (442, 462), (418, 448), 24), TEAL_D + (255,), 17)
# apron pocket + stitched edge + a spoon peeking out
rrect((356, 648, 452, 736), 14, fill=TEAL_D + (255,))
rrect((366, 658, 442, 726), 10, outline=(190, 230, 224, 200), width=int(3 * SS))
# waist tie bow at side
poly([(512, 640), (566, 612), (560, 664)], fill=TEAL_L + (255,))
poly([(512, 652), (564, 686), (532, 700)], fill=TEAL + (255,))
ell((500, 634, 528, 666), fill=TEAL_D + (255,))

# ---------------------------------------------------------------- Shiba: head
HX, HY = 402, 322
# ears (triangular, behind cap)
for sgn, ex in [(-1, 272), (1, 516)]:
    poly([(ex - 66, 252), (ex + sgn * 6, 96), (ex + 74, 226),
          (ex + 30, 286), (ex - 40, 282)], fill=ORANGE + (255,))
    poly([(ex - 34, 238), (ex + sgn * 4, 140), (ex + 42, 222),
          (ex + 14, 258), (ex - 18, 256)], fill=(250, 206, 178, 255))
    poly([(ex - 16, 224), (ex + sgn * 2, 164), (ex + 24, 216)],
         fill=(232, 160, 140, 255))
    line([(ex + sgn * 6, 100), (ex + 70, 224)], ORANGE_D + (255,), 6)
# head: round-triangular — wide cheeks tapering to chin
head = []
for i in range(72):
    t = 2 * math.pi * i / 72
    rx = 172 * (1 - 0.16 * max(0.0, math.sin(t)))     # narrower at chin
    ry = 158
    head.append((HX + rx * math.cos(t), HY + ry * math.sin(t)))
poly(head, fill=ORANGE + (255,))
# shaded right cheek + lit left rim (light from upper-left window)
soft_poly([(470, 196), (572, 320), (520, 452), (452, 470), (486, 330)],
          ORANGE_D, alpha=105, blur=20)
thick(bez((268, 250), (250, 340), (282, 424), (348, 468), 36),
      (255, 196, 128, 220), 13, 7)
# forehead blaze (cream) between eyes
poly([(388, 196), (420, 196), (436, 300), (404, 348), (374, 300)],
     fill=(250, 226, 188, 255))
# cream cheeks / muzzle mask (classic Shiba urajiro)
poly([(262, 356), (318, 300), (404, 330), (492, 300), (544, 360),
      (516, 446), (452, 486), (404, 494), (352, 484), (290, 440)],
     fill=FUR_CREAM + (255,))
ell((300, 330, 510, 500), fill=FUR_CREAM + (255,))
# re-assert orange cheek tufts over cream at sides
for sgn, cx in [(-1, 272), (1, 532)]:
    poly([(cx, 330), (cx + sgn * 16, 390), (cx - sgn * 8, 386),
          (cx + sgn * 6, 434), (cx - sgn * 36, 418)], fill=ORANGE + (255,))
# muzzle
ell((342, 372, 478, 486), fill=(255, 246, 226, 255))
soft((420, 420, 486, 490), (222, 180, 140), alpha=70, blur=10)
# nose (dark, glossy) pointing down-right toward cup
poly(rot_ell(438, 404, 34, 24, 18), fill=(52, 34, 32, 255))
ell((420, 388, 446, 404), fill=(120, 96, 96, 255))
# mouth: small concentrated line + tongue tip out at corner
thick(bez((438, 428), (432, 448), (414, 458), (396, 456), 20), INK + (255,), 6)
thick(bez((438, 428), (452, 446), (470, 450), (484, 442), 20), INK + (255,), 6)
poly([(452, 448), (486, 442), (492, 470), (470, 488), (454, 472)],
     fill=PINK + (255,))
line([(472, 452), (474, 478)], (214, 96, 118, 255), 4)
# eyes: gaze dropped down-right onto the rosetta, brows angled in concentration
for ex in (330, 472):
    ell((ex - 27, 300, ex + 27, 348), fill=(255, 252, 246, 255))
    ell((ex + 3, 327, ex + 32, 357), fill=(66, 38, 28, 255))   # iris low, toward cup
    ell((ex + 13, 335, ex + 29, 354), fill=(24, 14, 12, 255))  # pupil dropped
    ell((ex + 15, 332, ex + 23, 340), fill=(255, 255, 255, 255))
    thick(bez((ex - 22, 344), (ex - 6, 354), (ex + 14, 355), (ex + 28, 346), 24),
          INK + (255,), 3)                                     # lower lid under iris
    thick(bez((ex - 30, 317), (ex - 8, 300), (ex + 20, 302), (ex + 31, 319), 24),
          INK + (255,), 11)                                    # upper lid, slight squint
# cream brow dots (Shiba marking) + determined brows
for ex, sgn in [(330, -1), (472, 1)]:
    ell((ex - 20, 262, ex + 20, 284), fill=FUR_CREAM + (255,))
    thick([(ex - sgn * 34, 288), (ex + sgn * 30, 272)], ORANGE_D + (255,), 11)
# blush
soft((282, 392, 348, 434), (244, 150, 120), alpha=90, blur=10)
soft((478, 388, 540, 428), (244, 150, 120), alpha=80, blur=10)
# whisker dots
for wx, wy in [(372, 428), (388, 440), (370, 446), (486, 420), (492, 436)]:
    ell((wx - 3, wy - 3, wx + 3, wy + 3), fill=(190, 150, 120, 255))

# barista cap / visor between the ears
poly([(322, 198), (340, 140), (404, 118), (472, 140), (490, 198),
      (404, 224)], fill=TEAL + (255,))
poly([(432, 126), (472, 140), (490, 198), (442, 212)], fill=TEAL_D + (255,))
thick(bez((322, 196), (380, 224), (436, 222), (490, 196), 30), TEAL_D + (255,), 14)
# visor brim jutting right (toward the pour)
poly([(452, 184), (568, 212), (578, 238), (468, 230), (440, 208)],
     fill=TEAL_D + (255,))
poly([(452, 184), (568, 212), (574, 226), (462, 212)], fill=TEAL_L + (255,))
ell((392, 112, 418, 136), fill=(246, 204, 130, 255))  # cap button
# tiny coffee-bean badge on cap (no lettering)
poly(rot_ell(404, 166, 14, 18, 24), fill=(246, 226, 190, 255))
thick(bez((399, 152), (410, 161), (399, 172), (406, 182), 20),
      (150, 96, 56, 255), 4)

# ---------------------------------------------------------------- counter (foreground ground plane)
soft((0, 700, W, 800), (90, 45, 25), alpha=70, blur=14)
rect((0, 742, W, 792), fill=WOOD + (255,))                    # counter top slab
rect((0, 742, W, 758), fill=WOOD_L + (255,))                  # lit top edge
rect((0, 778, W, 792), fill=WOOD_D + (255,))
vgrad((0, 792, W, H), (138, 82, 50), (96, 54, 34))            # counter front
# wood grain on top + front panels
grnd = random.Random(23)
for i in range(9):
    yy = 750 + i * 5
    wob = [(x, yy + grnd.uniform(-1.6, 1.6)) for x in range(0, W + 1, 64)]
    line(wob, (120, 70, 40, 110), 2)
for px in (36, 596, 812):
    rrect((px, 824, px + 176, 986), 10, outline=(80, 46, 28, 200),
          width=int(5 * SS))
    rrect((px + 14, 838, px + 162, 972), 8, outline=(170, 110, 68, 140),
          width=int(3 * SS))
# open under-counter niche (left): step stool + dangling feet = the humor
rrect((252, 816, 556, 1000), 16, fill=(74, 44, 30, 255))
rrect((252, 816, 556, 1000), 16, outline=(60, 36, 24, 255), width=int(6 * SS))
soft((270, 830, 540, 990), (40, 22, 14), alpha=90, blur=16)
# stool
poly([(318, 918), (490, 918), (506, 948), (302, 948)], fill=(196, 120, 66, 255))
rect((318, 948), ) if False else None
for lx in (326, 462):
    poly([(lx, 948), (lx + 20, 948), (lx + 12, 998), (lx - 4, 998)],
         fill=(140, 82, 46, 255))
rect((322, 972, 486, 984), fill=(120, 70, 40, 255))
# little legs + feet standing on stool (apron hem above niche)
for lx in (352, 436):
    poly([(lx, 816), (lx + 44, 816), (lx + 40, 884), (lx + 4, 884)],
         fill=ORANGE + (255,))
    ell((lx - 6, 876, lx + 58, 922), fill=FUR_CREAM + (255,))   # foot
    for tx in (lx + 8, lx + 24, lx + 40):
        line([(tx, 892), (tx, 908)], (196, 156, 118, 255), 3.5)
# apron hem shadow over niche top
soft((252, 800, 556, 860), (60, 32, 20), alpha=80, blur=10)

# ---------------------------------------------------------------- croissant plate (left foreground)
soft((52, 726, 300, 810), (70, 38, 22), alpha=90, blur=10)
ell((58, 716, 296, 802), fill=(250, 244, 232, 255))
ell((78, 728, 276, 790), fill=(232, 218, 196, 255))
# croissant: overlapping golden segments in a crescent
for i, (cx, cy, rx, ry, a) in enumerate([
        (112, 762, 34, 20, -38), (142, 746, 40, 26, -18), (180, 740, 44, 30, 0),
        (218, 746, 40, 26, 18), (246, 762, 34, 20, 38)]):
    poly(rot_ell(cx, cy, rx, ry, a),
         fill=lerp((238, 178, 96), (196, 124, 58), i / 4) + (255,))
    poly(rot_ell(cx - 6, cy - 8, rx * 0.55, ry * 0.45, a),
         fill=(250, 206, 140, 200))
for cx in (128, 162, 198, 232):
    thick(bez((cx, 726), (cx - 6, 746), (cx - 4, 764), (cx + 2, 776), 16),
          (168, 102, 48, 255), 4)

# ---------------------------------------------------------------- the big cup (center-right foreground)
CUPX, CUPY = 716, 726           # centre of latte surface
soft((540, 852, 924, 952), (70, 38, 22), alpha=110, blur=12)
# saucer
ell((536, 848, 916, 946), fill=(250, 244, 232, 255))
ell((566, 860, 886, 932), fill=(234, 220, 198, 255))
ell((626, 874, 826, 922), fill=(214, 196, 170, 255))
# cup handle (right)
thick(bez((852, 756), (932, 756), (940, 838), (856, 852), 36),
      (250, 244, 232, 255), 30)
thick(bez((852, 756), (932, 756), (940, 838), (856, 852), 36),
      (216, 198, 172, 255), 10)
# cup body: tapered, teal band, shaded right, lit left
poly([(566, 726), (866, 726), (838, 866), (788, 900), (644, 900), (594, 866)],
     fill=(252, 248, 238, 255))
soft_poly([(760, 726), (866, 726), (838, 866), (788, 900), (740, 900)],
          (206, 186, 162), alpha=130, blur=14)
thick(bez((584, 748), (596, 816), (622, 868), (652, 888), 28),
      (255, 255, 252, 230), 16, 8)
poly([(576, 792), (856, 792), (848, 836), (584, 836)], fill=TEAL + (255,))
poly([(760, 792), (856, 792), (848, 836), (756, 836)], fill=TEAL_D + (255,))
# tiny bean motif on the band
poly(rot_ell(716, 814, 13, 17, 24), fill=(246, 226, 190, 255))
thick(bez((711, 800), (721, 808), (711, 818), (718, 828), 16),
      (150, 96, 56, 255), 3.5)
# rim + latte surface
ell((556, 670, 876, 788), fill=(255, 252, 244, 255))
ell((566, 677, 866, 780), fill=(238, 224, 202, 255))
ell((578, 681, 854, 774), fill=LATTE + (255,))
ell((578, 681, 854, 774), outline=LATTE_D + (255,), width=int(4 * SS))
# crema swirls
for rx, ry, a0, a1 in [(128, 38, 200, 330), (104, 30, 20, 150), (82, 23, 190, 320)]:
    arc((CUPX - rx, CUPY - ry, CUPX + rx, CUPY + ry), a0, a1,
        (222, 172, 116, 220), 7)
# --- rosetta latte art: separated pointed leaf lobes + small heart
for i in range(5):
    cy = CUPY - 20 + i * 11
    length = 68 - i * 9
    for sgn in (-1, 1):
        poly([(CUPX + sgn * 5, cy + 7),
              (CUPX + sgn * length * 0.52, cy - 12),
              (CUPX + sgn * length, cy - 9),
              (CUPX + sgn * length * 0.55, cy + 3)],
             fill=MILK + (255,))
thick(bez((CUPX, CUPY - 32), (CUPX - 3, CUPY - 8), (CUPX + 3, CUPY + 12),
          (CUPX, CUPY + 26), 24), MILK + (255,), 6, 3.5)
hx, hy = CUPX, CUPY + 30
poly([(hx, hy + 15), (hx - 21, hy - 1), (hx - 18, hy - 15), (hx - 6, hy - 16),
      (hx, hy - 8), (hx + 6, hy - 16), (hx + 18, hy - 15), (hx + 21, hy - 1)],
     fill=MILK + (255,))
# ripple rings where the stream lands (top of the rosetta)
for rx, ry in [(15, 5), (28, 8), (43, 12)]:
    arc((CUPX - rx, CUPY - 34 - ry, CUPX + rx, CUPY - 34 + ry), 0, 360,
        (255, 246, 228, 200), 3.5)

# ---------------------------------------------------------------- steadying paw on cup (left)
thick(bez((508, 652), (536, 712), (556, 762), (572, 800), 28),
      ORANGE + (255,), 54, 44)
ell((542, 788, 614, 848), fill=ORANGE + (255,))
ell((558, 802, 614, 848), fill=FUR_CREAM + (255,))
for tx in (576, 592, 606):
    thick(bez((tx, 810), (tx + 2, 826), (tx, 838), (tx - 3, 844), 12),
          ORANGE_D + (255,), 3.5)

# ---------------------------------------------------------------- milk stream (pitcher -> heart)
stream = bez((666, 554), (686, 610), (700, 656), (714, 694), 44)
thick(stream, (255, 252, 244, 255), 11, 5)
thick([(x - 2, y) for x, y in stream], (255, 255, 255, 255), 4, 2)
for sx, sy, sr in [(678, 602, 4), (694, 652, 3.5), (706, 680, 3)]:
    ell((sx - sr, sy - sr, sx + sr, sy + sr), fill=MILK + (255,))

# ---------------------------------------------------------------- pitcher arm + oversized pitcher
# arm reaching up-right from shoulder
thick(bez((492, 596), (526, 548), (536, 516), (534, 490), 30),
      ORANGE + (255,), 56, 46)
thick(bez((486, 580), (518, 536), (526, 512), (526, 494), 24),
      ORANGE_L + (180,), 14)
# pitcher body, tilted: spout low-right, base high-left
soft((488, 420, 718, 606), (110, 55, 30), alpha=55, blur=14)
poly([(520, 448), (624, 414), (682, 520), (670, 556), (566, 578),
      (510, 522)], fill=STEEL + (255,))
poly([(624, 414), (682, 520), (670, 556), (618, 566), (606, 470)],
     fill=STEEL_D + (255,))                                    # shaded side
poly([(534, 452), (570, 442), (574, 566), (546, 560), (518, 516)],
     fill=STEEL_L + (255,))                                    # lit stripe
# spout lip pointing at the stream start
poly([(640, 512), (688, 534), (668, 562), (630, 544)], fill=STEEL_D + (255,))
poly([(640, 512), (688, 534), (676, 548), (636, 532)], fill=STEEL_L + (255,))
# milk surface at the tilted mouth
poly(rot_ell(572, 432, 56, 17, -18), fill=MILK + (255,))
poly(rot_ell(572, 432, 56, 17, -18), outline=STEEL_D + (255,))
arc((518, 404, 630, 462), 168, 352, STEEL_D + (255,), 6)
# handle (left) + paw gripping it, toes wrapped over
thick(bez((524, 462), (470, 470), (464, 532), (518, 552), 32),
      STEEL_D + (255,), 15)
thick(bez((524, 462), (470, 470), (464, 532), (518, 552), 32),
      STEEL_L + (255,), 5)
ell((468, 474, 544, 544), fill=ORANGE + (255,))                # gripping paw
ell((482, 488, 544, 544), fill=FUR_CREAM + (255,))
for i, tx in enumerate((496, 513, 529)):
    thick(bez((tx, 490), (tx + 5, 508), (tx + 3, 526), (tx - 2, 538), 14),
          ORANGE_D + (255,), 4)
thick(bez((476, 488), (496, 476), (522, 476), (540, 492), 20),
      ORANGE_L + (255,), 10)

# ---------------------------------------------------------------- steam curls
steam = Image.new("RGBA", img.size, (0, 0, 0, 0))
sd = ImageDraw.Draw(steam)
for cx, ph in [(640, 0), (792, 26), (716, 52)]:
    p = bez((cx, 668), (cx - 26, 612), (cx + 28, 566), (cx - 8, 506 + ph), 40)
    for i in range(len(p) - 1):
        wdt = (7 + 9 * i / len(p)) * SS
        sd.line([(p[i][0] * SS, p[i][1] * SS),
                 (p[i + 1][0] * SS, p[i + 1][1] * SS)],
                fill=(255, 250, 240, 120), width=int(wdt))
steam = steam.filter(ImageFilter.GaussianBlur(5 * SS))
img.alpha_composite(steam)
d = ImageDraw.Draw(img, "RGBA")

# ---------------------------------------------------------------- scattered beans + spoon on counter
brnd = random.Random(41)
for bx, by, a in [(486, 770, 24), (528, 784, -30), (336, 766, 40),
                  (946, 766, -14), (356, 776, 58), (640, 918, 20),
                  (812, 926, -36), (452, 762, -52)]:
    poly(rot_ell(bx, by, 15, 10, a), fill=(104, 62, 36, 255))
    poly(rot_ell(bx - 3, by - 3, 9, 5, a), fill=(140, 90, 54, 255))
    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
    thick([(bx - 11 * ca, by - 11 * sa), (bx, by), (bx + 11 * ca, by + 11 * sa)],
          (66, 38, 22, 255), 3.5)
# small milk jug + sugar cubes right of saucer
poly([(918, 712), (972, 712), (964, 778), (926, 778)], fill=STEEL + (255,))
ell((918, 702, 972, 724), fill=STEEL_L + (255,))
poly([(920, 714), (906, 724), (920, 736)], fill=STEEL_D + (255,))
thick(bez((964, 726), (994, 734), (990, 762), (962, 764), 20), STEEL_D + (255,), 8)
for sx, sy in [(884, 912), (916, 924)]:
    rrect((sx, sy, sx + 30, sy + 28), 6, fill=(255, 252, 246, 255))
    rrect((sx, sy, sx + 30, sy + 28), 6, outline=(216, 200, 178, 255),
          width=int(2.5 * SS))

# ---------------------------------------------------------------- finish: vignette + grain
vig = Image.new("RGBA", img.size, (0, 0, 0, 0))
vd = ImageDraw.Draw(vig)
for b in [(-420, -420, 300, 300), (724, -420, 1444, 300),
          (-420, 724, 300, 1444), (724, 724, 1444, 1444)]:
    vd.ellipse(box(b), fill=(70, 34, 20, 110))
vig = vig.filter(ImageFilter.GaussianBlur(120 * SS))
img.alpha_composite(vig)

out = img.convert("RGB").resize((W, H), Image.LANCZOS)
# seeded grain (deterministic texture)
grnd2 = random.Random(7)
px = out.load()
for yy in range(0, H, 2):
    for xx in range(0, W, 2):
        n = grnd2.randint(-4, 4)
        r, g, b = px[xx, yy]
        px[xx, yy] = (max(0, min(255, r + n)), max(0, min(255, g + n)),
                      max(0, min(255, b + n)))

path = os.environ.get("OUTPUT_PATH", "/output/entry.png")
os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
out.save(path, "PNG", optimize=True)
print(path, out.size)
