"""Paint the small tiling textures for rooms. Usage: python room_textures.py ../../game/assets/textures"""
import sys
import numpy as np
from PIL import Image, ImageDraw
OUT = sys.argv[1]; rng = np.random.default_rng(7)

def cloud(size, cells):
    """Tiling soft noise around zero."""
    g = rng.normal(size=(cells, cells)); g = np.pad(g, ((0, 1), (0, 1)), mode='wrap')
    t = np.linspace(0, cells, size, endpoint=False); i = t.astype(int); f = t - i; f = f * f * (3 - 2 * f)
    a = g[np.ix_(i, i)] * (1 - f) + g[np.ix_(i, i + 1)] * f; b = g[np.ix_(i + 1, i)] * (1 - f) + g[np.ix_(i + 1, i + 1)] * f
    return a * (1 - f[:, None]) + b * f[:, None]

def paint(color, soft, fine, size=64):
    n = cloud(size, 4) * soft + cloud(size, 11) * soft * .5 + rng.normal(0, fine, (size, size))
    return np.array(color, float) + n[..., None]

def save(name, a): Image.fromarray(np.clip(a, 0, 255).astype('uint8')).save(f'{OUT}/{name}.png')

save('plaster', paint((168, 160, 142), 5, 2.5))
save('paint_green', paint((74, 94, 88), 4, 2.5))
save('concrete', paint((112, 110, 108), 7, 4))
save('metal_dark', paint((50, 52, 58), 3, 2))
save('lamp', paint((250, 244, 224), 1, 1, 16))
f = paint((116, 98, 78), 5, 3)               # old linoleum tiles
f[:32, :32] *= .84; f[32:, 32:] *= .84; f[::32] *= .72; f[:, ::32] *= .72
save('linoleum', f)
w = paint((122, 88, 58), 4, 2)               # planks
w += (np.sin(np.arange(64) * .8 + cloud(64, 3) * 3) * 6)[..., None]; w[:, ::16] *= .55
save('planks', w)
s = paint((222, 214, 190), 3, 2)[:, :46]     # typed script page, matches the 0.21 x 0.3 m sheet
s[5:7, 12:34] *= .35
for y in range(12, 58, 3):
    if y % 15: s[y, 5:rng.integers(24, 42)] *= .5
save('script_page', s)

# --- Simple base textures for the rented studio. Final art replaces the PNG files, names stay the same.
save('set_beige', paint((176, 164, 142), 4, 2))
save('set_blue', paint((40, 62, 138), 3, 2))
save('varnish', paint((104, 66, 42), 3, 2) + (np.sin(np.arange(64) * .55 + cloud(64, 4) * 4) * 5)[..., None])
save('plywood', paint((172, 140, 98), 4, 2) + (np.sin(np.arange(64)[:, None] * .4 + cloud(64, 3) * 4) * 4)[..., None])
save('cardboard', paint((150, 116, 78), 3, 3))
save('fabric', paint((104, 74, 60), 4, 5))
save('suit', paint((44, 50, 72), 2, 3))
save('carpet', paint((58, 56, 62), 4, 5))
save('paper', paint((222, 214, 190), 3, 2))
save('skin', paint((196, 150, 122), 2, 1))
save('leaf', paint((62, 88, 50), 12, 8))
save('rust', paint((128, 80, 60), 9, 4))
t = paint((138, 130, 118), 4, 3)             # speckled stone floor of old public buildings
chips = rng.random((64, 64)); t[chips > .93] *= 1.22; t[chips < .08] *= .66
save('terrazzo', t)
h = 192                                      # one tile is the whole 3 m wall: skirting, oil paint, whitewash
wall = paint((178, 172, 156), 5, 2.5, h); up = (h - np.arange(h)) * 3 / h
wall[up < 1.4] = paint((92, 116, 104), 4, 2.5, h)[up < 1.4]
wall[(up >= 1.36) & (up < 1.4)] *= .62; wall[up < .1] = paint((84, 58, 42), 3, 2, h)[up < .1]
wall[up > 2.5] *= (1 - np.clip(cloud(h, 5), 0, 1) * .14)[up > 2.5][..., None]
save('wall_paint', wall)

# --- The curtain set. One curtain tile is one fold: light on the ridge, dark in the valley.
fold = .2 + .8 * (.5 + .5 * np.cos(np.arange(64) / 64 * 2 * np.pi)) ** .8
save('curtain', paint((186, 74, 20), 4, 3) * fold[None, :, None])
save('curtain_odd', paint((150, 50, 22), 4, 3) * fold[None, :, None])  # bought later, in another shop
save('armchair', paint((146, 120, 90), 5, 4))

# --- The host and his desk.
save('host_suit', paint((46, 34, 70), 3, 1.5))
save('host_lapel', paint((54, 41, 80), 3, 1.5))
save('host_tie', paint((26, 58, 132), 3, 2))
save('mug', paint((206, 184, 148), 3, 1.5))
save('desk_top', paint((112, 68, 54), 3, 2))
save('desk_edge', paint((62, 40, 38), 3, 2))
d = paint((116, 54, 30), 3, 2, 128); x = np.arange(128)  # front panel: vertical grain and old scratches
d += (np.sin(x * .9 + cloud(128, 5) * 2.5) * 7 + np.sin(x * .23) * 5)[..., None]
im = Image.fromarray(np.clip(d, 0, 255).astype('uint8')); pen = ImageDraw.Draw(im)
for x0, y0, x1, y1 in ((82, 28, 90, 20), (108, 24, 113, 26), (110, 34, 118, 26), (20, 70, 27, 66), (56, 92, 58, 101)): pen.line((x0, y0, x1, y1), (176, 98, 58))
save('desk_panel', np.array(im, float))
save('host_sheet', paint((178, 164, 172), 2, 1.5))
save('host_skin', paint((176, 126, 96), 3, 1.5, 32))
