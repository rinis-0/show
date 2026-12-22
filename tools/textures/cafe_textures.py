"""Paint the textures of the cafe and of the street behind its window.
Usage: python cafe_textures.py ../../game/assets/textures
The signs use the Georgia, Arial and Comic Sans fonts of macOS.
"""
import sys
import numpy as np
from surface import Brush, Pen

b = Brush(1986, sys.argv[1]); save, paint, noise, rng = b.save, b.paint, b.noise, b.rng


def both(name, a):
    """The second one is for surfaces with the grain lying down."""
    save(name, a); save(name + '_side', a.transpose(1, 0, 2))


# The room.
u = np.arange(256) / 256
pad = .5 + .5 * np.sin(np.pi * u) ** .55                      # one channel of the seat: the seam is dark
fold = noise(256, 256, 7, 34) * (1 - np.sin(np.pi * u)) ** 1.2 * 1.7 + noise(256, 256, 40, 26) * .5       # the skin is creased at the seam
v = paint((128, 27, 43), 5, 1.5) * b.relief(fold, .09) * b.relief(noise(256, 256, 2.4), .035) * pad[None, :, None]
v += (np.exp(-((u - .42) / .13) ** 2) * (15 + noise(256, 256, 60, 12) * 4))[..., None] * np.array((1.1, .9, .9))
v *= (1 - b.cracks(256, 256, 22, .06) * .3)[..., None]; save('vinyl', v)
both('honey_wood', b.wood((178, 98, 42), 0, rings=6, strength=1.1, knots=1, gloss=3)); both('dark_wood', b.wood((92, 42, 28), 4, strength=1.25))
s = b.wood((168, 84, 42), 0, rings=7, strength=1.2, knots=1)     # the window sill has been washed for thirty years
bare = np.clip(noise(512, 512, 90, 9) * .32 + noise(512, 512, 110) * .42 + noise(512, 512, 5) * .06 - .12, 0, 1)[..., None] * .8
s = s * (1 - bare) + np.array((206, 160, 118)) * (1 + noise(512, 512, 70, 2) * .05)[..., None] * bare; save('worn_sill', s)
t = paint((196, 92, 40), 4, 1.5, 512, 512) + (noise(512, 512, 2, 40) * 1.6)[..., None]; t += (b.scratches(512, 512, 90, 70, 3) * 13)[..., None]; save('table_orange', b.stains(t, (150, 64, 28), .3, 70))
light, dark = paint((172, 142, 108), 6, 4, 512, 512), paint((112, 52, 38), 6, 4, 512, 512); f = light; yy, xx = np.mgrid[0:512, 0:512]
black = (yy < 256) == (xx < 256); f[black] = dark[black]; veins = np.exp(-(noise(512, 512, 70, 120) / .035) ** 2) * np.clip(noise(512, 512, 90), 0, 1); f *= (1 + veins * np.where(black, .3, -.16))[..., None]
f = b.tiles(f, 2, 3, .55); f = b.stains(f, (92, 66, 48), .34, 80); f += (b.scratches(512, 512, 110, 60, 3) * 13)[..., None]; save('cafe_floor', f)
save('chrome', paint((168, 166, 162), 6, 1, 128, 128) + (noise(128, 128, 1.5, 40) * 5)[..., None])
w = np.arange(256) % 32; s = paint((206, 196, 176), 3, 1.5) * (.72 + .36 * np.sin(np.pi * np.clip(w / 28, 0, 1)) - .5 * (w >= 28))[:, None, None]; save('blinds', s)
save('lamp_brown', paint((112, 52, 34), 4, 1.5, 128, 128) + (noise(128, 128, 1.5, 30) * 2)[..., None]); save('lamp_cream', paint((236, 214, 176), 3, 1, 128, 128))


