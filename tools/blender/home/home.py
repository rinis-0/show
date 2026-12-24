"""The flat of the host: a living room, a kitchen behind the opening, a hall and a bedroom.
Usage: Blender -b --factory-startup --python-exit-code 1 --python home.py -- ../../../game/assets home.blend
Writes home.blend for light.py. Zero is the far left corner of the living room, x right, y up, z to the viewer.
"""
import json
import sys; sys.dont_write_bytecode = True
from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
from kit import Kit, PRINTS, TILES, newell, pack, unit

GAME, OUT = (Path(a).resolve() for a in sys.argv[sys.argv.index('--') + 1:][:2])
k = Kit(); rng = k.rng; HIGH = 2.5


# ---- Walls -------------------------------------------------------------------------------------

def floor(x0, z0, x1, z1, material, ceiling='ceiling'):
    k.sheet([(x0, 0, z1), (x1, 0, z1), (x1, 0, z0), (x0, 0, z0)], material); k.sheet([(x0, HIGH, z0), (x1, HIGH, z0), (x1, HIGH, z1), (x0, HIGH, z1)], ceiling)


def board(a, b, material='pine', low=0.0, tall=.07, holes=()):
    """A skirting board along a wall, or a strip under the ceiling."""
    a, b = np.array(a, float), np.array(b, float); long = np.linalg.norm(b - a); way = (b - a) / long; free = sorted(holes); at = 0.0
    for h in [*free, (long, long)]:
        if h[0] - at > .02: m = a + way * (at + h[0]) / 2; k.box((m[0] - way[1] * .007, low + tall / 2, m[1] + way[0] * .007), (h[0] - at, tall, .014), material, .004, 'x', yaw=np.degrees(np.arctan2(-way[1], way[0])))
        at = h[1]


def room(points, material, holes={}, skirting='pine', cornice='pine', skip=()):
    """Walls through the points (x, z), clockwise from above. Holes and skips by the number of a wall."""
    for i, (a, b) in enumerate(zip(points, points[1:] + points[:1])):
        if i in skip: continue
        q = holes.get(i, ()); k.wall(a, b, material, 0, HIGH, q); doors = [h[:2] for h in q if h[2] <= .3]
        if skirting: board(a, b, skirting, 0, .07, doors)
        if cornice: board(a, b, cornice, HIGH - .045, .045, [h[:2] for h in q if h[3] >= HIGH - .01])


def reveal(x0, z0, x1, z1, low, high, material, sill=False):
    """The inner sides of a hole in a wall. The box of air goes from one corner to the other."""
    along_x = abs(x1 - x0) > abs(z1 - z0); a, b = ((x0, z0), (x1, z1))
    if along_x: k.sheet([(x0, low, z1), (x0, low, z0), (x0, high, z0), (x0, high, z1)], material); k.sheet([(x1, low, z0), (x1, low, z1), (x1, high, z1), (x1, high, z0)], material)
    else: k.sheet([(x0, low, z0), (x1, low, z0), (x1, high, z0), (x0, high, z0)], material); k.sheet([(x1, low, z1), (x0, low, z1), (x0, high, z1), (x1, high, z1)], material)
    k.sheet([(x0, high, z0), (x1, high, z0), (x1, high, z1), (x0, high, z1)], material)
    if sill: k.sheet([(x0, low, z1), (x1, low, z1), (x1, low, z0), (x0, low, z0)], material)
    else: k.sheet([(x0, low, z1), (x1, low, z1), (x1, low, z0), (x0, low, z0)], 'floor_planks')


def frame(w, high, depth=.02, wide=.075, material='pine'):
    """Boards around an opening, in the plane of the wall. The middle of the opening is at x = 0."""
    for s in (-1, 1): k.box((s * (w / 2 + wide / 2), high / 2, depth / 2), (wide, high, depth), material, .005)
    k.box((0, high + wide / 2, depth / 2), (w + wide * 2, wide, depth), material, .005, 'x')


WINDOW, KITCHEN_WINDOW, BED_WINDOW = (2.55, 4.15, .85, 2.15), (1.95, 2.75, 1.12, 2.02), (3.0, 4.3, .85, 2.15)       # from, to, bottom, top


def walls():
    floor(0, 0, 5.5, 5.0, 'carpet_beige'); k.sheet([(3.7, 0, 0), (5.5, 0, 0), (5.5, 0, -.35), (3.7, 0, -.35)], 'carpet_beige'); k.sheet([(3.7, HIGH, -.35), (5.5, HIGH, -.35), (5.5, HIGH, 0), (3.7, HIGH, 0)], 'ceiling')
    floor(0, -2.9, 3.0, -.12, 'floor_planks'); floor(1.5, 5.12, 3.5, 6.9, 'floor_planks'); floor(5.62, 2.2, 8.3, 5.0, 'floor_planks')
    # Living room: the back wall with the opening, the pillar with the calendar, the niche of the sofa, then around.
    room([(0, 0), (3.7, 0), (3.7, -.35), (5.5, -.35), (5.5, 5.0), (0, 5.0)], 'pine_panel', {0: [(.95, 3.0, 0, 2.28)], 3: [(4.35, 5.15, 0, 2.05)], 4: [(2.4, 3.6, 0, 2.15)], 5: [(5 - WINDOW[1], 5 - WINDOW[0], *WINDOW[2:])]}, cornice='pine')
    reveal(.95, -.12, 3.0, 0, 0, 2.28, 'pine'); reveal(1.9, 5.0, 3.1, 5.12, 0, 2.15, 'pine'); reveal(5.5, 4.0, 5.62, 4.8, 0, 2.05, 'cabinet')
    k.box((1.975, 2.28, -.06), (2.05, .03, .15), 'cabinet', .006, 'x')
    room([(0, -2.9), (3.0, -2.9), (3.0, -.12), (0, -.12)], 'ceiling', {0: [(*KITCHEN_WINDOW[:2], *KITCHEN_WINDOW[2:])], 2: [(0, 2.05, 0, 2.28)]}, 'cabinet', None)
    room([(1.5, 5.12), (3.5, 5.12), (3.5, 6.9), (1.5, 6.9)], 'wallpaper', {0: [(.4, 1.6, 0, 2.15)]}, 'cabinet', 'cabinet')
    room([(5.62, 2.2), (8.3, 2.2), (8.3, 5.0), (5.62, 5.0)], 'wallpaper', {1: [(BED_WINDOW[0] - 2.2, BED_WINDOW[1] - 2.2, *BED_WINDOW[2:])], 3: [(.2, 1.0, 0, 2.05)]}, 'cabinet', 'cabinet')
    with k.at(2.5, 0, 5.0, 180): frame(1.2, 2.15)
    with k.at(2.5, 0, 5.12): frame(1.2, 2.15, material='cabinet')
    with k.at(5.5, 0, 4.4, -90): frame(.8, 2.05, material='cabinet')
    with k.at(5.62, 0, 4.4, 90): frame(.8, 2.05, material='cabinet')
    for x, z in ((3.0, .008), (.95, .008)): k.box((x + (.03 if x > 2 else -.03), 1.14, z), (.06, 2.28, .016), 'pine', .005)
    k.box((1.975, 2.31, .008), (2.17, .06, .016), 'pine', .005, 'x'); k.box((3.7, 1.25, .0), (.03, 2.5, .03), 'pine', .006)


def door(material='cabinet', w=.78, high=2.02):
    """A door leaf with panels, the hinges at x = 0, it looks to +z."""
    k.box((w / 2, high / 2, 0), (w, high, .038), material, .004)
    for side in (-1, 1):
        for y, h in ((.52, .72), (1.45, .92)):
            for s in (-1, 1): k.box((w / 2 + s * .235, y, side * .021), (.03, h, .014), material, .005); k.box((w / 2, y + s * (h / 2 - .015), side * .021), (.5, .03, .014), material, .005, 'x')
        k.box((w - .065, 1.0, side * .022), (.035, .16, .008), 'brass+', .003); k.tube([(w - .065, 1.03, side * .02), (w - .065, 1.03, side * .055), (w - .09, 1.03, side * .062), (w - .17, 1.03, side * .062)], .009, 'brass+', 8, 1)


