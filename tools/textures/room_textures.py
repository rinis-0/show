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
