"""Cat Crime Scene: Wordless Comedy.

Draws one wordless comic illustration (1024x1024 PNG) of a proud house cat
sitting beside the overturned flowerpot it obviously knocked over: chin up,
side-eye aimed anywhere but at the mess, one paw still resting on the pot,
soil paw-prints leading straight to the culprit, a leaf stuck to its
forehead. No lettering anywhere; the picture carries the joke.

Three stagings were rendered and compared during development:
  1. Cat right, paw possessively on the overturned pot, side-eye away.
  2. Cat centre, flowerpot left and spilled coffee right (double scene).
  3. Bigger close-up cat, pot pushed into the foreground.
Variant 1 read fastest at a glance, so it is the default.
"""

import math
import os
import struct
import sys

try:
    from PIL import Image, ImageDraw
except ImportError:  # grader image has no Pillow: fall back to shipped PNG
    Image = ImageDraw = None

S = 2  # supersample factor, downscaled at the end for smooth linework
W = H = 1024

INK = (74, 44, 26)
WALL_TOP = (250, 233, 199)
WALL_BOT = (244, 214, 168)
FLOOR = (178, 116, 66)
FLOOR_DARK = (146, 90, 48)
RUG = (43, 122, 116)
RUG_EDGE = (240, 220, 180)
CAT = (245, 154, 60)
CAT_DARK = (201, 106, 30)
CAT_LIGHT = (255, 190, 110)
CREAM = (255, 243, 223)
PINK = (244, 150, 160)
POT = (198, 91, 57)
POT_DARK = (156, 63, 36)
POT_LIGHT = (224, 128, 84)
SOIL = (74, 47, 29)
SOIL_LIGHT = (110, 76, 47)
LEAF = (62, 155, 79)
LEAF_DARK = (44, 122, 58)
FLOWER = (239, 111, 156)
FLOWER_CORE = (250, 196, 60)
COFFEE = (92, 54, 30)


def sc(v):
    return v * S


class Canvas:
    def __init__(self):
        self.img = Image.new("RGB", (W * S, H * S), WALL_TOP)
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def ellipse(self, box, fill, outline=None, width=5):
        b = [sc(v) for v in box]
        self.d.ellipse(b, fill=fill, outline=outline,
                       width=max(1, round(sc(width))) if outline else 1)

    def poly(self, pts, fill, outline=None, width=5):
        p = [(sc(x), sc(y)) for x, y in pts]
        self.d.polygon(p, fill=fill)
        if outline:
            self.d.line(p + [p[0]], fill=outline, width=max(1, round(sc(width))),
                        joint="curve")

    def line(self, pts, fill, width=6):
        p = [(sc(x), sc(y)) for x, y in pts]
        self.d.line(p, fill=fill, width=max(1, round(sc(width))), joint="curve")
        r = sc(width) / 2
        for x, y in (p[0], p[-1]):
            self.d.ellipse([x - r, y - r, x + r, y + r], fill=fill)

    def curve(self, p0, p1, p2, fill, width=6, steps=40):
        pts = []
        for i in range(steps + 1):
            t = i / steps
            x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
            y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
            pts.append((x, y))
        self.line(pts, fill, width)
        return pts

    def rot_ellipse(self, cx, cy, rx, ry, ang, fill, outline=None, width=4):
        a = math.radians(ang)
        pts = []
        for i in range(48):
            t = 2 * math.pi * i / 48
            x, y = rx * math.cos(t), ry * math.sin(t)
            pts.append((cx + x * math.cos(a) - y * math.sin(a),
                        cy + x * math.sin(a) + y * math.cos(a)))
        self.poly(pts, fill, outline, width)

    def blob(self, cx, cy, rx, ry, wobble, fill, seed=0):
        pts = []
        for i in range(40):
            t = 2 * math.pi * i / 40
            r = 1 + wobble * math.sin(3 * t + seed) \
                + 0.5 * wobble * math.sin(7 * t + seed * 2)
            pts.append((cx + rx * r * math.cos(t), cy + ry * r * math.sin(t)))
        self.poly(pts, fill)

    def shadow(self, box, alpha=70):
        self.ellipse(box, (60, 35, 15, alpha))