def doors():
    with k.at(5.66, 0, 4.86, 6): door()                                                             # the bedroom, always open
    k.solid((6.05, 1, 4.88), (.8, 2, .06))
    with k.at(1.5, 0, 6.0, 90):                                                                      # the bathroom, closed
        frame(.72, 2.02, material='cabinet')
        with k.at(-.36, 0, .012): door(w=.72)
        k.box((0, .004, .04), (.72, .008, .02), 'dark', .002, 'x')
    with k.at(2.5, 0, 6.9, 180):                                                                     # the way out: padded, with a chain and an eye
        frame(.92, 2.08, .03, .09, 'cabinet'); k.box((0, 1.04, .012), (.92, 2.08, .024), 'dark', .002); k.cushion((0, 1.04, .03), (.90, 2.05, .05), 'leather', .02, .004, .001, 8)
        for x in (-.41, .41):
            for y in np.arange(.08, 2.05, .164): k.lathe((x, y, .054), [(.011, 0), (.009, .005), (.0, .008)], 'brass+', 8, (0, 90, 0))
        k.lathe((0, 1.52, .056), [(.017, 0), (.015, .008), (.007, .009), (0, .009)], 'brass+', 12, (0, 90, 0)); k.box((-.36, 1.06, .06), (.10, .15, .03), 'dark+', .006); k.tube([(-.36, 1.02, .07), (-.36, 1.02, .11), (-.33, 1.02, .118), (-.22, 1.02, .118)], .010, 'steel+', 8, 1); k.lathe((-.36, 1.10, .074), [(.016, 0), (.016, .012), (.006, .013), (0, .013)], 'brass+', 12, (0, 90, 0))
        k.tube([(-.42, 1.32, .07), (-.36, 1.27, .08), (-.31, 1.16, .07), (-.33, 1.12, .066)], .004, 'steel+', 6, 2); k.box((-.44, 1.32, .06), (.05, .03, .03), 'steel+', .004); k.box((0, .012, .06), (.92, .024, .08), 'cabinet', .004, 'x')
    k.box((2.5, .008, 6.45), (.72, .016, .44), 'umber', .006, 'x'); [k.box((2.5, .017, 6.27 + i * .06), (.66, .006, .02), 'brown', .002, 'x') for i in range(7)]


def window(w, high, low, sashes=2, deep=.12, radiator=True, sill=.2):
    """A window in a wall that looks to +z, the wall is at z = 0. The zero is on the floor in the middle."""
    y = low + high / 2; bar = .055
    with k.at(0, 0, -deep + .03):
        for s in (-1, 1): k.box((s * (w / 2 - bar / 2), y, 0), (bar, high, .05), 'frame+', .006); k.box((0, y + s * (high / 2 - bar / 2), 0), (w, bar, .05), 'frame+', .006, 'x')
        step = w / sashes; [k.box((-w / 2 + step * i, y, 0), (.09, high - .10, .046), 'frame+', .006) for i in range(1, sashes)]
        for i in range(sashes):
            x = -w / 2 + step * (i + .5); ww, hh = step - .055, high - .085
            for s in (-1, 1): k.box((x + s * (ww / 2 - .02), y, .022), (.042, hh, .034), 'frame+', .006); k.box((x, y + s * (hh / 2 - .02), .022), (ww, .042, .034), 'frame+', .006, 'x')
            k.box((x + ww / 2 - .02, y - .02, .044), (.014, .10, .014), 'brass+', .003)
            with k.named('Glass'): k.sheet([(x - ww / 2, y - hh / 2, .02), (x + ww / 2, y - hh / 2, .02), (x + ww / 2, y + hh / 2, .02), (x - ww / 2, y + hh / 2, .02)], 'glass')
    for s in (-1, 1): k.sheet([(s * w / 2, low, 0), (s * w / 2, low, -deep), (s * w / 2, low + high, -deep), (s * w / 2, low + high, 0)][::s], 'ceiling')     # the sides of the hole
    k.sheet([(-w / 2, low + high, -deep), (w / 2, low + high, -deep), (w / 2, low + high, 0), (-w / 2, low + high, 0)], 'ceiling')
    k.box((0, low - .015, sill / 2 - deep / 2), (w + .16, .032, sill + deep), 'frame+', .008, 'x')
    if radiator:
        for i in range(11): k.cushion(((i - 5) * .082, .42, .085), (.074, .50, .09), 'radiator+', .03, .0, 0, 1)
        for yy in (.22, .62): k.tube([(-.46, yy, .085), (.46, yy, .085)], .018, 'radiator+', 8)
        k.tube([(-.46, .62, .085), (-.60, .62, .085), (-.62, .62, .06), (-.62, 2.46, .05)], .014, 'radiator+', 8); k.tube([(-.46, .22, .085), (-.58, .22, .085), (-.60, .20, .06), (-.60, .0, .05)], .014, 'radiator+', 8); k.solid((0, .45, .10), (1.0, .9, .2))


def curtain(x0, x1, top, bottom, material, folds, deep=.035, tie=0.0, seed=1.0):
    """Hanging cloth. Tie: how far it is pulled to its outer edge at a third of the height."""
    n = folds * 6; t = np.linspace(0, 1, n + 1); rows = []; places = []
    for y in np.linspace(0, 1, 9):
        pull = tie * np.exp(-((y - .34) / .24) ** 2); wide = 1 - pull; x = x0 + (x1 - x0) * t * wide; wave = np.sin(t * folds * 2 * np.pi + .5 * np.sin(y * 3 + seed)) * deep * (.55 + .45 * y) + .010 * np.sin(t * 9 + y * 5 + seed); rows.append(np.stack([x, np.full(n + 1, bottom + (top - bottom) * (1 - y)), wave], -1)); places.append(np.stack([t * abs(x1 - x0) * 1.5, np.full(n + 1, y * (top - bottom))], -1))
    places = np.array(places); mat, uv = k.spot(material, 1) if material != 'tulle' else ('tulle', lambda q: q * 2.5); k.grid(mat, rows[::-1], uv(places[::-1]), flip=x1 < x0, angle=80)


def windows():
    with k.at(0, 0, (WINDOW[0] + WINDOW[1]) / 2, 90):
        window(1.6, 1.3, .85, 2); k.tube([(-1.12, 2.33, .13), (1.12, 2.33, .13)], .014, 'brass+', 10)
        for s in (-1, 1): k.lathe((s * 1.13, 2.33, .13), [(0, -.03), (.024, -.01), (.024, .01), (0, .03)], 'brass+', 12, (0, 0, 90))
        for s in (-1, 1):
            with k.at(0, 0, .14): curtain(s * 1.06, s * .56, 2.32, .06, 'curtain_mustard', 5, .035, .12, s)
        with k.named('Tulle'), k.at(0, 0, .075): curtain(-.86, .86, 2.31, .92, 'tulle', 13, .016)
        with k.at(.42, .867, .09): k.lathe((0, 0, 0), [(.0, 0), (.045, 0), (.06, .085), (.066, .085), (.066, .10), (.055, .10), (.052, .085), (0, .085)], 'clay', 16); [k.cushion((x, .085 + h / 2, z), (w, h, w), 'cactus', w * .48, 0, .002, 1) for x, z, w, h in ((0, 0, .062, .15), (.033, .012, .036, .07), (-.03, -.01, .032, .05))]
        k.box((-.40, .885, .08), (.13, .035, .19), 'navy', .006, yaw=14); k.box((-.40, .915, .08), (.12, .025, .18), 'wine', .006, yaw=-6)
    with k.at((KITCHEN_WINDOW[0] + KITCHEN_WINDOW[1]) / 2, 0, -2.9):
        window(.8, .9, 1.12, 2, radiator=False, sill=.10)
        with k.at(0, 0, .09): k.tube([(-.52, 2.12, 0), (.52, 2.12, 0)], .008, 'brass+', 8); curtain(-.49, .49, 2.12, 1.90, 'linen', 9, .018)
        with k.named('Tulle'), k.at(0, 0, .07): k.tube([(-.42, 1.60, 0), (.42, 1.60, 0)], .004, 'tulle', 6); curtain(-.41, .41, 1.60, 1.17, 'tulle', 9, .012)
    with k.at(8.3, 0, (BED_WINDOW[0] + BED_WINDOW[1]) / 2, -90):
        window(1.3, 1.3, .85, 2); k.tube([(-1.0, 2.33, .13), (1.0, 2.33, .13)], .014, 'brass+', 10)
        for s in (-1, 1):
            with k.at(0, 0, .14): curtain(s * .95, s * .50, 2.32, .30, 'blanket', 4, .035, .1, s)
        with k.named('Tulle'), k.at(0, 0, .075): curtain(-.72, .72, 2.31, .92, 'tulle', 11, .016)


# ---- Furniture. Zero is on the floor in the middle, the front looks to +z. -----------------------

def sofa(w, seats):
    """Plaid, with round arms, on low feet. The colors are from the reference: wine, brown and cream."""
    d = .92; arm = .24; inner = w - arm * 2
    k.cushion((0, .245, .02), (w - .10, .25, d - .10), 'plaid', .03, .0, .002, 6); k.box((0, .115, .0), (w - .16, .05, d - .18), 'umber', .004)
    for x in (-w / 2 + .10, w / 2 - .10):
        for z in (-d / 2 + .10, d / 2 - .10): k.lathe((x, 0, z), [(.018, 0), (.028, .10)], 'cabinet', 10)
    for i in range(seats):
        x = -inner / 2 + inner / seats * (i + .5); s = inner / seats
        k.cushion((x, .425, .075), (s - .006, .17, d - .20), 'plaid', .060, .022, .003, 6, sag=.018); k.cushion((x, .70, -.255), (s - .004, .50, .24), 'plaid', .095, .035, .005, 6, (0, -13, 0))
    k.cushion((0, .48, -d / 2 + .075), (inner + .10, .72, .13), 'plaid', .05, .004, .002, 8, (0, -5, 0))
    roll = [(.085, .12), (.085, .50)] + [(.018 + .118 * np.cos(a), .575 + .105 * np.sin(a)) for a in np.linspace(-.72, np.pi + .62, 16)] + [(-.085, .47), (-.085, .12)]
    for s in (-1, 1):
        with k.at(s * (w / 2 - arm / 2 + .015), 0, .015): k.push((0, 0, 0), [(s * x, y) for x, y in roll][::s], d - .05, 'plaid', soft=62, swell=.018)
    k.solid((0, .30, 0), (w, .60, d)); k.solid((0, .6, -d / 2 + .12), (w, .8, .24))


