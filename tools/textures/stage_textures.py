"""Textures of the dark studio: the red curtain, the panels behind the desk, the carpet, the desk, the concrete floor and the walls.
Usage: python stage_textures.py ../../game/assets
"""
import sys
import numpy as np
from surface import Brush, Pen

b = Brush(847, f'{sys.argv[1]}/places'); rng, noise, paint, save = b.rng, b.noise, b.paint, b.save
y, x = np.mgrid[0:512, 0:512].astype(float)
spots = lambda high, wide=None, cut=.4: np.clip(noise(512, 512, high, wide) - cut, 0, 1.6)[..., None]


def lit(height, strength):
    """Light from above and a little from the left."""
    return 1 + np.clip((np.roll(height, 2, 0) - np.roll(height, -2, 0)) * strength + (np.roll(height, -2, 1) - np.roll(height, 2, 1)) * strength * .7, -.6, .7)[..., None]


# Velvet: the pile lies in different directions, so the red is never the same. Dust stays in it.
t = paint((106, 18, 17), 8, 5, 512, 512) * (1 + noise(512, 512, 130, 5) * .10 + noise(512, 512, 50, 2) * .07)[..., None]
save('velvet_red', b.stains(t, (70, 20, 20), .5, 120, 24) * (1 - .10 * spots(9)))

# Boards wrapped in grey cloth against echo, with the marks of hands and moisture.
t = b.weave((104, 92, 82), 9, 128, 512, 512, .10) * (1 + noise(512, 512, 200, 9) * .045)[..., None]
save('panel_felt', b.stains(t, (62, 52, 46), .55, 150, 60) * (1 - .10 * spots(16)))

# Walnut veneer under old varnish: the grain lies along the front of the desk.
t = b.wood((112, 56, 30), 0, rings=7, strength=1.25, knots=.0, gloss=6); t = b.stains(t, (58, 28, 18), .45, 60, 120) + b.scratches(512, 512, 90, 60, .5)[..., None] * 24
save('walnut', t)

# Dark boards of the round stage. Chairs were dragged over them for years.
t = b.wood((74, 54, 42), 5, rings=2.6, strength=.9, knots=.2, gloss=2); t = b.stains(t, (40, 32, 28), .5, 110) + b.scratches(512, 512, 200, 80, .8)[..., None] * 24
save('stage_dark', t * (1 - .12 * spots(12)))

# Concrete that was polished once: patches, cracks, traces of wheels and of water.
t = paint((98, 92, 86), 11, 6, 512, 512) * (1 + noise(512, 512, 150) * .07 + noise(512, 512, 40) * .05)[..., None]
t = b.stains(b.stains(t, (56, 50, 46), .7, 130), (128, 116, 102), .35, 70); t *= 1 - .42 * b.cracks(512, 512, 120, .035)[..., None]
t = t + b.scratches(512, 512, 130, 200, .25)[..., None] * 18 - b.scratches(512, 512, 50, 300, .15)[..., None] * 22; save('concrete_floor', t * (1 - .13 * spots(7)))

# Big plates of the walls with painted seams and bolts; damp has run down from every seam.
row, col = y % 256, x % 256; seam = np.exp(-(np.minimum(row, 256 - row) / 2.4) ** 2) + np.exp(-(np.minimum(col, 256 - col) / 2.4) ** 2); own = rng.normal(0, 1, (2, 2))[(y // 256).astype(int), (x // 256).astype(int)]
bolt = sum(np.exp(-(((row - r) ** 2 + (col - c) ** 2) / 16)) for r in (18, 238) for c in (18, 238)); h = -seam * 3 + bolt * 2.5 + noise(512, 512, 5) * .35 + noise(512, 512, 22) * .5
t = paint((82, 77, 72), 9, 5, 512, 512) * (1 + own * .06)[..., None] * lit(h, .10) * (1 - .55 * np.clip(seam, 0, 1))[..., None]
run = np.clip(noise(512, 512, 200, 7) - .3, 0, 2) * np.exp(-row / 120); t *= 1 - .26 * np.clip(run, 0, 1.6)[..., None]; save('wall_plate', b.stains(b.stains(t, (52, 45, 40), .65, 120, 60), (104, 72, 50), .22, 50, 16))

# The skin of a flight case: black laminate with a fine pattern and grey scratches.
t = paint((40, 39, 40), 4, 4) * (1 + .10 * np.sin(np.pi * x / 4) * np.sin(np.pi * y / 4))[:256, :256, None]; save('case_black', t + b.scratches(256, 256, 70, 60, 1.5)[..., None] * 52)

# The front of a lamp: a grid of small cells with a warm bulb behind every one.
u, v = (x + 16 * (np.floor(y / 28) % 2)) % 32, y % 28; cell = np.clip(1.25 - np.hypot((u - 16) / 15, (v - 14) / 13), 0, 1) ** .6; save('honeycomb', (np.array((255, 206, 128)) * cell[..., None] + np.array((90, 40, 10)) * (1 - cell[..., None]) * .6)[:448, :512])

# A brown jacket nobody has come back for.
save('jacket', b.stains(b.weave((88, 58, 38), 9, 90, 256, 256, .14, True), (50, 34, 26), .45, 60))


def persian(w=512, h=320):
    """The carpet of somebody's grandmother: a border, a field, a medallion, and the path of the shoes across it."""
    red, dark, blue, sand, rose = (112, 26, 24), (58, 16, 18), (34, 40, 58), (172, 140, 96), (142, 62, 46); p = Pen(w, h, red, 1)
    for d, c in ((0, sand), (5, dark), (11, blue), (39, sand), (42, dark), (46, red)): p.box((d, d, w - d, h - d), c)
    def star(cx, cy, r, c, n=8, thin=.45): p.poly([(cx + r * (1 if i % 2 else thin) * np.cos(np.pi * i / n), cy + r * (1 if i % 2 else thin) * np.sin(np.pi * i / n)) for i in range(2 * n)], c)
    for i in range(20):
        for cy in (25, h - 25): cx = 25 + i * (w - 50) / 19; star(cx, cy, 10, sand if i % 2 else rose, 4); star(cx, cy, 4, dark, 4)
    for i in range(1, 11):
        for cx in (25, w - 25): cy = 25 + i * (h - 50) / 11; star(cx, cy, 10, rose if i % 2 else sand, 4); star(cx, cy, 4, dark, 4)
    for r, c in ((100, dark), (90, blue), (74, rose), (64, dark), (50, sand), (42, red), (24, blue), (13, sand)): p.poly([(w / 2 + r * 1.45 * np.sign(np.cos(a)) * abs(np.cos(a)) ** 1.35, h / 2 + r * np.sign(np.sin(a)) * abs(np.sin(a)) ** 1.35) for a in np.linspace(0, 2 * np.pi, 49)[:-1]], c)
    for cx in range(64, w - 60, 24):
        for cy in range(64, h - 60, 24):
            if abs(cx - w / 2) / 150 + abs(cy - h / 2) / 105 > 1: star(cx, cy, 7, (sand, rose, blue)[(cx * 7 + cy * 3) // 24 % 3], 4, .35)
    a = p.done(.6); n = lambda *q: noise(h, w, *q); a = a * (1 + n(1.5) * .07 + n(2, 14) * .05 + n(40) * .05)[..., None]; worn = np.clip(n(90, 130) * .5 + .15, 0, .6)[..., None]
    a = a * (1 - worn * .5) + np.array((92, 66, 52)) * worn * .5; b.save('persian', b.stains(a, (46, 30, 26), .5, 60))


persian()
