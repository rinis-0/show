"""Paint the interface: the panel of the studio desk, its keys and faders, and the paper cards with answers.
Usage: python interface_textures.py ../../game/assets/ui
Two pixels of a texture are one unit of the interface, so it stays sharp on a big screen.
"""
import sys
import numpy as np
from PIL import Image

OUT = sys.argv[1]
rng = np.random.default_rng(86)


def soft(h, w, cell):
    """Soft noise around zero, spots of about `cell` pixels."""
    g = rng.normal(size=(h // cell + 3, w // cell + 3)).astype('float32')
    return np.asarray(Image.fromarray(g).resize((w + 2 * cell, h + 2 * cell), Image.BICUBIC))[cell:cell + h, cell:cell + w]


def grid(h, w): return np.mgrid[0:h, 0:w] + .5


def box(h, w, x0, y0, x1, y1, r):
    """Distance to the edge of a round box, negative inside."""
    y, x = grid(h, w); qx = np.abs(x - (x0 + x1) / 2) - (x1 - x0) / 2 + r; qy = np.abs(y - (y0 + y1) / 2) - (y1 - y0) / 2 + r
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r


def inside(d): return np.clip(.5 - d, 0, 1)


def slope(d):
    """How much every point of the edge looks up."""
    return -np.gradient(d, axis=0)


def over(low, color, alpha):
    """low is color and alpha. Colors are 0 to 255."""
    a = low[..., 3:] ; t = alpha[..., None]; out = t + a * (1 - t)
    return np.concatenate(((np.asarray(color, float) * t + low[..., :3] * a * (1 - t)) / np.maximum(out, 1e-6), out), 2)


def empty(h, w): return np.zeros((h, w, 4))


def save(name, a):
    a = a.copy(); a[..., 3] *= 255; Image.fromarray(np.clip(a, 0, 255).astype('uint8'), 'RGBA').save(f'{OUT}/{name}.png', optimize=True)


def scratches(h, w, count, long=60):
    from PIL import ImageDraw
    im = Image.new('L', (w, h)); d = ImageDraw.Draw(im)
    for _ in range(count):
        x, y, a, n = rng.uniform(0, w), rng.uniform(0, h), rng.normal(0, .35), rng.uniform(8, long); d.line((x, y, x + n * np.cos(a), y + n * np.sin(a)), int(rng.uniform(60, 255)), 1)
    return np.asarray(im, float) / 255


H, W = 104, 1040                                              # a key of 52 x 520 units
WEAR, GRAIN, MARKS = soft(H, W, 26) + soft(H, W, 7) * .6, rng.normal(0, 1, (H, W)), scratches(H, W, 26)


def key(name, color, worn, down=0.0, light=0.0):
    """A plastic key in its hole. Down: it is pressed. Light: the lamp under it."""
    a = empty(H, W); hole = box(H, W, 0, 0, W, H, 11)
    a = over(a, (10, 9, 9), inside(hole) * .92)
    y, x = grid(H, W); drop = 3 * down; d = box(H, W, 5, 4 + drop, W - 5, H - 8 + drop * 1.6, 9)
    c = np.array(color, float) * (1 - .17 * down)
    dish = (y / H - .5) * (-.10 if down < .5 else .16)                    # the finger rests in a shallow dish
    face = c[None, None] * (1 + dish + WEAR * .022 + GRAIN * .014)[..., None]
    edge = np.clip(1 + d / 6, 0, 1); lit = slope(d)
    face *= (1 + edge * lit * (-.55 if down < .5 else -.25) * -1)[..., None]
    rub = np.clip((edge - .35) * 1.4 + WEAR * .32 - .42, 0, 1) * .75 + MARKS * .16
    face = face * (1 - rub[..., None]) + np.array(worn, float) * rub[..., None]
    if light: face += (np.exp(-((y - H * .95) / (H * .55)) ** 2) * light)[..., None] * np.array((255, 170, 84)) * .15 + light * np.array(color) * .10
    if down: face *= (1 - .42 * np.exp(-np.clip(y - 5, 0, None) / 7) * down)[..., None]          # shadow of the edge of the hole
    a = over(a, face, inside(d)); a = over(a, (255, 240, 214), inside(np.abs(box(H, W, 1, 1, W - 1, H - 1, 10)) + .1) * .10 * (y > H * .5))
    save(name, a)


CREAM, DARK = (205, 190, 156), (66, 58, 55)
for name, color, worn in (('key_light', CREAM, (238, 226, 198)), ('key_dark', DARK, (124, 108, 96))):
    key(name, color, worn); key(name + '_hover', color, worn, 0, 1); key(name + '_pressed', color, worn, 1, .5)
key('key_off', (44, 41, 41), (60, 56, 54))

# The key that Enter will press: a small lamp on its left and a warm edge.
a = empty(H, W); y, x = grid(H, W); r = np.hypot(x - 34, y - 50)
a = over(a, (255, 166, 66), np.clip(np.exp(-(r / 19) ** 2) * .55, 0, 1)); a = over(a, (52, 26, 14), inside(r - 9)); a = over(a, (255, 190, 92), inside(r - 7)); a = over(a, (255, 240, 206), np.exp(-((x - 32) ** 2 + (y - 47) ** 2) / 9))
a = over(a, (255, 176, 80), inside(np.abs(box(H, W, 3, 2, W - 3, H - 4, 10)) - 1) * .75); save('key_focus', a)


def panel(w=1200, h=1000):
    """Painted steel, touched for years. Four screws hold it."""
    d = box(h, w, 14, 10, w - 14, h - 18, 16); y, x = grid(h, w); a = empty(h, w)
    a = over(a, (0, 0, 0), np.clip(1 - box(h, w, 18, 18, w - 18, h - 14, 16) / 13, 0, 1) ** 2 * .55)
    big, small = soft(h, w, 150), soft(h, w, 5)
    c = np.array((57, 51, 50), float) * (1 + big * .05 + small * .028 + rng.normal(0, .016, (h, w)))[..., None]
    c *= (1.10 - .22 * y / h)[..., None]; edge = np.clip(1 + d / 5, 0, 1); c *= (1 + edge * slope(d) * .7)[..., None]
    bare = np.clip((np.clip(1 + d / 16, 0, 1) - .3) * 1.1 + soft(h, w, 34) * .3 + small * .12 - .62, 0, 1) * .8 + scratches(h, w, 60, 90) * .13
    c = c * (1 - bare[..., None]) + np.array((138, 122, 106)) * bare[..., None]
    a = over(a, c, inside(d))
    for sx, sy, turn in ((46, 42, .5), (w - 46, 42, 1.9), (46, h - 50, 2.6), (w - 46, h - 50, .9)):
        r = np.hypot(x - sx, y - sy); a = over(a, (18, 16, 16), inside(r - 13) * .8)
        metal = np.array((126, 116, 106)) * (1.15 - .5 * (y - sy + 11) / 22 + small * .04)[..., None]; a = over(a, metal, inside(r - 10.5))
        slot = np.abs((x - sx) * np.sin(turn) - (y - sy) * np.cos(turn)); a = over(a, (28, 25, 25), inside(slot - 1.6) * inside(r - 9))
    save('panel', a)


def paper(name, light, w=760, h=300):
    """A card of the host: cheap thick paper, a little dirty where the fingers hold it."""
    ragged = soft(h, w, 5) * .2; d = box(h, w, 12, 8, w - 12, h - 16, 5) + ragged; y, x = grid(h, w); a = empty(h, w)
    a = over(a, (0, 0, 0), np.clip(1 - box(h, w, 14, 16, w - 14, h - 13, 6) / 11, 0, 1) ** 2 * .6)
    c = np.array((222, 208, 176), float) * (1 + soft(h, w, 70) * .022 + soft(h, w, 9) * .012 + rng.normal(0, .014, (h, w)))[..., None]
    old = np.clip(1 + d / 34, 0, 1) ** 2 * (.8 + soft(h, w, 30) * .4); c = c * (1 - old[..., None] * .26) + np.array((128, 84, 44)) * old[..., None] * .26
    fibers = scratches(h, w, 90, 16); c *= (1 - fibers * .05)[..., None]; c *= (1.03 - .08 * y / h)[..., None]
    c *= (1 + np.clip(1 + d / 3, 0, 1) * slope(d) * .16)[..., None]
    if light: c = c * 1.07 + np.array((10, 6, 0))
    a = over(a, c, inside(d))
    if light: a = over(a, (196, 92, 34), inside(np.abs(d + 9) - 1.6) * .8)
    save(name, a)


def tape(w=420, h=92):
    """Masking tape with torn ends for the title."""
    y, x = grid(h, w); torn = np.asarray(soft(h, 1, 6)) * 5 + soft(h, w, 4) * 1.2; d = np.maximum(np.maximum(9 + torn - x, x - (w - 9 + torn)), np.maximum(8 - y, y - (h - 12)))
    a = over(empty(h, w), (0, 0, 0), np.clip(1 - (d + 0) / 8, 0, 1) ** 2 * .3 * (y > 14))
    c = np.array((206, 184, 134), float) * (1 + soft(h, w, 40) * .03 + rng.normal(0, .012, (h, w)) + np.asarray(soft(h, w // 1, 3)) * .02 + (np.sin(x * .9 + soft(h, w, 20)) * .018))[..., None]
    save('tape', over(a, c, inside(d) * .97))


def fader():
    w, h = 44, 72; y, x = grid(h, w); t = y / h
    for name, k in (('fader', 1.0), ('fader_hover', 1.12)):
        a = over(empty(h, w), (0, 0, 0), np.clip(1 - box(h, w, 6, 8, w - 6, h - 5, 6) / 6, 0, 1) ** 2 * .6)
        d = box(h, w, 5, 4, w - 5, h - 8, 6); ribs = 1 + .16 * np.sin(y * 1.05) * (np.abs(y - h / 2 + 2) > 9)
        c = np.array(CREAM, float) * k * (ribs * (1.12 - .34 * np.abs(x / w - .42) * 2) + rng.normal(0, .015, (h, w)))[..., None]; c *= (1 + np.clip(1 + d / 4, 0, 1) * slope(d) * .4)[..., None]
        a = over(a, c, inside(d)); a = over(a, (150, 44, 30), inside(np.abs(x - w / 2) - 2) * inside(np.abs(y - h / 2 + 2) - 26)); save(name, a)


def slot(name, color, glow, w=500, h=20):
    """The slit of a fader. The lit part shows how much is on."""
    a = over(empty(h, w), (232, 214, 180), inside(box(h, w, 0, 1, w, h, 8)) * .10); d = box(h, w, 1, 1, w - 1, h - 2, 7); y, x = grid(h, w)
    c = np.array(color, float) * (.72 + .5 * (y / h if not glow else 1 - np.abs(y / h - .5)))[..., None]; save(name, over(a, c, inside(d)))


panel(); paper('card', 0); paper('card_active', 1); tape(); fader(); slot('slot', (20, 18, 18), 0); slot('slot_lit', (214, 128, 52), 1); slot('slot_lit_hover', (246, 160, 74), 1)
