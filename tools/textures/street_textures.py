"""Paint the street behind the windows of the cafe: walls, windows, shop signs, cars and leaves.
Usage: python street_textures.py ../../game/assets/street ../blender/street
Every small painted thing is a part of one picture, prints.png; prints.json says where it is, street.py reads it.
car_*.png are gray: the game gives them the color of the car. The sizes of the cars are in cars.json.
"""
import json
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from surface import Brush, Pen

FOLDER, TOOLS = sys.argv[1:3]
b = Brush(1986, FOLDER); save, paint, noise, rng = b.save, b.paint, b.noise, b.rng
INK = (40, 38, 38)


# ---- Walls. One tile is 3 meters. --------------------------------------------------------------------
def bricks(color, seam, h=512, rows=40):
    """Rows of bricks, every second one is moved."""
    y, x = np.mgrid[0:h, 0:h] * 1.0; high = h / rows; wide = h / 12; row = (y // high).astype(int); at = (x + (row % 2) * wide / 2) % h; tone = rng.normal(0, .075, (rows, 12))
    a = paint(color, 7, 6, h, h) * (1 + tone[row, (at // wide).astype(int)])[..., None]; k = np.maximum(np.exp(-((y % high) / 1.5) ** 2), np.exp(-((at % wide) / 1.5) ** 2))[..., None] * .5
    return b.stains(a * (1 - k) + np.array(seam) * k, np.array(color) * .62, .4, 120, 60)


save('wall_brick', bricks((142, 82, 62), (150, 138, 122))); save('wall_light', bricks((178, 170, 152), (140, 134, 122)))
a = paint((152, 150, 142), 7, 5, 512, 512) * b.relief(noise(512, 512, 4), .05); y, x = np.mgrid[0:512, 0:512]
stones = noise(512, 512, 3.2); a *= (1 + np.clip(stones - 1.1, 0, 2) * .10 - np.clip(-stones - 1.2, 0, 2) * .10)[..., None]; d = np.minimum(np.minimum(y, 512 - y), np.minimum(x, 512 - x))
a *= (1 - .42 * np.exp(-(d / 3.2) ** 2))[..., None]; save('wall_panel', b.stains(a, (112, 108, 100), .45, 160, 34))
a = paint((190, 156, 100), 8, 4, 512, 512) * b.relief(noise(512, 512, 9), .03); a = b.stains(a, (150, 118, 78), .5, 130, 50); a = b.stains(a, (166, 160, 146), .9, 60); save('wall_plaster', a * (1 - b.cracks(512, 512, 150, .015) * .4)[..., None])
y, x = np.mgrid[0:256, 0:256]; a = paint((112, 58, 46), 7, 4) * (1 - .34 * np.exp(-((x % 64) / 2.0) ** 2) + .14 * np.exp(-(((x % 64) - 5) / 2.0) ** 2))[..., None]; save('roof_iron', b.stains(a, (84, 62, 50), .5, 60, 12))
a = paint((78, 76, 74), 8, 6); save('roof_tar', b.stains(a, (104, 100, 94), .5, 50))


# Grass with leaves that nobody sweeps, and leaves alone for the pavement.
def fallen(back, count, size=512):
    pen = Pen(size, size, (0, 0, 0), 1); pen.im.paste(Image.fromarray(np.clip(np.kron(back, np.ones((2, 2, 1))), 0, 255).astype('uint8')))
    for _ in range(count):
        c = np.array([(206, 142, 52), (184, 92, 42), (150, 112, 56), (216, 170, 70)][rng.integers(4)]) * rng.uniform(.62, 1.04); cx, cy, q, l = rng.uniform(0, size), rng.uniform(0, size), rng.uniform(0, 7), rng.uniform(4, 8); ux, uy = np.cos(q), np.sin(q)
        for sx in (-size, 0, size):
            for sy in (-size, 0, size): pen.poly([(cx + sx + (px * ux - py * uy) * l, cy + sy + (px * uy + py * ux) * l) for px, py in ((-1, 0), (-.3, .6), (.4, .5), (1, 0), (.4, -.5), (-.3, -.6))], c)
    return pen.done()


grass = np.asarray(Image.open(f'{FOLDER}/../textures/grass.png').convert('RGB'), float); grass = np.tile(grass, (2, 2, 1)) * .92; save('lawn', fallen(b.stains(grass, (110, 96, 58), .5, 120), 620))
ground = np.asarray(Image.open(f'{FOLDER}/../textures/asphalt.png').convert('RGB'), float); save('yard', fallen(b.stains(ground * 1.12, (120, 114, 104), .4, 140), 60))


# ---- Printed things. Units are about 2 centimeters. ----------------------------------------------------
prints = {}
def put(name, a): prints[name] = np.clip(a, 0, 255).astype('uint8')
def aged(d, much=.3, color=(120, 108, 88)): a = d.done(.3); h, w = a.shape[:2]; return b.stains(a + (noise(h, w, 40) * 3 + noise(h, w, 1.8) * 2)[..., None], color, much, 50)


def pane(d, box, lit=None, cloth=None, dark=1.0):
    """Glass with the sky in it, or a warm room. The cloth hangs at the sides."""
    x0, y0, x1, y1 = box
    for i in range(24):
        t = i / 24; sky = np.array((112, 134, 156)) * (1 - t) + np.array((38, 46, 56)) * t; warm = np.array(lit or (0, 0, 0)) * (1.05 - .35 * t); d.box((x0, y0 + (y1 - y0) * t, x1, y0 + (y1 - y0) * (t + .05)), warm if lit else sky * dark)
    if not lit:
        w = x1 - x0; d.poly([(x0 + w * .15, y1), (x0 + w * .45, y0), (x0 + w * .62, y0), (x0 + w * .32, y1)], np.array((128, 148, 166)) * dark)
    if cloth is not None:
        w = (x1 - x0) * .26
        for x in (x0, x1 - w):
            for i in range(6): d.box((x + w * i / 6, y0, x + w * (i + 1) / 6, y1), np.array(cloth) * (.62 if i % 2 else .84) * (.95 if lit else .8))
    d.line((x0, y0, x1, y0), (22, 24, 28), 1.2); d.line((x0, y0, x0, y1), (30, 32, 36), .8)


FRAMES = [(214, 208, 192), (204, 200, 188), (150, 104, 66), (196, 192, 182)]
CLOTHS = [(206, 200, 184), (170, 120, 84), None, (150, 164, 140), (210, 190, 140), None]
WARM = [(238, 184, 104), (228, 160, 84), (240, 206, 140), (206, 176, 160)]


def window(n, lit=False, door=False):
    """A window of a flat, 1.5 x 1.5 meters. A balcony door is 0.75 x 2.1 more."""
    w, h = (112, 105) if door else (76, 76); d = Pen(w, h, np.array(FRAMES[n % 4]) * (.45 if lit else 1), 2); f = np.array(FRAMES[n % 4]) * (.45 if lit else 1); lamp = WARM[n % 4] if lit else None; cloth = CLOTHS[n % 6]
    if door: d.box((38, 76, w, h), (88, 86, 82) if not lit else (30, 28, 28)); pane(d, (4, 5, 31, 66), lamp, cloth); d.box((4, 70, 31, 101), f * .9, f * .7, .6); x0 = 38
    else: x0 = 0
    for a, z in (((x0 + 4, x0 + 24), (x0 + 28, x0 + 72)) if n % 2 else ((x0 + 4, x0 + 36), (x0 + 40, x0 + 72))): pane(d, (a, 5, z, 71), lamp, cloth)
    if n % 3 == 0: d.box((x0 + 4, 5, x0 + 24 if n % 2 else x0 + 36, 20), f); pane(d, (x0 + 7, 8, (x0 + 24 if n % 2 else x0 + 36) - 3, 18), lamp)
    if n in (1, 4) and not door:                               # flowers on the sill
        for x in (46, 56, 64): d.box((x - 3, 64, x + 3, 71), (130, 72, 46)); [d.line((x, 64, x + rng.uniform(-6, 6), rng.uniform(48, 58)), (58, 84, 46), 1.4) for _ in range(5)]
    d.line((0, 0, w, 0), (60, 58, 54), 1.6); return aged(d, .15)


for n in range(6): put(f'window{n}', window(n)); put(f'lit{n}', window(n, True))
for n in range(3): put(f'balcony{n}', window(n + 1, door=True)); put(f'balcony_lit{n}', window(n + 1, True, True))


def glazing(n):
    """A balcony that somebody closed with glass from old frames, 2.9 x 1.5."""
    d = Pen(145, 75, (186, 180, 164) if n else (128, 92, 62), 2)
    for i in range(5): x = 3 + i * 28.4; pane(d, (x, 4, x + 25, 71), None, CLOTHS[(n + i) % 6] if i % 2 else None, .9)
    return aged(d)


put('glazing0', glazing(0)); put('glazing1', glazing(1))


def shop(lit, kind):
    """A shop window, 2.6 x 2.0: shelves with goods behind the glass."""
    d = Pen(130, 100, (70, 74, 74), 2); back = np.array((226, 190, 128) if lit else (58, 62, 64)); d.box((4, 4, 126, 96), back)
    for i in range(12): d.box((4, 4 + i * 7.7, 126, 12 + i * 7.7), back * (1.1 - i * .045))
    for y in (38, 62, 86):
        d.box((8, y, 122, y + 2), back * .55); x = 10
        while x < 116:
            w, h = rng.uniform(3, 8), rng.uniform(7, 17); c = np.array([(170, 60, 44), (208, 178, 92), (82, 118, 92), (196, 188, 166), (74, 96, 138), (160, 104, 60)][rng.integers(6)]) * (1.0 if lit else .62)
            if kind == 1: d.box((x, y - h * .5, x + w * .7, y), c); d.box((x + w * .15, y - h * .7, x + w * .5, y - h * .5), c * .8)
            else: d.box((x, y - h, x + w, y), c); d.box((x, y - h * .6, x + w, y - h * .4), c * 1.25)
            x += w + rng.uniform(.6, 4)
    if not lit: d.poly([(20, 96), (56, 4), (74, 4), (38, 96)], back * 1.7); d.poly([(80, 96), (116, 4), (122, 4), (86, 96)], back * 1.5)
    d.box((62, 0, 66, 100), (84, 88, 88)); d.box((0, 0, 130, 100), None, (84, 88, 88), 4); d.box((8, 10, 30, 26), (222, 214, 190)); d.center(19, 13, 'СВЕЖИЙ' if kind == 0 else 'УЧЁТ' if kind == 1 else 'СКИДКИ', d.font('Arial Bold', 4), (150, 44, 36)); d.center(19, 18.5, 'ХЛЕБ' if kind == 0 else 'ДО 14:00' if kind == 1 else 'НЕТ', d.font('Arial Bold', 4), (150, 44, 36)); return aged(d, .12)


for n in range(3): put(f'shop{n}', shop(False, n)); put(f'shop_lit{n}', shop(True, n))


def door(n):
    """0: a shop, 1: the entrance of a house, 2: a steel one."""
    d = Pen(52, 108, [(92, 62, 44), (104, 70, 48), (92, 98, 96)][n], 2); c = np.array([(92, 62, 44), (104, 70, 48), (92, 98, 96)][n])
    if n == 2: d.box((3, 3, 49, 105), c * 1.05, c * .6, 1); d.box((36, 50, 42, 60), c * .5); d.box((8, 14, 30, 24), (214, 208, 190)); d.center(19, 16, 'КОДА НЕТ', d.font('Arial Bold', 3.6), INK)
    else:
        for x in (3, 27):
            d.box((x, 4, x + 22, 105), c * 1.08, c * .6, .8); pane(d, (x + 4, 10, x + 18, 50), None, None, .8); d.box((x + 4, 58, x + 18, 98), c * .92, c * .6, .8)
        d.box((24, 54, 25.4, 68), (190, 180, 150)); d.box((27, 54, 28.4, 68), (190, 180, 150))
    return aged(d, .3)


for n in range(3): put(f'door{n}', door(n))


def board(text, w, h, back, ink, face='Arial Bold', size=None, frame=None):
    d = Pen(w, h, back, 2); f = d.font(face, size or h * .62); wide = d.length(text, f); size = (size or h * .62) * min(1, (w - 8) / wide); f = d.font(face, size); d.center(w / 2, h / 2 - size * .58, text, f, ink)
    if frame: d.box((1.5, 1.5, w - 1.5, h - 1.5), None, frame, 1)
    return aged(d, .25)


put('sign_food', board('ПРОДУКТЫ', 200, 28, (46, 84, 118), (232, 224, 200))); put('sign_drugs', board('АПТЕКА', 130, 28, (60, 104, 74), (232, 228, 210))); put('sign_hair', board('Парикмахерская', 150, 28, (128, 44, 52), (238, 220, 180), 'Georgia Bold Italic'))
put('sign_repair', board('РЕМОНТ ТЕЛЕВИЗОРОВ', 170, 22, (212, 200, 168), (70, 52, 44))); put('sign_books', board('КНИГИ', 90, 24, (96, 60, 44), (232, 214, 170), 'Georgia Bold')); put('sign_press', board('ПЕЧАТЬ', 110, 18, (52, 80, 128), (236, 232, 216))); put('sign_post', board('ПОЧТА', 100, 24, (48, 74, 128), (236, 232, 216)))
put('street_name', board('ул. Садовая  12', 70, 14, (44, 62, 110), (236, 232, 216), size=7, frame=(236, 232, 216)))
d = Pen(40, 60, (226, 196, 60), 2); d.box((2, 2, 38, 58), None, (60, 56, 40), 1.2); d.center(20, 6, 'А', d.font('Arial Bold', 20), INK); d.center(20, 30, '3   11', d.font('Arial Bold', 8), INK); d.center(20, 42, 'ул. Садовая', d.font('Arial', 5), INK); put('bus_sign', aged(d))
d = Pen(40, 40, (44, 78, 142), 2); d.poly([(20, 5), (35, 33), (5, 33)], (234, 232, 224)); d.ellipse((18, 11, 22, 15), INK); d.line((20, 15, 19, 23), INK, 2); d.line((19, 23, 15, 30), INK, 1.6); d.line((19, 23, 24, 30), INK, 1.6); d.line((20, 17, 25, 21), INK, 1.4); [d.box((9 + i * 6, 30.4, 12 + i * 6, 32), INK) for i in range(4)]; put('cross_sign', aged(d, .15))


def kiosk():
    """Newspapers behind the glass, 2.0 x 1.2."""
    d = Pen(100, 60, (40, 44, 50), 3)
    for i in range(8):
        for j in range(3):
            x, y = 3 + i * 12, 3 + j * 19; c = [(214, 206, 184), (200, 190, 166), (188, 70, 54), (92, 118, 150), (216, 182, 96)][rng.integers(5)]; d.box((x, y, x + 10.6, y + 16), c); d.box((x + 1, y + 1.4, x + 9, y + 4), np.array(c) * .45); d.box((x + 1.4, y + 6, x + 6, y + 11), np.array(c) * .66); [d.line((x + 1.4, y + q, x + 9, y + q), np.array(c) * .7, .4) for q in (12.4, 13.6, 14.8)]
    d.box((38, 34, 62, 60), (30, 32, 36)); d.box((40, 36, 60, 58), (66, 60, 54)); d.poly([(8, 60), (30, 0), (36, 0), (14, 60)], (120, 132, 140)); return aged(d, .1)


put('kiosk', kiosk())


def mosaic():
    """The wall of the bus stop, 3 x 1.8: the sun over the fields in small pieces of glass, like it was done in the seventies."""
    w, h = 300, 180; y, x = np.mgrid[0:h, 0:w] * 1.0; a = np.zeros((h, w, 3)); a[:] = (112, 146, 160); r = np.hypot(x - 206, y - 74); ray = np.cos(np.arctan2(y - 74, x - 206) * 12) > .1
    a[(r < 100) & ray] = (206, 170, 92); a[r < 40] = (196, 96, 52); a[r < 28] = (222, 160, 66); a[y > 116 + 10 * np.sin(x / 40)] = (128, 138, 74); a[y > 138 + 9 * np.sin(x / 31 + 2)] = (186, 150, 74); a[y > 158 + 6 * np.sin(x / 22)] = (112, 78, 56)
    for i in range(3): cx = 40 + i * 26; m = (np.abs(y - 60 - i * 9 - np.abs(x - cx) * .5) < 3) & (np.abs(x - cx) < 14); a[m] = (232, 226, 208)
    small = a[2::5, 2::5] * (1 + rng.normal(0, .09, (36, 60, 1))); a = np.kron(small, np.ones((5, 5, 1))); edge = np.minimum(x % 5, y % 5) < .9; a[edge] = (150, 146, 134); gone = np.kron(noise(36, 60, 6) > 2.1, np.ones((5, 5))) > 0; a[gone] = (142, 138, 128); return a


put('mosaic', mosaic())
d = Pen(100, 80, (112, 74, 52), 2); [d.line((i * 10, 0, i * 10, 80), (84, 54, 40), .8) for i in range(11)]; d.box((46, 34, 54, 46), (60, 58, 58)); d.line((50, 0, 50, 80), (50, 36, 30), 1.4); put('garage', aged(d, .6, (140, 84, 54)))
d = Pen(80, 50, (196, 188, 168), 2); [d.box((x, y, x + 17, y + 20), c) or [d.line((x + 2, y + 4 + q * 3, x + 14, y + 4 + q * 3), INK, .6) for q in range(4)] for x, y, c in ((4, 4, (222, 214, 190)), (24, 6, (206, 196, 130)), (46, 3, (224, 218, 204)), (60, 24, (190, 120, 90)), (10, 27, (220, 212, 196)), (36, 26, (214, 204, 176)))]; put('notices', aged(d))

# Parts of the cars.
d = Pen(64, 64, (22, 22, 24), 2); d.ellipse((5, 5, 59, 59), (128, 130, 128)); d.ellipse((9, 9, 55, 55), (166, 168, 164)); d.ellipse((13, 13, 51, 51), (138, 140, 138))
for i in range(10): q = i * np.pi / 5; x, y = 32 + 15.5 * np.cos(q), 32 + 15.5 * np.sin(q); d.ellipse((x - 2.6, y - 2.6, x + 2.6, y + 2.6), (34, 34, 36))
d.ellipse((22, 22, 42, 42), (92, 94, 94)); d.ellipse((23, 22, 41, 40), (190, 192, 188)); d.ellipse((27, 25, 36, 33), (222, 222, 216)); put('wheel', aged(d, .35, (86, 74, 62)))


def glass(w, h, seats):
    """A window of a car: rubber around it, the sky in it, seats behind."""
    d = Pen(w, h, (20, 20, 22), 3); m = 2.2
    for i in range(20): t = i / 20; d.box((m, m + (h - 2 * m) * t, w - m, m + (h - 2 * m) * (t + .06)), np.array((86, 104, 120)) * (1 - t) ** 1.5 + np.array((26, 31, 36)))
    for x in seats: d.box((x - 9, h * .64, x + 9, h + 4), (30, 32, 36), r=3); d.box((x - 5, h * .53, x + 5, h * .62), (34, 36, 40), r=1.6)
    d.poly([(w * .1, h - m), (w * .3, m), (w * .42, m), (w * .22, h - m)], (84, 98, 112)); d.poly([(w * .5, h - m), (w * .7, m), (w * .74, m), (w * .54, h - m)], (74, 88, 102)); d.box((.4, .4, w - .4, h - .4), None, (150, 152, 150), .7, 3); return d.done(.5)


put('glass_side', glass(60, 34, (34,))); put('glass_front', glass(110, 44, (30, 80))); put('glass_back', glass(110, 40, (28, 55, 82)))
d = Pen(130, 26, (30, 30, 32), 3); [d.line((0, 3 + i * 3.4, 130, 3 + i * 3.4), (142, 144, 142), .9) for i in range(7)]; [d.line((8 + i * 9.5, 0, 8 + i * 9.5, 26), (60, 62, 62), .6) for i in range(13)]; d.box((57, 8, 73, 18), (164, 40, 34), (200, 200, 196), 1); put('grille', d.done(.3))
def lamp(round_):
    d = Pen(40, 26, (150, 152, 150), 3); box = (8, 1.5, 32, 24.5) if round_ else (2, 2, 38, 24)
    for i in range(8): q = [box[j] + (i if j < 2 else -i) * (1.3 if round_ else 1) for j in range(4)]; (d.ellipse if round_ else d.box)(q, np.array((150, 160, 164)) + i * 11)
    [d.line((x, 5, x, 21), (176, 184, 186), .5) for x in range(12, 32, 4)]; return d.done(.3)
put('lamp_round', lamp(True)); put('lamp_square', lamp(False))
d = Pen(40, 26, (120, 26, 24), 3); d.box((0, 0, 40, 9), (196, 112, 40)); d.box((0, 17, 40, 26), (184, 176, 166)); [d.line((0, y, 40, y), (90, 22, 22), .5) for y in range(2, 26, 3)]; put('lamp_back', d.done(.3))
for i, t in enumerate(('к 847 ав', 'м 316 ор', 'с 190 те', 'о 052 ну')): d = Pen(78, 17, (226, 226, 220), 3); d.box((.8, .8, 77, 16), None, INK, .8, 2); d.center(33, 1.5, t, d.font('Arial Bold', 12), INK); d.line((60, 1, 60, 16), INK, .7); d.center(69, 3, '86', d.font('Arial Bold', 8), INK); put(f'plate{i}', aged(d, .3))


def pack(size=1536):
    """Rows of pictures, the tall ones first, every one with a border of its own edge color."""
    out = np.zeros((size, size, 3), 'uint8'); where = {}; x = y = row = 0; pad = 6
    for name, a in sorted(prints.items(), key=lambda q: -q[1].shape[0]):
        h, w = a.shape[:2]
        if x + w + 2 * pad > size: x, y, row = 0, y + row, 0
        assert y + h + 2 * pad <= size, 'the sheet of prints is full'
        out[y:y + h + 2 * pad, x:x + w + 2 * pad] = np.pad(a, ((pad, pad), (pad, pad), (0, 0)), 'edge'); where[name] = [round(v / size, 5) for v in (x + pad + .5, y + pad + .5, w - 1, h - 1)]; x += w + 2 * pad; row = max(row, h + 2 * pad)
    print('prints fill', round((y + row) / size, 2)); return out, where


sheet, where = pack(); Image.fromarray(sheet).quantize(256, Image.MEDIANCUT, dither=Image.FLOYDSTEINBERG).save(f'{FOLDER}/prints.png', optimize=True); open(f'{TOOLS}/prints.json', 'w').write(json.dumps(where, indent=1) + '\n')
COLORS = json.loads(open(f'{TOOLS}/colors.json').read()); sheet = np.zeros((256, 256, 3))
for i, c in enumerate(COLORS.values()): sheet[i // 8 * 32:i // 8 * 32 + 32, i % 8 * 32:i % 8 * 32 + 32] = paint(c, 3, 4, 32, 32)
Image.fromarray(np.clip(sheet, 0, 255).astype('uint8')).save(f'{FOLDER}/colors.png', optimize=True)


# ---- The skin of a car: the side above, the roof and the hood under it. 1024 x 512. -------------------
def skin(car):
    """Gray. The side goes from the front to the back, one unit is a centimeter; the top is seen from above."""
    long, wide, high = (round(v * 100) for v in car['size']); w, h = 1024, 512; d = Pen(long, 105 if high < 180 else 160, (226, 226, 226), 3); tall = 105 if high < 180 else 160; up = lambda y: tall - y * 100; at = lambda z: z * 100 + long / 2
    belt = car['top'][3][1]
    for i in range(40): t = i / 40; d.box((0, tall * t, long, tall * (t + .03)), np.array((236, 236, 236)) * (1.0 - .16 * t))
    crease = up(belt - .20); d.box((0, crease, long, crease + 2.2), (170, 170, 170)); d.box((0, crease - 2.2, long, crease), (250, 250, 250)); mould = up(belt - .42); d.box((8, mould, long - 8, mould + 4.4), (52, 52, 54)); d.box((8, mould, long - 8, mould + 1.1), (120, 120, 120))
    for z in car['doors']:                                     # gaps of the doors, and the handles
        low = up(car['sill'] + .05); d.line((at(z), up(belt), at(z), low), (58, 58, 60), 1.3); d.line((at(z) + 1.4, up(belt), at(z) + 1.4, low), (248, 248, 248), .7)
    d.line((at(car['doors'][0]), up(car['sill'] + .05), at(car['doors'][-1]), up(car['sill'] + .05)), (58, 58, 60), 1.3)
    for z in car['doors'][1:]: d.box((at(z) - 19, crease - 9, at(z) - 6, crease - 5), (40, 40, 42)); d.box((at(z) - 19, crease - 9, at(z) - 6, crease - 7.6), (190, 190, 190))
    d.box((at(car['wheels'][1]) + 18, crease - 12, at(car['wheels'][1]) + 32, crease - 1), None, (110, 110, 110), .8)
    for z in car['wheels']: r = car['wheel'] * 100 + 9; d.ellipse((at(z) - r, up(car['wheel']) - r, at(z) + r, up(car['wheel']) + r), (130, 130, 130)); r -= 3; d.ellipse((at(z) - r, up(car['wheel']) - r, at(z) + r, up(car['wheel']) + r), (40, 40, 40))
    side = Image.fromarray(np.clip(d.done(.5), 0, 255).astype('uint8')).resize((w, 256), Image.LANCZOS); d = Pen(long, wide, (234, 234, 234), 3); half = wide / 2; hood, back = car['cabin']
    if high < 180:
        d.box((at(hood) - 118, 14, at(hood) - 4, wide - 14), (238, 238, 238), (70, 70, 72), 1.2, 6)
        for y in (half - 34, half + 34): d.line((at(hood) - 110, y, at(hood) - 10, y), (200, 200, 200), 3); d.line((at(hood) - 110, y - 2.4, at(hood) - 10, y - 2.4), (250, 250, 250), 1.6)
        [d.line((at(hood) - 14, y, at(hood) - 7, y), (60, 60, 62), 1.6) for y in range(int(half) - 40, int(half) + 41, 8)]
        if long / 2 - back * 100 > 30: d.box((at(back) + 4, 14, long - 8, wide - 14), (238, 238, 238), (70, 70, 72), 1.2, 6)
    else: [d.line((at(-1.6) + i * 60, 20, at(-1.6) + i * 60, wide - 20), (206, 206, 206), 2) for i in range(7)]
    top = Image.fromarray(np.clip(d.done(.5), 0, 255).astype('uint8')).resize((w, 224), Image.LANCZOS); out = Image.new('RGB', (w, h), (222, 222, 222)); out.paste(side, (0, 0)); out.paste(top, (0, 264)); a = np.asarray(out, float); y, x = np.mgrid[0:h, 0:w]
    a *= (1 + noise(h, w, 120) * .02 + noise(h, w, 2) * .012)[..., None]; mud = np.where(y < 256, np.clip((y - 150) / 100, 0, 1) ** 1.5, 0) * np.clip(.75 + noise(h, w, 30) * .22 + noise(h, w, 6) * .1, 0, 1); a = a * (1 - mud[..., None] * .62) + np.array((112, 102, 88)) * mud[..., None] * .62; return a


for name, car in json.loads(open(f'{TOOLS}/cars.json').read()).items(): save(f'car_{name}', skin(car))


# ---- Branches with leaves. White, the color comes from the tree. Around the leaves the picture is empty. ------------
def branch(seed, count=330, size=256):
    r = np.random.default_rng(seed); s = 4; color = Image.new('RGB', (size * s, size * s), (96, 92, 84)); mask = Image.new('L', color.size); dc, dm = ImageDraw.Draw(color), ImageDraw.Draw(mask); c = size * s / 2
    twigs = [(q, r.uniform(.5, .86)) for q in np.linspace(0, 2 * np.pi, 9)[:-1] + r.uniform(-.3, .3, 8)]
    for q, l in twigs: p = [(c, c), (c + np.cos(q) * l * c, c + np.sin(q) * l * c)]; dc.line(p, (84, 72, 62), 7); dm.line(p, 255, 7)
    for n in range(count):
        q, l = twigs[r.integers(len(twigs))]; at = r.uniform(.1, 1) * l; cx, cy = c + (np.cos(q) * at + r.normal(0, .17)) * c, c + (np.sin(q) * at + r.normal(0, .17)) * c
        if np.hypot(cx - c, cy - c) > c * .9: continue
        a, big = r.uniform(0, 7), size * s * r.uniform(.036, .058); tone = (.56 + .44 * n / count) * r.uniform(.86, 1.08); fill = tuple(int(min(255, v * tone)) for v in (255, 250, 236)); shape = [(cx + (px * np.cos(a) - py * np.sin(a)) * big, cy + (px * np.sin(a) + py * np.cos(a)) * big) for px, py in ((-1, 0), (-.45, .55), (.3, .5), (1, 0), (.3, -.5), (-.45, -.55))]
        dc.polygon(shape, fill); dm.polygon(shape, 255); dc.line((shape[0], shape[3]), tuple(int(v * .8) for v in fill), 3)
    color = color.resize((size, size), Image.LANCZOS); mask = mask.resize((size, size), Image.LANCZOS); wide = color
    for _ in range(12): grown = wide.filter(ImageFilter.MaxFilter(3)); wide = Image.composite(color, grown, mask.point(lambda v: 255 if v > 90 else 0))
    return Image.merge('RGBA', (*wide.split(), mask))


sheet = Image.new('RGBA', (512, 512)); [sheet.paste(branch(i + 4), (i % 2 * 256, i // 2 * 256)) for i in range(4)]; sheet.save(f'{FOLDER}/leaves.png', optimize=True)
print('done')
