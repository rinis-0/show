"""Paint the tiling textures for rooms, the set and the host. Usage: python room_textures.py ../../game/assets/textures"""
import sys
import numpy as np
from surface import Brush, Pen

b = Brush(7, sys.argv[1]); save, paint, noise, rng = b.save, b.paint, b.noise, b.rng
y, x = np.mgrid[0:512, 0:512]


def painted(color, soft=4, chips=.0, size=512):
    """Old oil paint over plaster: traces of the roller, hairline cracks."""
    a = paint(color, soft, 2.5, size, size) * b.relief(noise(size, size, 7) * .5 + noise(size, size, 26), .035)
    return a * (1 - b.cracks(size, size, size / 5, .03) * .13)[..., None]


def stone(color, soft, size=512):
    a = paint(color, soft, 5, size, size); pits = np.clip(noise(size, size, 5) - 1.7, 0, 1) + np.clip(noise(size, size, 11) - 2.1, 0, 1) * .7
    a *= b.relief(noise(size, size, 18) + noise(size, size, 6) * .4, .04); return a * (1 - pits * .4 - b.cracks(size, size, size / 3, .022) * .5)[..., None]


def leather_or_foam(color, soft, size=256): return paint(color, soft, 3, size, size) * b.relief(noise(size, size, 4), .05)


# Walls and floors.
save('plaster', painted((168, 160, 142), 5)); save('paint_green', painted((74, 94, 88)))
save('concrete', stone((112, 110, 108), 7))
m = paint((50, 52, 58), 3, 2) * b.relief(noise(256, 256, 3), .03); m += b.scratches(256, 256, 40, 40)[..., None] * 16; save('metal_dark', m)
save('lamp', paint((250, 244, 224), 1, 1, 64, 64))
f = paint((116, 98, 78), 5, 4, 512, 512) + (noise(512, 512, 4, 26) * 3)[..., None]              # old linoleum tiles
f[:256, :256] *= .84; f[256:, 256:] *= .84; f = b.tiles(f, 2, 3, .62); f = b.stains(f, (74, 60, 48), .35, 90); f += b.scratches(512, 512, 60, 70, 3)[..., None] * 14; save('linoleum', f)
save('planks', b.wood((126, 91, 60), 4)); save('plywood', (b.wood((172, 140, 98), 0, 512, 512, 4, .3, 0) + (noise(512, 512, 130, 26) * 3.5)[..., None]).transpose(1, 0, 2)); save('varnish', b.wood((104, 66, 42), 0, rings=6, strength=.8, knots=1))
save('set_beige', painted((176, 164, 142))); save('set_blue', painted((40, 62, 138), 3))
c = paint((150, 116, 78), 3, 3); c *= (1 + .045 * np.sin(np.arange(256) / 256 * 2 * np.pi * 42))[None, :, None]; save('cardboard', b.stains(c, (112, 82, 52), .3, 60))
save('fabric', b.weave((104, 74, 60), 6, 128, 512, 512, .13)); save('suit', b.weave((44, 50, 72), 4, 128, 512, 512, .09))
g = b.weave((58, 56, 62), 6, 40, 512, 512, .10); g *= b.relief(noise(512, 512, 4), .10); g *= (1 + noise(512, 512, 3) * .07)[..., None]; save('carpet', g)
p = paint((222, 214, 190), 3, 2) * (1 - b.scratches(256, 256, 160, 9, 9) * .05)[..., None]; save('paper', p)
save('skin', paint((196, 150, 122), 3, 1.5, 128, 128))
save('rust', b.stains(paint((128, 80, 60), 9, 6) * b.relief(noise(256, 256, 7), .06), (84, 46, 32), .6, 30))
save('leaf', b.leaves((70, 98, 56)))
t = stone((138, 130, 118), 4); chips = noise(512, 512, 9)                                   # speckled stone floor of old public buildings
for low, high, k in ((1.35, 9, 1.24), (-9, -1.45, .64)): t[(chips > low) & (chips < high)] *= k
chips = noise(512, 512, 5); t[chips > 1.8] *= np.array((1.12, .86, .74)); save('terrazzo', t)