def pillow(material, size=.42): k.cushion((0, 0, 0), (size, size, .15), material, .07, .03, .006, 5)


def coffee_table():
    w, d, h = 1.18, .62, .43; [k.box((0, h - .02, (i - 1.5) * d / 4), (w, .036, d / 4 - .002), 'pine', .006, 'x') for i in range(4)]; k.box((0, h - .075, 0), (w - .16, .07, d - .14), 'pine', .005, 'x')
    for x in (-w / 2 + .09, w / 2 - .09):
        for z in (-d / 2 + .08, d / 2 - .08): k.box((x, (h - .04) / 2, z), (.075, h - .04, .075), 'pine', .012)
    k.solid((0, h / 2, 0), (w, h, d))
    with k.at(.12, h, -.03): magazines()
    with k.at(.44, h, -.19, -62): remote()
    with k.at(-.15, h, -.19): mug('teal', .75)
    with k.at(-.44, h, .16, 24): glasses()


def magazines():
    for i, (n, yaw, x, z) in enumerate(((2, -14, 0, 0), (0, 9, .02, .01), (3, -4, -.02, .015), (1, 22, .03, -.01))): k.box((x, .005 + i * .010, z), (.21, .009, .28), 'paper', .002, yaw=yaw); k.card(f'cover{n}', (x, .0105 + i * .010, z), (.208, .278), (yaw, -90, 0))
    with k.at(-.27, .001, .0, 34): k.box((0, .006, 0), (.25, .012, .34), 'news', .003); k.card((.5, 0, .5, 1), (0, .0135, 0), (.248, .338), (0, -90, 0), 'newspaper')


def remote(): k.box((0, .010, 0), (.050, .020, .17), 'dark', .006); [k.box((-.014 + i % 3 * .014, .0215, -.055 + i // 3 * .016), (.009, .004, .009), 'grey' if i else 'red', .002) for i in range(18)]


def mug(color, tea=0.0):
    k.lathe((0, 0, 0), [(0, .002), (.034, 0), (.040, .008), (.041, .088), (.038, .090), (.036, .086), (.035, .012), (0, .010)], color + '+', 20); k.tube([(.038, .072, 0), (.062, .072, 0), (.072, .052, 0), (.062, .028, 0), (.038, .024, 0)], .006, color + '+', 8, 2)
    if tea: k.lathe((0, 0, 0), [(.0355, .092 * tea), (0, .092 * tea + .0001)], 'tea+', 20)


def glasses():
    for s in (-1, 1): k.tube([(s * .034 + .026 * np.cos(a), .022 + .020 * np.sin(a), 0) for a in np.linspace(0, 2 * np.pi, 17)], .0018, 'umber', 6); k.tube([(s * .060, .026, 0), (s * .062, .024, -.05), (s * .058, .006, -.12)], .0016, 'umber', 6)
    k.tube([(-.008, .026, 0), (.008, .026, 0)], .0016, 'umber', 6)


def tv_stand():
    """Pine, two doors, a shelf with the video recorder and a drawer, like in the reference. On it stands the TV set."""
    w, d, h = 1.16, .50, .56; k.box((0, h - .018, 0), (w + .05, .036, d + .04), 'pine', .008, 'x'); k.box((0, .035, 0), (w - .06, .07, d - .06), 'pine', .004, 'x')
    for x in (-w / 2 + .012, -.225, .225, w / 2 - .012): k.box((x, h / 2 + .01, -.005), (.024, h - .06, d - .02), 'pine', .003)
    k.box((0, h / 2, -d / 2 + .015), (w, h - .06, .012), 'pine', .002); [k.box((0, y, -.005), (w - .04, .020, d - .03), 'pine', .003, 'x') for y in (.075, .235, .385)]
    for s in (-1, 1):
        k.box((s * .402, .29, d / 2 - .008), (.335, .43, .022), 'pine', .006); [k.box((s * .402 + a * .125, .29, d / 2 + .008), (.045, .40, .012), 'pine', .005) for a in (-1, 1)]; [k.box((s * .402, .29 + a * .185, d / 2 + .008), (.21, .045, .012), 'pine', .005, 'x') for a in (-1, 1)]
        k.lathe((s * .275, .30, d / 2 + .014), [(.006, 0), (.006, .010), (.014, .016), (.012, .026), (0, .028)], 'brass+', 12, (0, 90, 0))
    k.box((0, .155, d / 2 - .008), (.425, .125, .022), 'pine', .006, 'x'); k.lathe((0, .155, d / 2 + .003), [(.006, 0), (.006, .010), (.014, .016), (.012, .026), (0, .028)], 'brass+', 12, (0, 90, 0))
    k.box((0, .287, .04), (.39, .085, .30), 'dark', .005); k.card('vcr', (0, .287, .1915), (.385, .080), material='prints_lit'); k.box((-.02, .345, .02), (.21, .026, .12), 'black', .003, yaw=8); k.box((0, .415, .06), (.19, .026, .105), 'black', .003, yaw=-5); k.box((.02, .442, .06), (.19, .026, .105), 'dark', .003, yaw=4); k.card('note_work', (.02, .442, .1135), (.10, .018), (4, 0, 0))
    for i in range(7): k.box((-.17 + i * .028, .455, .08), (.026, .105, .19), 'black' if i % 3 else 'dark', .002)
    k.card('tapes', (-.086, .455, .1765), (.196, .105)); k.solid((0, .55, 0), (w, 1.1, d)); tv(h)


def tv(y):
    """A big old set. The glass itself is a node of the scene: SCREEN below must be the same there."""
    with k.at(-.06, y, .01):
        k.push((0, .30, .0875), [(-.36, -.285), (.36, -.285), (.375, -.27), (.375, .27), (.36, .285), (-.36, .285), (-.375, .27), (-.375, -.27)], .195, 'black', soft=50); k.push((0, .29, -.09), [(-.31, -.255), (.31, -.255), (.33, -.23), (.30, .22), (.27, .24), (-.27, .24), (-.30, .22), (-.33, -.23)], .20, 'black', soft=50); k.box((0, .27, -.21), (.40, .36, .08), 'black', .03)
        o, i, z = (.345, .255), (.300, .222), .212                                                    # the frame goes down to the glass
        [k.box((s * .3585, .30, .199), (.027, .57, .027), 'black', .006) for s in (-1, 1)]; k.box((0, .579, .199), (.70, .012, .027), 'black', .005); k.box((0, .042, .199), (.70, .054, .027), 'black', .005)
        for a, b_ in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))): q = [(a[0] * o[0], .318 + a[1] * o[1], z), (b_[0] * o[0], .318 + b_[1] * o[1], z), (b_[0] * i[0], .325 + b_[1] * i[1], z - .022), (a[0] * i[0], .325 + a[1] * i[1], z - .022)]; k.mesh('gloss', q, [[0, 1, 2, 3]], [k.spot('dark+', .7)[1](np.array(q)[:, :2])], 10)
        k.card('tv_panel', (0, .042, .2140), (.62, .046)); [k.box((s * .3, .006, .08), (.06, .012, .2), 'rubber', .003) for s in (-1, 1)]
        k.box((.10, .600, .02), (.14, .028, .09), 'dark', .008); k.lathe((.10, .614, .02), [(.024, 0), (.018, .018), (0, .022)], 'dark', 12); [k.tube([(.10, .63, .02), (.10 + s * .24, .98, -.03)], .0028, 'steel+', 6) for s in (-1, 1)]; [k.lathe((.10 + s * .24, .98, -.03), [(0, -.005), (.005, 0), (0, .005)], 'black', 8) for s in (-1, 1)]
        k.box((.30, .622, .06), (.075, .05, .10), 'cream', .003, yaw=18)


def end_table():
    w, d, h = .50, .46, .54; k.box((0, h - .016, 0), (w, .032, d), 'pine', .007, 'x'); k.box((0, h / 2 + .02, 0), (w - .06, h - .08, d - .06), 'pine', .004); k.box((0, .02, 0), (w - .10, .04, d - .10), 'umber', .003); k.box((0, h - .12, d / 2 - .026), (w - .10, .13, .016), 'pine', .005, 'x'); k.box((0, .22, d / 2 - .026), (w - .10, .30, .016), 'pine', .005)
    for y in (h - .12, .34): k.lathe((0, y, d / 2 - .018), [(.005, 0), (.005, .008), (.012, .014), (0, .022)], 'brass+', 10, (0, 90, 0))
    k.solid((0, h / 2, 0), (w, h, d))


