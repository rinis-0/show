"""Paint the textures of the first episode: the fair, the houses in the photos and the newspaper.
Usage: python episode_textures.py ../../game/assets/textures
The newspaper uses the Georgia font of macOS.
"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

OUT = sys.argv[1]
rng = np.random.default_rng(86)


def soft(h, w, cells):
    g = Image.fromarray(rng.normal(size=(cells, cells)).astype('float32')).resize((w, h), Image.BICUBIC); return np.asarray(g)


def paint(color, wide, fine, h=64, w=64):
    return np.array(color, float) + (soft(h, w, 5) * wide + rng.normal(0, fine, (h, w)))[..., None]


def save(name, a): Image.fromarray(np.clip(a, 0, 255).astype('uint8')).save(f'{OUT}/{name}.png')


def awning(color):
    a = paint((206, 196, 172), 5, 3); a[:, :32] = paint(color, 5, 3)[:, :32]; return a


def facade(wall, frame, h=96, w=64):
    """One floor and one window: the tile is 3 x 2 meters or so."""
    a = paint(wall, 6, 4, h, w); a[:3] *= .8                                       # the seam between the panels
    a[24:70, 14:50] = np.array(frame, float); glass = paint((58, 66, 78), 9, 3, h, w)
    for x0, x1 in ((17, 31), (33, 47)): a[27:67, x0:x1] = glass[27:67, x0:x1]
    a[27:34, 17:47] *= .7; a[36:64, 34:40] += 26                                    # shade and a curtain
    a[70:73, 12:52] *= .75; a[73:90, 14:50] -= (np.linspace(16, 0, 17)[:, None] * (rng.random(36) > .4))[..., None]   # dirt under the sill
    return a


def newspaper():
    k = 2; w, h = 300 * k, 210 * k; im = Image.new('RGB', (w, h), (206, 200, 182)); d = ImageDraw.Draw(im); ink = (44, 42, 42)
    font = lambda s, b='Georgia Bold': ImageFont.truetype(f'/System/Library/Fonts/Supplemental/{b}.ttf', s * k)
    def column(x, y0, y1, width):
        y = y0
        while y < y1:
            d.line((x, y, x + width * (rng.uniform(.4, .8) if rng.random() < .16 else 1), y), fill=(112, 108, 102), width=k); y += 3 * k
    def center(x, y, text, f): d.text((x - d.textlength(text, f) / 2, y), text, ink, f)
    left, right = 75 * k, 225 * k                                                   # the back page is on the left, the front page on the right
    center(right, 6 * k, 'ГОРОДСКОЙ ВЕСТНИК', font(11)); d.line((158 * k, 24 * k, 292 * k, 24 * k), fill=ink, width=k)
    center(right, 28 * k, 'КАБАЧОК', font(22)); center(right, 53 * k, 'ПОБЕДИЛ ТЫКВУ', font(13))
    d.rectangle((160 * k, 74 * k, 226 * k, 122 * k), fill=(118, 114, 106)); d.ellipse((168 * k, 86 * k, 218 * k, 108 * k), fill=(186, 182, 168)); d.rectangle((214 * k, 92 * k, 222 * k, 98 * k), fill=(70, 68, 64))
    column(232 * k, 76 * k, 200 * k, 58 * k); column(160 * k, 128 * k, 200 * k, 66 * k)
    center(left, 8 * k, 'ОБЪЯВЛЕНИЯ', font(12))
    for i in range(3):
        for j in range(4): x, y = (9 + i * 46) * k, (28 + j * 44) * k; d.rectangle((x, y, x + 42 * k, y + 39 * k), outline=(120, 116, 108), width=k); d.rectangle((x + 5 * k, y + 5 * k, x + 30 * k, y + 9 * k), fill=ink); column(x + 5 * k, y + 14 * k, y + 36 * k, 32 * k)
    a = np.asarray(im.resize((300, 210), Image.LANCZOS), float) + (soft(210, 300, 9) * 5 + rng.normal(0, 3, (210, 300)))[..., None]
    a[:, 146:154] *= .86; a[104:106] *= .93; return a


z = paint((74, 92, 54), 7, 4); z[rng.random((64, 64)) > .9] += 22; z[:, ::11] += 9; save('zucchini', z)
p = paint((196, 108, 38), 8, 5); p[:, ::8] *= .7; p[:, 1::8] *= .88; save('pumpkin', p)
save('awning_red', awning((150, 48, 42))); save('awning_blue', awning((58, 84, 118)))
save('facade_panel', facade((150, 148, 140), (188, 184, 172))); save('facade_yellow', facade((176, 152, 104), (206, 200, 186)))
save('facade_brick', facade((132, 84, 68), (190, 186, 174)))
g = paint((92, 90, 84), 12, 7); save('asphalt', g)
save('newspaper', newspaper())
