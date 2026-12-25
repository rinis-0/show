"""Paints what the stress of the host does to walls and floors: game/assets/textures/grime.png.
Usage: python3 grime.py. Needs numpy and pillow.
The picture is not a color but three maps, read by game/assets/shaders/stress.gdshaderinc. All of them repeat without a seam.
Red: where damp comes through, the brightest places first. Green: streaks that run down. Blue: cracks.
"""
from pathlib import Path

import numpy as np
from PIL import Image

OUT = Path(__file__).resolve().parents[2] / 'game/assets/textures/grime.png'
SIZE = 512
rng = np.random.default_rng(86)


def noise(across, down, power=2.0):
    """Clouds that repeat. across and down: how many of them fit into the picture."""
    fx, fy = np.meshgrid(np.fft.fftfreq(SIZE, 1 / SIZE), np.fft.fftfreq(SIZE, 1 / SIZE))
    far = np.sqrt((fx / across) ** 2 + (fy / down) ** 2)
    waves = np.fft.fft2(rng.normal(size=(SIZE, SIZE))) / (1 + far ** 2) ** power
    waves[0, 0] = 0
    return even(np.fft.ifft2(waves).real)


def even(a):
    """Every brightness takes the same area, so a threshold in the shader says how much of a wall is spoiled."""
    order = np.empty(a.size)
    order[np.argsort(a, axis=None)] = np.linspace(0, 1, a.size)
    return order.reshape(a.shape)


def cracks(cells):
    """Edges between cells, bent by noise. Most of them are rubbed out, so that single branches are left."""
    points = rng.uniform(0, SIZE, (cells, 2))
    y, x = np.mgrid[0:SIZE, 0:SIZE].astype(float)
    x += (noise(9, 9) - .5) * 60 + (noise(40, 40) - .5) * 9
    y += (noise(9, 9) - .5) * 60 + (noise(40, 40) - .5) * 9
    near = np.full((2, SIZE, SIZE), 1e9)
    for px, py in points:
        dx, dy = np.abs(x - px) % SIZE, np.abs(y - py) % SIZE
        d = np.hypot(np.minimum(dx, SIZE - dx), np.minimum(dy, SIZE - dy))
        near = np.sort(np.concatenate([near, d[None]]), axis=0)[:2]
    line = np.clip(1 - (near[1] - near[0]) / 2.6, 0, 1)
    return line * np.clip((noise(5, 5) - .45) * 4, 0, 1)


damp = even(noise(3, 3, 1.6) + .16 * noise(24, 24))
streaks = even(noise(46, 2.2, 1.5) + .35 * noise(120, 4))
broken = np.maximum(cracks(14), .6 * cracks(46))
Image.fromarray((np.stack([damp, streaks, broken], -1) * 255).round().astype(np.uint8)).save(OUT, optimize=True)
print(OUT, OUT.stat().st_size // 1024, 'KB')