def table_lamp(glow, k_size=1.0, base='ivory+'):
    """A ceramic belly, a brass neck and a pleated shade. Zero is under the base."""
    s = k_size; k.lathe((0, 0, 0), [(a * s, b * s) for a, b in ((.0, 0), (.075, 0), (.078, .014), (.050, .024), (.044, .034), (.072, .07), (.088, .115), (.084, .165), (.052, .215), (.026, .240), (.030, .252), (.018, .262))], base, 24)
    k.lathe((0, 0, 0), [(.011 * s, .255 * s), (.011 * s, .33 * s)], 'brass+', 10); k.lathe((0, .30 * s, 0), [(.185 * s, 0), (.105 * s, .235 * s)], glow, 28, turns=5, angle=80)
    for r, y in ((.186, .30), (.106, .535)): k.tube([(r * s * np.cos(a), y * s, r * s * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 29)], .0028 * s, 'mustard', 6)
    k.tube([(.05 * s, .30 * s, .03 * s), (.05 * s, .20 * s, .03 * s)], .0012, 'brass+', 5); k.lathe((.05 * s, .185 * s, .03 * s), [(0, 0), (.006, .006), (.003, .018)], 'brass+', 8)


def ceiling_fan():
    """Four blades and three glass tulips, two chains hang down."""
    k.lathe((0, -.07, 0), [(.02, 0), (.065, .02), (.075, .07)], 'brass+', 20); k.lathe((0, -.20, 0), [(.011, 0), (.011, .14)], 'brass+', 10); k.lathe((0, -.31, 0), [(.03, 0), (.095, .015), (.115, .05), (.105, .09), (.04, .115)], 'brass+', 24)
    for i in range(4):
        with k.at(0, -.262, 0, 27 + i * 90): k.box((.15, 0, 0), (.13, .008, .035), 'brass+', .003, 'x'); k.box((.42, .004, 0), (.46, .010, .125), 'cabinet', .004, 'x', roll=0, pitch=11)
    k.lathe((0, -.37, 0), [(.0, 0), (.045, .008), (.05, .06)], 'brass+', 18)
    for i in range(3):
        with k.at(0, -.35, 0, 10 + i * 120): k.tube([(.03, .01, 0), (.075, .015, 0), (.10, -.01, 0)], .009, 'brass+', 8, 1); k.lathe((.105, -.012, 0), [(.018, 0), (.030, -.02), (.044, -.055), (.056, -.085)], 'shade_ceiling', 18, (0, 0, 22), flip=True, angle=80)
    for x, y in ((.02, .27), (-.025, .20)): k.tube([(x, -.37, .03), (x, -.37 - y, .03)], .0014, 'brass+', 5); k.lathe((x, -.385 - y, .03), [(0, 0), (.007, .006), (.004, .020)], 'brass+', 8)


def framed(name, w, h, wide=.028, material='cabinet', paper=True):
    """A picture on a wall that looks to +z. The size is the size of the print."""
    m = .02 if paper else 0; ww, hh = w + m * 2, h + m * 2; k.box((0, 0, .006), (ww, hh, .010), 'paper', .001, skip='-z')
    for s in (-1, 1): k.box((s * (ww / 2 + wide / 2), 0, .011), (wide, hh + wide * 2, .022), material, .005); k.box((0, s * (hh / 2 + wide / 2), .011), (ww, wide, .022), material, .005, 'x')
    k.card(name, (0, 0, .0125), (w, h))


def plate(kind='switch'):
    k.box((0, 0, .005), (.085, .085, .010), 'white+', .004); k.box((0, 0, .012), (.036, .055, .010), 'cream+', .003, pitch=6) if kind == 'switch' else [k.lathe((x, 0, .010), [(.007, 0), (.006, .001), (0, .001)], 'black', 8, (0, 90, 0)) for x in (-.012, .012)]


def books_row(x, y, z, w, name, h=.225, deep=.17): k.box((x, y + h / 2 - .01, z - deep / 2), (w, h - .03, deep), 'umber', .002); k.card(name, (x, y + h / 2, z + .001), (w, h))


def shelving():
    """The wall unit by the way out of the room: books, the music centre, tapes and the papers he does not open."""
    w, d, h = 1.62, .36, 1.92; pine = 'cabinet'
    for x in (-w / 2 + .012, -.18, w / 2 - .012): k.box((x, h / 2, 0), (.024, h, d), pine, .003)
    for y in (.05, .52, .90, 1.28, 1.62, h - .012): k.box((0, y, 0), (w - .01, .024, d), pine, .003, 'x')
    k.box((0, h / 2, -d / 2 + .006), (w - .02, h - .02, .010), pine, .001); [k.box((x, .285, d / 2 - .006), (ww, .43, .020), pine, .005) for x, ww in ((-.59, .39), (.12, .46), (.59, .40), (-.29, .19))]; [k.lathe((x, .30, d / 2 + .004), [(.005, 0), (.005, .008), (.012, .014), (0, .022)], 'brass+', 10, (0, 90, 0)) for x in (-.43, .31, .43)]
    with k.at(.33, .532, .0): stereo()
    books_row(-.50, .532, .09, .56, 'books', .27); books_row(-.55, .912, .09, .46, 'books2', .25); k.box((-.27, .912 + .10, .05), (.05, .20, .15), 'wine', .004, roll=9)
    books_row(.21, 1.292, .09, .74, 'tapes', .195, .18); k.box((.68, 1.31, .06), (.19, .026, .105), 'black', .003, yaw=12); k.box((.68, 1.336, .06), (.19, .026, .105), 'dark', .003, yaw=-7)
    with k.at(-.50, 1.292, .05): framed_stand('crew', .20, .14)
    with k.at(-.30, 1.292, .06): k.lathe((0, 0, 0), [(.028, 0), (.03, .01), (.012, .03), (.016, .06), (.04, .09), (.045, .13), (.042, .13), (.037, .09), (0, .07)], 'gold+', 16)              # a cup for something
    books_row(.45, 1.632, .08, .60, 'books', .22); k.box((-.02, 1.632 + .055, .02), (.22, .11, .26), 'cork', .004, yaw=5)
    with k.at(-.50, 1.632, .02): globe()
    with k.at(.30, .912, .02, 4): folder_pile()
    k.solid((0, h / 2, 0), (w, h, d))
    with k.at(-.45, h, 0): k.box((0, .09, 0), (.42, .18, .28), 'leather', .02); k.box((0, .09, .142), (.05, .04, .01), 'brass+', .003)


def framed_stand(name, w, h):
    with k.at(0, h / 2 + .03, 0, 0, -10): framed(name, w, h, .016, 'brass+', False)
    k.box((0, .05, -.03), (.02, .11, .004), 'umber', .001, pitch=24)


def globe():
    k.lathe((0, 0, 0), [(.055, 0), (.05, .012), (.012, .02), (.010, .05)], 'cabinet', 18)
    with k.at(0, .13, 0, 40, 0, 23): k.cushion((0, 0, 0), (.17, .17, .17), 'teal+', .085, 0, 0, 3); k.tube([(.092 * np.sin(a), .092 * np.cos(a), 0) for a in np.linspace(-.1, np.pi + .1, 18)], .004, 'brass+', 6)
    for a, b_, s in ((20, -14, .024), (34, 8, .020), (8, 6, .015), (44, 24, .012), (95, 18, .022), (112, 2, .026), (124, 24, .014), (200, -24, .027), (222, -8, .020), (190, -2, .014), (238, 14, .011), (286, 6, .018), (300, -14, .013)):
        with k.at(0, .13, 0, a, b_): k.lathe((0, 0, .0825), [(s, 0), (s * .8, .0022), (0, .0032)], 'leaf' if s > .017 else 'mustard', 11, (0, 90, 0))


def folder_pile():
    """The contract is in the folder at the bottom, under the script of today. Nobody points at it."""
    k.box((0, .012, 0), (.24, .024, .32), 'cork', .003); k.card('folder', (0, .0255, 0), (.238, .318), (0, -90, 0)); k.box((.0, .012, .161), (.05, .012, .002), 'red', .0005)
    with k.at(.30, 0, .01, -12): k.box((0, .004, 0), (.21, .008, .29), 'paper', .001); k.card('script', (0, .0095, 0), (.208, .288), (0, -90, 0))


def stereo():
    k.box((0, .125, 0), (.36, .25, .24), 'black', .008); k.card('stereo', (0, .125, .1215), (.352, .200)); k.box((0, .238, .11), (.34, .012, .02), 'dark+', .003)
    for s in (-1, 1): k.box((s * .275, .125, .01), (.17, .25, .22), 'black', .006); k.card('speaker', (s * .275, .125, .1215), (.158, .240))
    k.card('cassettes', (.0, .3075, .06), (.27, .108)); k.box((0, .305, 0), (.272, .11, .118), 'dark', .002)


def phone_table():
    w, d, h = .56, .36, .66; k.box((0, h - .014, 0), (w, .028, d), 'cabinet', .006, 'x'); k.box((0, .22, 0), (w - .06, .02, d - .04), 'cabinet', .004, 'x')
    for x in (-w / 2 + .035, w / 2 - .035):
        for z in (-d / 2 + .035, d / 2 - .035): k.box((x, h / 2 - .01, z), (.035, h - .02, .035), 'cabinet', .006)
    with k.at(-.13, h, .0, 8): phone()
    with k.at(.14, h, -.03, -8): k.box((0, .024, 0), (.20, .048, .15), 'dark', .008); k.card('answering', (0, .0495, 0), (.186, .128), (0, -90, 0), 'prints_lit')
    k.box((.13, h + .004, .115), (.10, .008, .09), 'mustard', .002, yaw=6); k.tube([(.10, h + .012, .10), (.17, h + .012, .13)], .0035, 'navy', 6); k.box((0, .27, 0), (.30, .08, .22), 'mustard', .008, yaw=3); k.box((.02, .33, 0), (.28, .035, .20), 'news', .006, yaw=-5); k.solid((0, h / 2, 0), (w, h, d))