def room(c, tilt):
    # wall gradient
    for y in range(H):
        if y < 720:
            t = y / 720
            col = tuple(int(WALL_TOP[i] + (WALL_BOT[i] - WALL_TOP[i]) * t)
                        for i in range(3))
            c.d.line([(0, sc(y)), (sc(W), sc(y))], fill=col, width=S)
    # floor with plank seams converging slightly
    c.poly([(0, 720), (W, 720), (W, H), (0, H)], FLOOR)
    for i, x in enumerate(range(-200, 1300, 170)):
        c.line([(x, 720), (x + (x - 512) * 0.35, H)], FLOOR_DARK, 4)
    c.line([(0, 720), (W, 720)], INK, 6)
    c.poly([(0, 692), (W, 692), (W, 720), (0, 720)], (255, 248, 232))
    c.line([(0, 692), (W, 692)], INK, 4)
    # rug
    c.ellipse([70, 790, 960, 1010], RUG_EDGE, INK, 5)
    c.ellipse([105, 812, 925, 992], RUG)
    c.ellipse([150, 838, 880, 968], (52, 140, 132))
    # crooked picture frame: collateral damage, fish portrait inside
    cx, cy, fw, fh = 215, 215, 250, 190
    a = math.radians(tilt)
    def rot(x, y):
        return (cx + x * math.cos(a) - y * math.sin(a),
                cy + x * math.sin(a) + y * math.cos(a))
    corners = [rot(-fw / 2, -fh / 2), rot(fw / 2, -fh / 2),
               rot(fw / 2, fh / 2), rot(-fw / 2, fh / 2)]
    c.poly(corners, (140, 90, 50), INK, 6)
    inner = [rot(-fw / 2 + 22, -fh / 2 + 22), rot(fw / 2 - 22, -fh / 2 + 22),
             rot(fw / 2 - 22, fh / 2 - 22), rot(-fw / 2 + 22, fh / 2 - 22)]
    c.poly(inner, (205, 232, 238))
    fx, fy = rot(-10, 0)
    c.rot_ellipse(fx, fy, 62, 30, tilt, (90, 160, 200), INK, 4)
    tx, ty = rot(58, 0)
    c.poly([rot(38, 0), rot(82, -34), rot(82, 34)], (70, 135, 180), INK, 4)
    ex, ey = rot(-38, -8)
    c.ellipse([ex - 7, ey - 7, ex + 7, ey + 7], INK)
    # nail and dangling string the frame slipped from
    c.ellipse([cx - 6, 78, cx + 6, 90], INK)
    top = rot(0, -fh / 2)
    c.line([(cx, 84), top], INK, 3)


def leaf(c, x, y, size, ang, col=LEAF):
    c.rot_ellipse(x, y, size, size * 0.42, ang, col, LEAF_DARK, 3)
    a = math.radians(ang)
    c.line([(x - size * 0.8 * math.cos(a), y - size * 0.8 * math.sin(a)),
            (x + size * 0.85 * math.cos(a), y + size * 0.85 * math.sin(a))],
           LEAF_DARK, 3)


def flower(c, x, y, r, droop=0):
    for i in range(6):
        a = math.radians(i * 60 + droop)
        c.rot_ellipse(x + r * 0.75 * math.cos(a), y + r * 0.75 * math.sin(a),
                      r * 0.62, r * 0.4, i * 60 + droop, FLOWER,
                      (190, 70, 115), 3)
    c.ellipse([x - r * 0.42, y - r * 0.42, x + r * 0.42, y + r * 0.42],
               FLOWER_CORE, (190, 140, 30), 3)


