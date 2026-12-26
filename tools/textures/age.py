"""Paints the age that every surface of the game has from the first day: game/assets/textures/age.png.
Usage: python3 age.py. Needs numpy and pillow.
Four maps that repeat without a seam, read by game/assets/shaders/stress.gdshaderinc.
Red: large clouds of dirt. Green: small spots and pores. Blue: streaks that run down. Alpha: scratches and rubbed places.
"""
from pathlib import Path

import numpy as np
from PIL import Image

from surface import Brush

OUT = Path(__file__).resolve().parents[2] / 'game/assets/textures/age.png'
N = 512
b = Brush(1974, ''); noise = b.noise


def even(a):
    """Every brightness takes the same area."""
    order = np.empty(a.size); order[np.argsort(a, axis=None)] = np.linspace(0, 1, a.size); return order.reshape(a.shape)


clouds = even(noise(N, N, 190) + .7 * noise(N, N, 80) + .42 * noise(N, N, 30) + .2 * noise(N, N, 9))
pores = even(noise(N, N, 14) * .8 + noise(N, N, 5) + .8 * noise(N, N, 2) + .5 * noise(N, N, 1.2))
runs = even(noise(N, N, 260, 9) + .6 * noise(N, N, 120, 3) + .35 * noise(N, N, 20))
rubbed = np.clip(.5 + b.scratches(N, N, 260, 90, .8) * .5 - b.scratches(N, N, 160, 60, 1.4) * .45 + np.clip(noise(N, N, 46) - 1.1, 0, 1) * .22, 0, 1)
Image.fromarray((np.stack([clouds, pores, runs, rubbed], -1) * 255).round().astype(np.uint8), 'RGBA').save(OUT, optimize=True)
print(OUT, OUT.stat().st_size // 1024, 'KB')
