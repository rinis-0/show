"""Tools for painting. Everything is computed from the place of a pixel on the body, so the seams of the texture do not matter."""
import numpy as np


def noise(p, scale, seed=0):
    """Soft spots from -1 to 1, scale is their size in meters."""
    q = np.asarray(p) / scale + 100 + seed * 17.3
    i = np.floor(q).astype(np.int64)
    f = q - i
    f = f * f * (3 - 2 * f)

    def corner(a, b, c):
        n = (i[..., 0] + a) * 374761393 + (i[..., 1] + b) * 668265263 + (i[..., 2] + c) * 1440662683
        n = (n ^ (n >> 13)) * 1274126177 & 0x7fffffff
        return (n ^ (n >> 16)) % 1000 / 500 - 1
    out = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                k = np.where(a, f[..., 0], 1 - f[..., 0]) * np.where(b, f[..., 1], 1 - f[..., 1]) * np.where(c, f[..., 2], 1 - f[..., 2])
                out = out + corner(a, b, c) * k
    return out


def clouds(p, scale, seed=0):
    return noise(p, scale, seed) * .6 + noise(p, scale / 2.1, seed + 1) * .28 + noise(p, scale / 4.3, seed + 2) * .12


def line(x, width):
    """1 on the line, 0 further than its width."""
    return np.clip(1 - np.abs(x) / width, 0, 1)


def crease(x, width):
    """A fold: a dark side and a lit side next to it."""
    t = x / width
    return -np.exp(-(t + .5) ** 2 * 2.2) + .75 * np.exp(-(t - .8) ** 2 * 1.6)


def color(*rgb):
    return np.array(rgb, float)


def mix(a, b, k):
    k = np.clip(k, 0, 1)[..., None]
    return a * (1 - k) + b * k


def lit(base, normal, open_, relief, strength=1.0):
    """Soft light from above and shadow in the depths, painted in."""
    k = .60 + .40 * np.clip(open_, 0, 1) ** 1.1 + .10 * normal[..., 1] + .45 * relief
    return base * (1 + (k - 1) * strength)[..., None]


def skin(p, tone, seed=0):
    c = tone * (1 + .045 * clouds(p, .05, seed) + .02 * noise(p, .008, seed + 5))[..., None]
    return c