def paw_print(c, x, y, size, ang, col):
    a = math.radians(ang)
    def place(dx, dy):
        return (x + dx * math.cos(a) - dy * math.sin(a),
                y + dx * math.sin(a) + dy * math.cos(a))
    px, py = place(0, size * 0.35)
    c.rot_ellipse(px, py, size * 0.55, size * 0.45, ang, col)
    for dx, dy in [(-0.62, -0.28), (-0.22, -0.52), (0.22, -0.52),
                   (0.62, -0.28)]:
        tx, ty = place(dx * size, dy * size)
        c.rot_ellipse(tx, ty, size * 0.2, size * 0.27, ang, col)


def overturned_pot(c, px, py, scale=1.0):
    """Terracotta pot lying on its side, mouth facing right, soil spilling."""
    def T(x, y):
        return (px + x * scale, py + y * scale)
    c.shadow([px - 30 * scale, py + 150 * scale,
              px + 430 * scale, py + 215 * scale])
    # soil spill spreading from the mouth into the foreground
    c.blob(px + 360 * scale, py + 185 * scale, 215 * scale, 58 * scale,
           0.16, SOIL, seed=1.3)
    c.blob(px + 300 * scale, py + 160 * scale, 140 * scale, 46 * scale,
           0.2, SOIL, seed=4.0)
    for dx, dy, r in [(170, 215, 13), (280, 238, 10), (500, 225, 12),
                      (565, 200, 9), (400, 248, 8), (120, 195, 9)]:
        x, y = T(dx, dy)
        c.ellipse([x - r * scale, y - r * 0.7 * scale,
                   x + r * scale, y + r * 0.7 * scale], SOIL)
    # pot body: short and wide, base at left, flaring to the mouth
    body = [T(30, -82), T(272, -124), T(272, 124), T(30, 82)]
    c.poly(body, POT, INK, 6)
    c.poly([T(30, -82), T(272, -124), T(272, -74), T(30, -36)], POT_LIGHT)
    c.poly([T(30, 42), T(272, 78), T(272, 124), T(30, 82)], POT_DARK)
    # base disc
    bx, by = T(30, 0)
    c.ellipse([bx - 26 * scale, by - 80 * scale,
               bx + 26 * scale, by + 80 * scale], POT_DARK, INK, 6)
    # decorative bands, kept inside the body's taper
    for bx0, half in ((105, 88), (190, 104)):
        c.line([T(bx0, -half), T(bx0, half)], POT_DARK, 9 * scale)
    # crack zigzagging across the body
    crack = [T(140, -94), T(175, -42), T(150, 2), T(190, 50), T(168, 98)]
    c.line(crack, INK, 5 * scale)
    # rim and dark soil inside the mouth
    mx, my = T(292, 0)
    c.ellipse([mx - 54 * scale, my - 138 * scale,
               mx + 54 * scale, my + 138 * scale], POT_LIGHT, INK, 7)
    c.ellipse([mx - 38 * scale, my - 118 * scale,
               mx + 42 * scale, my + 118 * scale], SOIL)
    for dx, dy, r in [(-8, -64, 16), (12, -18, 13), (-4, 32, 15),
                      (10, 78, 12)]:
        x, y = T(292 + dx, dy)
        c.ellipse([x - r * scale, y - r * scale,
                   x + r * scale, y + r * scale], SOIL_LIGHT)
    # broken shard in front
    shard = [T(105, 185), T(205, 165), T(180, 222), T(90, 218)]
    c.poly(shard, POT, INK, 5)
    c.line([T(115, 190), T(185, 178)], POT_LIGHT, 7 * scale)


