"""Textures of the big studio: black walls against echo, black bricks, the floor, the white wall behind the set and the air ducts.
Usage: python pavilion_textures.py ../../game/assets
"""
import sys
import numpy as np
from surface import Brush

b = Brush(1986, f'{sys.argv[1]}/places'); rng, noise, paint, save = b.rng, b.noise, b.paint, b.save
y, x = np.mgrid[0:512, 0:512].astype(float)


def lit(height, strength):
    """Light from above and a little from the left."""
    return 1 + np.clip((np.roll(height, 2, 0) - np.roll(height, -2, 0)) * strength + (np.roll(height, -2, 1) - np.roll(height, 2, 1)) * strength * .7, -.62, .75)[..., None]


# Sewn mats with a filling that has gone down over the years: upright rolls, stitches across them.
bend = noise(512, 512, 90, 60) * 5; roll = np.abs(np.sin(np.pi * (x + bend) / 64)) ** .55; row = (y + 6 * np.sin(np.floor((x + bend) / 64) * 2.1)) % 128; stitch = 1 - .55 * np.exp(-((row - 64) / 7) ** 2)
h = roll * stitch * 9 + noise(512, 512, 26) * .55 + noise(512, 512, 9) * .22
save('foam_black', b.stains(paint((66, 64, 69), 4, 3, 512, 512) * lit(h, .16) * (.50 + .62 * roll * stitch)[..., None], (96, 90, 84), .16, 90))

# Bricks painted black more than once: 4 in a row, 14 rows.
line = np.floor(y / (512 / 14)); u = (x + (line % 2) * 64) % 512; v = y % (512 / 14); near = np.minimum(np.minimum(u % 128, 128 - u % 128), np.minimum(v, 512 / 14 - v) * 1.0)
own = rng.normal(0, 1, (14, 4))[line.astype(int), (u // 128).astype(int)]; h = np.clip(near / 5, 0, 1) * 3.4 + own * .25 + noise(512, 512, 7) * .30 + noise(512, 512, 3) * .14
t = paint((70, 68, 72), 4, 3, 512, 512) * lit(h, .15) * (1 + own * .045)[..., None] * (.62 + .38 * np.clip(near / 5, 0, 1))[..., None]
chip = np.clip((noise(512, 512, 13) + noise(512, 512, 5) * .5 - 2.35) * 3, 0, 1)[..., None]; save('brick_black', t * (1 - chip) + np.array((128, 80, 62)) * lit(h, .12) * chip)

# Sheets of plywood under black paint, one tile is 2 x 2 sheets. People have dragged things over them.
t = b.tiles(paint((70, 66, 66), 6, 3, 512, 512), 2, 1.6, .35) * (1 + .05 * np.sign(np.sin(x * np.pi / 256) * np.sin(y * np.pi / 256)))[..., None]
rub = np.clip(noise(512, 512, 70) * .6 + noise(512, 512, 12) * .25 - .5, 0, 1)[..., None]; t = t * (1 - rub * .38) + np.array((112, 100, 90)) * rub * .38
t += b.scratches(512, 512, 90, 120, .5)[..., None] * 26 + b.scratches(512, 512, 26, 260, .2)[..., None] * 18; save('stage_floor', t)

# Warm boards of the set, they lie across the room and end in different places.
t = b.wood((134, 88, 58), 6, rings=2.4, strength=.8, knots=.25, gloss=3); board = np.floor(x / (512 / 6)).astype(int); end = (y - np.array((40, 300, 170, 440, 100, 240))[np.minimum(board, 5)]) % 512
t *= (1 - .6 * np.exp(-(np.minimum(end, 512 - end) / 1.8) ** 2))[..., None]; t = b.stains(t, (84, 58, 42), .26, 90) + b.scratches(512, 512, 60, 90, .6)[..., None] * 22; save('stage_wood', t.transpose(1, 0, 2))

# The white wall: rolled paint over old paint, a hand has mended it here and there.
t = paint((214, 211, 202), 4, 1.6, 512, 512) * b.relief(noise(512, 512, 3, 5), .008); patch = np.clip(noise(512, 512, 46, 70) * 3 - 4, 0, 1)[..., None]; t = t * (1 - patch * .5) + np.array((228, 228, 224)) * patch * .5
save('cyc_white', b.stains(t, (178, 164, 134), .20, 120))

# A duct of thin steel wound from a band: the seams go around it.
s = y % 64; ring = np.exp(-((s - 32) / 3.2) ** 2); shine = noise(512, 512, 400, 34) * .05 + noise(512, 512, 60, 12) * .025
save('duct', b.stains(paint((158, 162, 164), 4, 2, 512, 512) * (1 + shine)[..., None] * lit(ring * 3, .13), (104, 96, 86), .30, 80)[::2, ::2])

# Heavy cloth of the drapes beside the set.
save('drape_black', b.stains(b.weave((58, 54, 60), 7, 84, 256, 256, .13), (92, 84, 78), .22, 60))