def phone():
    """Ivory, with buttons. The number of Nina belongs here."""
    k.push((0, .0, 0), [(-.10, 0), (.10, 0), (.085, .05), (-.085, .05)], .20, 'ivory+', soft=30, swell=.012); k.card('phone_keys', (0, .0512, .035), (.090, .100), (0, -90, 0))
    for s in (-1, 1): k.box((s * .062, .066, -.055), (.03, .034, .045), 'ivory+', .006)
    k.tube([(-.10, .090, -.055), (-.05, .100, -.055), (.05, .100, -.055), (.10, .090, -.055)], .013, 'ivory+', 10, 1); [k.lathe((s * .092, .062, -.055), [(.022, 0), (.029, .012), (.026, .032), (.012, .038)], 'ivory+', 16) for s in (-1, 1)]
    k.tube([(-.105 - .012 + .010 * np.cos(t), .012 + .010 * np.sin(t) + .006, -.05 + t * .0036) for t in np.linspace(0, 40, 150)], .0025, 'ivory', 5)


def bed():
    w, d = 1.08, 2.04; k.box((0, .16, 0), (w, .20, d), 'cabinet', .006, 'z'); k.box((0, .46, -d / 2 - .015), (w + .06, .92, .035), 'cabinet', .010); k.box((0, .26, d / 2 + .015), (w + .06, .50, .035), 'cabinet', .010); [k.box((x, .04, z), (.06, .08, .06), 'cabinet', .006) for x in (-w / 2 + .05, w / 2 - .05) for z in (-.94, .94)]
    k.cushion((0, .345, 0), (w - .04, .20, d - .05), 'linen', .05, .01, .003, 6); k.cushion((0, .395, .32), (w + .10, .17, d - .78), 'blanket', .055, .016, .008, 9); k.cushion((0, .475, -.40), (w + .08, .06, .22), 'linen', .028, .006, .006, 8); k.cushion((.03, .50, -.74), (.68, .15, .42), 'linen', .07, .028, .009, 6, (4, 10, 0)); k.solid((0, .25, 0), (w + .06, .55, d + .06))


def nightstand():
    w, d, h = .42, .36, .52; k.box((0, h - .014, 0), (w, .028, d), 'cabinet', .006, 'x'); k.box((0, h / 2, 0), (w - .04, h - .04, d - .03), 'cabinet', .004); [(k.box((0, y, d / 2 - .010), (w - .08, .19, .016), 'cabinet', .005, 'x'), k.lathe((0, y, d / 2 - .002), [(.005, 0), (.005, .008), (.012, .014), (0, .022)], 'brass+', 10, (0, 90, 0))) for y in (.15, .36)]; k.solid((0, h / 2, 0), (w, h, d))
    with k.at(-.08, h, -.05): table_lamp('shade_bed', .72, 'green+')
    with k.at(.12, h, .07, 16): k.box((0, .032, 0), (.14, .064, .07), 'dark', .010); k.box((0, .034, .0352), (.118, .040, .002), 'black+', .0005)     # the numbers are in the scene
    k.box((-.10, h + .012, .12), (.12, .024, .085), 'wine', .004, yaw=-22)


def wardrobe():
    w, d, h = 1.35, .56, 2.12; k.box((0, h / 2, 0), (w, h, d), 'cabinet', .008); k.box((0, h + .02, .01), (w + .06, .04, d + .05), 'cabinet', .010, 'x')
    for s in (-1, 1):
        k.box((s * .336, 1.10, d / 2 + .006), (.655, 1.92, .018), 'cabinet', .005); k.box((s * .336, 1.42, d / 2 + .016), (.46, 1.05, .012), 'cabinet', .008); k.box((s * .336, .52, d / 2 + .016), (.46, .55, .012), 'cabinet', .008); k.tube([(s * .045, 1.02, d / 2 + .014), (s * .045, 1.02, d / 2 + .040), (s * .045, 1.16, d / 2 + .040), (s * .045, 1.16, d / 2 + .014)], .006, 'brass+', 8)
    k.solid((0, h / 2, 0), (w, h, d + .02)); k.box((.25, h + .13, -.02), (.62, .18, .40), 'leather', .025); k.box((-.38, h + .10, 0), (.36, .12, .30), 'cork', .004, yaw=9)


def chair(cloth=None):
    for x, z, h in ((-.18, -.18, .86), (.18, -.18, .86), (-.18, .18, .44), (.18, .18, .44)): k.box((x, h / 2, z), (.034, h, .034), 'cabinet', .006)
    k.cushion((0, .455, 0), (.42, .06, .42), 'wine', .026, .008, .002, 3); [k.box((0, y, -.18), (.34, .07, .018), 'cabinet', .006, 'x') for y in (.62, .80)]; k.box((0, .38, 0), (.36, .04, .36), 'cabinet', .004); k.solid((0, .45, 0), (.42, .9, .42))


def coat(color, long=.95, wide=.40, scarf=None):
    """Hangs on a hook at zero, looks to +z."""
    k.cushion((0, -long / 2 - .05, .075), (wide, long, .13), color, .055, .006, .005, 6); [k.cushion((s * wide * .53, -long * .37 - .06, .070), (.115, long * .70, .11), color, .052, .008, .010, 5, (0, 0, s * 5)) for s in (-1, 1)]; k.cushion((0, -.055, .08), (.18, .10, .13), color, .04, .008, .006, 3); k.box((0, -long / 2 - .06, .150), (.012, long * .86, .010), 'umber', .003); [k.lathe((.03, -.24 - i * .16, .152), [(.011, 0), (.009, .004), (0, .005)], 'umber', 10, (0, 90, 0)) for i in range(4)]
    if scarf: k.cushion((-.07, -.36, .155), (.09, .62, .025), scarf, .012, .004, .008, 5, (0, 0, 3)); k.cushion((.06, -.28, .16), (.09, .46, .025), scarf, .012, .004, .008, 5, (0, 0, -4))


def hall():
    with k.at(3.5, 0, 6.32, -90):
        k.box((0, 1.72, .012), (.92, .10, .022), 'cabinet', .006, 'x'); [k.tube([(x, 1.72, .02), (x, 1.71, .055), (x, 1.735, .075)], .006, 'brass+', 7, 1) for x in (-.36, -.12, .12, .36)]
        with k.at(-.30, 1.72, .045): coat('coat', 1.02, .42, 'scarf')
        with k.at(.17, 1.72, .045): coat('jeans', .72, .40)
        k.box((0, 1.90, .13), (.92, .020, .26), 'cabinet', .005, 'x'); k.cushion((.22, 1.95, .13), (.26, .09, .22), 'umber', .04, .01, .003, 3); k.box((-.22, 1.96, .13), (.30, .10, .20), 'cork', .004, yaw=6)
        k.box((0, .20, .15), (.86, .018, .28), 'cabinet', .004, 'x'); k.box((0, .40, .15), (.86, .018, .28), 'cabinet', .004, 'x'); [k.box((x, .21, .15), (.018, .42, .28), 'cabinet', .004) for x in (-.43, .43)]; k.solid((0, .21, .15), (.86, .42, .28))
        for x, c, y in ((-.28, 'shoe', .21), (-.02, 'jeans', .21), (.27, 'shoe', .0)):
            for s in (-1, 1): shoe(x + s * .055, y, .15, c)
    for x, z, yaw in ((3.08, 5.42, 150), (3.20, 5.45, 166)):
        with k.at(x, 0, z, yaw): k.cushion((0, .018, 0), (.095, .030, .26), 'slipper', .014, 0, .001, 2); k.cushion((0, .048, .06), (.095, .055, .13), 'slipper', .026, .004, .002, 2)
    with k.at(1.5, 1.72, 6.62, 90): k.box((0, 0, .05), (.17, .24, .10), 'black', .008); k.card('meter', (0, 0, .1015), (.155, .20))
    with k.at(3.31, 1.25, 5.12): plate()
    with k.at(2.5, HIGH, 6.0): k.lathe((0, -.02, 0), [(.045, 0), (.05, .02)], 'white', 14); k.tube([(0, -.02, 0), (0, -.20, 0)], .004, 'black', 6); k.lathe((0, -.34, 0), [(.15, 0), (.13, .035), (.075, .085), (.025, .14)], 'shade_hall', 22, angle=80)
    with k.at(1.5, 1.45, 5.36, 90): framed('picture1', .27, .36)
    with k.at(3.5, 1.20, 5.52, -90): k.box((0, 0, .008), (.26, .10, .014), 'cabinet', .004, 'x'); [k.tube([(x, -.01, .014), (x, -.02, .035), (x, -.005, .042)], .003, 'brass+', 6) for x in (-.08, 0, .08)]; k.tube([(-.08 + .014 * np.cos(a), -.032 + .014 * np.sin(a), .038) for a in np.linspace(0, 2 * np.pi, 13)], .0015, 'steel+', 5); k.box((-.08, -.075, .038), (.012, .055, .003), 'steel+', .001); k.box((-.066, -.070, .040), (.010, .050, .003), 'brass+', .001, roll=14)