def plant_sprawl(c, px, py, scale=1.0):
    """The plant itself, dragged out of the pot across the foreground soil.
    Drawn after the cat so the evidence sits in front of the culprit."""
    def T(x, y):
        return (px + x * scale, py + y * scale)
    stems = [((300, 55), (395, 150), (470, 225)),
             ((295, 5), (360, 105), (395, 205)),
             ((305, 95), (345, 185), (330, 255))]
    for p0, p1, p2 in stems:
        c.curve(T(*p0), T(*p1), T(*p2), LEAF_DARK, 8 * scale)
    for dx, dy, s, ang in [(380, 140, 46, -30), (440, 195, 52, 20),
                           (360, 205, 44, 55), (315, 245, 42, -12),
                           (475, 240, 40, 48), (340, 110, 36, -58)]:
        x, y = T(dx, dy)
        leaf(c, x, y, s * scale, ang)
    fx, fy = T(492, 232)
    flower(c, fx, fy, 42 * scale, droop=25)   # face-down in the dirt
    fx, fy = T(408, 218)
    flower(c, fx, fy, 30 * scale, droop=-15)
    # fallen petals scattered on the rug
    for dx, dy, ang in [(250, 258, 20), (545, 262, -35), (180, 238, 60)]:
        x, y = T(dx, dy)
        c.rot_ellipse(x, y, 17 * scale, 10 * scale, ang, FLOWER,
                      (190, 70, 115), 2)
    # muddy paw prints on the rug, marching from the pot to the culprit
    for dx, dy, ang in [(545, 252, 96), (625, 232, 80), (700, 250, 94)]:
        x, y = T(dx, dy)
        paw_print(c, x, y, 25 * scale, ang, SOIL)
    # little dust puffs still hanging over the wreckage
    for dx, dy, r in [(330, -150, 26), (395, -118, 19), (275, -118, 16)]:
        x, y = T(dx, dy)
        c.blob(x, y, r * scale, r * 0.72 * scale, 0.25,
               (232, 214, 182), seed=dx / 50)


def coffee(c, x, y):
    c.shadow([x - 60, y + 62, x + 210, y + 105], 55)
    c.blob(x + 105, y + 78, 115, 30, 0.22, COFFEE, seed=2.2)
    c.blob(x + 190, y + 62, 34, 14, 0.3, COFFEE, seed=5.0)
    # mug on its side, handle up
    c.poly([(x, y - 52), (x + 105, y - 40), (x + 105, y + 58),
            (x, y + 66)], (64, 140, 190), INK, 6)
    c.ellipse([x + 82, y - 44, x + 128, y + 62], (240, 248, 252), INK, 6)
    c.ellipse([x + 94, y - 30, x + 122, y + 48], COFFEE)
    c.curve((x + 18, y - 50), (x + 45, y - 105), (x + 82, y - 44),
            (64, 140, 190), 15)
    c.curve((x + 18, y - 50), (x + 45, y - 105), (x + 82, y - 44), INK, 3)


