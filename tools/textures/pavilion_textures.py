"""The air ducts of the studio. The rest of its textures are in stage_textures.py.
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


# A duct of thin steel wound from a band: the seams go around it.
s = y % 64; ring = np.exp(-((s - 32) / 3.2) ** 2); shine = noise(512, 512, 400, 34) * .05 + noise(512, 512, 60, 12) * .025
save('duct', b.stains(paint((158, 162, 164), 4, 2, 512, 512) * (1 + shine)[..., None] * lit(ring * 3, .13), (104, 96, 86), .30, 80)[::2, ::2])
