"""Paint the textures of the flat of the host: pine panels, plaid cloth, carpet, prints and the yard behind the window.
Usage: python home_textures.py ../../game/assets/home ../blender/home/prints.json
Every small printed thing (calendar, diploma, covers, buttons) is a part of one picture, prints.png.
prints.json says where each of them is, home.py reads it.
"""
import json
import sys
import numpy as np
from PIL import Image
from surface import Brush, Pen

FOLDER = sys.argv[1]
b = Brush(847, FOLDER); save, paint, noise, rng = b.save, b.paint, b.noise, b.rng
INK, PAPER = (44, 38, 34), (222, 212, 188)


# Surfaces. One tile is about a meter, home.py knows the exact size.
save('pine_panel', b.wood((204, 152, 88), 5, rings=3.2, strength=.95, knots=.75, gloss=2))
save('pine', b.wood((172, 114, 64), 0, rings=6, strength=.8, knots=1, gloss=3))
save('cabinet', b.wood((98, 58, 36), 0, rings=7, strength=1.15, knots=.3, gloss=2))
planks = b.wood((92, 54, 34), 6, rings=3, strength=1.1, knots=.4); planks += (b.scratches(512, 512, 90, 60, .3).T * 10)[..., None]
save('floor_planks', b.stains(planks, (52, 34, 26), .35, 90))

pile = noise(512, 512, 2.2) * .055 + noise(512, 512, 5, 3) * .035 + noise(512, 512, 90) * .035
loops = np.sin(np.arange(512) * 2 * np.pi / 512 * 86)[:, None] * np.sin(np.arange(512) * 2 * np.pi / 512 * 86)[None] * .035
c = np.array((158, 122, 88.)) * (1 + pile + loops)[..., None]; save('carpet_beige', b.stains(c, (116, 84, 60), .30, 110))


def plaid(size=512):
    """Brown and wine tartan with a cream line, as on every second sofa of that time."""
    base = np.array((126, 60, 44.)); u = np.arange(size) / size
    bands = [(.00, .17, (86, 50, 40), .8), (.17, .20, (206, 178, 140), .7), (.20, .30, (166, 110, 72), .7), (.47, .60, (62, 66, 88), .75), (.60, .64, (206, 182, 146), .8), (.64, .77, (62, 66, 88), .75), (.89, .93, (212, 188, 150), .85)]
    way = np.repeat(base[None], size, 0)
    for lo, hi, color, k in bands:
        m = np.clip((u - lo) * 300, 0, 1) * np.clip((hi - u) * 300, 0, 1) * k; way = way * (1 - m[:, None]) + np.array(color, float) * m[:, None]
    down, across = np.repeat(way[None], size, 0), np.repeat(way[:, None], size, 1)
    y, x = np.mgrid[0:size, 0:size]; twill = (np.sin((x + y) * 2 * np.pi / 8) > 0) * .24 + .38          # the thread that is on top
    a = down * twill[..., None] + across * (1 - twill[..., None])
    a *= (1 + noise(size, size, 1.8, 7) * .035 + noise(size, size, 7, 1.8) * .035 + noise(size, size, 110) * .045)[..., None]
    fluff = np.clip(noise(size, size, 60) * .4 + noise(size, size, 3) * .12 - .2, 0, 1)[..., None] * .22
    return a * (1 - fluff) + np.array((168, 128, 104.)) * fluff


save('plaid', plaid())
check = b.weave((86, 98, 92), 4, 96, 512, 512, .12); u = np.arange(512) / 512
for lo, hi, color, k in ((0, .30, (48, 60, 66), .55), (.52, .60, (186, 168, 128), .5), (.74, .78, (140, 62, 44), .55)):
    m = ((u > lo) & (u < hi)) * k; check = check * (1 - m[None, :, None]) + np.array(color, float) * m[None, :, None]; check = check * (1 - m[:, None, None]) + np.array(color, float) * m[:, None, None]