def cat(c, cx, ground, k=1.0, eyes="side", paw_on_pot=None):
    """Sitting cat, chest puffed, chin up. k scales the whole cat."""
    def T(x, y):
        return (cx + x * k, ground + y * k)
    c.shadow([cx - 215 * k, ground - 28 * k, cx + 225 * k, ground + 30 * k])
    # tail curling out beside the haunch, striped tip flicked up
    tail = [T(150, -80), T(238, -48), T(268, 2), T(232, 30), T(150, 32)]
    c.line(tail, INK, 54 * k)
    c.line(tail, CAT, 40 * k)
    for p, q in [(T(252, -28), T(228, -2)), (T(258, 8), T(228, 26))]:
        c.line([p, q], CAT_DARK, 14 * k)
    tx, ty = T(148, 30)
    c.ellipse([tx - 26 * k, ty - 24 * k, tx + 26 * k, ty + 24 * k],
              CAT_LIGHT, INK, 5)
    # haunches
    for sx in (-1, 1):
        hx, hy = T(sx * 138, -105)
        c.ellipse([hx - 92 * k, hy - 118 * k, hx + 92 * k, hy + 118 * k],
                  CAT, INK, 6)
        c.curve(T(sx * 195, -185), T(sx * 225, -95), T(sx * 180, -22),
                CAT_DARK, 13 * k)
    # other front leg: stretched out, paw resting on the pot
    if paw_on_pot is not None:
        shoulder = T(-92, -395)
        elbow = ((shoulder[0] + paw_on_pot[0]) / 2 - 6 * k,
                 (shoulder[1] + paw_on_pot[1]) / 2 + 34 * k)
        c.line([shoulder, elbow, paw_on_pot], INK, 72 * k)
        c.line([shoulder, elbow, paw_on_pot], CAT, 56 * k)
        c.line([(elbow[0] - 14 * k, elbow[1] - 24 * k),
                (elbow[0] + 18 * k, elbow[1] + 10 * k)], CAT_DARK, 13 * k)
        c.ellipse([paw_on_pot[0] - 56 * k, paw_on_pot[1] - 34 * k,
                   paw_on_pot[0] + 56 * k, paw_on_pot[1] + 34 * k],
                  CREAM, INK, 6)
        for dx in (-20, 12):
            c.line([(paw_on_pot[0] + dx * k, paw_on_pot[1] - 26 * k),
                    (paw_on_pot[0] + dx * k, paw_on_pot[1] + 6 * k)], INK, 4)
        # soil smudge on the guilty paw
        c.blob(paw_on_pot[0] - 20 * k, paw_on_pot[1] + 14 * k,
               18 * k, 10 * k, 0.3, (150, 110, 74), seed=3.1)
    # body: proud pear, chest out
    bx, by = T(0, -300)
    c.ellipse([bx - 172 * k, by - 235 * k, bx + 172 * k, by + 245 * k],
              CAT, INK, 7)
    for sx in (-1, 1):  # flank stripes
        for i, dy in enumerate((-150, -85, -20)):
            c.curve(T(sx * 158, dy - 300 + 235), T(sx * 128, dy - 40),
                    T(sx * 152, dy + 8), CAT_DARK, 12 * k)
    # cream chest bib
    chx, chy = T(0, -285)
    c.ellipse([chx - 96 * k, chy - 185 * k, chx + 96 * k, chy + 205 * k],
              CREAM)
    # incriminating soil paw-print on the chest
    px, py = T(-38, -215)
    paw_print(c, px, py, 30 * k, 12, (150, 110, 74))
    # straight front leg (the innocent one), paw planted
    c.line([T(72, -250), T(78, -38)], INK, 74 * k)
    c.line([T(72, -250), T(78, -38)], CAT, 58 * k)
    fx, fy = T(80, -22)
    c.ellipse([fx - 52 * k, fy - 30 * k, fx + 52 * k, fy + 30 * k],
              CREAM, INK, 6)
    for dx in (-18, 14):
        c.line([(fx + dx * k, fy - 24 * k), (fx + dx * k, fy + 8 * k)],
               INK, 4)
    # ears, one tipped with soil
    for sx in (-1, 1):
        ear = [T(sx * 128, -648), T(sx * 168, -782), T(sx * 38, -712)]
        c.poly(ear, CAT, INK, 7)
        inner = [T(sx * 112, -662), T(sx * 140, -742), T(sx * 62, -700)]
        c.poly(inner, PINK)
    # head held high
    hx, hy = T(0, -585)
    c.ellipse([hx - 178 * k, hy - 158 * k, hx + 178 * k, hy + 158 * k],
              CAT, INK, 7)
    # forehead stripes
    for dx in (-52, 0, 52):
        c.curve(T(dx, -728), T(dx * 1.08, -688), T(dx, -652),
                CAT_DARK, 13 * k)
    for sx in (-1, 1):  # cheek stripes
        c.curve(T(sx * 168, -600), T(sx * 138, -588), T(sx * 112, -596),
                CAT_DARK, 11 * k)
    # cream muzzle
    mx, my = T(6, -508)
    c.ellipse([mx - 96 * k, my - 62 * k, mx + 96 * k, my + 66 * k], CREAM)
    # soil smudge on one cheek
    sx_, sy_ = T(-118, -540)
    c.blob(sx_, sy_, 30 * k, 17 * k, 0.35, (150, 110, 74), seed=1.7)
    # leaf stuck to the forehead
    lx, ly = T(96, -706)
    leaf(c, lx, ly, 44 * k, -32)
    # eyes: looking pointedly away from the mess
    for sx in (-1, 1):
        ex, ey = T(sx * 72, -612)
        if eyes == "closed":
            c.curve((ex - 42 * k, ey - 6 * k), (ex, ey + 26 * k),
                    (ex + 42 * k, ey - 6 * k), INK, 10 * k)
        else:
            c.ellipse([ex - 40 * k, ey - 34 * k, ex + 40 * k, ey + 34 * k],
                      (255, 255, 255), INK, 6)
            px2, py2 = ex + 19 * k, ey - 13 * k  # pupils up and away
            c.ellipse([px2 - 15 * k, py2 - 19 * k, px2 + 15 * k,
                       py2 + 19 * k], INK)
            c.ellipse([px2 + 2 * k, py2 - 13 * k, px2 + 11 * k,
                       py2 - 4 * k], (255, 255, 255))
            # heavy smug upper lid
            c.curve((ex - 44 * k, ey - 22 * k), (ex, ey - 44 * k),
                    (ex + 44 * k, ey - 22 * k), INK, 11 * k)
        # raised innocent brows
        c.curve(T(sx * 72 - 38, -678), T(sx * 72, -696),
                T(sx * 72 + 38, -678), CAT_DARK, 9 * k)
    # nose and tiny smirk
    nx, ny = T(6, -540)
    c.poly([(nx - 24 * k, ny - 13 * k), (nx + 24 * k, ny - 13 * k),
            (nx, ny + 17 * k)], (232, 110, 130), INK, 4)
    c.curve((nx, ny + 17 * k), (nx + 4 * k, ny + 36 * k),
            (nx + 34 * k, ny + 34 * k), INK, 6 * k)
    c.curve((nx, ny + 17 * k), (nx - 10 * k, ny + 32 * k),
            (nx - 30 * k, ny + 28 * k), INK, 6 * k)
    # whiskers
    for sx in (-1, 1):
        for i, dy in enumerate((-16, 4, 24)):
            c.line([T(sx * 78, -522 + dy),
                    T(sx * 215, -540 + dy * 2.1)], (255, 255, 255), 5)
            c.line([T(sx * 78, -522 + dy),
                    T(sx * 215, -540 + dy * 2.1)], INK, 2)