def shoe(x, y, z, color): k.cushion((x, y + .010, z), (.088, .020, .27), 'sole', .009, 0, 0, 2); k.cushion((x, y + .045, z + .045), (.086, .062, .18), color + '+', .030, .004, .001, 2); k.cushion((x, y + .060, z - .075), (.080, .095, .115), color + '+', .028, .002, .001, 2)


# ---- Kitchen -------------------------------------------------------------------------------------

def cabinet(w, h, d, doors_=1, drawer=0.0):
    """A dark wooden cabinet, zero is at the bottom in the middle of the back."""
    k.box((0, h / 2, d / 2), (w, h, d), 'cabinet', .003); s = w / doors_
    for i in range(doors_):
        x = -w / 2 + s * (i + .5); hh = h - .03 - drawer; y = .015 + hh / 2; k.box((x, y, d + .008), (s - .012, hh, .018), 'cabinet', .005)
        for a in (-1, 1): k.box((x + a * (s / 2 - .036), y, d + .019), (.050, hh - .012, .010), 'cabinet', .004); k.box((x, y + a * (hh / 2 - .034), d + .019), (s - .11, .050, .010), 'cabinet', .004, 'x')
        k.box((x, y, d + .018), (s - .17, hh - .17, .010), 'cabinet', .008); k.lathe((x + (s / 2 - .036) * (1 if i % 2 == 0 and doors_ > 1 else -1), y + (hh * .3 if h > .75 else -hh * .3), d + .024), [(.005, 0), (.005, .008), (.013, .014), (0, .022)], 'brass+', 10, (0, 90, 0))
        if drawer: k.box((x, h - drawer / 2, d + .008), (s - .012, drawer - .02, .018), 'cabinet', .005, 'x'); k.lathe((x, h - drawer / 2, d + .017), [(.005, 0), (.005, .008), (.013, .014), (0, .022)], 'brass+', 10, (0, 90, 0))


def fridge():
    """Round shoulders, a big handle, it hums."""
    w, d, h = .60, .60, 1.52; k.cushion((0, h / 2 + .03, 0), (w, h, d - .06), 'enamel+', .05, .0, 0, 3); k.cushion((0, h / 2 + .05, d / 2 - .02), (w - .01, h - .10, .075), 'enamel+', .035, .006, 0, 4); k.box((w / 2 - .07, 1.02, d / 2 + .035), (.028, .26, .035), 'steel+', .010); k.box((0, .02, 0), (w - .08, .04, d - .12), 'dark', .003); k.card('fridge_door', (-.05, 1.12, d / 2 + .0290), (.36, .36)); k.box((-.16, 1.44, d / 2 + .027), (.10, .022, .006), 'steel+', .002)
    k.solid((0, h / 2, 0), (w, h, d)); k.box((0, h + .11, -.02), (.40, .16, .26), 'cork', .004, yaw=4); k.lathe((.20, h + .03, .15), [(0, 0), (.05, 0), (.055, .10), (.045, .13), (0, .135)], 'green+', 16)


def stove():
    w, d, h = .55, .56, .88; k.box((0, h / 2, 0), (w, h, d), 'enamel+', .006); k.card('oven', (0, .40, d / 2 + .0015), (.46, .34)); k.card('stove', (0, .77, d / 2 + .0015), (.50, .09)); k.tube([(-.20, .625, d / 2), (-.20, .625, d / 2 + .035), (.20, .625, d / 2 + .035), (.20, .625, d / 2)], .008, 'steel+', 8); k.box((0, h + .003, 0), (w - .02, .006, d - .02), 'dark+', .002)
    for x in (-.13, .13):
        for z in (-.13, .13): k.lathe((x, h + .006, z), [(.045, 0), (.045, .010), (.02, .014), (0, .014)], 'black', 16); [k.box((x, h + .024, z), (.21, .007, .009), 'black', .002, 'x', yaw=a) for a in (0, 90)]
    with k.at(-.13, h + .028, .11): kettle()
    with k.at(.13, h + .028, -.12, 30): pan()


def kettle(): k.lathe((0, 0, 0), [(0, 0), (.088, 0), (.095, .015), (.090, .07), (.060, .115), (.032, .125), (.030, .130), (.012, .134), (.014, .148), (0, .152)], 'red+', 24); k.tube([(.08, .055, 0), (.12, .085, 0), (.145, .125, 0)], [.020, .014, .010], 'red+', 10); k.tube([(-.055, .118, 0), (-.055, .18, 0), (-.02, .205, 0), (.03, .205, 0), (.055, .18, 0), (.055, .118, 0)], .007, 'umber', 8, 2)


def pan(): k.lathe((0, 0, 0), [(0, 0), (.095, 0), (.115, .045), (.111, .045), (.092, .005), (0, .005)], 'black', 24); k.box((.20, .042, 0), (.19, .016, .024), 'umber', .006, 'x')


def kitchen():
    z = -2.9
    with k.at(.34, 0, z + .32): fridge()
    with k.at(1.22, 0, z + .30): stove(); k.solid((0, .45, 0), (.55, .9, .56))
    for x0, x1, n in ((.66, .94, 1), (1.50, 3.0, 3)):
        with k.at((x0 + x1) / 2, .08, z): cabinet(x1 - x0, .78, .54, n, .15)
        k.box(((x0 + x1) / 2, .04, z + .25), (x1 - x0, .08, .48), 'dark', .002); k.box(((x0 + x1) / 2, .88, z + .29), (x1 - x0, .036, .60), 'counter', .008, 'x', solid=False); k.solid(((x0 + x1) / 2, .45, z + .29), (x1 - x0, .9, .60))
    k.sheet([(.66, .895, z + .004), (KITCHEN_WINDOW[0] - .08, .895, z + .004), (KITCHEN_WINDOW[0] - .08, 1.50, z + .004), (.66, 1.50, z + .004)], 'tile'); k.sheet([(KITCHEN_WINDOW[0] - .08, .895, z + .004), (3.0, .895, z + .004), (3.0, 1.09, z + .004), (KITCHEN_WINDOW[0] - .08, 1.09, z + .004)], 'tile')
    for x0, x1, y, h, n in ((.02, .90, 1.72, .60, 2), (.92, 1.50, 1.90, .42, 2), (1.52, 1.84, 1.50, .82, 1)):
        with k.at((x0 + x1) / 2, y, z): cabinet(x1 - x0, h, .31, n)
    k.box((.93, 2.34, z + .17), (1.86, .04, .36), 'cabinet', .008, 'x')
    with k.at(1.21, 1.62, z):                                                                        # the hood
        k.push((0, 0, 0), [(.0, .0), (.46, .0), (.46, .06), (.30, .28), (.0, .28)], .56, 'steel+', (-90, 0, 0), 30); k.box((0, -.004, .24), (.50, .006, .38), 'dark', .001); k.box((.0, -.010, .30), (.12, .010, .06), 'bulb_kitchen', .003); [k.lathe((x, .03, .461), [(.010, 0), (.008, .008), (0, .009)], 'dark', 10, (0, 90, 0)) for x in (.12, .16, .20)]
    with k.at(2.35, .898, z + .30):                                                                  # the sink
        k.box((0, .003, 0), (.52, .010, .42), 'steel+', .004); k.box((0, .0088, .02), (.40, .002, .30), 'grey+', .001); k.tube([(0, .0, -.17), (0, .20, -.17), (0, .25, -.14), (0, .25, -.04), (0, .21, -.01)], .011, 'steel+', 10, 2); [k.lathe((s * .07, .006, -.17), [(.016, 0), (.012, .03), (.020, .04), (.018, .058), (0, .06)], 'steel+', 12) for s in (-1, 1)]; k.box((.21, .030, -.13), (.09, .035, .06), 'sponge', .006, yaw=12); k.lathe((-.22, .008, -.15), [(0, 0), (.028, 0), (.028, .13), (.012, .15), (.012, .19), (0, .19)], 'green+', 14)
        with k.at(.02, .012, .02): k.lathe((0, 0, 0), [(.04, 0), (.095, .02), (.10, .024), (.092, .022), (.04, .006), (0, .006)], 'white+', 24); k.lathe((.01, .010, .01), [(.04, 0), (.090, .02), (.095, .024), (.088, .022), (.04, .006), (0, .006)], 'cream+', 24, (0, 6, 4))
    with k.at(1.72, .898, z + .30): drainer()
    with k.at(2.86, .898, z + .24): k.box((0, .10, 0), (.10, .20, .13), 'pine', .006, pitch=-8); [k.box((-.028 + i * .019, .235, -.01), (.012, .09, .020), 'black', .004, pitch=-8) for i in range(4)]
    for i, (x, h) in enumerate(((.71, .15), (.80, .13), (.885, .11))): k.lathe((x, .898, z + .12), [(0, 0), (.040, 0), (.040, h), (.042, h), (.042, h + .015), (0, h + .018)], ['red+', 'brown+', 'cream+'][i], 18); k.card(f'label{i}', (x, .898 + h / 2, z + .1615), (.062, .035))
    with k.at(1.62, 1.16, z + .012): k.tube([(-.10, .0, .02), (.12, .0, .02)], .005, 'steel+', 6); [(k.box((-.07 + i * .07, -.10, .02), (.012, .17, .004), 'steel+', .001), k.lathe((-.07 + i * .07, -.205, .02), [(0, -.03), (.026, -.01), (.026, .01), (0, .03)], 'steel+', 12)) for i in range(3)]
    k.cushion((.79, .70, z + .575), (.20, .36, .018), 'towel', .008, .003, .005, 5); peninsula()
    with k.at(2.45, HIGH, -.70):                                                                     # a lamp over the counter
        k.lathe((0, -.03, 0), [(.04, 0), (.05, .03)], 'umber', 14); k.tube([(0, -.03, 0), (0, -.50, 0)], .0035, 'black', 6); k.lathe((0, -.72, 0), [(.165, 0), (.160, .03), (.105, .10), (.045, .15), (.03, .22), (.0, .23)], 'wine+', 28); k.lathe((0, -.718, 0), [(.160, .0), (.155, .03), (.10, .098), (.04, .146), (0, .148)], 'cream', 28, flip=True); k.cushion((0, -.63, 0), (.062, .075, .062), 'bulb_kitchen', .030, 0, 0, 2)
    with k.at(.95, 1.25, -.06, 90): plate()
    k.box((3.0 - .01, 1.75, -1.6), (.02, .30, .22), 'cabinet', .005); k.card('picture2', (2.978, 1.75, -1.6), (.19, .27), (-90, 0, 0))