def goods():
    """A shelf full of jars, bottles, plates and tins."""
    p = Pen(192, 48, (46, 24, 18), 6); shade = np.ones((192 * 6,)); at = 2.0; edges = []
    while at < 186:
        kind = rng.integers(4); w = float(rng.integers(7, 15)); h = float(rng.integers(20, 42)); x = at
        color = np.array([(74, 98, 60), (150, 70, 36), (188, 160, 110), (128, 34, 34), (84, 96, 112), (206, 196, 168)][rng.integers(6)]) * rng.uniform(.88, 1.08)
        if kind == 0:                                          # a bottle
            p.box((x + w * .33, 48 - h, x + w * .67, 48 - h * .55), color); p.poly(((x + w * .33, 48 - h * .7), (x + w * .67, 48 - h * .7), (x + w, 48 - h * .54), (x, 48 - h * .54)), color); p.box((x, 48 - h * .56, x + w, 50), color, r=1)
            p.box((x + w * .3, 48 - h - 1.5, x + w * .7, 48 - h + 1.5), (188, 154, 74), r=.5); p.box((x, 48 - h * .42, x + w, 48 - h * .16), (220, 208, 180)); p.line((x + 1.5, 48 - h * .34, x + w - 1.5, 48 - h * .34), (128, 44, 36), 1.4); p.line((x + 2, 48 - h * .25, x + w - 2, 48 - h * .25), (110, 100, 88), .6)
        elif kind == 1:                                        # a jar with a lid and something inside
            p.box((x, 48 - h * .7, x + w, 50), color * .8, r=1.5)
            for _ in range(26): cx, cy = rng.uniform(x + 1.6, x + w - 1.6), rng.uniform(48 - h * .6, 47); p.ellipse((cx - 1.4, cy - 1.4, cx + 1.4, cy + 1.4), np.clip(color * rng.uniform(.8, 1.25), 0, 255))
            p.box((x - .4, 48 - h * .8, x + w + .4, 48 - h * .69), (176, 60, 44), r=.6)
        elif kind == 2:                                        # plates
            for y in np.arange(47, 47 - h * .5, -2.6): p.box((x, y - 1.7, x + w, y), (214, 206, 190), r=.8); p.line((x + 1, y - .1, x + w - 1, y - .1), (112, 98, 86), .5)
        else:                                                  # a tin
            p.box((x, 48 - h * .55, x + w, 50), color, r=.6); p.box((x, 48 - h * .55, x + w, 48 - h * .55 + 1.2), (188, 184, 176), r=.5); p.box((x, 48 - h * .4, x + w, 48 - h * .2), (226, 214, 184)); p.ellipse((x + w * .32, 48 - h * .385, x + w * .68, 48 - h * .215), color)
        i = np.arange(int(x * 6), min(int((x + w) * 6), 1152)); q = (i / 6 - x) / w; shade[i] = .62 + .62 * np.sin(np.pi * np.clip(q, 0, 1)) ** .7 * (1.1 - q * .4) + .30 * np.exp(-((q - .27) / .06) ** 2); at += w + float(rng.integers(1, 5))
    a = p.done(.5); g = np.arange(288) / 288
    return a * shade[None, :, None] * (.55 + .5 * np.clip(g * 3, 0, 1))[:, None, None] + (noise(288, 1152, 1.5) * 2)[..., None]


