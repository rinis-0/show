"""Paint all low resolution textures for the studio test frame."""
import sys, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops
OUT = sys.argv[1]
random.seed(4); np.random.seed(4)

def noise(img, amt, cell=1):
    w, h = img.size
    n = np.random.normal(0, amt, (h // cell + 1, w // cell + 1, 1)).repeat(cell, 0).repeat(cell, 1)[:h, :w]
    return Image.fromarray(np.clip(np.asarray(img, float) + n, 0, 255).astype('uint8'))

# Face: texture covers 0.24 x 0.24 m, chin at the bottom
S = 1024; M = S / .24
def P(x, z): return (S / 2 + x * M, S - z * M)
face = Image.new('RGB', (S, S), (196, 150, 122))
def soft(pts, col, a, blur, mirror=True):
    global face
    for s in ((1, -1) if mirror else (1,)):
        m = Image.new('L', (S, S), 0)
        ImageDraw.Draw(m).polygon([P(x * s, z) for x, z in pts], fill=int(255 * a))
        face.paste(Image.new('RGB', (S, S), col), (0, 0), m.filter(ImageFilter.GaussianBlur(blur)))
def ell(cx, cz, rx, rz, n=28):
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    return [(cx + rx * np.cos(a), cz + rz * np.sin(a)) for a in t]
soft(ell(0, .17, .05, .022), (214, 170, 140), .6, 40, False)
soft(ell(.045, .098, .016, .012), (208, 150, 122), .7, 25)
soft([(.05, .10), (.13, .13), (.13, 0), (.03, .0), (.047, .05)], (140, 98, 80), .6, 32)
soft([(.028, .085), (.052, .092), (.045, .05), (.036, .045)], (158, 112, 92), .55, 18)
soft(ell(0, .03, .05, .026), (150, 118, 104), .5, 28, False)       # shaved beard area
soft(ell(0, .024, .014, .009), (196, 148, 122), .6, 14, False)
soft(ell(.031, .127, .02, .011), (128, 84, 70), .7, 14)             # eye sockets
soft([(.007, .135), (.016, .135), (.013, .10), (.010, .092)], (142, 98, 80), .6, 9)
soft([(-.004, .14), (.004, .14), (.005, .086), (-.005, .086)], (222, 178, 148), .7, 8, False)
soft(ell(.031, .110, .014, .003), (138, 94, 84), .55, 8)            # eye bags
soft([(.015, .084), (.018, .084), (.032, .062), (.028, .06)], (140, 96, 80), .55, 8)
soft(ell(0, .0755, .015, .004), (120, 76, 64), .8, 7, False)
soft(ell(.0075, .0765, .004, .0022), (58, 32, 28), .95, 4)
soft(ell(.0145, .082, .004, .006), (150, 100, 82), .6, 5)
# eyes, slightly tired upper lid
soft([(.0165, .1205), (.023, .1258), (.032, .1272), (.041, .1245), (.0465, .1200), (.038, .1165), (.026, .1160)], (196, 188, 180), 1, 2)
soft(ell(.0312, .1218, .0062, .0060), (74, 58, 44), 1, 1.5)
soft(ell(.0312, .1218, .0030, .0032), (16, 12, 12), 1, 1)
soft([(.0165, .1258), (.032, .1285), (.0465, .1255), (.0465, .1225), (.032, .1243), (.0165, .1225)], (92, 58, 50), .85, 2)
soft([(.0155, .1200), (.023, .1248), (.032, .1262), (.041, .1238), (.0480, .1190), (.041, .1222), (.032, .1240), (.023, .1228)], (30, 18, 18), 1, 1.2)
soft([(.018, .1186), (.027, .1158), (.038, .1162), (.046, .1192), (.038, .1150), (.027, .1146)], (110, 70, 62), .8, 2)
for s in (1, -1): soft(ell(.0312 * s - .0022, .1240, .0013, .0013), (240, 238, 232), 1, .8, False)
# brows, the inner ends raised a little for a worried look
soft([(.013, .1385), (.016, .1455), (.032, .1452), (.050, .1385), (.053, .1345), (.034, .1405), (.018, .1395)], (44, 29, 25), .95, 3)
# mouth
soft([(0, .0590), (.005, .0606), (.024, .0535), (.012, .0525), (0, .0530)], (150, 88, 80), .9, 3)
soft([(0, .0530), (.022, .0535), (.012, .0462), (0, .0452)], (178, 112, 100), .85, 4)
soft([(0, .0527), (.012, .0538), (.026, .0526), (.027, .0540), (.012, .0552), (0, .0540)], (66, 34, 34), .95, 1.8)
soft(ell(0, .0415, .013, .0025), (134, 92, 78), .7, 6, False)
soft([(-.12, .24), (.12, .24), (.12, .197), (-.12, .197)], (120, 82, 66), .7, 14, False)
f = noise(face.resize((144, 144), Image.LANCZOS), 2.6)
f.quantize(80, dither=Image.Dither.FLOYDSTEINBERG).convert('RGB').save(f'{OUT}/face.png')
noise(Image.new('RGB', (32, 32), (172, 126, 102)), 4).save(f'{OUT}/skin.png')

# Hair strands (v runs from the crown to the tips)
h = Image.new('RGB', (128, 64), (40, 27, 22)); d = ImageDraw.Draw(h)
for _ in range(420):
    x = random.randrange(-6, 134); y = random.randrange(-20, 60); l = random.randrange(10, 40)
    k = random.choice([.55, .75, 1, 1.3, 1.6, 1.95]); c = tuple(int(v * k) for v in (42, 28, 22))
    d.line([(x, y), (x + random.randrange(-4, 5), y + l)], fill=c)
h.filter(ImageFilter.GaussianBlur(.45)).save(f'{OUT}/hair.png')

def cloth(name, col, amt, size=64):
    im = noise(noise(Image.new('RGB', (size, size), col), amt, 8).filter(ImageFilter.GaussianBlur(3)), amt * .55)
    im.save(f'{OUT}/{name}.png')
cloth('suit', (33, 38, 62), 5); cloth('lapel', (40, 46, 73), 5)
cloth('shirt', (196, 196, 202), 5); cloth('tie_base', (38, 62, 116), 5)
cloth('wall', (150, 142, 132), 7); cloth('desk', (92, 70, 54), 7); cloth('metal', (44, 45, 50), 5)
t = Image.open(f'{OUT}/tie_base.png'); d = ImageDraw.Draw(t)
for i in range(-64, 64, 16):
    d.line([(i, 64), (i + 64, 0)], fill=(66, 94, 150), width=3)
t.save(f'{OUT}/tie.png')

# Night city seen through the studio window
W, H = 224, 256
g = np.zeros((H, W, 3)); a = np.linspace(0, 1, H)[:, None]
for c, (p, q) in enumerate(((20, 58), (24, 50), (58, 92))): g[..., c] = p + (q - p) * a
city = Image.fromarray(g.astype('uint8')); d = ImageDraw.Draw(city); x = -6
for layer, (base, tone) in enumerate((((60, 120), (32, 32, 60)), ((100, 170), (18, 19, 36)))):
    x = -8
    while x < W:
        w = random.randrange(26, 46); top = random.randrange(*base)
        d.rectangle([x, top, x + w, 206], fill=tone)
        if random.random() < .5: d.rectangle([x + 6, top - 9, x + w - 6, top], fill=tone)
        for yy in range(top + 6, 200, 8):
            for xx in range(x + 4, x + w - 4, 6):
                if random.random() < (.28 if layer == 0 else .42):
                    d.rectangle([xx, yy, xx + 2, yy + 3], fill=random.choice([(228, 178, 104), (198, 146, 84), (236, 206, 150), (120, 104, 104)]))
        x += w + random.randrange(0, 5)
wat = city.crop((0, 156, W, 206)).transpose(Image.FLIP_TOP_BOTTOM).filter(ImageFilter.GaussianBlur((1, 5)))
city.paste(Image.blend(wat, Image.new('RGB', wat.size, (32, 34, 66)), .5), (0, 206))
city.save(f'{OUT}/city.png')

# Show panel
W, H = 384, 288
g = np.zeros((H * 2, W * 2, 3)); yy, xx = np.mgrid[0:H * 2, 0:W * 2]
r = np.clip(1 - np.hypot((xx - 420) / 620, (yy - 240) / 460), 0, 1)[..., None]
g = np.array([22, 34, 92]) + r * np.array([26, 46, 92])
pn = Image.fromarray(g.astype('uint8'))
fnt = ImageFont.truetype('/usr/share/fonts/truetype/freefont/FreeSansBoldOblique.ttf', 92)
lay = Image.new('RGBA', pn.size, 0); d = ImageDraw.Draw(lay)
d.text((236, 130), 'Вечерний', font=fnt, fill=(214, 218, 232, 255)); d.text((360, 224), 'город', font=fnt, fill=(214, 218, 232, 255))
t = np.linspace(0, 1, 40)
top = [(300 + 400 * k, 372 - 50 * k ** 1.8) for k in t]; bot = [(300 + 400 * k, 372 - 50 * k ** 1.8 + 20 * (1 - k)) for k in t[::-1]]
d.polygon(top + bot, fill=(226, 176, 58, 255))
pn.paste(lay, (0, 0), lay)
noise(pn.resize((W, H), Image.LANCZOS), 2).save(f'{OUT}/panel.png')

pp = Image.new('RGB', (64, 88), (206, 202, 192)); d = ImageDraw.Draw(pp)
for y in range(10, 80, 5): d.line([(7, y), (random.randrange(36, 57), y)], fill=(110, 108, 112))
pp.save(f'{OUT}/paper.png')