h = 1024; up = (h - np.arange(h)) * 3 / h                                                 # one tile is the whole 3 m wall: skirting, oil paint, whitewash
wall = painted((178, 172, 156), 5, size=h); oil = painted((92, 116, 104), 4, size=h); wall[up < 1.4] = oil[up < 1.4]
border = np.exp(-((up - 1.385) / .016) ** 2); wall *= (1 - .42 * border)[:, None, None]
skirt = paint((84, 58, 42), 3, 2, h, h) * (1 + noise(h, h, 2, 120) * .05)[..., None]; wall[up < .1] = skirt[up < .1]
wall *= (1 - .5 * np.exp(-((up - .1) / .008) ** 2) - .16 * np.exp(-((up - .1) / .12) ** 2) * (up > .1))[:, None, None]
drip = np.clip(noise(h, h, 420, 40) * .3 + noise(h, h, 240) * .5 - .35, 0, 1); wall *= (1 - drip * np.clip((up - 1.5) / 1.5, 0, 1)[:, None] * .17)[..., None]; save('wall_paint', wall)

# The curtain set. One curtain tile is one fold: light on the ridge, dark in the valley.
u = np.arange(256) / 256; fold = .2 + .8 * (.5 + .5 * np.cos(u * 2 * np.pi)) ** .8
for name, color in (('curtain', (186, 74, 20)), ('curtain_odd', (150, 50, 22))):          # the second one was bought later, in another shop
    v = b.weave(color, 4, 64, depth=.10) * (1 + noise(256, 256, 130, 9) * .05 + noise(256, 256, 60, 3) * .035)[..., None]; save(name, v * fold[None, :, None])
save('armchair', b.weave((146, 120, 90), 6, 96, 512, 512, .18) * b.relief(noise(512, 512, 9), .05))

# The host and his desk.
save('host_suit', b.weave((46, 34, 70), 3, 72, depth=.09)); save('host_lapel', b.weave((54, 41, 80), 3, 72, depth=.09))
s = b.weave((26, 58, 132), 3, 64, depth=.10); yy, xx = np.mgrid[0:256, 0:256]; s *= (1 + .16 * (np.sin((xx + yy) / 256 * 2 * np.pi * 6) > .72))[..., None]; save('host_tie', s)
save('mug', paint((206, 184, 148), 3, 1.5)); save('desk_top', b.wood((112, 68, 54), 0, rings=5, strength=.75, knots=1, gloss=3)); save('desk_edge', b.wood((62, 40, 38), 0, 256, 256, 4, .7))
d = b.wood((116, 54, 30), 0, rings=9, strength=1.5, knots=1)                              # front panel: vertical grain and old scratches
d += (b.scratches(512, 512, 26, 60, 1.2) * 1.0)[..., None] * np.array((60, 44, 28)); pen = Pen(128, 128, (0, 0, 0), 4)
for x0, y0, x1, y1 in ((82, 28, 90, 20), (108, 24, 113, 26), (110, 34, 118, 26), (20, 70, 27, 66), (56, 92, 58, 101)): pen.line((x0, y0, x1, y1), (255, 255, 255), .5)
k = pen.done(.6)[..., :1] / 255; save('desk_panel', d * (1 - k) + np.array((176, 98, 58)) * k)
save('host_sheet', paint((178, 164, 172), 2, 1.5)); save('host_skin', paint((176, 126, 96), 3, 1.5, 128, 128))

pen = Pen(46, 64, (222, 214, 190), 8); ink = (84, 80, 74)                                 # typed script page, matches the 0.21 x 0.3 m sheet
for line in range(16):
    yy = 5 if line == 0 else 11 + line * 3; xx = 13 if line == 0 else 5; end = 33 if line == 0 else rng.uniform(24, 41)
    if line and line % 5 == 0: continue
    while xx < end: n = rng.uniform(1.2, 4.6); pen.line((xx, yy, min(xx + n, end), yy), ink, .9 if line == 0 else .62); xx += n + .8
s = pen.done(.7); save('script_page', s + (noise(512, 368, 90) * 2 + noise(512, 368, 2) * 1.5)[..., None])