def drainer():
    [k.box((0, .012, -.13 + i * .045), (.24, .006, .006), 'steel+', .002, 'x') for i in range(7)]
    for i in range(4): k.lathe((-.07 + i * .036, .105, .0), [(.04, 0), (.088, .010), (.092, .014), (.085, .012), (.04, .004), (0, .004)], 'white+', 22, (90, 80, 0))
    with k.at(.09, .016, .08): mug('orange')


def peninsula():
    """The counter that is seen from the sofa: bread, sugar, a zucchini that was a present."""
    x0, x1 = 1.95, 3.0; m = (x0 + x1) / 2
    with k.at(m, 0, -.98): k.box((0, .46, .28), (1.03, .84, .52), 'cabinet', .004); [k.box((a, .46, .546), (.30, .66, .012), 'cabinet', .008) for a in (-.34, 0, .34)]; [k.box((a, .46, .552), (.21, .55, .012), 'cabinet', .008) for a in (-.34, 0, .34)]; k.box((0, .04, .28), (1.0, .08, .48), 'dark', .002)
    k.box((m - .02, .90, -.68), (x1 - x0 + .06, .040, .68), 'counter', .010, 'x'); k.solid((m, .45, -.68), (x1 - x0 + .04, .9, .64))
    with k.at(2.22, .92, -.80, 18): k.box((0, .010, 0), (.30, .020, .20), 'pine', .006, 'x'); k.cushion((.03, .062, 0), (.18, .085, .095), 'bread', .036, .006, .002, 3); k.box((-.105, .024, .0), (.012, .075, .085), 'bread', .004, 'x', roll=80); k.box((-.02, .026, .085), (.20, .004, .020), 'steel+', .001, 'x', yaw=4)
    with k.at(2.60, .92, -.62, -28): k.lathe((-.14, .038, 0), [(0, 0), (.022, .006), (.036, .04), (.039, .12), (.036, .20), (.028, .26), (.016, .285), (.013, .30), (.012, .33), (0, .332)], 'zucchini+', 18, (0, 0, -90))
    with k.at(2.84, .92, -.78): k.lathe((0, 0, 0), [(0, 0), (.055, 0), (.062, .04), (.058, .07), (.048, .078), (.010, .086), (.012, .098), (0, .102)], 'cream+', 20)
    with k.at(2.40, .92, -.50): mug('orange', .5)
    for x, yaw in ((2.18, 8), (2.62, -14)):
        with k.at(x, 0, -.02, yaw): k.cushion((0, .635, 0), (.30, .06, .30), 'wine', .028, .008, .001, 3); k.box((0, .595, 0), (.24, .02, .24), 'cabinet', .003); [k.tube([(a * .09, .60, b_ * .09), (a * .15, 0, b_ * .15)], .012, 'cabinet', 8) for a in (-1, 1) for b_ in (-1, 1)]; [k.box((0, .22, s * .125), (.24, .018, .018), 'cabinet', .004, 'x') for s in (-1, 1)]; k.solid((0, .33, 0), (.30, .66, .30))


# ---- Everything in its place ---------------------------------------------------------------------

def living_room():
    with k.at(.72, 0, .74, 50): tv_stand()
    with k.at(4.52, 0, .13): sofa(1.88, 2)
    with k.at(4.98, 0, 2.30, -90): sofa(1.62, 2)
    with k.at(5.02, .70, 2.80, -112, -18): pillow('curtain_mustard')
    with k.at(5.14, .70, .23, -30, -20): pillow('blanket')
    with k.at(3.30, 0, 1.74, -7): coffee_table()
    with k.at(3.30, 0, .30): end_table()
    with k.at(3.30, .54, .28): table_lamp('shade_lamp', 1.12)
    k.box((3.13, .546, .42), (.13, .012, .095), 'navy', .003, yaw=20)
    k.box((2.45, .006, .62), (1.30, .012, .62), 'rug', .004, 'x', yaw=-4); [k.box((2.45 + s * .665 * np.cos(np.radians(4)), .004, .62 + s * .665 * np.sin(np.radians(4)) + t * .055), (.045, .004, .010), 'cream', .001, 'x', yaw=-4 + rng.uniform(-9, 9)) for s in (-1, 1) for t in np.arange(-5, 5.5)]
    with k.at(3.05, HIGH, 2.70): ceiling_fan()
    # Walls: a picture over the TV, the pillar with the calendar, the board over the sofa.
    with k.at(.46, 1.62, 0): framed('picture0', .33, .44, .045, 'pine', False)
    with k.at(3.36, 1.92, 0): framed('picture2', .15, .20, .012)
    with k.at(3.30, 1.36, .004): k.box((0, 0, .003), (.262, .362, .006), 'paper', .001, roll=-1.5); k.card('calendar', (0, 0, .0075), (.26, .36), (0, 0, -1.5)); k.lathe((0, .172, .006), [(.006, 0), (.004, .006), (0, .007)], 'red+', 8, (0, 90, 0))
    with k.at(3.60, 1.22, 0): plate()
    with k.at(3.98, 0, -.35):                                                                        # the closet in the niche: pale folding doors
        [(k.box((s * .125, 1.06, .016), (.245, 2.10, .024), 'pine_panel', .004), k.box((s * .125, 1.06, .030), (.17, 1.96, .010), 'pine_panel', .006)) for s in (-1, 1)]; k.lathe((.03, 1.02, .034), [(.005, 0), (.005, .008), (.013, .014), (0, .022)], 'brass+', 10, (0, 90, 0)); [k.box((s * .275, 1.07, .012), (.05, 2.14, .026), 'pine', .004) for s in (-1, 1)]; k.box((0, 2.15, .012), (.60, .05, .026), 'pine', .004, 'x')
    with k.at(4.90, 1.62, -.35):
        k.box((0, 0, .008), (.98, .92, .016), 'umber', .004); [k.box((s * .505, 0, .012), (.035, .99, .026), 'cabinet', .005) for s in (-1, 1)]; [k.box((0, s * .475, .012), (.98, .035, .026), 'cabinet', .005, 'x') for s in (-1, 1)]
        with k.at(.02, .20, .016): framed('diploma', .32, .24, .022)
        with k.at(-.22, -.22, .017): framed('crew', .23, .16, .012, 'brass+', False)
        k.card('note_work', (.10, -.17, .0185), (.085, .085), (0, 0, 4)); k.card('note_ticket', (.24, -.24, .0185), (.08, .08), (0, 0, -7)); [k.lathe((x, y, .018), [(.005, 0), (.004, .006), (0, .007)], c, 8, (0, 90, 0)) for x, y, c in ((.10, -.137, 'red+'), (.24, -.207, 'blue+'))]
    with k.at(5.5, 1.78, 2.30, -90): k.lathe((0, 0, 0), [(.165, 0), (.165, .025), (.150, .036), (.142, .030)], 'cabinet', 32, (0, 90, 0)); clock_face()
    with k.at(.98, 0, 4.80, 180): shelving()
    with k.at(3.72, 0, 4.80, 180): phone_table()
    with k.at(3.24, 1.22, 5.0, 180): plate()
    with k.at(4.55, 1.55, 5.0, 180): framed('picture1', .30, .40, .03, 'pine')
    with k.at(4.60, 0, 4.66, 168): chair()
    with k.at(4.60, 0, 4.66, 168): k.cushion((0, .72, -.20), (.44, .52, .09), 'suit', .035, .010, .010, 6); [k.cushion((s * .235, .63, -.20), (.10, .52, .085), 'suit', .038, .004, .010, 5, (0, 0, s * 4)) for s in (-1, 1)]
    with k.at(.30, 0, 2.28): floor_plant()


