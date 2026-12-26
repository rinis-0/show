"""Textures of the office, the control room of channel 86, the cable company and the hospital: materials that tile,
plain colors, and for every place one sheet of printed things (binders, panels, screens, notices).
Usage: python place_textures.py ../../game/assets ../blender/places
"""
import json
import sys
import numpy as np
from PIL import Image, ImageFilter
from surface import Brush, Pen

ASSETS, TOOLS = sys.argv[1:3]
b = Brush(8686, f'{ASSETS}/places'); rng, noise, paint, save = b.rng, b.noise, b.paint, b.save; INK = (44, 40, 40); BLUE = (40, 48, 104)

# ---- Materials ---------------------------------------------------------------------------------
y, x = np.mgrid[0:512, 0:512]


def marble(color, seed_high=40): v = np.abs(noise(512, 512, seed_high)) ; return paint(color, 5, 4, 512, 512) * (1 - .16 * np.exp(-(v / .10) ** 2) + .05 * noise(512, 512, 9))[..., None]


check = ((x // 128 + y // 128) % 2)[..., None]; tone = np.repeat(np.repeat(rng.normal(1, .035, (4, 4)), 128, 0), 128, 1)[..., None]
save('vinyl_check', b.stains(b.tiles(np.where(check, marble((186, 168, 134)), marble((58, 50, 46))) * tone, 4, 2.0, .60), (112, 90, 66), .22, 120))
save('office_wall', b.stains(paint((204, 192, 166), 4, 2.2, 512, 512) * b.relief(noise(512, 512, 6) + .5 * noise(512, 512, 18), .014), (164, 138, 100), .16, 170, 60))
holes = (noise(512, 512, 2.6) > 1.55) & (noise(512, 512, 30) > -1.2); t = paint((206, 200, 182), 4, 2, 512, 512); t[holes] *= .74; save('ceiling_tiles', b.stains(b.tiles(t, 2, 4.2, .66), (168, 128, 76), .20, 130))
save('raised_floor', b.stains(b.tiles(paint((132, 138, 142), 4, 3, 512, 512) * (1 - .10 * (noise(512, 512, 2.2) > 1.7))[..., None], 2, 2.2, .45), (92, 88, 80), .30, 120))
worn = noise(512, 512, 70, 60); save('mint_wall', b.stains(paint((150, 194, 182), 4, 1.8, 512, 512) * b.relief(noise(512, 512, 9) * .8 + noise(512, 512, 24), .012), (190, 206, 190), .28, 110))
save('mint_light', b.stains(paint((196, 204, 190), 4, 2, 512, 512) * b.relief(noise(512, 512, 9), .012), (176, 166, 134), .18, 120))
tone = np.repeat(np.repeat(rng.normal(1, .02, (2, 2)), 256, 0), 256, 1)[..., None]; save('hospital_tile', b.stains(b.tiles(paint((204, 178, 150), 5, 3, 512, 512) * tone, 2, 2.6, .60), (140, 112, 88), .22, 100))
save('plaster_warm', b.stains(paint((190, 142, 74), 7, 3, 512, 512) * b.relief(noise(512, 512, 7) + noise(512, 512, 22), .016), (138, 96, 48), .34, 120))
save('laminate', b.wood((96, 66, 50), 0, rings=9, strength=.75, knots=0, gloss=2)); save('door_red', b.wood((104, 48, 34), 0, rings=6, strength=.9, knots=0, gloss=2))
save('carpet_dark', b.stains(paint((58, 54, 58), 4, 7, 512, 512) * (1 + .10 * noise(512, 512, 2))[..., None], (36, 32, 34), .4, 90))
save('cloth_blue', b.weave((56, 72, 108), 5, 90, 256, 256, .10)); save('cardboard', b.stains(paint((166, 122, 78), 4, 2) * (1 + .035 * np.sin(np.arange(256) * 2 * np.pi / 8))[None, :, None], (112, 78, 48), .25, 60))
yy, xx = np.mgrid[0:256, 0:256]; g = np.full((256, 256), -.9)          # a blanket with curls
for i in range(15):
    u, v = (xx - rng.uniform(0, 256) + 128) % 256 - 128, (yy - rng.uniform(0, 256) + 128) % 256 - 128; far = np.hypot(u, v); size = rng.uniform(26, 44); inside = np.clip((size - far) / 5, 0, 1)
    curl = np.sin(far / 4.6 + rng.choice((-1, 1)) * np.arctan2(v, u) + i) + .15; g = g * (1 - inside) + curl * inside
m = np.clip((g + noise(256, 256, 7) * .18) * 2.4, -1, 1)[..., None] * .5 + .5; save('blanket_brown', (np.array((70, 60, 54)) * m + np.array((156, 142, 122)) * (1 - m)) * (1 + .06 * noise(256, 256, 2))[..., None])
s = paint((150, 154, 152), 3, 1.6); d = np.hypot((xx % 64) - 32, ((yy % 64) - 32) / 2.0); s[d < 9] = (54, 54, 56); save('punched', s); save('whitewash', b.stains(paint((206, 202, 188), 4, 2, 512, 512) * b.relief(noise(512, 512, 8), .012), (170, 150, 112), .22, 130))

# Behind the window of the ward: an old garden in autumn, out of focus.
t = b.leaves((150, 158, 84), 512, 3400, 26, .16); sky = np.clip(noise(512, 512, 70) * .6 + .1 + (256 - y) / 512, 0, 1)[..., None]; t = t * (1 - sky * .75) + np.array((226, 232, 226)) * sky * .75
for u, w in ((90, 13), (250, 8), (400, 17)): trunk = np.exp(-((x - u - 14 * np.sin(y / 90)) / w) ** 4)[..., None] * .75; t = t * (1 - trunk) + np.array((92, 78, 62)) * trunk
Image.fromarray(np.clip(t, 0, 255).astype('uint8')).filter(ImageFilter.GaussianBlur(4)).save(f'{ASSETS}/places/garden.png', optimize=True)

COLORS = json.loads(open(f'{TOOLS}/colors.json').read()); assert len(COLORS) <= 64; sheet = np.zeros((512, 512, 3))
for i, color in enumerate(COLORS.values()): r, col = divmod(i, 8); sheet[r * 64:r * 64 + 64, col * 64:col * 64 + 64] = paint(color, 3.5, 2.2, 64, 64)
Image.fromarray(np.clip(sheet, 0, 255).astype('uint8')).save(f'{ASSETS}/places/colors.png', optimize=True)

# ---- Printed things ------------------------------------------------------------------------------
sheets = {}; prints = None


def place(name): global prints; prints = sheets.setdefault(name, {})
def put(name, a): prints[name] = np.clip(a, 0, 255).astype('uint8')
def aged(d, much=.22, color=(166, 134, 88), blur=.4): a = d.done(blur); h, w = a.shape[:2]; return b.stains(a + (noise(h, w, 40) * 2.5 + noise(h, w, 1.6) * 2)[..., None], color, much, 50)


def binders(n=15, colors=((60, 78, 128), (60, 78, 128), (206, 202, 190), (150, 48, 40)), names=('ДОГОВОРЫ', 'АКТЫ', 'ВХОДЯЩИЕ', 'ИСХОДЯЩИЕ', 'РАЗНОЕ', 'ОТКАЗЫ', 'СМЕТЫ', 'КОПИИ')):
    d = Pen(n * 7, 32, (26, 22, 20), 4); f = d.font('Arial', 2.0)
    for i in range(n):
        c = np.array(colors[rng.integers(len(colors))]) * rng.uniform(.88, 1.08); lean = .4 * (rng.random() < .15); d.box((i * 7 + .3 + lean, 1 + lean, i * 7 + 6.7, 32), c, c * .6, .3, .4); d.box((i * 7 + 1.3, 5, i * 7 + 5.7, 17), (220, 214, 198)); d.ellipse((i * 7 + 2.2, 23, i * 7 + 4.8, 25.6), (30, 28, 28), (170, 168, 160), .6)
        [d.line((i * 7 + 2, 8 + j * 2.4, i * 7 + 5, 8 + j * 2.4), INK, .35) for j in range(3)]; d.center(i * 7 + 3.5, 13.8, str(rng.integers(91, 100)), f, INK)
    return aged(d, .10, blur=.3)


def keyboard():
    d = Pen(92, 34, (196, 186, 158), 3)
    def key(x0, y0, w=4.0, c=(218, 210, 188)): d.box((x0, y0, x0 + w, y0 + 4), np.array(c) * .72, r=.6); d.box((x0 + .5, y0 + .3, x0 + w - .5, y0 + 3.2), c, r=.5)
    [key(3 + i * 4.5 + i // 4 * 1.6, 3, c=(190, 180, 154) if i // 4 % 2 else (218, 210, 188)) for i in range(12)]
    for r in range(4): [key(3 + i * 4.5, 10 + r * 4.6, 4 if i < 13 else 5.4, (190, 180, 154) if i in (0, 13) else (218, 210, 188)) for i in range(14)]
    key(20, 28.4, 26); [key(xx, 28.4, 5.2, (190, 180, 154)) for xx in (3, 9, 50, 56)]; [key(70 + i % 4 * 4.7, 10 + i // 4 * 4.6) for i in range(16)]; [d.ellipse((72 + i * 5, 5, 73.4 + i * 5, 6.4), (90, 200, 90)) for i in range(3)]; return aged(d, .12, blur=.2)


def sheet_screen():
    d = Pen(64, 48, (0, 100, 104), 4); d.box((2, 2, 62, 43), (194, 190, 182), (70, 70, 70), .3); d.box((2.6, 2.6, 61.4, 6), (0, 0, 120)); f = d.font('Arial Bold', 2.5); d.text(4, 2.8, 'Смета_итог_новая_2', f, (240, 240, 240)); d.box((3, 9, 61, 42), (244, 242, 232)); s = d.font('Arial', 2)
    [d.line((3, 9 + i * 3, 61, 9 + i * 3), (180, 180, 176), .2) for i in range(11)]; [d.line((3 + i * 9.6, 9, 3 + i * 9.6, 42), (180, 180, 176), .2) for i in range(7)]
    for i in range(10): d.text(4, 9.4 + i * 3, ('Аренда', 'Свет', 'Монтаж', 'Вещание', 'Цветы', 'Вода', 'Ремонт', 'Гости', 'Прочее', 'ИТОГО')[i], s, INK); [d.text(14 + j * 9.6, 9.4 + i * 3, str(rng.integers(100, 9900)) if not (i == 6) else '0', s, (170, 30, 30) if i == 9 else INK) for j in range(4)]
    d.box((0, 44, 64, 48), (194, 190, 182)); d.box((1, 44.6, 9, 47.4), (210, 206, 198), (90, 90, 90), .2); d.text(2, 44.7, 'Пуск', f, INK); return d.done(.3)


def phone_keys():
    d = Pen(30, 40, (196, 186, 160)); f = d.font('Arial Bold', 4.6)
    for i, n in enumerate('123456789*0#'): u, v = 3 + i % 3 * 8.6, 3 + i // 3 * 9; d.box((u, v, u + 7, v + 7), (226, 218, 198), (142, 130, 106), .4, 1); d.center(u + 3.5, v + .6, n, f, INK)
    return aged(d, .15, blur=.2)


def clock():
    d = Pen(64, 64, (218, 212, 196)); f = d.font('Arial Bold', 7.4); d.ellipse((1, 1, 63, 63), (226, 220, 202), (70, 70, 72), 2.6)
    for i in range(60): a = i * np.pi / 30; r = 24 if i % 5 == 0 else 26; d.line((32 + r * np.sin(a), 32 - r * np.cos(a), 32 + 27.6 * np.sin(a), 32 - 27.6 * np.cos(a)), INK, 1.2 if i % 5 == 0 else .4)
    for i in range(1, 13): a = i * np.pi / 6; d.center(32 + 19.4 * np.sin(a), 27.6 - 19.4 * np.cos(a), str(i), f, INK)
    return aged(d, .2)


def forbidden(phone):
    d = Pen(40, 40, (216, 210, 194)); d.ellipse((4, 4, 36, 36), (232, 228, 216), (176, 36, 34), 3.6)
    if phone: d.box((15, 10, 25, 31), INK, r=1.5); d.box((16.6, 13, 23.4, 20), (200, 210, 190)); [d.box((16.6 + i % 3 * 2.5, 22 + i // 3 * 2.6, 18.2 + i % 3 * 2.5, 23.6 + i // 3 * 2.6), (220, 216, 200)) for i in range(9)]
    else: d.box((10, 20, 26, 23), INK); d.box((26.6, 20, 30, 23), (196, 90, 50)); [d.line([(28 + 1.6 * np.sin(q * 2), 18 - q * 1.6) for q in np.linspace(0, 4, 9)], (120, 116, 110), .9)]
    d.line((9.6, 9.6, 30.4, 30.4), (176, 36, 34), 3.4); return aged(d, .12)


def still_life():
    d = Pen(56, 78, (206, 200, 178)); [d.line((0, i * 6, 56, i * 6), (160, 160, 150), .4) for i in range(13)]; [d.line((i * 6, 0, i * 6, 54), (160, 160, 150), .4) for i in range(10)]; d.box((0, 54, 56, 78), (150, 104, 62))
    for u, w, h, c in ((18, 9, 34, (120, 150, 140)), (36, 7, 40, (150, 170, 160))): d.poly([(u - w * .4, 58 - h), (u + w * .4, 58 - h), (u + w * .3, 58 - h * .7), (u + w, 58 - h * .3), (u + w * .7, 62), (u - w * .7, 62), (u - w, 58 - h * .3), (u - w * .3, 58 - h * .7)], c); d.line((u - w * .5, 58 - h * .4, u - w * .4, 58), np.array(c) * 1.25, 1)
    for u, v in ((14, 63), (23, 67), (33, 64), (42, 66), (29, 60)): d.ellipse((u - 5, v - 4, u + 5, v + 4), (214, 168, 46)); d.ellipse((u - 3, v - 3, u, v - 1), (236, 206, 110))
    [d.ellipse((u - 3, 56, u + 5, 61), (74, 98, 56)) for u in (10, 46)]; return aged(d, .25, blur=1.2)


def landscape():
    d = Pen(78, 52, (150, 172, 180)); [d.poly([(-5, 52), (-5, v), (14, v - 9), (30, v - 1), (48, v - 12), (66, v - 3), (84, v - 8), (84, 52)], c) for v, c in ((28, (126, 134, 132)), (36, (110, 112, 86)), (45, (92, 96, 60)))]; return aged(d, .3, blur=2)


def magazine():
    d = Pen(42, 56, (176, 162, 140)); d.box((0, 0, 42, 11), (196, 186, 170)); d.center(21, .6, 'СМЕТА', d.font('Arial Black', 8), (170, 40, 44)); d.box((4, 24, 38, 50), (150, 122, 96)); d.poly(((4, 30), (21, 18), (38, 30)), (120, 84, 66)); [d.box((8 + i * 7.6, 34, 12 + i * 7.6, 44), (92, 96, 104)) for i in range(4)]; d.text(3, 12, 'Журнал о расходах', d.font('Arial Bold', 3), INK); return aged(d, .1)


def form(title, lines=9, stamp=True, size=3.4):
    d = Pen(42, 60, (222, 216, 200)); d.center(21, 5, title, d.font('Times New Roman Bold', size), INK)
    for i in range(lines): d.line((5, 14 + i * 3.6, 37 - rng.uniform(0, 12) * (i % 3 == 2), 14 + i * 3.6), (120, 118, 116), .5)
    if stamp: d.ellipse((23, 45, 36, 57), None, (70, 66, 130), .8); d.ellipse((25.4, 47.4, 33.6, 54.6), None, (70, 66, 130), .4); d.line((6, 51, 11, 48, 14, 53, 20, 49), BLUE, .6)
    return aged(d, .12, blur=.3)


def plate(text, w=70, small=''):
    d = Pen(w, 18, (92, 60, 40)); d.box((1, 1, w - 1, 17), None, (196, 158, 92), .6); d.center(w / 2, 2.6 if small else 4.6, text, d.font('Georgia Bold', 6), (218, 184, 118)); small and d.center(w / 2, 10.6, small, d.font('Georgia', 3.6), (206, 172, 110)); return aged(d, .1, (60, 40, 26), .2)


def notice(head, lines, w=60, h=44, color=(224, 218, 202), ink=INK, size=4.2):
    d = Pen(w, h, color); d.center(w / 2, 4, head, d.font('Arial Bold', size * 1.25), (150, 40, 36)); f = d.font('Arial', size); [d.center(w / 2, 4 + size * 2.2 + i * size * 1.35, line, f, ink) for i, line in enumerate(lines)]; return aged(d, .14, blur=.2)


def org_chart():
    d = Pen(90, 64, (222, 216, 200)); f = d.font('Arial', 3); d.center(45, 2, 'СТРУКТУРА', d.font('Arial Bold', 5), INK); boxes = [(45, 12, 'Руководство'), (18, 26, 'Отдел 1'), (45, 26, 'Отдел 2'), (72, 26, 'Отдел 3'), (18, 40, 'См. отдел 2'), (45, 40, 'См. отдел 3'), (72, 40, 'См. отдел 1'), (45, 54, 'Ответственный')]
    for a, c in ((0, 1), (0, 2), (0, 3), (1, 4), (2, 5), (3, 6)): d.line((boxes[a][0], boxes[a][1] + 4, boxes[c][0], boxes[c][1]), INK, .5)
    for u, v, s in boxes: d.box((u - 12, v, u + 12, v + 7), (206, 214, 214), INK, .4); d.center(u, v + 1.6, s, f, INK)
    return aged(d)


def calendar(month='ОКТЯБРЬ'):
    d = Pen(52, 34, (228, 222, 206)); d.box((0, 0, 52, 8), (120, 140, 150)); d.center(26, 1, month, d.font('Arial Bold', 5), (240, 236, 220)); s = d.font('Arial', 3.4)
    for i in range(31): n = i + 3; d.center(6 + n % 7 * 6.6, 10 + n // 7 * 4.6, str(i + 1), s, (160, 50, 40) if n % 7 > 4 else INK)
    return aged(d, .1)


def screen(kind):
    d = Pen(64, 48, (16, 18, 24), 4); f = lambda s, n='Arial Bold': d.font(n, s)
    if kind == 'bars':
        [d.box((i * 64 / 7, 0, (i + 1) * 64 / 7, 33), c) for i, c in enumerate(((196, 196, 190), (190, 188, 40), (40, 186, 186), (40, 180, 50), (184, 44, 180), (186, 40, 36), (40, 40, 180)))]; [d.box((i * 16, 36, i * 16 + 16, 48), (c,) * 3) for i, c in enumerate((20, 210, 36, 12))]; d.box((0, 33, 64, 36), (40, 40, 120))
    elif kind in ('card', 'card17'):
        d.box((0, 0, 64, 48), (26, 38, 150)); t = (('ВЕЩАНИЕ', 'НАЧНЕТСЯ', 'ПОЗЖЕ') if kind == 'card' else ('КАНАЛ 17', '', 'ВРЕМЯ СВОБОДНО')); [(d.center(32.5, 9.5 + i * 10, s, f(6.4), (8, 10, 40)), d.center(32, 9 + i * 10, s, f(6.4), (236, 226, 150))) for i, s in enumerate(t)]
    elif kind == 'studio':
        d.box((0, 0, 64, 48), (72, 30, 34)); [d.line((i * 4, 0, i * 4, 34), (52, 20, 26), 1.6) for i in range(17)]; d.box((0, 34, 64, 48), (92, 70, 54)); d.box((14, 26, 50, 42), (120, 84, 52)); d.box((14, 26, 50, 28), (168, 124, 80)); d.box((28, 12, 37, 27), (44, 44, 50), r=2); d.text(3, 2, '1', f(6), (230, 230, 220))
    elif kind == 'weather':
        d.box((0, 0, 64, 48), (44, 110, 150)); d.poly([(8, 12), (24, 6), (44, 10), (58, 20), (50, 38), (30, 42), (12, 32)], (92, 146, 74)); [(d.ellipse((u - 4, v - 3, u + 4, v + 3), (226, 226, 222)), d.text(u + 4, v - 3, n, f(4.6), (250, 236, 120))) for u, v, n in ((20, 16, '+7'), (40, 20, '+7'), (30, 32, '+7'))]
    elif kind == 'snow': return np.repeat(np.repeat(rng.uniform(30, 210, (96, 128)), 2, 0), 2, 1)[..., None] * np.array((.92, .97, 1.02))
    elif kind == 'text':
        d.box((0, 0, 64, 48), (8, 18, 12)); [d.text(3, 3 + i * 5, s, f(3.4, 'Courier New Bold'), (90, 220, 120)) for i, s in enumerate(('ЖУРНАЛ ВЫХОДОВ', '--------------', '18:00 НОВОСТИ   ОК', '18:40 ПОГОДА    ОК', '19:00 КЛЕВОЕ М. ОК', '19:30 КОНЦЕРТ   ОК', '20:10 КОНЦЕРТ   ОК', '_'))]
    elif kind == 'scope':
        d.box((0, 0, 64, 48), (10, 30, 24)); [d.line((i * 8, 0, i * 8, 48), (26, 70, 54), .3) for i in range(9)]; [d.line((0, i * 8, 64, i * 8), (26, 70, 54), .3) for i in range(7)]; q = np.linspace(0, 64, 180); d.line([(u, 24 + 11 * np.sin(u * .45) * np.exp(-((u - 32) / 26) ** 2)) for u in q], (130, 255, 170), .9)
    elif kind == 'fish': d.box((0, 0, 64, 48), (140, 170, 180)); d.box((0, 26, 64, 48), (70, 106, 112)); d.poly(((0, 26), (14, 18), (34, 24), (64, 17), (64, 27), (0, 27)), (64, 88, 62)); d.box((24, 20, 33, 36), (74, 82, 56), r=2); d.ellipse((25, 13, 32, 21), (206, 160, 130)); d.line((32, 26, 56, 10), (60, 44, 30), .7)
    a = d.done(.5); a[::4] *= .86; return a


def rack(kind):
    """Fronts of machines, 48 units wide like everywhere in the world."""
    h = {'vtr': 14, 'meters': 11, 'buttons': 14, 'patch': 22, 'vent': 6, 'blank': 9, 'tuner': 8, 'router': 12, 'audio': 12}[kind]; c = {'vtr': (150, 152, 148), 'meters': (62, 64, 68), 'patch': (32, 28, 28), 'audio': (46, 48, 52)}.get(kind, (164, 166, 162)); d = Pen(48, h, c, 6); s = d.font('Arial', 1.5)
    [d.ellipse((u - .5, v - .5, u + .5, v + .5), (70, 70, 72)) for u in (1.2, 46.8) for v in (1.5, h - 1.5)]
    if kind == 'vtr': d.box((4, 1.6, 30, 6), (20, 20, 22), (90, 90, 90), .3); d.text(5, 2.6, 'U-MATIC', d.font('Arial Bold', 2), (150, 150, 150)); d.box((32, 2, 44, 5), (16, 30, 20)); d.text(33, 2, '00:41:17', d.font('Courier New Bold', 2.4), (100, 255, 130)); [d.box((4 + i * 5, 8.6, 8 + i * 5, 11.6), (206, 204, 196) if i != 3 else (170, 50, 40), (60, 60, 60), .25, .4) for i in range(8)]
    elif kind == 'meters':
        for i in range(4): d.box((3 + i * 11, 2, 12 + i * 11, 9), (226, 214, 170), (20, 20, 20), .4); d.line([(4 + i * 11 + t, 5.4 - 1.6 * np.sin(t / 7 * np.pi)) for t in np.linspace(0, 7, 9)], INK, .3); d.line((7.5 + i * 11, 8.6, 7.5 + i * 11 + rng.uniform(-3, 1), 4), (150, 30, 30), .35)
    elif kind == 'buttons': [d.box((3 + i % 12 * 3.6, 2 + i // 12 * 3.6, 5.8 + i % 12 * 3.6, 4.8 + i // 12 * 3.6), ((226, 220, 200), (230, 180, 90), (190, 70, 56), (120, 190, 130))[rng.choice(4, p=(.76, .1, .08, .06))], (70, 70, 72), .25, .3) for i in range(36)]
    elif kind == 'patch': [(d.line((2, 1.4 + r * 3, 46, 1.4 + r * 3), (120, 114, 100), .3), [d.ellipse((3 + i * 1.82, 2 + r * 3, 4.2 + i * 1.82, 3.2 + r * 3), (150, 120, 60) if rng.random() < .8 else (176, 50, 44)) for i in range(24)]) for r in range(7)]
    elif kind == 'vent': [d.line((4 + i * 2.2, 1.4, 4 + i * 2.2, h - 1.4), (70, 72, 74), .8) for i in range(19)]
    elif kind == 'tuner': d.box((4, 2, 26, 5.6), (18, 20, 24)); d.text(5, 2.3, '86', d.font('Courier New Bold', 3), (255, 160, 60)); [d.ellipse((29 + i * 5.4, 1.8, 33.4 + i * 5.4, 6.2), (40, 40, 44), (190, 190, 186), .3) for i in range(3)]
    elif kind == 'router': [d.box((3 + i * 2.6, 2, 5 + i * 2.6, 4.4), (22, 22, 26), (110, 110, 108), .2) for i in range(16)]; [d.box((3 + i * 2.6, 6.8, 5 + i * 2.6, 9.4), (22, 22, 26), (110, 110, 108), .2) for i in range(16)]; [d.ellipse((3.7 + i * 2.6, 5.1, 4.5 + i * 2.6, 5.9), (90, 230, 110) if rng.random() < .7 else (236, 170, 60)) for i in range(16)]
    elif kind == 'audio': [(d.line((4 + i * 4, 2, 4 + i * 4, 10), (16, 16, 18), .7), d.box((2.8 + i * 4, v := 3 + rng.uniform(0, 4.6), 5.2 + i * 4, v + 1.8), (200, 196, 186), r=.3)) for i in range(11)]
    else: d.text(5, 3, 'РЕЗЕРВ', s, INK)
    return aged(d, .12, (110, 96, 76), .3)


def cabinet_front(seed):
    """One cabinet of the cable company: rows of cards with little levers and paper labels."""
    r = np.random.default_rng(seed); d = Pen(60, 220, (198, 200, 192), 4); s = d.font('Arial', 1.7); d.box((1, 1, 59, 219), None, (130, 134, 132), .6); v = 4
    while v < 208:
        h = float(r.choice((19, 19, 24, 9)))
        if v + h > 214: break
        if h == 9: [d.box((4 + i * 3.2, v + 1, 6 + i * 3.2, v + 7), (96, 100, 100)) for i in range(16)]
        elif r.random() < .16: d.box((3, v, 57, v + h - 1), (206, 208, 200), (140, 142, 140), .3); d.text(5, v + 2, 'РЕЗЕРВ', s, (90, 90, 90))
        else:
            n = int(r.choice((10, 14, 18))); w = 54 / n
            for i in range(n):
                u = 3 + i * w; d.box((u, v, u + w - .3, v + h - 3), (208, 208, 198) if r.random() > .06 else (226, 218, 170), (150, 152, 148), .25); d.ellipse((u + w * .3, v + 2, u + w * .3 + 1, v + 3), (90, 210, 100) if r.random() < .55 else (110, 60, 50)); d.line((u + w * .4, v + 5, u + w * .4, v + h - 6), (170, 172, 168), .3)
                if r.random() < .10: d.box((u, v + 6, u + w, v + 9), ((226, 200, 60), (190, 56, 50), (90, 130, 190))[r.integers(3)])
            d.box((3, v + h - 2.8, 57, v + h - 1), (66, 68, 72)); [d.box((3 + i * w + .4, v + h - 2.6, 3 + i * w + w - 1, v + h - 1.4), (206, 204, 192)) for i in range(n) if r.random() < .8]
        v += h
    return aged(d, .10, (150, 132, 98), .4)


def net_map():
    d = Pen(90, 70, (214, 210, 190)); [d.box((8 + i % 6 * 13, 10 + i // 6 * 14, 17 + i % 6 * 13, 19 + i // 6 * 14), (184, 178, 156), (140, 134, 116), .3) for i in range(24)]; q = [(12, 14), (12, 36), (38, 36), (38, 64), (64, 64), (64, 50), (82, 50)]; d.line(q, (170, 44, 40), 1.1); [d.ellipse((u - 1.6, v - 1.6, u + 1.6, v + 1.6), (40, 60, 130)) for u, v in q]; d.center(45, 1.4, 'СХЕМА СЕТИ', d.font('Arial Bold', 5), INK); return aged(d)


def box_label(text): d = Pen(44, 26, (166, 122, 78)); f = d.font('Arial Bold', 6); d.text(4, 4, text, f, (44, 34, 30)); d.text(4, 14, 'ВЕРХ', f, (150, 44, 36)); d.line((34, 22, 34, 10), (150, 44, 36), 1); d.line((31, 13, 34, 9, 37, 13), (150, 44, 36), 1); return aged(d, .1, (120, 84, 50))


def device(kind):
    d = Pen(44, 9 if kind == 'modem' else 16, (206, 200, 178) if kind != 'switch' else (32, 32, 34), 5)
    if kind == 'modem': d.box((3, 2, 30, 7), (188, 182, 160)); [d.ellipse((5 + i * 3, 4, 6 + i * 3, 5), (150, 40, 34)) for i in range(8)]
    elif kind == 'switch': [d.box((3 + i % 12 * 3.2, 3 + i // 12 * 5, 5.6 + i % 12 * 3.2, 6 + i // 12 * 5), (90, 92, 90)) for i in range(24)]
    else: d.box((20, 2, 41, 6), (150, 144, 124), (110, 104, 90), .3); d.box((20, 8, 41, 12), (188, 182, 158), (120, 114, 98), .3); d.box((3, 3, 14, 8), (60, 110, 150)); d.ellipse((4, 10, 7, 13), (100, 200, 110))
    return aged(d, .15, blur=.2)


def hospital_board():
    d = Pen(60, 100, (224, 218, 208)); d.box((0, 0, 60, 14), (150, 36, 48)); d.box((0, 94, 60, 100), (150, 36, 48)); d.center(30, 4, 'ИНФОРМАЦИЯ', d.font('Arial Bold', 6), (238, 226, 214)); s = d.font('Arial', 2.2)
    for i in range(6): u, v = 5 + i % 3 * 17.6, 19 + i // 3 * 36; d.box((u, v, u + 15, v + 32), (240, 236, 224), (176, 168, 158), .4); d.center(u + 7.5, v + 1.4, ('ПРАВИЛА', 'ГРАФИК', 'СПИСОК', 'ПАМЯТКА', 'ПРАВА', 'ОБЯЗАН.')[i], s, INK); [d.line((u + 2, v + 6 + j * 2.4, u + 13 - (j % 3) * 2, v + 6 + j * 2.4), (130, 126, 124), .4) for j in range(10)]
    return aged(d, .08)


def number(n): d = Pen(24, 14, (220, 214, 200)); d.box((.6, .6, 23.4, 13.4), None, (110, 104, 96), .5); d.center(12, 1.6, str(n), d.font('Arial Bold', 9), INK); return aged(d, .1)
def poster_86(): d = Pen(60, 84, (28, 40, 84)); d.center(30, 10, '86', d.font('Arial Black', 34), (236, 190, 70)); d.center(30, 56, 'ВАШ КАНАЛ', d.font('Arial Bold', 7), (236, 230, 214)); d.center(30, 67, 'в вашем городе', d.font('Arial', 5), (200, 200, 206)); return aged(d, .2)
def pale(): a = paint((214, 204, 184), 3, 2, 336, 240); a[:10] *= .86; a[-10:] *= .86; a[:, :10] *= .86; a[:, -10:] *= .86; return a
def portrait(hair, coat, name):
    d = Pen(44, 58, (120, 140, 156)); d.poly(((4, 46), (12, 36), (32, 36), (40, 46)), coat); d.box((17, 28, 27, 39), (196, 150, 122)); d.ellipse((13, 11, 31, 34), (212, 168, 138)); d.pie((11, 7, 33, 32), 180, 360, hair); d.box((0, 46, 44, 58), (226, 220, 204)); d.center(22, 49, name, d.font('Arial Bold', 4.6), INK); return aged(d, .15, blur=1.0)


def note(lines, color=(222, 206, 120), size=5):
    d = Pen(34, 34, color); f = d.font('Comic Sans MS', size); [d.text(3, 3 + i * size * 1.45, line, f, BLUE) for i, line in enumerate(lines)]; return aged(d, .08, blur=.2)


def tapes(n=14):
    d = Pen(n * 5, 26, (22, 20, 20)); f = d.font('Arial', 2)
    for i in range(n): c = ((40, 38, 40), (56, 54, 56), (96, 40, 36), (44, 58, 88))[rng.integers(4)]; d.box((i * 5 + .3, rng.uniform(.5, 3), i * 5 + 4.7, 26), c); d.box((i * 5 + 1, 8, i * 5 + 4, 21), (216, 208, 186)); [d.line((i * 5 + 1.6, 10 + j * 2.4, i * 5 + 3.4, 10 + j * 2.4), BLUE, .3) for j in range(4)]
    return aged(d, .1, blur=.3)


def papers(n=1): return form(('ЗАЯВЛЕНИЕ', 'ОТВЕТ НА ОТВЕТ', 'СПРАВКА О СПРАВКЕ', 'ПРИКАЗ')[n % 4], 9, n % 2 == 0, 3.0)
def electric(): d = Pen(30, 40, (120, 164, 152)); d.box((1, 1, 29, 39), None, (84, 124, 114), .8); d.poly(((15, 8), (6, 24), (24, 24)), (226, 196, 60)); d.line((15.6, 11, 13.4, 17, 16.6, 17, 14, 22), INK, 1); return aged(d, .1)
def panel_light(): d = Pen(40, 40, (252, 248, 236), 3); [d.line((0, i * 5, 40, i * 5), (226, 226, 218), .5) for i in range(8)]; [d.line((i * 5, 0, i * 5, 40), (226, 226, 218), .5) for i in range(8)]; return d.done()


def common():
    put('clock', clock()); put('keyboard', keyboard()); put('phone_keys', phone_keys()); put('panel', panel_light()); put('calendar', calendar()); [put(f'form{i}', papers(i)) for i in range(4)]


place('office'); common(); [put(f'binders{i}', binders()) for i in range(3)]; put('sheet_screen', sheet_screen()); put('no_smoking', forbidden(False)); put('no_phone', forbidden(True)); put('still_life', still_life()); put('landscape', landscape()); put('magazine', magazine()); put('org_chart', org_chart())
put('door_producers', plate('ПРОДЮСЕРЫ', 70, 'прием по записи')); put('door_accounts', plate('БУХГАЛТЕРИЯ', 76, 'перерыв')); put('door_archive', plate('АРХИВ', 60, 'ключ в бухгалтерии')); put('notice_queue', notice('ПОРЯДОК ПРИЕМА', ('Прием ведется в порядке очереди.', 'Очередь ведется в порядке записи.', 'Запись ведется на приеме.'), 78, 34)); put('notice_form', notice('ОБРАЗЕЦ', ('Образец заполнения', 'выдается после', 'заполнения'), 46, 44)); put('number', notice('ВАШ НОМЕР', ('86',), 58, 34, size=6)); put('note_call', note(('Позвонить', 'в архив!!', '(занято)')))
place('channel86'); common(); [put(f'screen_{n}', screen(n)) for n in ('bars', 'card', 'studio', 'weather', 'snow', 'text', 'scope', 'fish')]; [put(f'rack_{n}', rack(n)) for n in ('vtr', 'meters', 'buttons', 'patch', 'vent', 'blank', 'tuner', 'router', 'audio')]; [put(f'tapes{i}', tapes()) for i in range(3)]; put('poster', poster_86()); put('pale', pale())
put('host0', portrait((90, 60, 40), (60, 70, 100), 'НОВОСТИ')); put('host1', portrait((190, 150, 80), (150, 60, 60), 'ПОГОДА')); put('host2', portrait((60, 50, 46), (70, 90, 60), 'КЛЕВОЕ МЕСТО')); put('door_control', plate('АППАРАТНАЯ', 74, 'не входить, идет эфир')); put('schedule', notice('СЕТКА', ('18:00 Новости', '18:40 Погода', '19:00 Клевое место', '19:30 Концерт', '20:10 Концерт'), 56, 50)); put('note0', note(('Не трогать', 'левый', 'тумблер'))); put('note1', note(('19:00', 'РЫБА', 'не забыть'), (214, 180, 170))); put('note2', note(('Ключ у', 'дежурного')))
place('cable'); common(); [put(f'cabinet{i}', cabinet_front(i + 3)) for i in range(3)]; put('screen_card17', screen('card17')); put('screen_scope', screen('scope')); put('screen_text', screen('text')); [put(f'device_{n}', device(n)) for n in ('modem', 'switch', 'tower')]; put('net_map', net_map()); [put(f'box{i}', box_label(t)) for i, t in enumerate(('КАБЕЛЬ', 'РАЗНОЕ', 'НЕ НАШЕ'))]; put('tapes0', tapes()); put('binders0', binders())
put('door_hall', plate('ОБОРУДОВАНИЕ', 78, 'вход по журналу')); put('door_storage', plate('СКЛАД', 50)); put('notice_window', notice('АБОНЕНТАМ', ('Окно работает с 9 до 9.', 'Жалобы на сигнал', 'принимаются по сигналу.'), 64, 36)); put('note17', note(('17: ночь', 'оплачено', 'до конца'), size=5.4))
place('hospital'); common(); put('board', hospital_board()); [put(f'number{n}', number(n)) for n in (1, 2, 3, 4, 5, 6)]; put('electric', electric()); put('screen_fish', screen('fish')); put('notice_quiet', notice('ТИШИНА', ('Тихий час с 14 до 16.', 'Остальное время тоже.'), 64, 28)); put('door_doctor', plate('ВРАЧ', 50, 'на обходе')); put('chart', form('ЛИСТ НАБЛЮДЕНИЯ', 10, False, 3.0)); put('hands', notice('МОЙТЕ РУКИ', ('перед приемом,', 'после приема,', 'вместо приема'), 50, 46, (196, 214, 206)))



def cassettes(n=22, first=112):
    """Home tapes with the number of the show written by hand. One of them is older than the others."""
    d = Pen(n * 5, 38, (18, 18, 20), 5); f = d.font('Comic Sans MS', 3.1); g = d.font('Arial Bold', 1.9)
    for i in range(n):
        old = first + i == 127; x = i * 5; d.box((x + .2, .4, x + 4.8, 38), (48, 40, 36) if old else (30, 30, 33) if i % 5 else (52, 50, 54)); d.box((x + .9, 5, x + 4.1, 33), (206, 176, 112) if old else ((222, 216, 200), (214, 208, 196), (198, 206, 208))[i % 3])
        d.box((x + .9, 5, x + 4.1, 9), (150, 44, 36) if old else (60, 78, 128)); d.center(x + 2.5, 5.9, '86', g, (232, 226, 210)); [d.center(x + 2.5, 11 + j * 4.2, c, f, BLUE) for j, c in enumerate(str(first + i))]; [d.line((x + 1.5, 26 + j * 2, x + 3.5, 26 + j * 2), (120, 118, 130), .25) for j in range(3)]
    return aged(d, .08, blur=.25)


def egg_tray():
    """A cardboard tray for thirty eggs: the cheapest thing against echo."""
    y, x = np.mgrid[0:240, 0:240] / 40.0; v = np.cos(2 * np.pi * x) * np.cos(2 * np.pi * y); gy, gx = np.gradient(v); shade = 1 + (gy * 2.6 + gx * 1.2) + v * .16; edge = np.minimum(np.minimum(x, 6 - x), np.minimum(y, 6 - y)); return paint((126, 118, 104), 4, 4, 240, 240) * np.clip(shade * (1 - .35 * np.exp(-(edge / .12) ** 2)), .35, 1.5)[..., None]


def old_mirror():
    """What a dull mirror remembers of the room."""
    d = Pen(60, 68, (84, 82, 86)); d.box((0, 50, 60, 68), (70, 64, 60)); d.box((0, 8, 60, 11), (126, 128, 126)); d.box((34, 22, 54, 52), (150, 68, 36)); d.box((6, 26, 18, 56), (150, 122, 92)); d.box((21, 14, 28, 50), (190, 186, 176)); a = d.done(7)
    h, w = a.shape[:2]; y, x = np.mgrid[0:h, 0:w]; edge = np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y)); spots = np.clip(noise(h, w, 12) - 1.9 + 1.7 * np.exp(-(edge / 9) ** 2), 0, 1)[..., None]; return a * (1 - spots * .6) + np.array((40, 36, 32)) * spots * .6


def letters_86(): d = Pen(80, 90, (196, 150, 60)); d.box((2, 2, 78, 88), (30, 42, 86), (222, 184, 90), 1.6); d.center(40, 6, '86', d.font('Arial Black', 48), (232, 188, 76)); d.center(40, 70, 'НОВОСТНОЕ РАГУ', d.font('Arial Bold', 7.6), (226, 218, 198)); return aged(d, .32, (70, 56, 40))
def missing_cat(): d = Pen(42, 60, (218, 212, 194)); d.center(21, 4, 'ПРОПАЛ КОТ', d.font('Arial Bold', 5.6), INK); d.ellipse((12, 20, 30, 38), (70, 66, 64)); d.poly(((13, 25), (13, 15), (20, 21)), (70, 66, 64)); d.poly(((29, 25), (29, 15), (22, 21)), (70, 66, 64)); [d.ellipse((x, 26, x + 3, 29), (206, 196, 120)) for x in (15.5, 23.5)]; d.center(21, 42, 'Отзывается', d.font('Arial', 4), INK); d.center(21, 48, 'не всегда', d.font('Arial', 4), INK); return aged(d, .4)
def quiet_lamp(): d = Pen(64, 24, (120, 24, 20)); d.box((1, 1, 63, 23), None, (60, 14, 12), 1); d.center(32, 2.6, 'ТИХО!', d.font('Arial Bold', 9), (250, 226, 200)); d.center(32, 13.6, 'ИДЕТ СЪЕМКА', d.font('Arial Bold', 6), (250, 226, 200)); return d.done(.3)


place('studio'); common(); put('cassettes', cassettes()); put('egg_tray', egg_tray()); put('mirror', old_mirror()); put('letters_86', letters_86()); put('poster', poster_86()); put('pale', pale()); put('electric', electric()); put('quiet', quiet_lamp()); put('no_smoking', forbidden(False)); [put(f'tapes{i}', tapes()) for i in range(2)]; put('binders0', binders()); [put(f'box{i}', box_label(t)) for i, t in enumerate(('РЕКВИЗИТ', 'ПРОВОДА', 'НЕ НАШЕ'))]
for name, text, small in (('notary', 'НОТАРИУС', 'заверено'), ('storage', 'СКЛАД', 'ключ у нотариуса'), ('insurance', 'СТРАХОВАНИЕ', 'по записи'), ('shoes', 'РЕМОНТ ОБУВИ', 'ключ на складе'), ('wc', 'ТУАЛЕТ', 'ключ в страховании'), ('exit', 'ВЫХОД', '')): put('door_' + name, plate(text, 76, small))
put('for_rent', notice('СДАЕТСЯ', ('помещение', 'с историей', 'звонить вечером'), 60, 46)); put('cat', missing_cat()); put('slam', notice('АРЕНДАТОРАМ', ('дома Заводская, 12!', 'Просьба не хлопать', 'дверьми. Потолок.'), 62, 44)); put('schedule', notice('МОНТАЖ', ('Пн Новостное рагу', 'Вт Новостное рагу', 'Ср Новостное рагу', 'Чт Новостное рагу', 'Пт Новостное рагу'), 56, 50))
put('note_tape', note(('Отдать до 7!', 'до 7 ВЕЧЕРА', '(вечера)'), size=4.6)); put('note_makeup', note(('Пудра', 'кончилась.', 'Не ищите'), (214, 180, 170))); put('note_roof', note(('Течет.', 'Ведро', 'не убирать'), (190, 206, 190)))


def front_page(head, title, seed):
    """A page of the town newspaper: more advertisements than news."""
    q = np.random.default_rng(seed); d = Pen(60, 84, (206, 198, 176)); d.center(30, 2, head, d.font('Georgia Bold', 5.6), INK); d.line((3, 10, 57, 10), INK, .5); d.center(30, 11.4, title, d.font('Arial Bold', 4), INK); d.box((4, 19, 30, 38), (140, 134, 120)); d.poly(((4, 38), (12, 28), (19, 34), (25, 25), (30, 32), (30, 38)), (96, 92, 82))
    for x0, y0, n in ((33, 19, 10), (4, 41, 9), (33, 41, 9)): [d.line((x0, y0 + i * 2.1, x0 + 23 - q.uniform(0, 7) * (i % 4 == 3), y0 + i * 2.1), (112, 106, 96), .55) for i in range(n)]
    for i in range(4): x0, y0 = 4 + i % 2 * 27, 62 + i // 2 * 10.5; d.box((x0, y0, x0 + 25, y0 + 9), None, INK, .35); d.center(x0 + 12.5, y0 + 1.6, ('КУПЛЮ', 'ПРОДАМ', 'ГАРАЖ', 'ОТДАМ')[(i + seed) % 4], d.font('Arial Bold', 3.4), INK); d.line((x0 + 4, y0 + 6.6, x0 + 21, y0 + 6.6), (112, 106, 96), .5)
    return aged(d, .3, (156, 124, 76), blur=.3)


def volumes(n=11):
    """Newspapers of a year sewn together, a quarter in every volume."""
    d = Pen(n * 9, 44, (30, 24, 22), 4)
    for i in range(n): c = np.array(((92, 60, 46), (70, 76, 66), (62, 66, 92), (110, 88, 58))[rng.integers(4)]) * rng.uniform(.88, 1.1); d.box((i * 9 + .3, rng.uniform(.5, 2.2), i * 9 + 8.7, 44), c, c * .6, .3, .5); d.box((i * 9 + 1.6, 10, i * 9 + 7.4, 24), (214, 204, 178)); d.center(i * 9 + 4.5, 11.6, ('I', 'II', 'III', 'IV')[i % 4], d.font('Georgia Bold', 4.2), INK); d.center(i * 9 + 4.5, 18, 'кв.', d.font('Georgia', 3.2), INK); d.line((i * 9 + 1, 36, i * 9 + 8, 36), c * .6, .5)
    return aged(d, .14, blur=.3)


def crossed_note():
    """Half of the note about the bus stop did not go into print."""
    d = Pen(42, 60, (224, 218, 204)); f = d.font('Courier New Bold', 2.9); d.text(4, 4, 'Закрыта остановка', d.font('Courier New Bold', 3.6), INK); red = (170, 44, 40)
    for i, line in enumerate(('С понедельника закрыта', 'остановка «Поликлиника».', 'До ближайшей 1,5 км.', 'Жители писали в адми-', 'нистрацию четыре раза.', 'Ответ: вопрос решается.', 'Кем решается, не указано.', 'Приносим извинения.')): d.text(4, 13 + i * 4.6, line, f, INK); 2 < i < 7 and d.line((3.4, 14.8 + i * 4.6, 38.5, 14.4 + i * 4.6), red, .7)
    d.text(23, 52, 'в номер', d.font('Comic Sans MS', 4), red); return aged(d, .08, blur=.25)


place('newspaper'); common(); [put(f'volumes{i}', volumes()) for i in range(3)]; [put(f'page{i}', front_page('ГОРОДСКОЙ ЛИСТОК', t, i)) for i, t in enumerate(('Скамейки установят', 'Продается все', 'Мост еще стоит'))]; put('crossed', crossed_note()); put('door_archive', plate('АРХИВ', 60, 'руками не листать')); put('door_paper', plate('ГОРОДСКОЙ ЛИСТОК', 96, 'объявления до 16')); put('still_life', still_life()); put('net_map', org_chart()); put('binders0', binders(names=('ЗАКАЗЫ', 'РЕКЛАМА', 'ГАРАЖИ', 'СЧЕТА', 'ПИСЬМА', 'РАЗНОЕ', 'СНЯТО'))); put('box0', box_label('СНЯТО')); put('sheet_screen', sheet_screen())
put('notice_price', notice('ОБЪЯВЛЕНИЯ', ('Продажа: 40 за строку.', 'Покупка: 40 за строку.', 'Новости: бесплатно,', 'если останется место.'), 64, 44)); put('note_nina', note(('скрепки!!', 'остановка', 'позвонить А.'))); put('note_editor', note(('Гараж', 'оплачен.', 'Остановка нет'), (214, 180, 170), 4.4))



def books(n=22):
    """Old books, most of them read once."""
    d = Pen(n * 4, 30, (24, 18, 16), 4); u = 0
    while u < n * 4 - 2: w = rng.uniform(2.4, 4.8); c = np.array(((92, 46, 38), (60, 66, 52), (52, 54, 78), (116, 92, 58), (70, 56, 46))[rng.integers(5)]) * rng.uniform(.8, 1.15); d.box((u + .15, rng.uniform(.5, 5), u + w - .15, 30), c, c * .55, .3, .5); [d.line((u + .6, v, u + w - .6, v), (186, 156, 96), .35) for v in (9, 11, 24)]; u += w
    return aged(d, .16, blur=.3)


def handwriting(lines, seed):
    """A sheet of the old man: a fountain pen, the lines go down to the right."""
    q = np.random.default_rng(seed); d = Pen(42, 60, (218, 208, 180)); f = d.font('Bradley Hand Bold', 4.0); [d.text(4, 5 + i * 5.2 + q.uniform(-.4, .4), line, f, (36, 40, 86)) for i, line in enumerate(lines)]; return aged(d, .3, (150, 112, 70), blur=.2)


place('lawyer'); common(); [put(f'binders{i}', binders(colors=((66, 78, 66), (66, 78, 66), (118, 86, 54), (74, 70, 78)), names=('ИСКИ', 'ОТКАЗЫ', 'СРОКИ', 'АРЕНДА', 'ТРУД', 'ОТВЕТЫ', 'РАЗНОЕ', 'ЖДЕМ'))) for i in range(3)]; put('door_lawyer', plate('ЮРИСТ', 50, 'по записи')); put('diploma', form('ДИПЛОМ', 5, True, 5)); put('landscape', landscape()); put('box0', box_label('ЗАКРЫТО')); put('box1', box_label('ЖДЕМ'))
put('notice_price', notice('КОНСУЛЬТАЦИЯ', ('Вопрос: бесплатно.', 'Ответ: по тарифу.', 'Надежда не входит', 'в стоимость услуг.'), 64, 44)); put('note_lawyer', note(('Срок ответа', '10 дней', '(рабочих!)')))
place('study'); common(); [put(f'books{i}', books()) for i in range(3)]; put('landscape', landscape()); put('still_life', still_life()); put('thanks', notice('БЛАГОДАРНОСТЬ', ('Городская библиотека', 'И. С. Орлову', 'за читальный зал'), 60, 42, (226, 216, 186))); put('page0', front_page('ГОРОДСКОЙ ЛИСТОК', 'Фонтан открыт', 7))
put('hand0', handwriting(('В третий раз.', 'Ленточка новая.', '', 'Если пригодится,', 'не обязательно', 'целиком.'), 1)); put('hand1', handwriting(('В среду', 'была среда.', 'В следующую', 'среду не будет', 'среды.'), 2)); put('hand2', handwriting(('Две правды', 'и одна ложь.', '', 'Коллектив', 'единое целое'), 3))


def chair_back(text): d = Pen(62, 20, (30, 29, 31), 5); d.center(31, 6, text, d.font('Arial Bold', 7), (196, 190, 176)); return aged(d, .16, (96, 88, 76))


def plate_dark(text): d = Pen(44, 11, (36, 36, 40), 5); d.center(22, 2.2, text, d.font('Arial Bold', 5.4), (206, 200, 184)); return aged(d, .14, (96, 88, 76))


def flat_sun():
    """A piece of scenery from a morning show nobody remembers."""
    d = Pen(120, 100, (120, 160, 178), 4); d.poly(((0, 74), (30, 62), (62, 72), (92, 60), (120, 70), (120, 100), (0, 100)), (104, 134, 82)); d.ellipse((36, 18, 84, 66), (226, 178, 74))
    for i in range(14): a = i * 2 * np.pi / 14; d.line((60 + 28 * np.cos(a), 42 + 28 * np.sin(a), 60 + 37 * np.cos(a), 42 + 37 * np.sin(a)), (226, 178, 74), 3)
    [d.ellipse((u - 2.6, 36, u + 2.6, 42), (60, 44, 34)) for u in (52, 68)]; d.line([(50 + i * 2, 50 + 5 * np.sin(i / 10 * np.pi)) for i in range(11)], (60, 44, 34), 1.8); d.center(60, 80, 'ДОБРОЕ УТРО', d.font('Arial Black', 11), (236, 228, 206)); return aged(d, .4, (110, 92, 66))


def exit_green(): d = Pen(46, 16, (30, 120, 74)); d.center(23, 3.2, 'ВЫХОД', d.font('Arial Bold', 8), (222, 246, 226)); return d.done(.3)


# The big things of the studio come last: the brushes of the sheets above stay as they were.
place('studio'); [put(f'screen_{n}', screen(n)) for n in ('studio', 'bars', 'card', 'snow')]; put('chair_director', chair_back('РЕЖИССЕР')); put('chair_producer', chair_back('ПРОДЮСЕР')); put('flat_sun', flat_sun()); put('exit_green', exit_green())
put('note_crane', note(('Кран списан.', 'Не поднимать,', 'не уронить'), (206, 206, 160))); [put(f'city{i}', plate_dark(t)) for i, t in enumerate(('МОСКВА', 'ЛОНДОН', 'У НАС'))]; put('note_seat', note(('Место гостя.', 'Не занимать', '(гостей нет)'), size=4.6))


def pack(prints, size):
    """Rows of pictures, the tall ones first. Every picture has a border of its own edge color, so nothing leaks in from the neighbour."""
    out = np.zeros((size, size, 3), 'uint8'); where = {}; u = v = row = 0; pad = 4
    for name, a in sorted(prints.items(), key=lambda q: -q[1].shape[0]):
        h, w = a.shape[:2]
        if u + w + 2 * pad > size: u, v, row = 0, v + row, 0
        if v + h + 2 * pad > size: return None
        out[v:v + h + 2 * pad, u:u + w + 2 * pad] = np.pad(a, ((pad, pad), (pad, pad), (0, 0)), 'edge'); where[name] = [round(q / size, 5) for q in (u + pad + .5, v + pad + .5, w - 1, h - 1)]; u += w + 2 * pad; row = max(row, h + 2 * pad)
    return out, where


for name, all_ in sheets.items():
    size = next(s for s in (1024, 1280, 1536, 1792, 2048, 2560) if pack(all_, s)); out, where = pack(all_, size); print(name, len(all_), 'prints', size); Image.fromarray(out).quantize(256, Image.MEDIANCUT, dither=Image.FLOYDSTEINBERG).save(f'{ASSETS}/{name}/prints.png', optimize=True); open(f'{TOOLS}/prints_{name}.json', 'w').write(json.dumps(where) + '\n')
