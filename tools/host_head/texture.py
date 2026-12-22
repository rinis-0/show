"""Straighten the head from the reference picture into a front view texture.
Usage: python texture.py reference.png host_head.png

The picture is turned upright, the TV lines and the orange light are removed, and the curtain
around the head is replaced with the nearest hair or skin color.
"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

# Texture frame in meters, zero is between the eyes. mesh.py uses the same numbers.
LEFT, RIGHT, BOTTOM, TOP = -.128, .128, -.128, .160
SIZE = (256, 288)
CROP, ZOOM = (770, 190), 4          # landmarks below are measured on a 4x crop that starts here
MIDDLE, ANGLE, SCALE = (535, 655), np.radians(12.3), .000269

# point in the crop: place on a straight symmetric face, in millimeters
LANDMARKS = {
    (415, 633): (-32, 0), (648, 684): (32, 0),               # pupils
    (362, 625): (-45, 0), (468, 655): (-18, -3), (603, 676): (19, -3), (700, 690): (45, 0),
    (335, 570): (-55, 11), (380, 545): (-45, 17), (530, 570): (-9, 21), (524, 598): (-9, 13),
    (585, 600): (9, 21), (592, 632): (9, 13), (735, 625): (50, 17), (740, 660): (53, 9),  # brows
    (548, 640): (0, 5), (520, 838): (0, -49), (470, 820): (-15, -45), (572, 815): (15, -45),  # nose
    (388, 906): (-26, -73), (580, 940): (26, -73), (485, 918): (0, -71), (483, 950): (0, -80),  # mouth
    (480, 1083): (0, -116), (345, 1030): (-37, -106), (585, 1060): (37, -106),  # chin
    (260, 885): (-58, -72), (690, 935): (58, -72), (250, 700): (-70, -27), (735, 790): (67, -27),  # cheeks
    (385, 380): (-51, 66), (580, 405): (0, 67), (775, 440): (51, 66), (775, 540): (62, 36), (320, 485): (-65, 34),  # hairline
}
# the edge of the head in the crop: hair and ears
OUTLINE = [(560, 118), (440, 125), (345, 170), (252, 215), (232, 290), (160, 392), (132, 500), (130, 570), (140, 625), (165, 740),
           (198, 768), (205, 850), (236, 925), (248, 880), (290, 975), (345, 1032), (400, 1062), (480, 1083), (530, 1083), (590, 1055), (640, 1000),
           (690, 932), (720, 860), (748, 855), (800, 760), (828, 720), (850, 640), (888, 500), (885, 400), (835, 300), (810, 215), (750, 175), (660, 130)]


def straight(p):
    """Crop pixels to meters: turn and scale only."""
    d = np.asarray(p, float) - MIDDLE; c, s = np.cos(ANGLE), np.sin(ANGLE)
    return np.stack([d[..., 0] * c + d[..., 1] * s, d[..., 0] * s - d[..., 1] * c], -1) * SCALE


def spline(a, b, at):
    """Thin plate spline that carries points a to b, used for the points at."""
    k = lambda d: np.where(d > 0, d * d * np.log(np.maximum(d, 1e-12)), 0)
    n = len(a); K = k(np.linalg.norm(a[:, None] - a[None], axis=-1)) + np.eye(n) * 1e-6
    P = np.c_[np.ones(n), a]; L = np.block([[K, P], [P.T, np.zeros((3, 3))]])
    w = np.linalg.solve(L, np.r_[b, np.zeros((3, 2))])
    return k(np.linalg.norm(at[:, None] - a[None], axis=-1)) @ w[:n] + np.c_[np.ones(len(at)), at] @ w[n:]


def controls():
    """Landmarks plus a few outline points that are only turned, so the hair is not bent."""
    src = list(LANDMARKS); dst = [np.array(v) / 1000 for v in LANDMARKS.values()]
    for p in OUTLINE[:9] + OUTLINE[-8:]: src.append(p); dst.append(straight(p))
    return np.array(src, float), np.array(dst)


def outline():
    src, dst = controls(); return spline(src, dst, np.array(OUTLINE, float))


def without_lines(im):
    """Remove the TV lines: one vertical frequency and its double, almost constant from left to right."""
    f = np.fft.fft2(np.log(im + 4), axes=(0, 1)); h, w = im.shape[:2]
    ky = np.abs(np.fft.fftfreq(h)); kx = np.abs(np.fft.fftfreq(w))
    row = np.abs(f[:, 0]).sum(-1); row[(ky < .08) | (ky > .3)] = 0; line = ky[row.argmax()]
    for n in (1, 2, 3): f *= (1 - .97 * np.exp(-((ky - line * n) / .026) ** 4)[:, None] * np.exp(-(kx / .035) ** 4)[None])[..., None]
    return np.clip(np.exp(np.fft.ifft2(f, axes=(0, 1)).real) - 4, 0, 255)


def main():
    im = np.asarray(Image.open(sys.argv[1]).convert('RGB'), float)
    im = without_lines(im)
    src, dst = controls(); w, h = SIZE
    x = LEFT + (np.arange(w) + .5) / w * (RIGHT - LEFT); y = TOP - (np.arange(h) + .5) / h * (TOP - BOTTOM)
    grid = np.stack(np.meshgrid(x, y), -1).reshape(-1, 2)
    at = spline(dst, src, grid) / ZOOM + CROP
    x0 = np.clip(at[:, 0], 0, im.shape[1] - 2); y0 = np.clip(at[:, 1], 0, im.shape[0] - 2); i, j = x0.astype(int), y0.astype(int); u, v = (x0 - i)[:, None], (y0 - j)[:, None]
    out = (im[j, i] * (1 - u) + im[j, i + 1] * u) * (1 - v) + (im[j + 1, i] * (1 - u) + im[j + 1, i + 1] * u) * v
    out = (out.reshape(h, w, 3) / (1.0, .80, .66))           # take the orange light out of the colors
    mask = Image.new('L', SIZE); pen = ImageDraw.Draw(mask)
    pen.polygon([((a - LEFT) / (RIGHT - LEFT) * w, (TOP - b) / (TOP - BOTTOM) * h) for a, b in outline()], fill=255)
    inside = np.asarray(mask.filter(ImageFilter.MinFilter(5))) > 0
    fill = out * inside[..., None]; known = inside.astype(float)
    while (known == 0).any():                                 # grow the colors outwards over the curtain
        s = np.zeros_like(fill); n = np.zeros_like(known)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)): s += np.roll(fill, (dy, dx), (0, 1)); n += np.roll(known, (dy, dx), (0, 1))
        new = (known == 0) & (n > 0); fill[new] = s[new] / n[new][:, None]; known[new] = 1
    Image.fromarray(np.clip(9 + 255 * (fill / 255) ** 1.12 * .95, 0, 255).astype('uint8')).save(sys.argv[2])


if __name__ == '__main__': main()