def clock_face():
    u, v, du, dv = PRINTS['clock']; a = np.linspace(0, 2 * np.pi, 33)[:-1]; pts = [(.146 * np.cos(t), .146 * np.sin(t), .0285) for t in a]; k.mesh('prints', pts, [list(range(32))], [np.array([(u + du * (.5 + .5 * np.cos(t)), v + dv * (.5 - .5 * np.sin(t))) for t in a])], 10)


def floor_plant():
    """A rubber plant that has been here longer than he has."""
    k.lathe((0, 0, 0), [(0, 0), (.11, 0), (.145, .24), (.155, .24), (.155, .275), (.135, .275), (.13, .24), (0, .24)], 'clay', 22); k.lathe((0, .241, 0), [(.13, 0), (0, .004)], 'soil', 18); k.tube([(0, .22, 0), (.02, .55, .01), (-.02, .90, .0), (.02, 1.25, .02)], [.012, .010, .008, .005], 'umber', 7, 1); k.solid((0, .3, 0), (.28, .6, .28)); r = np.random.default_rng(4)
    for i in range(17):
        y = .42 + i * .052; a = i * 137.5; long = .27 - .006 * i
        with k.at(.0, y, .0, a, 0, 0):
            t = np.linspace(0, 1, 7); wide = .062 * np.sin(np.pi * np.clip(t * .93 + .05, 0, 1)) ** .7; droop = -.10 * t ** 2 + .13 * t * (1 + r.normal(0, .3)); rows = [np.stack([s * wide, droop + np.abs(s) * .012, .03 + t * long], -1) for s in (-1, 0, 1)]; q = np.stack([np.stack([np.full(7, s * .05), t * .25], -1) for s in (-1, 0, 1)]); mat, uv = k.spot('leaf+', .3); k.grid(mat, rows, uv(q), angle=80); k.tube([(0, 0, 0), (0, .01, .035)], .003, 'leaf', 5)


def bedroom():
    with k.at(7.62, 0, 3.27): bed()
    with k.at(6.82, 0, 2.42): nightstand()
    with k.at(5.92, 0, 2.95, 90): wardrobe()
    with k.at(7.62, 1.55, 2.2): framed('picture2', .30, .40, .03)
    k.box((6.72, .006, 3.75), (.62, .012, 1.05), 'rug', .004, 'z', yaw=3)
    with k.at(5.62, 1.22, 3.86, 90): plate()
    with k.at(6.95, HIGH, 3.6): k.lathe((0, -.02, 0), [(.045, 0), (.05, .02)], 'white', 14); k.tube([(0, -.02, 0), (0, -.24, 0)], .004, 'black', 6); k.lathe((0, -.36, 0), [(.17, 0), (.15, .05), (.06, .12), (.02, .14)], 'cream', 22, angle=80); k.cushion((0, -.33, 0), (.055, .07, .055), 'white+', .027, 0, 0, 2)
    with k.at(6.95, 1.0, 5.0, 180): k.box((0, .55, .10), (.80, .022, .20), 'cabinet', .005, 'x'); books_row(.13, .561, .185, .46, 'books2', .22, .16); [k.box((x, .47, .08), (.02, .14, .14), 'cabinet', .004) for x in (-.3, .3)]; k.box((-.27, .575, .11), (.16, .028, .12), 'wine', .004, yaw=10)


walls(); doors(); windows(); hall(); kitchen(); living_room(); bedroom()

# ---- To Blender ----------------------------------------------------------------------------------

to_blender = lambda p: np.stack([p[:, 0], -p[:, 2], p[:, 1]], 1)
PICTURES = {**{m: GAME / f'home/{m}.png' for m in TILES}, 'newspaper': GAME / 'textures/newspaper.png', 'prints': GAME / 'home/prints.png', 'prints_lit': GAME / 'home/prints.png', 'matte': GAME / 'home/colors.png', 'gloss': GAME / 'home/colors.png', 'tulle': GAME / 'home/linen.png',
            **{m: GAME / 'home/lampshade.png' for m in ('shade_lamp', 'shade_ceiling', 'shade_hall', 'shade_bed')}}
bpy.ops.wm.read_factory_settings(use_empty=True)


def material(name):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; s = t.nodes['Principled BSDF']; s.inputs['Roughness'].default_value = .9; s.inputs['Specular IOR Level'].default_value = .1
    if name in PICTURES: i = t.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(str(PICTURES[name]), check_existing=True); uv = t.nodes.new('ShaderNodeUVMap'); uv.uv_map = 'UVMap'; t.links.new(uv.outputs[0], i.inputs[0]); t.links.new(i.outputs[0], s.inputs['Base Color'])
    return m


# The map of light is common for all that catches it. The corners of a chart lie in the middle of pixels, so nothing leaks in from the neighbours.
SIZE = 2048; lit = [f for g in ('Room', 'Tulle') for f in k.parts[g]]; ends = {}
for f in lit: a, b = ends.get(f[5], (np.full(2, 1e9), np.full(2, -1e9))); ends[f[5]] = np.minimum(a, f[6].min(0)), np.maximum(b, f[6].max(0))


def hidden(faces, near=.05):
    """Charts nobody can look at: every way from them ends right there, like the back of a cupboard."""
    points = np.concatenate([f[1] for f in faces]); at = np.cumsum([0] + [len(f[1]) for f in faces]); tree = BVHTree.FromPolygons(points.tolist(), [list(range(a, b)) for a, b in zip(at, at[1:])]); seen = set(); count = {}
    for f in faces:
        chart, p = f[5], f[1]; n = unit(newell(p)); count[chart] = 1
        if chart in seen or not n.any(): continue
        side = unit(np.cross(n, (0, 1, 0) if abs(n[1]) < .9 else (1, 0, 0))); up = np.cross(n, side); n = n if f[2].sum(0) @ n > 0 else -n
        for q in (p.mean(0), *(p * .8 + p.mean(0) * .2)):
            if any(tree.ray_cast((q + n * .0015).tolist(), (n + side * a + up * b).tolist(), near)[0] is None for a, b in ((0, 0), (1.2, 0), (-1.2, 0), (0, 1.2), (0, -1.2))): seen.add(chart); break
    return set(count) - seen


dark = hidden(lit); print(len(dark), 'hidden charts'); charts = pack({c: (b - a) * (.02 if c in dark else 1) for c, (a, b) in ends.items()}, SIZE)


def on_map(chart, q):
    if chart not in charts: return np.zeros((len(q), 2))
    x, y, w, h, turn = charts[chart]; a, b = ends[chart]; t = (q - a) / np.maximum(b - a, 1e-9); t = t[:, ::-1] if turn else t; return (np.array((x, y)) + .5 - .02 + t * (np.array((w, h)) - 1 + .04)) / SIZE


def build(name, parts):
    ids = {}; verts, faces, uvs, normals, mats, lights = [], [], [], [], [], []; names = []
    for mat, p, n, q, piece, chart, light in parts:
        f = []
        for v in to_blender(p):
            key = (piece, *np.round(v, 5))
            if key not in ids: ids[key] = len(verts); verts.append(v)
            f.append(ids[key])
        if len(set(f)) < 3: continue
        if len(set(f)) < len(f): keep = [i for i in range(len(f)) if f[i] not in f[:i]]; f = [f[i] for i in keep]; n, q, light = n[keep], q[keep], light[keep]
        if mat not in names: names.append(mat)
        faces.append(f); mats.append(names.index(mat)); uvs.extend(q); normals.extend(to_blender(n)); lights.extend(on_map(chart, light))
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); [me.materials.append(material(m)) for m in names]; me.polygons.foreach_set('material_index', mats); me.polygons.foreach_set('use_smooth', [True] * len(faces))
    uv = np.array(uvs); uv[:, 1] = 1 - uv[:, 1]; me.uv_layers.new(name='UVMap').data.foreach_set('uv', uv.ravel()); me.uv_layers.new(name='Light').data.foreach_set('uv', np.array(lights).ravel()); assert len(me.loops) == len(normals); me.normals_split_custom_set(np.array(normals).tolist()); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); print(name, len(faces), 'faces', len(names), 'materials'); return o


objects = {g: build(g, parts) for g, parts in k.parts.items()}
me = bpy.data.meshes.new('Solid'); v = [p for box in k.solids for p in box]; quads = ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)); me.from_pydata(to_blender(np.array(v)).tolist(), [], [[i * 8 + a for a in q] for i in range(len(k.solids)) for q in quads])
fl = [(-.3, -3.2), (8.6, -3.2), (8.6, 7.2), (-.3, 7.2)]; o = bpy.data.objects.new('Solid-colonly', me); bpy.context.collection.objects.link(o)
me2 = bpy.data.meshes.new('Ground'); me2.from_pydata([(x, -z, 0) for x, z in fl], [], [[3, 2, 1, 0]]); o2 = bpy.data.objects.new('Ground-colonly', me2); bpy.context.collection.objects.link(o2)
text = bpy.data.texts.new('charts'); text.write(json.dumps([[int(v) for v in c[:4]] for c in charts.values()])); text.use_fake_user = True
bpy.ops.wm.save_as_mainfile(filepath=str(OUT)); print('saved', OUT)
