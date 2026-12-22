"""Paint the textures of the cafe and of the street behind its window.
Usage: python cafe_textures.py ../../game/assets/textures
The signs use the Georgia, Arial and Comic Sans fonts of macOS.
"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

OUT = sys.argv[1]
rng = np.random.default_rng(1986)
FONTS = '/System/Library/Fonts/Supplemental'


def cloud(h, w, cells):
    """Tiling soft noise around zero."""
    g = np.pad(rng.normal(size=(cells, cells)), ((0, 1), (0, 1)), mode='wrap')

    def steps(n):
        t = np.linspace(0, cells, n, endpoint=False); i = t.astype(int); f = t - i
        return i, f * f * (3 - 2 * f)
    (i, fi), (j, fj) = steps(h), steps(w)
    top = g[np.ix_(i, j)] * (1 - fj) + g[np.ix_(i, j + 1)] * fj
    low = g[np.ix_(i + 1, j)] * (1 - fj) + g[np.ix_(i + 1, j + 1)] * fj
    return top * (1 - fi[:, None]) + low * fi[:, None]


def paint(color, wide, fine, h=64, w=64):
    noise = cloud(h, w, 4) * wide + cloud(h, w, 9) * wide * .5 + rng.normal(0, fine, (h, w))
    return np.array(color, float) + noise[..., None]


def save(name, a):
    Image.fromarray(np.clip(a, 0, 255).astype('uint8')).save(f'{OUT}/{name}.png')


def font(name, size):
    return ImageFont.truetype(f'{FONTS}/{name}.ttf', size)


def drawing(w, h, color):
    im = Image.new('RGB', (w, h), color)
    return im, ImageDraw.Draw(im)


def center(d, x, y, text, f, color):
    d.text((x - d.textlength(text, f) / 2, y), text, color, f)


def wood(color, wave, board, h=64, w=64):
    """Upright grain. Boards are as wide as asked, 0 is one piece."""
    a = paint(color, 5, 2.5, h, w)
    a += (np.sin(np.arange(w) * .75 + cloud(h, w, 3) * 3.2) * wave)[..., None]
    a[rng.random((h, w)) > .985] *= .8
    if board:
        a[:, ::board] *= .5
        a[:, 1::board] *= 1.12
    return a


# The room.
u = np.arange(64) / 64
pad = .5 + .5 * np.sin(np.pi * u) ** .55                      # one channel of the seat: the seam is dark
v = paint((128, 27, 43), 5, 2) * pad[None, :, None]
v += (np.exp(-((u - .42) / .13) ** 2) * 16)[None, :, None]
save('vinyl', v)
for name, color, wave, board in (('honey_wood', (178, 98, 42), 8, 0), ('dark_wood', (88, 40, 27), 5, 16)):
    a = wood(color, wave, board); save(name, a); save(name + '_side', a.transpose(1, 0, 2))
s = wood((168, 84, 42), 8, 0, 128, 128)                       # the window sill has been washed for thirty years
bare = np.clip(cloud(128, 128, 17).repeat(3, 0)[:128] * .7 + cloud(128, 128, 5) * .6 - .25, 0, 1)
s = s * (1 - bare[..., None] * .8) + np.array((206, 160, 118)) * bare[..., None] * .8
save('worn_sill', s)
save('table_orange', paint((196, 92, 40), 4, 2))
f = np.zeros((64, 64, 3)); light, dark = paint((172, 142, 108), 6, 3), paint((112, 52, 38), 6, 3)
f[:] = light; f[:32, :32] = dark[:32, :32]; f[32:, 32:] = dark[32:, 32:]; f[::32] *= .7; f[:, ::32] *= .7
save('cafe_floor', f)
save('chrome', paint((168, 166, 162), 8, 2, 32, 32))
b = paint((206, 196, 176), 3, 2, 32, 32); b[::4] *= .55; b[1::4] *= .85; save('blinds', b)
save('lamp_brown', paint((112, 52, 34), 4, 2, 32, 32)); save('lamp_cream', paint((236, 214, 176), 3, 1, 32, 32))


def goods():
    """A shelf full of jars, bottles and tins."""
    im, d = drawing(192, 48, (46, 24, 18)); x = 2
    while x < 186:
        kind = rng.integers(4); w = int(rng.integers(7, 15)); h = int(rng.integers(20, 42))
        color = [(74, 98, 60), (150, 70, 36), (188, 160, 110), (128, 34, 34), (84, 96, 112), (206, 196, 168)][rng.integers(6)]
        if kind == 0:                                          # a bottle
            d.rectangle((x, 48 - h * .62, x + w, 47), color); d.rectangle((x + w * .35, 48 - h, x + w * .65, 48 - h * .6), color)
            d.rectangle((x + 1, 48 - h * .42, x + w - 1, 48 - h * .18), (216, 204, 176))
        elif kind == 1:                                        # a jar with a lid
            d.rectangle((x, 48 - h * .7, x + w, 47), color); d.rectangle((x - 1, 48 - h * .8, x + w + 1, 48 - h * .68), (176, 60, 44))
        elif kind == 2:                                        # plates
            for y in range(47, 47 - int(h * .5), -3): d.line((x, y, x + w, y), (214, 206, 190))
        else:
            d.rectangle((x, 48 - h * .55, x + w, 47), color); d.line((x, 48 - h * .4, x + w, 48 - h * .4), (222, 210, 180))
        d.line((x + 1, 48 - h * .5, x + 1, 46), tuple(min(255, c + 40) for c in color)); x += w + int(rng.integers(1, 5))
    return np.asarray(im, float) + rng.normal(0, 3, (48, 192))[..., None]


def photos():
    """Eight old photographs for the walls, four in a row."""
    w, h = 64, 48; sheet = np.zeros((h * 2, w * 4, 3))
    ink, mid, pale = (44, 40, 38), (112, 106, 98), (196, 188, 172)
    for n in range(8):
        im, d = drawing(w, h, (166, 158, 144)); d.rectangle((0, 33, w, h), mid)
        man = lambda x, y, k=1.0, c=ink: (d.ellipse((x - 4 * k, y - 9 * k, x + 4 * k, y), pale), d.polygon(((x - 8 * k, y + 20 * k), (x - 6 * k, y + 1 * k), (x + 6 * k, y + 1 * k), (x + 8 * k, y + 20 * k)), c), d.pieslice((x - 5 * k, y - 11 * k, x + 5 * k, y - 1 * k), 180, 360, c))
        if n == 0: man(24, 20, 1.3); man(42, 22, 1.2, mid)
        if n == 1: d.polygon(((8, 34), (56, 34), (48, 41), (15, 41)), ink); d.line((31, 34, 31, 8), ink, 2); d.polygon(((33, 9), (33, 31), (50, 31)), pale)
        if n == 2:
            for i in range(6): man(9 + i * 9, 20 + i % 2, .8, ink if i % 2 else (70, 66, 62))
        if n == 3: d.rectangle((10, 25, 54, 37), ink); d.polygon(((18, 25), (24, 16), (42, 16), (48, 25)), ink); d.rectangle((25, 18, 40, 24), pale); [d.ellipse((x, 32, x + 9, 41), (26, 24, 24)) for x in (15, 41)]
        if n == 4: d.rectangle((16, 18, 48, 40), pale); d.polygon(((12, 19), (32, 6), (52, 19)), ink); d.rectangle((28, 28, 35, 40), ink); d.rectangle((38, 24, 44, 30), ink)
        if n == 5: man(32, 24, 1.9)
        if n == 6: d.ellipse((12, 16, 48, 32), pale); d.polygon(((46, 24), (58, 15), (58, 33)), pale); d.ellipse((18, 21, 21, 24), ink); man(8, 28, .7)
        if n == 7: d.line((20, 44, 20, 14), ink, 3); d.ellipse((8, 4, 34, 24), (80, 76, 70)); man(46, 24, 1.1)
        a = np.asarray(im, float) + rng.normal(0, 6, (h, w))[..., None]; sheet[n // 4 * h:n // 4 * h + h, n % 4 * w:n % 4 * w + w] = a
    return sheet


def bankomat():
    im, d = drawing(96, 144, (178, 32, 30)); d.rectangle((4, 4, 91, 139), outline=(236, 228, 214), width=3)
    center(d, 48, 14, 'БАНКО', font('Arial Bold', 21), (240, 234, 222)); center(d, 48, 38, 'МАТ', font('Arial Bold', 21), (240, 234, 222))
    d.rectangle((36, 74, 60, 100), (240, 234, 222)); d.polygon(((22, 98), (74, 98), (48, 130)), (240, 234, 222)); return np.asarray(im, float)


def chalkboard():
    im, d = drawing(256, 176, (34, 40, 36)); chalk = (214, 212, 200); f = font('Comic Sans MS Bold', 14)
    center(d, 128, 6, 'МЕНЮ', font('Comic Sans MS Bold', 23), (228, 190, 110))
    for i, (dish, price) in enumerate((('Борщ', '90'), ('Котлета с пюре', '140'), ('Сырники', '80'), ('Пирог с яблоком', '60'), ('Кофе', '45'), ('Чай с лимоном', '30'))):
        y = 42 + i * 21; d.text((14, y), dish, chalk, f); d.text((242 - d.textlength(price, f), y), price, chalk, f)
    a = np.asarray(im, float); return a + (cloud(176, 256, 7) * 5 + rng.normal(0, 3, (176, 256)))[..., None]


def clock():
    im, d = drawing(64, 64, (222, 212, 186)); d.ellipse((1, 1, 62, 62), outline=(60, 34, 24), width=3)
    for i in range(12): a = i * np.pi / 6; d.line((32 + 23 * np.sin(a), 32 - 23 * np.cos(a), 32 + 27 * np.sin(a), 32 - 27 * np.cos(a)), (50, 40, 36), 2)
    # The hands are in the scene: they move.
    return np.asarray(im, float)


def sign(w, h, back, ink, rows):
    im, d = drawing(w, h, back)
    for y, text, face, size in rows: center(d, w / 2, y, text, font(face, size), ink)
    return np.asarray(im, float) + rng.normal(0, 2, (h, w))[..., None]


save('cafe_goods', goods()); save('cafe_photos', photos()); save('sign_bankomat', bankomat()); save('cafe_menu', chalkboard()); save('cafe_clock', clock())
save('sign_open', sign(128, 64, (232, 222, 196), (150, 34, 34), ((4, 'ОТКРЫТО', 'Georgia Bold', 20), (36, 'с 9 до 22', 'Georgia', 18))))
save('sign_cafe', sign(256, 64, (120, 30, 34), (244, 222, 170), ((8, 'Кафе «Рябинка»', 'Georgia Bold Italic', 26),)))
k = paint((196, 60, 40), 3, 2, 32, 32); k[8:24] = paint((232, 214, 170), 3, 2, 32, 32)[8:24]; k[13:15] *= .5; k[17:19] *= .6; save('sauce_label', k)

# The street.
a = paint((222, 212, 190), 4, 3); a[:, :32] = paint((158, 152, 142), 4, 3)[:, :32]; save('awning_grey', a); save('awning_grey_side', a.transpose(1, 0, 2))


def house(wall, frame, h=96, w=96):
    """A wooden house: boards and one window. The tile is 3 meters."""
    a = paint(wall, 5, 3, h, w); a[::6] *= .8
    a[26:66, 28:68] = np.array(frame, float); glass = paint((66, 78, 92), 9, 3, h, w); a[30:62, 32:64] = glass[30:62, 32:64]
    a[30:62, 47:49] = np.array(frame, float); a[44:46, 32:64] = np.array(frame, float); a[31:44, 33:40] += 60; a[31:44, 57:63] += 60
    a[66:69, 25:71] *= .7; return a


save('house_blue', house((96, 120, 136), (222, 218, 206))); save('house_white', house((200, 192, 174), (120, 74, 48))); save('house_green', house((112, 128, 92), (224, 216, 196)))
r = paint((104, 62, 52), 6, 4); r[::8] *= .72; save('roof', r)
g = paint((150, 146, 138), 7, 4); g[::32] *= .72; g[:, ::32] *= .72; save('pavement', g)
for name, color in (('hedge', (92, 112, 44)), ('leaf_yellow', (196, 146, 44)), ('leaf_orange', (182, 92, 36))):
    a = paint(color, 14, 12); a[rng.random((64, 64)) > .9] *= 1.3; a[rng.random((64, 64)) > .86] *= .6; save(name, a)
save('grass', paint((104, 112, 56), 9, 8))

# On the table
im, d = drawing(48, 48, (232, 226, 212)); d.line((0, 24, 47, 24), (214, 206, 190)); d.line((24, 0, 24, 47), (214, 206, 190))      # a napkin with a phone number
for y, w in ((14, 26), (22, 34), (31, 22)): d.line([(7 + x, y + rng.integers(-2, 3)) for x in range(0, w, 2)], (38, 48, 120))
save('napkin', np.asarray(im, float))
