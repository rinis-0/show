"""Paint the textures of the first episode: the fair, the houses in the photos and the newspaper.
Usage: python episode_textures.py ../../game/assets/textures
The newspaper uses the Georgia font of macOS.
"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from surface import Brush

b = Brush(86, sys.argv[1]); save, paint, noise, rng = b.save, b.paint, b.noise, b.rng


def awning(color):
    a = b.weave((206, 196, 172), 4, 64, depth=.07); a[:, :128] = b.weave(color, 4, 64, depth=.07)[:, :128]; return b.stains(a, (120, 100, 78), .25, 90, 14)


def facade(wall, frame, brick=False, h=768, w=512):
    """One floor and one window: the tile is 3 x 2 meters or so."""
    k = 8; y, x = np.mgrid[0:h, 0:w] / k; a = paint(wall, 6, 5, h, w) * b.relief(noise(h, w, 6), .045); wall = np.array(wall, float)
    if brick:
        row = (y // 3).astype(int); move = (x + (row % 2) * 4) % 64; tone = rng.normal(0, .09, (33, 8)); a *= (1 + tone[row, (move // 8).astype(int)])[..., None]
        seam = np.maximum(np.exp(-((y % 3) / .32) ** 2), np.exp(-((move % 8) / .32) ** 2))[..., None] * .55; a = a * (1 - seam) + np.array((148, 136, 122)) * seam
    a *= (1 - .45 * np.exp(-(y / 1.3) ** 2) - .3 * np.exp(-(x / .5) ** 2) * (not brick))[..., None]                 # the seam between the panels
    box = lambda x0, y0, x1, y1: (x >= x0) & (x < x1) & (y >= y0) & (y < y1)
    drip = np.clip(noise(h, w, 260, 9) * .5 + .35, 0, 1) * box(12, 73, 52, 96) * np.clip((96 - y) / 23, 0, 1); a *= (1 - drip * .32)[..., None]      # dirt under the sill
    wood = np.array(frame, float) * (1 + noise(h, w, 50, 2) * .03)[..., None]; m = box(14, 24, 50, 70); a[m] = wood[m]
    glass = np.array((50, 58, 70)) * (1.1 + .4 * np.clip((60 - y) / 34, 0, 1) + noise(h, w, 120) * .10)[..., None]; glass += (np.exp(-(((x - y * .5) % 30 - 12) / 2.6) ** 2) * 20)[..., None]
    cloth = np.array((150, 142, 124)) * (.68 + .2 * np.sin(x * 3.4 + np.sin(y * .15)))[..., None]; m = box(33, 27, 41, 67); glass[m] = cloth[m]
    for x0, x1 in ((17, 31), (33, 47)):
        m = box(x0, 27, x1, 67); edge = np.minimum(np.minimum(x - x0, x1 - x), np.minimum(y - 27, 67 - y)); a[m] = (glass * (1 - .5 * np.exp(-np.clip(edge, 0, None) / .8))[..., None])[m]
    a[box(17, 27, 47, 31)] *= .7; m = box(12, 70, 52, 72); a[m] = wood[m] * .9; a[box(12, 72, 52, 73.4)] *= .6; return a


def newspaper():
    k = 4; w, h = 300 * k, 210 * k; im = Image.new('RGB', (w, h), (206, 200, 182)); d = ImageDraw.Draw(im); ink = (44, 42, 42)
    font = lambda s, b='Georgia Bold': ImageFont.truetype(f'/System/Library/Fonts/Supplemental/{b}.ttf', s * k)
    def column(x, y0, y1, width):
        y = y0
        while y < y1:                                                               # lines of small words
            at, end = x, x + width * (rng.uniform(.4, .8) if rng.random() < .16 else 1)
            while at < end: n = rng.uniform(2, 9) * k; d.line((at, y, min(at + n, end), y), fill=(104, 100, 94), width=round(1.3 * k)); at += n + 1.2 * k
            y += 3 * k
    def center(x, y, text, f): d.text((x - d.textlength(text, f) / 2, y), text, ink, f)
    left, right = 75 * k, 225 * k                                                   # the back page is on the left, the front page on the right
    center(right, 6 * k, 'ГОРОДСКОЙ ВЕСТНИК', font(11)); d.line((158 * k, 24 * k, 292 * k, 24 * k), fill=ink, width=k)
    center(right, 28 * k, 'КАБАЧОК', font(22)); center(right, 53 * k, 'ПОБЕДИЛ ТЫКВУ', font(13))
    d.rectangle((160 * k, 74 * k, 226 * k, 122 * k), fill=(118, 114, 106)); d.ellipse((168 * k, 86 * k, 218 * k, 108 * k), fill=(186, 182, 168)); d.rectangle((214 * k, 92 * k, 222 * k, 98 * k), fill=(70, 68, 64))
    column(232 * k, 76 * k, 200 * k, 58 * k); column(160 * k, 128 * k, 200 * k, 66 * k)
    center(left, 8 * k, 'ОБЪЯВЛЕНИЯ', font(12))
    for i in range(3):
        for j in range(4): x, y = (9 + i * 46) * k, (28 + j * 44) * k; d.rectangle((x, y, x + 42 * k, y + 39 * k), outline=(120, 116, 108), width=k); d.rectangle((x + 5 * k, y + 5 * k, x + 30 * k, y + 9 * k), fill=ink); column(x + 5 * k, y + 14 * k, y + 36 * k, 32 * k)
    a = np.asarray(im, float) + (noise(h, w, 160) * 5 + noise(h, w, 2) * 2.5)[..., None]; x = np.arange(w) / k; y = np.arange(h) / k
    a *= (1 - .15 * np.exp(-((x - 150) / 3) ** 2))[None, :, None] * (1 - .08 * np.exp(-((y - 105) / 1.2) ** 2))[:, None, None]; return b.stains(a, (176, 154, 110), .4, 260)


y, x = np.mgrid[0:256, 0:256]
z = paint((74, 92, 54), 7, 3); spots = noise(256, 256, 16, 6); z += (np.clip(spots - .7, 0, 1) * 26 + np.clip(np.sin(x / 256 * 2 * np.pi * 6), 0, 1) ** 3 * 12)[..., None]; save('zucchini', z)
rib = np.abs(np.sin(np.pi * x / 32)); save('pumpkin', paint((204, 112, 40), 8, 4) * (.62 + .44 * rib ** .6 + noise(256, 256, 60, 3) * .025)[..., None])
save('awning_red', awning((150, 48, 42))); save('awning_blue', awning((58, 84, 118)))
save('facade_panel', facade((150, 148, 140), (188, 184, 172))); save('facade_yellow', facade((176, 152, 104), (206, 200, 186)))
save('facade_brick', facade((132, 84, 68), (190, 186, 174), True))
g = paint((92, 90, 84), 10, 6, 512, 512) * b.relief(noise(512, 512, 4), .09); stones = noise(512, 512, 5); g[stones > 1.7] *= 1.22; g[stones < -1.8] *= .72
save('asphalt', b.stains(g * (1 - b.cracks(512, 512, 150, .025) * .6)[..., None], (62, 60, 58), .4, 100))
save('newspaper', newspaper())
