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

noise(Image.new('RGB', (32, 32), (186, 138, 112)), 4).save(f'{OUT}/skin.png')

e = Image.new('RGB', (128, 128), (190, 134, 112)); d = ImageDraw.Draw(e)
d.ellipse([26, 26, 102, 102], fill=(150, 92, 78)); d.ellipse([40, 44, 84, 88], fill=(96, 54, 48)); d.arc([14, 14, 114, 114], 0, 360, fill=(208, 152, 128), width=8)
noise(e.filter(ImageFilter.GaussianBlur(5)).resize((32, 32), Image.LANCZOS), 2).save(f'{OUT}/ear.png')

# Hair strands (v runs from the crown to the tips)
h = Image.new('RGB', (128, 64), (40, 27, 22)); d = ImageDraw.Draw(h)
for _ in range(420):
    x = random.randrange(-6, 134); y = random.randrange(-20, 60); l = random.randrange(10, 40)
    k = random.choice([.55, .75, 1, 1.3, 1.6, 1.95]); c = tuple(int(v * k) for v in (46, 31, 24))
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