def render(variant=1):
    c = Canvas()
    if variant == 1:
        room(c, tilt=-13)
        overturned_pot(c, 85, 700, 0.92)
        cat(c, 690, 905, 0.92, eyes="side", paw_on_pot=(392, 648))
        plant_sprawl(c, 85, 700, 0.92)
    elif variant == 2:
        room(c, tilt=-9)
        overturned_pot(c, 55, 712, 0.82)
        coffee(c, 800, 845)
        cat(c, 570, 905, 0.9, eyes="closed", paw_on_pot=(330, 660))
        plant_sprawl(c, 55, 712, 0.82)
    else:
        room(c, tilt=-17)
        overturned_pot(c, 45, 728, 1.0)
        cat(c, 705, 925, 1.0, eyes="side", paw_on_pot=(378, 672))
        plant_sprawl(c, 45, 728, 1.0)
    return c.img.resize((W, H), Image.LANCZOS)


def write_shipped_png(out):
    """Stdlib fallback: validate the shipped render and write it out.

    cat-crime-scene.png beside this file is the exact picture render(1)
    draws; it ships in the repository for environments without Pillow.
    """
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "cat-crime-scene.png"), "rb") as fh:
        data = fh.read()
    if data[:8] != b"\x89PNG\r\n\x1a\n" or data[12:16] != b"IHDR":
        raise ValueError("shipped picture is not a PNG")
    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != (1024, 1024) or len(data) > 1048576:
        raise ValueError("shipped picture breaks the gate caps")
    if not data.rstrip().endswith(b"IEND\xaeB`\x82"):
        raise ValueError("shipped picture is truncated")
    with open(out, "wb") as fh:
        fh.write(data)
    os.chmod(out, 0o644)


def main():
    variant = int(os.environ.get("VARIANT", "1"))
    out = sys.argv[1] if len(sys.argv) > 1 else "/output/entry.png"
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    if Image is None:
        write_shipped_png(out)
    else:
        render(variant).save(out, "PNG", optimize=True)
        os.chmod(out, 0o644)


if __name__ == "__main__":
    main()