def photos():
    """Eight old photographs for the walls, four in a row."""
    w, h, k = 64, 48, 5; sheet = np.zeros((h * 2 * k, w * 4 * k, 3)); ink, mid, pale = (44, 40, 38), (112, 106, 98), (196, 188, 172)
    yy, xx = np.mgrid[0:h * k, 0:w * k]; far = np.hypot(yy / (h * k) - .5, xx / (w * k) - .5)
    for n in range(8):
        d = Pen(w, h, (170, 162, 148), k)
        for i in range(9): d.ellipse((rng.uniform(-10, 60), rng.uniform(-6, 12), rng.uniform(60, 80), rng.uniform(14, 24)), (178, 170, 156)) if i < 2 else None
        for i in range(12): x0 = i * 6 + rng.uniform(-2, 2); d.ellipse((x0 - 5, 26 + rng.uniform(-3, 2), x0 + 6, 40), (134, 128, 118))
        d.box((0, 33, w, h + 2), mid)

        def man(x, y, s=1.0, c=ink):
            d.poly(((x - 8 * s, y + 24 * s), (x - 7.4 * s, y + 5 * s), (x - 5 * s, y + 2 * s), (x - 1.6 * s, y + .6 * s), (x + 1.6 * s, y + .6 * s), (x + 5 * s, y + 2 * s), (x + 7.4 * s, y + 5 * s), (x + 8 * s, y + 24 * s)), c)
            d.poly(((x - 1.8 * s, y + .4 * s), (x + 1.8 * s, y + .4 * s), (x, y + 7 * s)), (206, 198, 184)); d.box((x - 1.3 * s, y - 2 * s, x + 1.3 * s, y + 1.4 * s), (168, 160, 146)); d.ellipse((x - 3.3 * s, y - 9 * s, x + 3.3 * s, y), pale)
            d.pie((x - 3.9 * s, y - 10.4 * s, x + 3.9 * s, y - 1.6 * s), 170, 370, c); d.box((x - 3.0 * s, y - 6.4 * s, x + 3.0 * s, y - 3.6 * s), pale)
            for e in (-1.3, 1.3): d.ellipse((x + e * s - .5 * s, y - 5.2 * s, x + e * s + .5 * s, y - 4.4 * s), (70, 62, 58))
            d.line((x - 1 * s, y - 2.1 * s, x + 1 * s, y - 2.1 * s), (120, 104, 96), .4 * s); d.line((x, y - 4.4 * s, x + .3 * s, y - 3 * s), (158, 148, 134), .3 * s)
        if n == 0: man(24, 20, 1.3); man(42, 22, 1.2, (92, 86, 80))
        if n == 1:
            for y in np.arange(35, 48, 2.2): d.line((rng.uniform(0, 30), y, rng.uniform(34, 64), y), (128, 122, 112), .5)
            d.poly(((8, 34), (56, 34), (48, 41), (15, 41)), ink); d.line((31, 34, 31, 8), ink, 1); d.poly(((33, 9), (33, 31), (50, 31)), pale); d.poly(((29.5, 12), (29.5, 31), (16, 31)), (182, 174, 158)); d.line((11, 36, 53, 36), (150, 142, 130), .5)
        if n == 2:
            for i in range(6): man(9 + i * 9, 20 + i % 2, .8, ink if i % 2 else (70, 66, 62))
        if n == 3:
            d.box((9, 25, 55, 37), ink, r=3); d.poly(((17, 26), (24, 15.5), (42, 15.5), (49, 26)), ink); d.poly(((21, 25), (25.5, 17.5), (31.5, 17.5), (31.5, 25)), pale); d.poly(((33.5, 25), (33.5, 17.5), (41, 17.5), (45, 25)), pale); d.line((10, 30, 54, 30), (120, 114, 106), .6)
            for x in (15, 41): d.ellipse((x, 32, x + 9, 41), (26, 24, 24)); d.ellipse((x + 2.5, 34.5, x + 6.5, 38.5), (140, 134, 126))
            d.ellipse((51, 27, 54, 30), pale)
        if n == 4:
            d.box((16, 18, 48, 40), pale); d.poly(((12, 19), (32, 6), (52, 19)), ink)
            for y in range(21, 40, 3): d.line((16, y, 48, y), (170, 162, 148), .4)
            d.box((28, 28, 35, 40), ink); d.ellipse((33, 33.4, 34, 34.4), pale)
            for x in (19, 38.5): d.box((x, 24, x + 6, 30), ink, pale, .5); d.line((x + 3, 24, x + 3, 30), pale, .5)
        if n == 5: man(32, 24, 1.9)
        if n == 6: d.poly(((46, 24), (58, 15), (56, 24), (58, 33)), pale); d.ellipse((12, 16, 49, 32), pale); d.poly(((26, 17), (34, 10), (38, 17)), (172, 164, 148)); d.ellipse((18, 21, 20.4, 23.4), ink); d.line((25, 19, 27, 24, 25, 29), (150, 142, 128), .6); d.line((22, 25, 46, 24), (160, 152, 138), .5); man(8, 28, .7)
        if n == 7: d.line((20, 44, 20, 14), ink, 2.4); [d.ellipse((cx - 7, cy - 6, cx + 7, cy + 6), (c, c - 4, c - 10)) for cx, cy, c in ((14, 15, 74), (26, 14, 84), (20, 9, 92), (20, 18, 66), (12, 10, 88))]; man(46, 24, 1.1)
        a = d.done(1.6) * (1.10 - far ** 2 * 1.1)[..., None] + (noise(h * k, w * k, 1.5) * 4 + noise(h * k, w * k, 60) * 5)[..., None]; a[b.scratches(h * k, w * k, 3, 120, 2) > .4] += 26
        sheet[n // 4 * h * k:(n // 4 + 1) * h * k, n % 4 * w * k:(n % 4 + 1) * w * k] = a * np.array((1.03, 1, .93))
    return sheet


def bankomat():
    d = Pen(96, 144, (178, 32, 30)); white = (240, 234, 222); d.box((4, 4, 92, 140), None, (236, 228, 214), 2.4, 4)
    d.center(48, 14, 'БАНКО', d.font('Arial Bold', 21), white); d.center(48, 38, 'МАТ', d.font('Arial Bold', 21), white)
    d.box((36, 74, 60, 100), white); d.poly(((22, 98), (74, 98), (48, 130)), white); a = d.done(); h, w = a.shape[:2]
    return b.stains(a + (noise(h, w, 100) * 3)[..., None], (120, 40, 30), .25, 80) + (b.scratches(h, w, 14, 90, 2) * 26)[..., None]


def chalkboard():
    d = Pen(256, 176, (34, 40, 36)); chalk = (214, 212, 200); f = d.font('Comic Sans MS Bold', 14); d.center(128, 6, 'МЕНЮ', d.font('Comic Sans MS Bold', 23), (228, 190, 110)); d.line((74, 37, 182, 36), (170, 146, 96), .8)
    for i, (dish, price) in enumerate((('Борщ', '90'), ('Котлета с пюре', '140'), ('Сырники', '80'), ('Пирог с яблоком', '60'), ('Кофе', '45'), ('Чай с лимоном', '30'))):
        y = 42 + i * 21; d.text(14, y, dish, f, chalk); d.text(242 - d.length(price, f), y, price, f, chalk)
        for x in np.arange(20 + d.length(dish, f), 236 - d.length(price, f), 5): d.ellipse((x, y + 14, x + 1.2, y + 15.2), (120, 122, 114))
    a = d.done(); h, w = a.shape[:2]; back = np.array((34, 40, 36)); k = np.clip(1 - np.clip(noise(h, w, 2.5) * .5 + .12, 0, .55), 0, 1)[..., None]
    a = back + (a - back) * k; smear = np.clip(noise(h, w, 26, 150) * .5 + noise(h, w, 4, 60) * .22, 0, 2); return a + (smear * 9 + noise(h, w, 2) * 1.2)[..., None]


def clock():
    d = Pen(64, 64, (222, 212, 186)); d.ellipse((1, 1, 63, 63), (228, 218, 194), (60, 34, 24), 3); d.ellipse((4, 4, 60, 60), None, (168, 152, 126), .5); f = d.font('Georgia Bold', 7)
    for i in range(60): a = i * np.pi / 30; r = 23.4 if i % 5 == 0 else 25.6; d.line((32 + r * np.sin(a), 32 - r * np.cos(a), 32 + 27 * np.sin(a), 32 - 27 * np.cos(a)), (50, 40, 36), 1.5 if i % 5 == 0 else .4)
    for i in range(1, 13): a = i * np.pi / 6; d.center(32 + 19 * np.sin(a), 28 - 19 * np.cos(a), str(i), f, (50, 40, 36))
    # The hands are in the scene: they move.
    return b.stains(d.done() + (noise(256, 256, 60) * 3)[..., None], (176, 142, 92), .35, 60)


def sign(w, h, back, ink, rows):
    d = Pen(w, h, back); d.box((2, 2, w - 2, h - 2), None, ink, .8, 3)
    for y, text, face, size in rows: d.center(w / 2, y, text, d.font(face, size), ink)
    a = d.done(); hh, ww = a.shape[:2]; return b.stains(a + (noise(hh, ww, 90) * 3 + noise(hh, ww, 2) * 1.5)[..., None], np.array(back) * .7, .3, 50)


save('cafe_goods', goods()); save('cafe_photos', photos()); save('sign_bankomat', bankomat()); save('cafe_menu', chalkboard()); save('cafe_clock', clock())
save('sign_open', sign(128, 64, (232, 222, 196), (150, 34, 34), ((4, 'ОТКРЫТО', 'Georgia Bold', 20), (36, 'с 9 до 22', 'Georgia', 18))))
save('sign_cafe', sign(256, 64, (120, 30, 34), (244, 222, 170), ((14, 'Кафе «Рябинка»', 'Georgia Bold Italic', 26),)))
d = Pen(32, 32, (196, 60, 40)); d.box((-2, 8, 34, 24), (232, 214, 170)); d.line((0, 14, 32, 14), (116, 107, 85), 1.6); d.line((0, 18, 32, 18), (139, 128, 102), 1.6); d.line((0, 8, 32, 8), (150, 120, 60), .6); d.line((0, 24, 32, 24), (150, 120, 60), .6); save('sauce_label', d.done() + (noise(128, 128, 30) * 2)[..., None])

# The street.
s = b.weave((222, 212, 190), 4, 64, depth=.07); s[:, :128] = b.weave((158, 152, 142), 4, 64, depth=.07)[:, :128]; s = b.stains(s, (136, 122, 98), .3, 90, 14); both('awning_grey', s)


def house(wall, frame, h=512, w=512):
    """A wooden house: boards and one window. The tile is 3 meters."""
    k = h / 96; y, x = np.mgrid[0:h, 0:w] / k; row = y % 6; wall = np.array(wall, float)
    a = wall * (1 + noise(h, w, 3, 90) * .035 + noise(h, w, 90) * .035 + np.repeat(rng.normal(0, .025, 16), h // 16 + 1)[:h, None])[..., None]
    a *= (1.05 - .035 * row - .42 * np.exp(-(row / .5) ** 2))[..., None]; a = b.stains(a, wall * .62 + 14, .5, 50, 16)
    box = lambda x0, y0, x1, y1: (x >= x0) & (x < x1) & (y >= y0) & (y < y1)
    dist = np.maximum(np.maximum(27 - x, x - 69), np.maximum(25 - y, y - 69)); a *= (1 - .4 * np.exp(-np.clip(dist, 0, None) / 1.6) * (y > 27))[..., None]
    wood = np.array(frame, float) * (1 + noise(h, w, 40, 2) * .035)[..., None]; m = box(28, 26, 68, 66); a[m] = wood[m]
    sky = np.clip((62 - y) / 32, 0, 1); glass = np.array((52, 62, 76)) * (1 + .5 * sky + noise(h, w, 90) * .10)[..., None]; streak = np.exp(-(((x - y * .5) % 34 - 17) / 3.2) ** 2) * .22; glass += (streak * 90)[..., None]
    curtain = np.where(x < 48, x < 41 - (y - 31) * .10, x > 56 + (y - 31) * .10); cloth = np.array((176, 168, 150)) * (.62 + .24 * np.sin(x * 2.7 + np.sin(y * .2)))[..., None]; glass = np.where(curtain[..., None], cloth * .78 + glass * .22, glass)
    m = box(32, 30, 64, 62); a[m] = glass[m]; inner = np.minimum(np.minimum(x - 32, 64 - x), np.minimum(y - 30, 62 - y)); a[m] *= (1 - .55 * np.exp(-np.clip(inner, 0, None) / .8))[m][:, None]
    m = box(47, 30, 49, 62) | box(32, 44, 64, 46); a[m] = wood[m] * .96
    m = box(25, 66, 71, 68.4); a[m] = wood[m] * 1.04; m = box(25, 68.4, 71, 69.4); a[m] *= .55; return a


save('house_blue', house((96, 120, 136), (222, 218, 206))); save('house_white', house((200, 192, 174), (120, 74, 48))); save('house_green', house((112, 128, 92), (224, 216, 196)))
y, x = np.mgrid[0:256, 0:256]; row = y // 32; shift = (x + (row % 2) * 16) % 256; tone = rng.normal(0, .07, (8, 8)); r = paint((104, 62, 52), 5, 4) * (1 + tone[row, shift // 32] - .45 * np.exp(-((y % 32) / 2.2) ** 2) - .32 * np.exp(-((shift % 32) / 1.3) ** 2) - .12 * (y % 32) / 32 + .08)[..., None]; save('roof', r)
g = paint((150, 146, 138), 7, 5, 512, 512) * b.relief(noise(512, 512, 5), .05); g *= (1 - b.cracks(512, 512, 120, .02) * .5)[..., None]; g = b.tiles(g, 2, 3.4, .5); save('pavement', b.stains(g, (108, 104, 96), .35, 90))
save('hedge', b.leaves((108, 130, 54), count=5200, size=11)); save('leaf_yellow', b.leaves((224, 168, 54))); save('leaf_orange', b.leaves((210, 108, 44)))
p = Pen(256, 256, (70, 76, 40), 1)
for n in range(9000):                                         # blades of grass
    k = .62 + .62 * n / 9000 + rng.normal(0, .08); cx, cy, l, a = rng.uniform(0, 256), rng.uniform(0, 256), rng.uniform(5, 13), rng.normal(0, .5); c = np.clip(np.array((112, 120, 60)) * k * (1 + rng.normal(0, .05, 3)), 0, 255)
    for sx in (-256, 0, 256):
        for sy in (-256, 0, 256):
            if -14 < cx + sx < 270 and -14 < cy + sy < 270: p.line((cx + sx, cy + sy, cx + sx + l * np.sin(a), cy + sy - l * np.cos(a)), c, 1.1)
save('grass', p.done())

# On the table
d = Pen(48, 48, (232, 226, 212), 8); d.line((0, 24, 48, 24), (214, 206, 190), .5); d.line((24, 0, 24, 48), (214, 206, 190), .5)      # a napkin with a phone number
[d.text(4, yy, t, d.font('Bradley Hand Bold', size), (38, 48, 120)) for yy, size, t in ((5, 8, 'Нина'), (17, 4.4, '«Городской листок»'), (28, 8.4, '2-17-40'))]
a = d.done(.6); save('napkin', a * b.relief(noise(384, 384, 5), .02) + (noise(384, 384, 100) * 2)[..., None])