save('blanket', check)
save('linen', b.weave((206, 196, 176), 5, 110, 256, 256, .07)); save('curtain_mustard', b.weave((158, 108, 52), 6, 90, 256, 256, .10))
rug = b.weave((192, 172, 134), 6, 26, 512, 512, .34); y, x = np.mgrid[0:512, 0:512] / 512
rug = b.stains(rug * (1 - .16 * (np.abs(np.sin((x + y) * np.pi * 8)) < .18) - .16 * (np.abs(np.sin((x - y) * np.pi * 8)) < .18))[..., None], (130, 104, 76), .4, 70); save('rug', rug)
ceil = paint((208, 196, 172), 5, 2, 512, 512) * b.relief(noise(512, 512, 5) + noise(512, 512, 14) * .7, .028); save('ceiling', b.stains(ceil, (176, 146, 104), .22, 120))
top = paint((202, 190, 166), 3, 2, 512, 512); specks = noise(512, 512, 2.4); top[specks > 2.1] = (132, 108, 84); top[specks < -2.2] = (232, 224, 206); save('counter', b.stains(top, (160, 134, 100), .3, 60))
t = paint((132, 116, 94), 9, 3, 512, 512); cell = (np.arange(512) // 128); shade = rng.normal(0, .06, (4, 4)); t *= (1 + shade[cell[:, None], cell[None]])[..., None]
save('tile', b.tiles(t, 4, 3.4, .62))
y, x = np.mgrid[0:256, 0:256] / 256; seam = np.minimum(np.abs(np.sin((x + y) * np.pi * 4)), np.abs(np.sin((x - y) * np.pi * 4)))      # quilted leatherette of the front door
save('leather', paint((74, 42, 32), 4, 2) * (.72 + .42 * np.clip(seam * 1.6, 0, 1))[..., None])


def wallpaper():
    """Pale stripes with a small faded sprig."""
    d = Pen(128, 128, (190, 176, 136))
    for i in range(4): d.box((i * 32, -1, i * 32 + 14, 129), (180, 166, 124)); d.line((i * 32, -1, i * 32, 129), (156, 138, 98), .5); d.line((i * 32 + 14, -1, i * 32 + 14, 129), (156, 138, 98), .5)
    for i in range(4):
        for j in range(4):
            x, y = i * 32 + 23, j * 32 + (16 if i % 2 else 0)
            for yy in (y, y + 128, y - 128):
                d.line((x, yy + 8, x + 1, yy - 5), (128, 130, 88), .7)
                for s in (-1, 1): d.ellipse((x + s * 4 - 2.4, yy + 1, x + s * 4 + 2.4, yy + 4), (134, 136, 92))
                d.ellipse((x - 2.6, yy - 9, x + 3.6, yy - 3.4), (166, 96, 74)); d.ellipse((x - .8, yy - 7.6, x + 1.8, yy - 5), (194, 142, 104))
    a = d.done(.6) * (1 + noise(512, 512, 120) * .022 + noise(512, 512, 3) * .012)[..., None]; return b.stains(a, (150, 120, 80), .18, 130)


save('wallpaper', wallpaper())
u = np.arange(256) / 256; pleat = .84 + .16 * np.abs(np.sin(u * np.pi * 20)); save('lampshade', paint((236, 214, 168), 3, 1.5) * pleat[None, :, None])

# Plain colors for small things: 8 x 8 soft patches. home.py takes a color by its name.
COLORS = json.loads(open(sys.argv[2].replace('prints.json', 'colors.json')).read())
sheet = np.zeros((512, 512, 3))
for i, color in enumerate(COLORS.values()):
    r, col = divmod(i, 8); sheet[r * 64:r * 64 + 64, col * 64:col * 64 + 64] = paint(color, 3.5, 2.2, 64, 64)
Image.fromarray(np.clip(sheet, 0, 255).astype('uint8')).save(f'{FOLDER}/colors.png', optimize=True)

# Printed things. Units are about a centimeter or less, k is how many pixels one unit has.
prints = {}


def put(name, a): prints[name] = np.clip(a, 0, 255).astype('uint8')
def aged(d, much=.25, color=(166, 134, 88), blur=.4): a = d.done(blur); h, w = a.shape[:2]; return b.stains(a + (noise(h, w, 40) * 2.5 + noise(h, w, 1.6) * 2)[..., None], color, much, 50)


def calendar():
    d = Pen(64, 88, (226, 218, 196)); d.box((0, 0, 64, 40), (110, 132, 140)); d.poly(((0, 40), (0, 26), (18, 14), (34, 26), (46, 18), (64, 30), (64, 40)), (70, 88, 70)); d.ellipse((44, 5, 52, 13), (232, 212, 160)); d.box((0, 33, 64, 41), (92, 112, 124))
    f, s = d.font('Arial Bold', 6), d.font('Arial', 4.6); d.center(32, 42, 'ОКТЯБРЬ', f, (146, 44, 34))
    for i in range(31):
        n = i + 3; x, y = 7 + n % 7 * 8.4, 52 + n // 7 * 6; d.center(x, y, str(i + 1), s, (160, 50, 40) if n % 7 > 4 else INK)
    d.ellipse((7 + 6 % 7 * 8.4 - 25.2 - 4, 52 + 12.4, 7 + 6 % 7 * 8.4 - 25.2 + 4, 52 + 19.4), None, (150, 40, 34), .7)          # the date
    return aged(d)


def diploma():
    d = Pen(80, 60, (224, 212, 180)); d.box((3, 3, 77, 57), None, (142, 104, 54), 1.2); d.box((5, 5, 75, 55), None, (142, 104, 54), .4)
    d.center(40, 9, 'ДИПЛОМ', d.font('Georgia Bold', 9), (120, 46, 34)); s = d.font('Georgia', 4.2); d.center(40, 22, 'награждается', s, INK); d.center(40, 28, 'лучший ведущий города', d.font('Georgia Bold', 4.6), INK); d.center(40, 35, 'в номинации из одного участника', s, INK)
    d.ellipse((56, 42, 67, 53), (156, 50, 40)); d.line((12, 49, 32, 49), INK, .4); d.line((14, 48, 20, 44, 23, 49, 29, 46), (50, 60, 110), .5); return aged(d)


def picture(kind):
    d = Pen(60, 80, (176, 164, 140))
    if kind == 0:                                              # a pine forest over a lake
        d.box((0, 0, 60, 30), (196, 188, 160)); d.box((0, 48, 60, 80), (112, 124, 120))
        for i in range(15): x = i * 4.4 - 1; h = rng.uniform(14, 28); c = (52 + rng.integers(16), 66 + rng.integers(14), 50); d.poly(((x - 4, 50), (x, 50 - h), (x + 4, 50)), c); d.poly(((x - 3, 51), (x, 51 + h * .6), (x + 3, 51)), (84, 98, 92))
        d.line((10, 60, 34, 60), (156, 164, 156), .5); d.line((26, 68, 52, 68), (156, 164, 156), .5)
    if kind == 1:                                              # flowers in a jug
        d.box((0, 0, 60, 80), (134, 104, 76)); d.box((0, 60, 60, 80), (92, 62, 44)); d.poly(((21, 66), (18, 48), (24, 40), (36, 40), (42, 48), (39, 66)), (72, 92, 104))
        for _ in range(34): x, y = 30 + rng.normal(0, 9), 26 + rng.normal(0, 7); q = [(204, 178, 120), (168, 74, 52), (214, 202, 178), (92, 104, 62)][rng.integers(4)]; d.ellipse((x - 3.4, y - 3, x + 3.4, y + 3), q); d.ellipse((x - 1, y - 1, x + 1, y + 1), (120, 74, 40))
    if kind == 2:                                              # the sea, from a holiday long ago
        d.box((0, 0, 60, 38), (206, 176, 132)); d.box((0, 38, 60, 80), (70, 104, 116)); d.ellipse((34, 22, 46, 34), (240, 210, 150)); d.poly(((0, 80), (0, 66), (30, 72), (60, 64), (60, 80)), (176, 150, 108)); d.poly(((14, 46), (30, 46), (26, 50), (17, 50)), (70, 44, 34)); d.poly(((22, 30), (22, 45), (30, 45)), (230, 222, 204))
    return aged(d, .3, blur=.9)


def crew():
    """The people of the studio, a photograph for the memory."""
    d = Pen(72, 50, (104, 60, 40)); [d.box((i * 6, 0, i * 6 + 3, 50), (134, 64, 38)) for i in range(12)]; d.box((0, 40, 72, 50), (70, 54, 46))
    for x, y, coat, hair in ((12, 20, (60, 70, 76), (70, 50, 36)), (25, 17, (52, 52, 62), (46, 34, 28)), (38, 15, (92, 62, 54), (60, 40, 30)), (51, 19, (30, 30, 34), (34, 26, 24)), (63, 22, (96, 98, 84), (150, 146, 138))):
        d.poly(((x - 6.5, 50), (x - 6, y + 11), (x - 2, y + 7), (x + 2, y + 7), (x + 6, y + 11), (x + 6.5, 50)), coat); d.ellipse((x - 3.4, y - 1, x + 3.4, y + 8), (206, 162, 132)); d.pie((x - 4, y - 3, x + 4, y + 6), 175, 365, hair)
    d.poly(((36, 23), (40, 23), (38, 32)), (220, 212, 196)); return aged(d, .15, blur=.7)


def cover(n):
    back = [(150, 48, 40), (60, 86, 104), (196, 164, 92), (88, 100, 70)][n]; d = Pen(42, 56, back); f = d.font('Arial Bold', [8.4, 8, 7.2, 7.6][n]); d.box((0, 0, 42, 11), tuple(c * .7 for c in back)); d.center(21, .6, ['ЭКРАН', 'ВОЛНА', 'РЫБОЛОВ', 'ДАЧА'][n], f, (236, 224, 190))
    if n == 0: d.ellipse((12, 17, 30, 40), (214, 168, 134)); d.pie((10, 14, 32, 38), 180, 360, (60, 36, 26)); d.poly(((6, 56), (12, 41), (30, 41), (36, 56)), (52, 48, 60)); d.line((17, 34, 25, 34), (160, 50, 44), 1)
    if n == 1: d.box((6, 18, 36, 40), (40, 40, 44), r=2); d.ellipse((9, 21, 22, 34), (120, 120, 118)); d.line((25, 24, 33, 24), (210, 190, 120), 1); d.line((25, 29, 33, 29), (210, 190, 120), 1); d.line((30, 18, 37, 12), (180, 180, 176), .6)
    if n == 2: d.ellipse((6, 24, 32, 38), (104, 116, 106)); d.poly(((30, 31), (39, 24), (39, 38)), (104, 116, 106)); d.ellipse((10, 28, 12.4, 30.4), INK)
    if n == 3: [d.ellipse((8 + i % 3 * 9, 20 + i // 3 * 9, 17 + i % 3 * 9, 29 + i // 3 * 9), (190, 60, 44)) for i in range(6)]; d.line((21, 15, 21, 22), (60, 80, 46), 1.4)
    for i in range(3): d.line((4, 46 + i * 3, 4 + rng.uniform(16, 30), 46 + i * 3), (232, 222, 196), .8)
    return aged(d, .15)


def books(count=26):
    """Spines standing on a shelf."""
    d = Pen(130, 26, (30, 20, 16)); x = 0.0
    while x < 130:
        w, h = rng.uniform(2.6, 6.2), rng.uniform(17, 25); c = np.array([(118, 40, 34), (52, 66, 60), (150, 118, 66), (44, 52, 78), (92, 62, 44), (166, 150, 118), (70, 70, 66)][rng.integers(7)]) * rng.uniform(.8, 1.15)
        d.box((x, 26 - h, x + w - .25, 27), c, r=.4); gold = (206, 174, 104)
        if rng.random() < .7: d.line((x + .5, 26 - h * .84, x + w - .8, 26 - h * .84), gold, .5); d.line((x + .5, 26 - h * .16, x + w - .8, 26 - h * .16), gold, .5)
        if rng.random() < .8: d.line((x + w / 2, 26 - h * .72, x + w / 2, 26 - h * rng.uniform(.3, .5)), gold, .9)
        d.line((x + w * .22, 26 - h + 1, x + w * .22, 26), np.clip(c * 1.3, 0, 255), .5); x += w
    return aged(d, .1, blur=.5)


def tapes():
    """Video cassettes with labels written by hand. The first year he kept them all."""
    d = Pen(120, 22, (22, 20, 22)); names = ['№ 1', '№ 2', '№ 3', '№ 5', '№ 8', '№ 12', '№ 21', '№ 40', 'Кино', 'Кино 2', '№ 63', 'НГ', '№ 90', 'Море', '№ 112']
    for i, n in enumerate(names):
        x = i * 8; d.box((x + .2, .6, x + 7.7, 22), (34, 32, 36) if i % 3 else (48, 44, 46), r=.4); d.box((x + 1.2, 3, x + 6.7, 18), (220, 210, 184) if i % 4 else (206, 180, 130)); d.box((x + 1.2, 3, x + 6.7, 5), [(160, 54, 42), (56, 80, 110), (110, 116, 70)][i % 3])
        f = d.font('Comic Sans MS', 3.1 if len(n) < 5 else 2.4); d.center(x + 3.95, 8, n, f, (40, 48, 92))
    return aged(d, .08)


def cassettes():
    d = Pen(60, 24, (24, 22, 24))
    for i in range(4):
        for j in range(5): x, y = j * 12, i * 6; q = [(206, 196, 170), (170, 70, 50), (60, 84, 96), (196, 160, 80), (90, 92, 84)][(i * 2 + j) % 5]; d.box((x + .3, y + .3, x + 11.7, y + 5.7), q, r=.4); d.line((x + 1.5, y + 2.2, x + rng.uniform(5, 10), y + 2.2), INK, .5); d.line((x + 1.5, y + 4, x + rng.uniform(4, 9), y + 4), INK, .4)
    return aged(d, .08)


def stereo():
    """The front of a music centre: two decks, a scale, buttons."""
    d = Pen(100, 44, (46, 46, 50)); d.box((2, 2, 98, 13), (22, 26, 26), (90, 90, 92), .4, 1); f = d.font('Arial', 2.6)
    for i in range(12): d.line((8 + i * 7.4, 4.4, 8 + i * 7.4, 7), (196, 168, 96), .35); d.center(8 + i * 7.4, 7.4, str(88 + i * 2), f, (196, 168, 96))
    d.line((47, 3, 47, 12.4), (206, 60, 40), .7); d.center(86, 14.2, 'РИТМ 207', d.font('Arial Bold', 2.8), (190, 186, 174))
    for s in (0, 1):
        x = 5 + s * 47; d.box((x, 18, x + 42, 35), (28, 28, 32), (96, 96, 98), .5, 1); d.box((x + 6, 21, x + 36, 32), (14, 14, 16)); d.box((x + 9, 22.6, x + 33, 30.4), (190, 176, 142)); d.box((x + 14, 25, x + 28, 28.6), (50, 40, 36))
        for c in (15.8, 26.2): d.ellipse((x + c - 1.5, 25.3, x + c + 1.5, 28.3), (214, 206, 190))
        for i in range(6): d.box((x + i * 7, 37.4, x + i * 7 + 6, 41.4), (120, 120, 122) if i else (150, 52, 40), r=.5)
    return aged(d, .05, blur=.3)


def speaker():
    d = Pen(28, 44, (36, 34, 36)); a = None
    for y, r in ((28, 11), (10, 5)): d.ellipse((14 - r, y - r, 14 + r, y + r), (24, 23, 25), (78, 78, 80), .8); d.ellipse((14 - r * .8, y - r * .8, 14 + r * .8, y + r * .8), (42, 40, 42)); d.ellipse((14 - r * .35, y - r * .35, 14 + r * .35, y + r * .35), (70, 68, 70))
    a = d.done(.4); h, w = a.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]; return a * (1 - .18 * ((xx + yy) % 6 < 2))[..., None]


def vcr():
    d = Pen(80, 18, (40, 40, 44)); d.box((3, 3, 42, 9), (18, 18, 20), (80, 80, 84), .4, .6); d.box((50, 3, 76, 9), (12, 18, 18)); d.text(56, 2.6, '0:00', d.font('Courier New Bold', 6), (88, 214, 170)); d.line((3, 12, 77, 12), (78, 78, 80), .3)
    for i in range(7): d.box((4 + i * 6, 13.2, 8.6 + i * 6, 15.6), (108, 108, 112), r=.4)
    d.text(54, 12.4, 'VHS', d.font('Arial Bold', 3.6), (190, 186, 176)); return d.done(.2)


def tv_panel():
    """The narrow strip under the screen."""
    d = Pen(100, 10, (34, 32, 34)); d.center(50, 2.4, 'РУБИН', d.font('Arial Bold', 4.4), (188, 182, 168))
    for i in range(5): d.box((72 + i * 4.6, 3.6, 75.4 + i * 4.6, 6.6), (84, 82, 84), r=.4)
    d.ellipse((95.4, 4, 97.4, 6), (170, 40, 30)); return d.done(.3)


def phone_keys():
    d = Pen(30, 40, (188, 176, 150)); f = d.font('Arial Bold', 4.6)
    for i, n in enumerate('123456789*0#'): x, y = 3 + i % 3 * 8.6, 3 + i // 3 * 9; d.box((x, y, x + 7, y + 7), (226, 216, 194), (142, 128, 104), .4, 1); d.center(x + 3.5, y + .6, n, f, INK)
    return aged(d, .15, blur=.2)


def answering():
    d = Pen(50, 34, (54, 50, 50)); d.box((4, 4, 34, 18), (24, 22, 24), (90, 86, 84), .4, 1); d.box((8, 7, 30, 15), (196, 184, 152)); [d.ellipse((x - 2, 9, x + 2, 13), (40, 36, 36)) for x in (14, 24)]; d.box((38, 4, 47, 14), (60, 12, 10)); d.center(42.5, 3.6, '0', d.font('Courier New Bold', 9), (240, 84, 50))
    for i in range(5): d.box((4 + i * 8.6, 22, 11 + i * 8.6, 28), (146, 142, 134) if i else (160, 52, 40), r=.6)
    return d.done(.2)


def note(lines, size, color=(222, 206, 130), ink=(40, 48, 100)):
    d = Pen(40, 40, color); f = d.font('Comic Sans MS', size)
    for i, line in enumerate(lines): d.text(4, 4 + i * size * 1.5, line, f, ink)
    return aged(d, .1, blur=.2)


def folder():
    d = Pen(66, 90, (176, 132, 82)); d.box((10, 18, 56, 40), (222, 212, 186), (110, 78, 46), .5); f = d.font('Courier New Bold', 6.4); d.center(33, 20, 'ДОГОВОР', f, INK); d.center(33, 29, '5 лет', d.font('Comic Sans MS', 6), (40, 48, 100)); d.center(33, 58, 'ДЕЛО №', d.font('Georgia', 6), (96, 62, 36)); d.line((14, 74, 52, 74), (96, 62, 36), .4)
    return aged(d, .35, (120, 80, 44))


def clock():
    d = Pen(64, 64, (224, 214, 190)); f = d.font('Arial Bold', 7.4); d.ellipse((1, 1, 63, 63), (226, 216, 192), (96, 58, 32), 2.4)
    for i in range(60): a = i * np.pi / 30; r = 24 if i % 5 == 0 else 26; d.line((32 + r * np.sin(a), 32 - r * np.cos(a), 32 + 27.6 * np.sin(a), 32 - 27.6 * np.cos(a)), INK, 1.2 if i % 5 == 0 else .4)
    for i in range(1, 13): a = i * np.pi / 6; d.center(32 + 19.4 * np.sin(a), 27.6 - 19.4 * np.cos(a), str(i), f, INK)
    return aged(d, .25)


def fridge_door():
    """Magnets, a list and a drawing on the fridge. Nothing important, that is the point."""
    d = Pen(60, 60, (206, 200, 184)); d.box((8, 10, 30, 42), (232, 224, 198)); f = d.font('Comic Sans MS', 3.8)
    for i, line in enumerate(('Хлеб', 'Чай', 'Лампочка', 'Позвонить в ЖЭК', 'Хлеб')): d.text(10, 13 + i * 5.2, line, d.font('Comic Sans MS', 3.8 if len(line) < 10 else 2.5), (44, 50, 100)); 
    d.line((10, 16, 18, 16), (44, 50, 100), .5); d.ellipse((16, 7.6, 22, 13), (170, 52, 40)); d.box((36, 14, 52, 26), (96, 130, 146)); d.poly(((36, 26), (44, 18), (52, 26)), (214, 194, 140)); d.ellipse((42, 34, 50, 42), (206, 142, 50)); d.poly(((45, 34), (50, 30), (48, 35)), (88, 110, 60)); return aged(d, .15, blur=.3)


def stove():
    d = Pen(56, 10, (196, 188, 170)); [(d.ellipse((5 + i * 10, 2, 11 + i * 10, 8), (44, 42, 42)), d.line((8 + i * 10, 2.4, 8 + i * 10, 5), (214, 206, 190), .7)) for i in range(5)]; return aged(d, .2, blur=.2)


def oven():
    d = Pen(50, 36, (30, 26, 26)); d.box((5, 6, 45, 28), (20, 16, 16), (92, 88, 82), .7, 1.4); d.poly(((10, 27), (22, 7), (27, 7), (15, 27)), (44, 38, 38)); return d.done(.5)


def label(n):
    q = [((196, 60, 44), 'ЧАЙ'), ((92, 64, 42), 'КОФЕ'), ((214, 204, 180), 'САХАР'), ((206, 160, 60), 'СОЛЬ')][n]; d = Pen(40, 20, q[0]); d.box((3, 4, 37, 16), (232, 222, 196), r=1.5); d.center(20, 4.4, q[1], d.font('Georgia Bold', 7), INK); return aged(d, .2, blur=.2)


def script():
    d = Pen(60, 84, (224, 216, 196)); f = d.font('Courier New Bold', 5.4); d.center(30, 5, 'ВЫПУСК № 847', f, INK)
    for i in range(20):
        w = rng.uniform(26, 48) if i % 5 != 4 else 14; d.line((6, 16 + i * 3.2, 6 + w, 16 + i * 3.2), (96, 88, 82), .7)
    d.line((6, 28.8, 46, 28.8), (160, 44, 36), .8); d.line((50, 26, 54, 40), (160, 44, 36), .6); return aged(d, .15)


def meter():
    d = Pen(30, 36, (36, 34, 34)); d.box((4, 5, 26, 14), (214, 206, 186)); d.center(15, 5, '08470', d.font('Courier New Bold', 6.4), INK); d.box((6, 18, 24, 22), (190, 184, 170)); d.line((8, 20, 14, 20), (170, 40, 30), 1); d.center(15, 26, 'кВт ч', d.font('Arial', 4), (200, 194, 180)); return d.done(.2)


put('calendar', calendar()); put('diploma', diploma()); put('crew', crew()); [put(f'picture{i}', picture(i)) for i in range(3)]; [put(f'cover{i}', cover(i)) for i in range(4)]; put('books', books()); put('books2', books()); put('tapes', tapes()); put('cassettes', cassettes())
put('stereo', stereo()); put('speaker', speaker()); put('vcr', vcr()); put('tv_panel', tv_panel()); put('phone_keys', phone_keys()); put('answering', answering()); put('folder', folder()); put('clock', clock()); put('fridge_door', fridge_door()); put('stove', stove()); put('oven', oven()); put('script', script()); put('meter', meter())
[put(f'label{i}', label(i)) for i in range(4)]; put('note_work', note(('Эфир', '19:00', '86 канал'), 7)); put('note_ticket', note(('БИЛЕТ', 'в кино', 'ряд 5', '1 шт.'), 6, (190, 120, 96), (60, 30, 26)))


def pack(size=1536):
    """Rows of pictures, the tall ones first. Every picture has a border of its own edge color, so nothing leaks in from the neighbour."""
    out = np.zeros((size, size, 3), 'uint8'); where = {}; x = y = row = 0; pad = 4
    for name, a in sorted(prints.items(), key=lambda q: -q[1].shape[0]):
        h, w = a.shape[:2]
        if x + w + 2 * pad > size: x, y, row = 0, y + row, 0
        assert y + h + 2 * pad <= size, 'the sheet of prints is full'
        out[y:y + h + 2 * pad, x:x + w + 2 * pad] = np.pad(a, ((pad, pad), (pad, pad), (0, 0)), 'edge'); where[name] = [round(v / size, 5) for v in (x + pad + .5, y + pad + .5, w - 1, h - 1)]
        x += w + 2 * pad; row = max(row, h + 2 * pad)
    print('prints fill', round((y + row) / size, 2)); return out, where


sheet, where = pack(); Image.fromarray(sheet).quantize(256, Image.MEDIANCUT, dither=Image.FLOYDSTEINBERG).save(f'{FOLDER}/prints.png', optimize=True)
open(sys.argv[2], 'w').write(json.dumps(where, indent=1) + '\n')


def yard(night):
    """What is behind the window on the fourth floor: another house exactly like this one."""
    w, h, k = 256, 128, 4; d = Pen(w, h, (16, 18, 32) if night else (188, 196, 200), k); wall = np.array((44, 42, 50) if night else (176, 168, 156)); far = np.array((26, 27, 40) if night else (166, 170, 172))
    if night:
        for i in range(24): d.box((0, i * 3, w, i * 3 + 3), (14 + i * 1.1, 16 + i * 1.0, 32 + i * .9))
    for x0, y0, wide in ((-6, 44, 40), (206, 38, 60)):
        d.box((x0, y0, x0 + wide, h), far)
        for r in range(16):
            for c in range(int(wide / 6)):
                if rng.random() < (.22 if night else 1): x, y = x0 + 3 + c * 6, y0 + 4 + r * 5; d.box((x, y, x + 2.2, y + 2.6), ((196, 148, 78) if rng.random() < .8 else (120, 140, 190)) if night else far * .8)
    d.box((38, 16, 202, h), wall); d.box((38, 14, 202, 17), wall * .7)
    for r in range(9):
        y = 22 + r * 11.4; d.line((38, y - 2.4, 202, y - 2.4), wall * .78, .5)
        for c in range(15):
            x = 42 + c * 10.8; d.line((x - 1.9, 17, x - 1.9, h), wall * .84, .4); lit = rng.random(); q = wall * .5 if night else (92, 104, 116)
            if night and lit < .34: q = [(226, 172, 92), (206, 150, 82), (232, 190, 122), (190, 140, 92)][rng.integers(4)]
            if c % 5 == 2: d.box((x - 1, y + 3.4, x + 8, y + 8), wall * .66); d.box((x - 1, y - .6, x + 8, y + 3.4), q)
            else: d.box((x + .6, y, x + 6.4, y + 6), q)
            if q[0] > 150 and rng.random() < .7: d.box((x + .6, y, x + 2.2, y + 6), np.array(q) * .72); d.box((x + 4.8, y, x + 6.4, y + 6), np.array(q) * .72)
            d.line((x + 3.5, y, x + 3.5, y + 6), wall * .8, .5)
    for i in range(46): x, y, r = rng.uniform(-5, w + 5), rng.uniform(112, 130), rng.uniform(5, 11); q = np.array((22, 21, 22) if night else (128, 104, 58)) * rng.uniform(.75, 1.2); d.ellipse((x - r, y - r, x + r, y + r), q)
    a = d.done(1.4)
    if night:
        yy, xx = np.mgrid[0:h * k, 0:w * k] / k
        for x, y in ((70, 108), (176, 110)): a += (np.exp(-np.hypot(xx - x, yy - y) / 9) * 130 + 200 * np.exp(-(np.hypot(xx - x, yy - y) / 1.8) ** 2))[..., None] * np.array((1, .66, .32))
    return a


for name, night in (('yard_night', True), ('yard_day', False)): Image.fromarray(np.clip(yard(night), 0, 255).astype('uint8')).save(f'{FOLDER}/{name}.png', optimize=True)
print('done')
