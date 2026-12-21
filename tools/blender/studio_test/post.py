"""Soft glow, light grain, reduced colours, then a hard pixel upscale."""
import sys, numpy as np
from PIL import Image, ImageFilter
a, b = sys.argv[1:3]
im = Image.open(a).convert('RGB'); x = np.asarray(im, float) / 255
hi = Image.fromarray((np.clip((x - .5) / .5, 0, 1) * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(5))
x = 1 - (1 - x) * (1 - np.asarray(hi, float) / 255 * .32)
g = x.mean(2, keepdims=True); x = g + (x - g) * .86
h, w = g.shape[:2]; yy, xx = np.mgrid[-1:1:h * 1j, -1:1:w * 1j]
x *= (1 - .22 * np.clip(xx ** 2 + yy ** 2 - .5, 0, 2))[..., None]
x = x * .96 + np.array([.016, .016, .026]) + np.random.default_rng(1).normal(0, .009, (h, w, 1))
B = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 - .47
x = np.round(np.clip(x, 0, 1) * 47 + np.tile(B, (h // 4 + 1, w // 4 + 1))[:h, :w, None] * .8) / 47
Image.fromarray((np.clip(x, 0, 1) * 255).astype('uint8')).resize((w * 4, h * 4), Image.NEAREST).save(b)
