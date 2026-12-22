"""Straighten the head from the reference pictures into front view textures.
Usage: python texture.py reference.png storyboard_1.png ../../game/assets/host_head

The hair comes from the first picture, the face from the storyboard. The pictures are turned upright,
the TV lines and the colored light are removed. Saves three textures: mouth closed, open and wide open.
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


def without_lines(im, wide=.026):
    """Remove the TV lines: one vertical frequency and its double, almost constant from left to right."""
    f = np.fft.fft2(np.log(im + 4), axes=(0, 1)); h, w = im.shape[:2]
    ky = np.abs(np.fft.fftfreq(h)); kx = np.abs(np.fft.fftfreq(w))
    row = np.abs(f[:, 0]).sum(-1); row[(ky < .08) | (ky > .3)] = 0; line = ky[row.argmax()]
    for n in (1, 2, 3): f *= (1 - .97 * np.exp(-((ky - line * n) / wide) ** 4)[:, None] * np.exp(-(kx / .035) ** 4)[None])[..., None]
    return np.clip(np.exp(np.fft.ifft2(f, axes=(0, 1)).real) - 4, 0, 255)


# The face comes from the close-up of the storyboard: it is larger there. Pixels of storyboard_1.png.
def _close(x, y): return (810 + x / 2.5, 628 + y / 2.5)
FACE = {_close(*k): v for k, v in {
    (286, 386): (-32, 0), (500, 421): (32, 0), (232, 378): (-48, 0), (343, 405): (-15, -3), (452, 413): (18, -2), (562, 432): (48, 0),  # eyes
    (216, 335): (-55, 11), (245, 312): (-47, 18), (383, 327): (-8, 21), (380, 355): (-8, 13),  # brows
    (445, 348): (10, 21), (445, 380): (10, 12), (570, 370): (49, 18), (580, 393): (54, 11),
    (330, 550): (-14, -45), (385, 567): (0, -49), (393, 595): (2, -56), (430, 575): (15, -47),  # nose
    (275, 643): (-25, -74), (440, 670): (25, -74), (355, 650): (0, -71), (352, 686): (0, -81),  # mouth
    (350, 805): (0, -117), (255, 775): (-24, -114), (415, 808): (26, -115), (200, 730): (-41, -104), (470, 750): (41, -104),  # chin
    (150, 640): (-59, -79), (550, 640): (58, -72), (143, 452): (-69, -27), (592, 535): (66, -27),  # cheeks
    (250, 168): (-51, 63), (430, 185): (0, 66), (610, 213): (52, 66), (600, 350): (62, 30), (205, 250): (-63, 36), (165, 370): (-69, 4)}.items()}
# Mouths of a talking face, after the third and the seventh picture: gap, tongue, lower lip. Millimeters.
MOUTHS = {
    'open': ([(-24, -74.5), (-11, -71), (0, -72.5), (11, -71), (24, -74.5), (13, -80), (-13, -80)], None,
             [(-19, -78), (-13, -80), (13, -80), (19, -78), (11, -85.5), (-11, -85.5)]),
    'wide': ([(-19, -74), (-10, -68.5), (0, -70), (10, -68.5), (19, -74), (17, -86), (8, -92), (-8, -92), (-17, -86)], [(-13, -88), (-6, -84), (7, -84), (13, -88), (8, -92), (-8, -92)],
             [(-17, -86), (-8, -92), (8, -92), (17, -86), (10, -97), (-10, -97)]),
}
LIP, GAP, TONGUE = (150, 84, 66), (34, 17, 20), (112, 50, 46)


def grid():
    w, h = SIZE
    x = LEFT + (np.arange(w) + .5) / w * (RIGHT - LEFT); y = TOP - (np.arange(h) + .5) / h * (TOP - BOTTOM)
    return np.stack(np.meshgrid(x, y), -1)


def front(path, src, dst, zoom=1, corner=(0, 0), wide=.026):
    """The front view of one picture: points src of the picture land on dst, meters."""
    im = without_lines(np.asarray(Image.open(path).convert('RGB'), float), wide)
    at = spline(np.asarray(dst, float), np.asarray(src, float), grid().reshape(-1, 2)) / zoom + corner
    x0 = np.clip(at[:, 0], 0, im.shape[1] - 2); y0 = np.clip(at[:, 1], 0, im.shape[0] - 2); i, j = x0.astype(int), y0.astype(int); u, v = (x0 - i)[:, None], (y0 - j)[:, None]
    out = (im[j, i] * (1 - u) + im[j, i + 1] * u) * (1 - v) + (im[j + 1, i] * (1 - u) + im[j + 1, i + 1] * u) * v
    return out.reshape(SIZE[1], SIZE[0], 3)


def shape(points, soft):
    """A soft mask from a polygon in meters."""
    mask = Image.new('L', SIZE)
    ImageDraw.Draw(mask).polygon([((a - LEFT) / (RIGHT - LEFT) * SIZE[0], (TOP - b) / (TOP - BOTTOM) * SIZE[1]) for a, b in points], fill=255)
    return np.asarray(mask.filter(ImageFilter.GaussianBlur(soft)), float)[..., None] / 255


def match(new, old, box):
    """Give the colors of new the same average as old inside a box (left, right, bottom, top), meters."""
    g = grid(); inside = (g[..., 0] > box[0]) & (g[..., 0] < box[1]) & (g[..., 1] > box[2]) & (g[..., 1] < box[3])
    return new * (np.median(old[inside], 0) / np.median(new[inside], 0))


def main():
    first, second, folder = sys.argv[1:4]
    head = front(first, *controls(), ZOOM, CROP) / (1.0, .80, .66)      # take the orange light out of the colors
    inside = shape(outline(), 0)[..., 0] > 0
    inside &= np.asarray(Image.fromarray((inside * 255).astype('uint8')).filter(ImageFilter.MinFilter(5))) > 0
    fill = head * inside[..., None]; known = inside.astype(float)
    while (known == 0).any():                                            # grow the colors outwards over the curtain
        s = np.zeros_like(fill); n = np.zeros_like(known)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)): s += np.roll(fill, (dy, dx), (0, 1)); n += np.roll(known, (dy, dx), (0, 1))
        new = (known == 0) & (n > 0); fill[new] = s[new] / n[new][:, None]; known[new] = 1
    fill = 9 + 255 * np.clip(fill / 255, 0, 1) ** 1.12 * .95

    meters = lambda points: np.array(list(points.values())) / 1000
    forehead = (-.035, .035, .030, .055)
    face = match(front(second, list(FACE), meters(FACE), wide=.011), fill, forehead)
    skin = shape([(-.050, .062), (.050, .063), (.060, .030), (.0625, -.030), (.056, -.074), (.040, -.106), (.024, -.1155), (-.024, -.1155),
                  (-.041, -.106), (-.058, -.076), (-.066, -.030), (-.064, .004), (-.060, .034)], 1.2)
    closed = fill * (1 - skin) + face * skin
    save = lambda a, name: Image.fromarray(np.clip(a, 0, 255).astype('uint8')).save(f'{folder}/{name}.png')
    save(closed, 'host_head')
    # cover the closed lips with the skin around them, then draw the mouth
    g = grid(); row = lambda y: int((TOP - y) / (TOP - BOTTOM) * SIZE[1]); above, below = closed[row(-.0655)], closed[row(-.0925)]
    k = np.clip((-.0655 - g[..., 1]) / .027, 0, 1)[..., None]; bare = above[None] * (1 - k) + below[None] * k
    cover = shape([(-.030, -.068), (.030, -.068), (.030, -.090), (-.030, -.090)], 1.5)
    for name, (gap, tongue, lip) in MOUTHS.items():
        talk = closed * (1 - cover) + bare * cover
        for points, color in ((lip, LIP), (gap, GAP), (tongue, TONGUE)):
            if points: m = shape(np.array(points) / 1000, .5); talk = talk * (1 - m) + np.array(color) * m
        save(talk, 'host_head_' + name)


if __name__ == '__main__': main()
