"""The studio of the show: a black hall that was built for a rich channel, rented by a poor one, and the common corridor of the house.
The set of the show takes a third of it. The white wall, the crane and the interview set are from the time before: nobody uses them.
Usage: Blender -b --factory-startup --python-exit-code 1 --python studio.py -- ../../../game/assets studio.blend
The cameras, the control desk, the sofa and the curtains belong to the game. Here they are only boxes that throw shadows.
What has gone bad with the years is in the part Wear: the memory of the first year hides it.
"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
from base import *
from things import *

kit.TILES.update(paint_green=.5, plaster=.5, linoleum=1.0, terrazzo=1.0, plywood=.8, planks=1.0, varnish=.9, rust=1.2, concrete=.6, carpet=1.0, fabric=1.4, metal_dark=2.0)
kit.TILES.update(foam_black=.78, brick_black=.96, stage_floor=1 / 2.44, stage_wood=1.05, cyc_white=.41, drape_black=1.6, duct=1.04)
HIGH, LOW = 4.8, 2.7; L, W, D = -4.5, 9.0, 11.0; GRID, TUBES = 3.75, 4.0; X0, X1, Z0, Z1 = -5.0, 14.0, .2, 2.2; DOOR = (7.15, 8.05); LINE = 1.5; MATS = 4.1; PROP = (6.2, -4.12)
HALL_TUBES = ((3.0, -2.3, 0, 1), (7.7, -2.0, 0, 1), (-2.6, -4.2, 90, 1), (.4, -8.3, 0, 1), (7.4, -5.7, 0, 0), (7.4, -9.2, 90, 1), (-3.4, -8.6, 90, 0))        # x, z, turn, on
BLINDERS = ((-1.0, 3.30, -7.4, 190, 24, 1), (3.2, 3.32, -7.4, 176, 20, 1), (2.6, 3.28, -3.0, 168, 34, 1), (-2.6, 3.30, -4.75, 150, 30, 0), (4.6, 3.26, -4.75, 200, 40, 0), (.1, 3.30, -3.0, 160, 28, 0))        # x, y, z, turn, tilt, on
wear = lambda: k.named('Wear'); shadow = lambda at, size, color='dark', yaw=0: k.box(at, size, color, 0, yaw=yaw)


def patch(w, h, material, seed, deep=.004, n=34):
    """A spot with an uneven edge that lies on a wall and looks to +z."""
    r = np.random.default_rng(seed); a = np.linspace(0, 2 * np.pi, n + 1)[:-1]; s = np.clip(.80 + sum(r.uniform(.05, .11) * np.sin(a * f + r.uniform(0, 7)) for f in (2, 3, 5)) + r.normal(0, .035, n), .4, 1); k.push((0, 0, deep / 2), [(w / 2 * q * np.cos(t), h / 2 * q * np.sin(t)) for t, q in zip(a, s)], deep, material, soft=10)


def fallen_paint(w, h, seed):
    """Paint has come off. Under it there is wallpaper: somebody lived here before."""
    patch(w, h, 'plaster', seed, .0015); patch(w * .84, h * .82, 'wallpaper', seed, .003)


def old_wall(w, h, seed):
    """Black paint has come off. Under it the hall is still a house of culture."""
    r = np.random.default_rng(seed); a = np.linspace(0, 2 * np.pi, 73)[:-1]; s = np.clip(.74 + sum(r.uniform(.04, .10) * np.sin(a * f + r.uniform(0, 7)) for f in (2, 3, 5, 9)) + np.repeat(r.normal(0, .045, 24), 3) + r.normal(0, .03, 72), .3, 1)
    for m, q, d in (('plaster', s, .0015), ('paint_green', s - .025 - np.repeat(np.abs(r.normal(0, .035, 18)), 4), .003)): k.push((0, 0, d / 2), [(w / 2 * v * np.cos(t), h / 2 * v * np.sin(t)) for t, v in zip(a, q)], d, m, soft=10)


def walls():
    floor(L, -D, W, 0, 'stage_floor'); ceiling(L, -D, W, 0, HIGH, 'stage_floor'); hole = (W - DOOR[1], W - DOOR[0], 0, 2.05)
    for a, b, mats in (((L, -D), (W, -D), 1), ((W, -D), (W, 0), 0), ((W, 0), (L, 0), 0), ((L, 0), (L, -D), 1)):
        q = [hole] if a == (W, 0) else ()
        if mats: k.wall(a, b, 'foam_black', 0, MATS); k.wall(a, b, 'brick_black', MATS, HIGH, solid=False)
        else: k.wall(a, b, 'brick_black', 0, HIGH, q)
        board(a, b, 'dark', holes=[h[:2] for h in q])
    k.tube([(L + .05, MATS, 0), (L + .05, MATS, -D)], .025, 'steel+', 8); k.tube([(L, MATS, -D + .05), (W, MATS, -D + .05)], .025, 'steel+', 8)
    for z in (-2.3, -4.95, -7.6): k.box(((L + W) / 2, HIGH - .13, z), (W - L, .26, .16), 'dark', .006, 'x')       # beams
    for x in (-2.2, 2.4): k.box((x, HIGH / 2, -.09), (.38, HIGH, .18), 'brick_black', .004, loose=False); k.solid((x, 1.5, -.09), (.38, 3, .18))
    floor(X0, Z0, X1, Z1, 'terrazzo'); ceiling(X0, Z0, X1, Z1, LOW, 'ceiling_tiles')
    room([(X0, Z0), (X1, Z0), (X1, Z1), (X0, Z1)], 'whitewash', LOW, {0: [(DOOR[0] - X0, DOOR[1] - X0, 0, 2.05)], 3: [(.5, 1.5, .95, 2.25)]}, 'cabinet', lower=('paint_green', LINE))
    doorway(DOOR[0], 0, DOOR[1], Z0, 2.05, 'varnish', 'stage_floor')
    for z, yaw in ((0, 180), (Z0, 0)):
        with put(sum(DOOR) / 2, 0, z, yaw): frame(.9, 2.05, 'varnish')
    door_c = [(DOOR[0] - X0 - .08, DOOR[1] - X0 + .08)]       # the painted line between the two colors
    for a, b, q in (((X0, Z0), (X1, Z0), door_c), ((X1, Z0), (X1, Z1), ()), ((X1, Z1), (X0, Z1), ()), ((X0, Z1), (X0, Z0), [(.45, 1.55)])): board(a, b, 'umber', LINE - .008, .018, q, .003)
    k.solid((3.3, .375, -4.65), (1.66, .75, .74))                          # the desk of the host
    with put(sum(DOOR) / 2, 2.42, 0, 180): k.box((0, 0, .03), (.50, .20, .06), 'dark', .006); k.card('exit_green', (0, 0, .0615), (.46, .16), material='prints_exit')


def blinder(x, y, z, yaw, pitch, on):
    """A wide lamp with blue doors on a chain. There are six of them, bulbs were bought for three."""
    k.tube([(x, y + .24, z), (x, GRID, z)], .008, 'steel+', 6); k.box((x, GRID, z), (.07, .10, .07), 'dark+', .006); k.tube([(x + .1, y + .1, z), (x + .22, y + .45, z + .05), (x + .1, GRID - .02, z)], .008, 'black', 5, 2)
    with put(x, y, z, yaw):
        for s in (-1, 1): k.box((s * .36, .09, 0), (.014, .30, .03), 'steel+', .002)
        k.box((0, .24, 0), (.734, .014, .03), 'steel+', .002, 'x')
        with k.at(0, 0, 0, 0, pitch):
            k.box((0, 0, -.06), (.66, .32, .18), 'rack_light', .012, 'x'); [k.box((0, .165, -.12 + i * .04), (.5, .012, .02), 'dark', 0) for i in range(4)]; k.sheet([(-.31, -.14, .034), (.31, -.14, .034), (.31, .14, .034), (-.31, .14, .034)], 'bulb_set' if on else 'ivory')
            for s in (-1, 1):
                k.box((s * .325, 0, .04), (.03, .34, .03), 'blue', .004); k.box((0, s * .155, .04), (.66, .03, .03), 'blue', .004, 'x')
                with k.at(0, s * .17, .05, 0, -s * 38): k.box((0, 0, .11), (.60, .008, .22), 'blue', .002, 'x')
                with k.at(s * .335, 0, .05, s * 34): k.box((0, 0, .09), (.008, .28, .18), 'blue', .002)


def lights():
    for x, z, yaw, on in HALL_TUBES:
        with put(x, TUBES, z, yaw): tube_light(1.25, 'tube_studio' if on else 'grey+'); [k.tube([(s * .5, 0, 0), (s * .5, HIGH - TUBES, 0)], .005, 'steel', 4) for s in (-1, 1)]
    for x, on in ((-3, 1), (2, 0), (7, 1), (11.5, 1)):
        with put(x, LOW, 1.2): tube_light(1.25, 'tube_corridor' if on else 'grey+')
    # A grid of pipes under the ceiling. It carries more than the show has.
    for z in (-3.0, -4.75, -7.4): k.tube([(-3.7, GRID, z), (6.1, GRID, z)], .025, 'metal_dark', 10); [k.tube([(x, GRID, z), (x, HIGH, z)], .010, 'dark+', 6) for x in (-3.5, .3, 5.9)]
    for x in (-3.2, 1.2, 5.6): k.tube([(x, GRID + .05, -1.5), (x, GRID + .05, -9.2)], .025, 'metal_dark', 10)
    for q in BLINDERS: blinder(*q)
    k.tube([(-3.6, GRID + .04, -3.0), (-2, 3.62, -3.02), (-.6, GRID + .04, -3.0), (1.4, 3.60, -3.02), (3.2, GRID + .04, -3.0), (5.4, 3.64, -3.05), (6.3, 3.2, -3.8), (6.42, 2.2, -4.3)], .012, 'black', 6, 2); k.tube([(-3.2, 3.84, -7.4), (-1.4, 3.6, -7.4), (.4, 3.82, -7.4), (2.4, 3.62, -7.42), (4.6, 3.84, -7.4), (6.1, 3.3, -7.2), (6.45, 2.2, -6.9)], .010, 'wire_red', 6, 2)


def ducts():
    """Air for sixty people. Eight work here."""
    for x, y, r, z0 in ((-1.7, 4.22, .27, 0), (4.55, 4.28, .21, 0)):
        k.tube([(x, y, z0), (x, y, -D / 2), (x, y, -D)], r, 'duct', 20); [k.lathe((x, y, z + .03), [(r, 0), (r + .03, 0), (r + .03, .05), (r, .05)], 'steel+', 20, (0, -90, 0)) for z in (-1.2, -3.9, -6.6, -9.3)]; [k.tube([(x + s * (r + .02), y, z), (x + s * (r + .02), HIGH, z)], .006, 'dark', 4) for z in (-1.2, -3.9, -6.6, -9.3) for s in (-1, 1)]
        for z in (-2.6, -5.8): k.box((x, y - r - .01, z), (.34, .05, .22), 'grey', .004); [k.box((x, y - r - .037, z - .08 + i * .04), (.30, .006, .012), 'black', 0) for i in range(5)]
    k.tube([(L, 4.0, -9.55), (0, 4.0, -9.55), (W, 4.0, -9.55)], .13, 'duct', 16); k.tube([(L, 4.42, -1.0), (W, 4.42, -1.0)], .05, 'rust', 10); k.tube([(L, 4.52, -1.14), (W, 4.52, -1.14)], .03, 'wine', 8)


def stand(x, z, yaw):
    """A lamp on three legs with a white cloth in front of it."""
    with put(x, 0, z, yaw):
        k.tube([(0, .10, 0), (0, 1.88, 0)], .014, 'steel+', 8); k.tube([(0, .30, 0), (0, 1.15, 0)], .019, 'dark+', 8); k.lathe((0, 1.13, 0), [(0, 0), (.028, 0), (.028, .05), (0, .05)], 'black+', 10)
        for i in range(3): a = np.radians(60 + i * 120); k.tube([(0, .62, 0), (.34 * np.sin(a), .012, .34 * np.cos(a))], .010, 'dark+', 6); k.tube([(0, .30, 0), (.20 * np.sin(a), .27, .20 * np.cos(a))], .006, 'dark+', 5)
        with k.at(0, 1.98, 0, 0, 14):
            for a, b in (((-.07, -.06), (.07, -.06)), ((.07, -.06), (.07, .06)), ((.07, .06), (-.07, .06)), ((-.07, .06), (-.07, -.06))): p = [(*np.multiply(q, 3.2 if i else 1), .22 if i else 0) for i, q in ((0, a), (1, a), (1, b), (0, b))]; [k.grid(k.spot(c)[0], q, k.spot(c)[1](np.zeros((2, 2, 2)))) for c, q in (('black', [[p[0], p[3]], [p[1], p[2]]]), ('grey', [[np.multiply(p[3], .97), np.multiply(p[0], .97)], [np.multiply(p[2], .97), np.multiply(p[1], .97)]]))]
            k.sheet([(-.22, -.19, .218), (.22, -.19, .218), (.22, .19, .218), (-.22, .19, .218)], 'bulb_set'); k.box((0, 0, -.07), (.13, .12, .15), 'dark+', .012)
            for s in (-1, 1): k.box((s * .225, 0, .222), (.012, .40, .012), 'black', .002); k.box((0, s * .195, .222), (.46, .012, .012), 'black', .002, 'x')
        k.tube([(.02, 1.85, -.06), (.05, 1.2, -.07), (.03, .5, -.05), (.10, .012, -.16), (.3, .012, -.5)], .006, 'black', 5, 2)
    k.solid((x, 1, z), (.3, 2, .3))


def set_floor():
    k.box((.85, .006, -6.6), (8.3, .012, 6.6), 'stage_wood', .003, 'x', loose=False)      # the boards of the big set
    for x0, z0, x1, z1 in ((-3.3, -3.27, 5.0, -3.27), (-3.27, -3.3, -3.27, -5.7), (4.97, -3.3, 4.97, -8.8)): k.box(((x0 + x1) / 2, .013, (z0 + z1) / 2), (abs(x1 - x0) + .05, .004, abs(z1 - z0) + .05), 'grey', 0)
    k.box((3.3, .016, -4.8), (3.2, .016, 2.2), 'carpet', .005, 'x', loose=False)
    for x in (1.72, 4.88): k.box((x, .018, -4.8), (.05, .018, 2.2), 'dark', .003)
    # Cables with tape over them, and marks for the guests who do not come any more.
    k.tube([(3.35, .028, -2.0), (3.9, .028, -2.55), (4.5, .028, -3.4), (5.2, .028, -4.0), (6.2, .028, -4.55), (6.5, .028, -4.9)], .011, 'black', 6, 3); k.tube([(5.15, .028, -2.85), (5.5, .028, -3.5), (5.9, .028, -4.2), (6.4, .028, -4.65)], .009, 'dark', 6, 2); k.tube([(1.5, .028, -2.75), (1.9, .028, -2.35), (2.8, .028, -2.2), (3.6, .028, -2.4), (4.6, .028, -3.3), (6.3, .028, -4.7)], .007, 'wire_blue', 6, 3)
    for x, z, a in ((4.35, -3.2, 52), (5.35, -4.05, 35), (2.5, -2.23, 5)): k.box((x, .037, z), (.07, .003, .34), 'grey', 0, yaw=a)
    for x, z in ((2.35, -3.4), (4.15, -3.9)): [k.box((x, .0135, z), (.16, .003, .03), 'yellow', 0, yaw=a) for a in (45, -45)]


def rail_for(points, high):
    """A pipe for the drapes of the show, hung from the grid with wire."""
    k.tube([(x, high, z) for x, z in points], .016, 'steel+', 8); [k.tube([(x, high, z), (x, GRID, z)], .004, 'steel', 4) for x, z in points]


def drape(a, b, high, seed=0):
    """Black cloth with folds on both sides of a flat drape of the game."""
    a, b = np.array(a), np.array(b); long = np.linalg.norm(b - a); w = (b - a) / long; n = np.array((-w[1], w[0])); t = np.linspace(0, long, int(long / .045)); wave = np.sin(t * 21 + seed + .8 * np.sin(t * 5)) ; mat, uv = k.spot('drape_black')
    for s in (-1, 1): k.grid(mat, [[(*(q := a + w * u + n * s * (.055 + .022 * v * g))[:1], y, q[1]) for u, v in zip(t, wave)] for y, g in ((.02, 1.2), (high * .5, 1), (high, .5))], uv(np.array([[(u * 1.15, -y) for u in t] for y in (.02, high * .5, high)])), flip=s < 0)
    for q, z in ((a, -1), (b, 1)): m = q + w * z * .012; k.box((m[0], high / 2, m[1]), (.012 if abs(w[0]) > .5 else .12, high, .012 if abs(w[1]) > .5 else .12), 'drape_black', 0)


def white_wall():
    """A white wall without corners. It is still the best thing in the building."""
    turn = lambda x, z, r, a, b: [(x + r * np.sin(t), z + r * np.cos(t)) for t in np.radians(np.linspace(a, b, 9))]
    path = np.array([(-3.7, -5.4), (-3.7, -6.9), *turn(-1.8, -8.4, 1.9, 270, 180), (.2, -10.3), (2.2, -10.3), *turn(4.0, -9.1, 1.2, 180, 90), (5.2, -8.5)]); long = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]); way = unit(np.gradient(path, axis=0)); inside = np.stack([-way[:, 1], way[:, 0]], 1)
    r, top = .40, 3.55; line = [(r * (1 - np.sin(t)), .012 + r * (1 - np.cos(t))) for t in np.linspace(0, np.pi / 2, 7)] + [(0, 1.4), (0, 2.5), (0, top)]; mat, uv = k.spot('cyc_white')
    k.grid(mat, [[(p[0] + n[0] * d, y, p[1] + n[1] * d) for p, n in zip(path, inside)] for d, y in line], uv(np.array([[(u, -y - d) for u in long] for d, y in line])), angle=60)
    mat, uv = k.spot('plywood'); k.grid(mat, [[(p[0] - n[0] * .05, y, p[1] - n[1] * .05) for p, n in zip(path, inside)] for y in (0, 1.8, top)], uv(np.array([[(u, -y) for u in long] for y in (0, 1.8, top)])), angle=60, flip=True)
    k.grid(mat, [[(p[0] - n[0] * d, top, p[1] - n[1] * d) for p, n in zip(path, inside)] for d in (0, .05)], uv(np.array([[(u, d) for u in long] for d in (0, .05)])))
    for p, n, yaw in ((path[0], inside[0], 0), (path[-1], inside[-1], 180)): k.box((p[0] - n[0] * .025, top / 2, p[1] + (.012 if yaw == 0 else .012)), (.06, top, .03), 'planks', .003)
    for a, b in zip(path, path[1:]): m = (a + b) / 2; w = unit(b - a); k.solid((m[0] + w[1] * .02, 1.75, m[1] - w[0] * .02), (np.linalg.norm(b - a) + .06, 3.5, .16), np.degrees(np.arctan2(-w[1], w[0])))
    for x in (-1.4, .8, 3.0): k.box((x, 1.7, -10.42), (.05, 3.4, .10), 'planks', .004); k.tube([(x, 2.6, -10.45), (x, .03, -10.93)], .025, 'planks', 6)
    for z in (-5.6, -7.0): k.box((-3.82, 1.7, z), (.10, 3.4, .05), 'planks', .004); k.tube([(-3.86, 2.6, z), (-4.40, .03, z)], .025, 'planks', 6)
    rail_for(((.03, -4.6), (.03, -7.1)), 2.99); rail_for(((.0, -6.88), (2.4, -6.88)), 2.99); [k.tube([(x, 2.70, -6.04), (x, GRID, -6.04)], .004, 'steel', 4) for x in (1.1, 3.0, 5.4)]
    drape((.03, -4.58), (.03, -7.12), 2.985); drape((-.02, -6.88), (2.42, -6.88), 2.985, 2)
    # Marks of a set that was here before: tape for a table and two chairs.
    for x, z, a, n in ((-1.3, -7.0, 0, .9), (-1.3, -7.9, 0, .9), (-1.75, -7.45, 90, .9), (-.85, -7.45, 90, .9)): k.box((x, .0135, z), (n, .003, .04), 'wire_blue', 0, yaw=a)


def tripod(x, z, yaw, tall=1.25):
    """A camera under a plastic bag, still aimed at the guest."""
    with put(x, 0, z, yaw):
        for i in range(3):
            a = np.radians(i * 120); u, w = np.sin(a), np.cos(a); k.tube([(.05 * u, tall - .06, .05 * w), (.46 * u, .06, .46 * w)], .017, 'black+', 7); k.tube([(.03 * u, .44, .03 * w), (.30 * u, .50, .30 * w)], .008, 'steel+', 5); k.lathe((.46 * u, .0, .46 * w), [(0, 0), (.03, .008), (.03, .045), (0, .055)], 'rubber+', 10)
        k.tube([(0, .42, 0), (0, tall, 0)], .022, 'dark+', 8); k.box((0, tall + .03, 0), (.12, .06, .14), 'dark+', .01); k.tube([(.05, tall + .02, -.05), (.12, tall - .06, -.42)], .009, 'steel+', 6)
        with k.at(0, tall + .17, 0, 0, 4): k.box((0, 0, -.04), (.15, .20, .40), 'plastic_dark', .015); k.lathe((0, .01, .15), [(.055, 0), (.062, .05), (.055, .16), (.045, .16)], 'black+', 18, (0, 90, 0)); k.box((-.10, .06, -.02), (.06, .06, .16), 'black+', .01); k.cushion((0, .03, -.06), (.24, .27, .40), 'bag', .05, .012, .012, 5)
    k.solid((x, .8, z), (.5, 1.6, .5))


def interview():
    """One chair in front of the white wall."""
    with put(-.75, 0, -8.55, 168): visitor_chair('black')
    with put(-.75, .505, -8.55, -12): k.card('note_seat', (0, .004, .02), (.16, .16), (0, -90, 0))
    tripod(-2.25, -6.0, 150)
    k.tube([(-2.2, .02, -5.8), (-2.6, .02, -5.0), (-2.3, .02, -4.1), (-2.7, .02, -3.2), (-3.4, .02, -2.8), (-4.35, .02, -3.0)], .009, 'black', 6, 3)


def crane():
    """A crane for the camera. It has not moved since the man who knew how left."""
    with put(-1.05, 0, -2.80, 139):
        for i in range(3):
            a = np.radians(180 + i * 120); u, w = np.sin(a), np.cos(a); k.push(((.06 + .72) / 2 * u, .80, (.06 + .72) / 2 * w), [(-.03, -.02), (.03, -.02), (.03, .02), (-.03, .02)], 1.53, 'black+', (np.degrees(a), np.degrees(np.arctan2(1.40, .66)), 0)); k.tube([(.05 * u, .52, .05 * w), (.50 * u, .56, .50 * w)], .015, 'dark+', 6)
            k.lathe((.78 * u - .025 * w, .10, .78 * w + .025 * u), [(0, 0), (.10, 0), (.10, .05), (0, .05)], 'rubber+', 18, (np.degrees(a), 0, -90)); k.lathe((.78 * u - .03 * w, .10, .78 * w + .03 * u), [(0, 0), (.045, 0), (.045, .06), (0, .06)], 'steel+', 12, (np.degrees(a), 0, -90))
        k.tube([(0, .46, 0), (0, 1.62, 0)], .035, 'steel+', 12); k.lathe((0, 1.46, 0), [(0, 0), (.12, 0), (.13, .05), (.09, .10), (0, .10)], 'dark+', 20)
        for s in (-1, 1): k.box((s * .13, 1.74, 0), (.02, .36, .12), 'dark+', .004)
        k.solid((0, 1, 0), (.9, 2, .9))
        with k.at(0, 1.80, 0, 0, -17):
            for s in (-1, 1):
                for y in (0, -.17): k.box((s * .085, y, 1.0), (.03, .045, 4.7), 'steel+', .004, 'z')
                k.tube([(s * .085, .52, .05), (s * .085, .03, 3.3)], .004, 'steel', 4); k.tube([(s * .085, .52, .05), (s * .085, .03, -1.3)], .004, 'steel', 4); k.box((s * .085, .25, .05), (.03, .52, .03), 'black+', .003)
            for z in np.arange(-1.1, 3.4, .55): k.box((0, 0, z), (.17, .02, .02), 'dark+', .002); [k.box((s * .085, -.085, z), (.016, .15, .016), 'dark+', .002) for s in (-1, 1)]
            k.tube([(-.26, -.08, -1.22), (.26, -.08, -1.22)], .02, 'steel+', 10)
            for s, n in ((-1, 3), (1, 2)): [k.lathe((s * (.13 + i * .045), -.08, -1.22), [(.022, 0), (.19, 0), (.20, .012), (.20, .028), (.19, .036), (.022, .036)], ('brass+', 'steel+', 'brass+')[i], 24, (0, 0, -90)) for i in range(n)]
            k.cushion((0, .06, -1.10), (.30, .12, .24), 'umber', .05, .02, .01, 4)                                    # a bag of sand instead of the last weight
            with k.at(-.02, .20, -.62, 180, -17): crt('screen_snow', .20, 'plastic_dark', 'prints_screen', False)
            with k.at(.0, -.085, .34, 90): pinned('note_crane', .13, 4)
            k.tube([(.10, -.04, -.6), (.12, -.03, .8), (.11, -.10, 1.9), (.12, -.03, 3.1), (.10, -.2, 3.4)], .008, 'black', 5, 2)
            with k.at(0, -.08, 3.36, 0, 17):
                k.box((0, 0, 0), (.24, .10, .10), 'dark+', .01); k.tube([(0, 0, 0), (0, -.34, 0)], .018, 'steel+', 8); k.box((.0, -.36, 0), (.05, .06, .30), 'dark+', .006); k.box((.13, -.46, 0), (.012, .22, .10), 'dark+', .003)
                with k.at(0, -.50, .0, 0, 14): k.box((0, 0, -.02), (.14, .17, .34), 'black+', .012); k.lathe((0, .01, .15), [(.05, 0), (.058, .05), (.05, .15), (.04, .15)], 'dark+', 18, (0, 90, 0)); k.lathe((0, .01, .20), [(.0585, 0), (.0585, .012)], 'red+', 18, (0, 90, 0)); k.tube([(0, .09, -.12), (0, .16, -.08), (0, .16, .06), (0, .09, .10)], .010, 'black+', 6, 1)
    k.solid((-1.93, 1.0, -1.79), (.56, 2.0, .56))


def boom():
    """A microphone like a cat on a long stick."""
    with put(.98, 0, -4.35, 98):
        for i in range(3): a = np.radians(40 + i * 120); k.tube([(0, .36, 0), (.32 * np.sin(a), .03, .32 * np.cos(a))], .011, 'steel+', 6)
        k.tube([(0, .20, 0), (0, 2.05, 0)], .014, 'steel+', 8); k.lathe((0, 1.2, 0), [(0, 0), (.026, 0), (.026, .05), (0, .05)], 'black+', 10); k.box((0, 2.06, 0), (.05, .07, .05), 'dark+', .008); k.solid((0, 1, 0), (.3, 2, .3))
        k.tube([(0, 1.94, -.75), (0, 2.42, 1.75)], .010, 'dark+', 7); k.cushion((0, 1.80, -.72), (.13, .22, .10), 'umber', .04, .015, .01, 3); k.cushion((0, 2.36, 1.86), (.13, .13, .36), 'radiator', .062, .012, .016, 5, (0, -8, 0)); k.tube([(.01, 2.0, -.3), (.03, 1.5, -.1), (.02, .7, .02), (.1, .03, .1)], .005, 'black', 5, 2)


def small_screens():
    """Four old monitors on wheels. Three of them know what the show is about."""
    with put(1.40, 0, -2.0, 6):
        for s in (-1, 1): [k.tube([(s * .46, .07, z), (s * .46, 1.86, z)], .014, 'steel+', 8) for z in (-.20, .16)]; [k.tube([(s * .46, y, -.20), (s * .46, y, .16)], .012, 'steel+', 6) for y in (.12, .93, 1.36, 1.84)]; [k.lathe((s * .46, 0, z), [(0, 0), (.03, .01), (.03, .06), (0, .07)], 'rubber+', 10) for z in (-.20, .16)]
        for y in (.30, .95, 1.38): k.box((0, y, -.02), (.94, .022, .40), 'plywood', .003, 'x')
        for (x, y), n in zip(((-.225, .955), (.225, .955), (-.225, 1.385), (.225, 1.385)), ('screen_card', None, 'screen_studio', 'screen_bars')):
            with k.at(x, y, .10, 0, 2): crt(n, .345, 'plastic_dark', 'prints_screen', False)
        k.box((-.2, .39, -.02), (.44, .14, .32), 'rack', .006); k.box((.24, .38, -.02), (.30, .12, .28), 'dark', .006); k.tube([(.2, .95, -.24), (.24, .6, -.28), (.1, .2, -.24), (.3, .03, -.5), (.9, .03, -.6)], .008, 'black', 5, 2); k.tube([(-.2, 1.4, -.24), (-.26, .9, -.28), (-.2, .45, -.22)], .007, 'wire_blue', 5, 2); k.solid((0, .95, -.02), (.96, 1.9, .42))


def folding_chair(x, z, yaw, name):
    """A chair for a person who has not come today either."""
    with put(x, 0, z, yaw):
        for zz in (-.19, .19):
            for s in (-1, 1): k.push((0, .36, zz + s * .012), [(-.012, -.018), (.012, -.018), (.012, .018), (-.012, .018)], .84, 'black+', (90 * s, 58.5, 0))
        for s in (-1, 1):
            k.box((s * .235, .02, 0), (.03, .03, .46), 'black+', .004, 'z'); k.box((s * .235, .715, 0), (.035, .025, .46), 'black+', .004, 'z'); k.box((s * .235, .90, .02), (.05, .022, .44), 'black+', .006, 'z'); k.box((s * .235, .81, .17), (.028, .19, .028), 'black+', .004); k.box((s * .235, .95, -.19), (.028, .48, .028), 'black+', .004)
        k.box((0, .30, .20), (.40, .02, .05), 'black+', .004, 'x'); t = np.linspace(-1, 1, 9); mat, uv = k.spot('black'); [k.grid(mat, [[(u * .235, .715 - .045 * (1 - u * u) - d, zz) for u in t] for zz in (.19, -.19)][::o], uv(np.zeros((2, 9, 2)))) for d, o in ((0, 1), (.004, -1))]
        k.box((0, 1.09, -.195), (.48, .17, .012), 'black', .004, 'x'); k.card(name, (0, 1.09, -.2025), (.46, .148), (180, 0, 0)); k.solid((0, .6, 0), (.5, 1.2, .46))


def coil(x, y, z, r, color, n=4, pitch=0, yaw=0):
    with put(x, y, z, yaw, pitch): [k.tube([((r + .01 * np.sin(5 * t + i)) * np.cos(t), .012 + .012 * i + .005 * np.sin(3 * t + i), (r + .01 * np.sin(5 * t + i)) * np.sin(t)) for t in np.linspace(0, 6.2, 18)], .009, color, 5) for i in range(n)]


def direction():
    """The place of the people who decide. Chairs, a table and nobody."""
    folding_chair(1.02, -1.02, 176, 'chair_director'); folding_chair(1.86, -.92, 190, 'chair_producer')
    with put(-.55, 0, -.72, 176):
        k.box((0, .73, 0), (1.35, .028, .68), 'sheet', .006, 'x'); k.solid((0, .37, 0), (1.35, .74, .68))
        for s in (-1, 1): [k.tube([(s * .60, .0, z), (s * .60, .72, z)], .020, 'cream+', 10) for z in (-.27, .27)]
        with k.at(-.30, .745, .02, 170): crt('screen_studio', .30, 'plastic')
        with k.at(.12, .745, .06, 196): radio_set()
        with k.at(.45, .745, -.02, 8): stack(.07, 'form3')
        with k.at(.50, .82, -.02, 30): k.box((0, .012, 0), (.187, .025, .103), 'black', .002)
        with k.at(.02, .745, -.20): cup('white')
        with k.at(-.02, .745, -.02, 14): sheets('form2', 'form0', spread=.03, w=.20)
    with put(-1.62, 0, -.52, 60): visitor_chair('black')
    for i, (hour, minute) in enumerate(((102, 40), (12, 40), (195, 250))):      # the time of the big cities and ours: all three have stopped
        with put(-.05 - i * .52, 2.12, 0, 180):
            clock(.15); k.card(f'city{i}', (0, -.245, .008), (.30, .075)); k.box((0, -.245, .003), (.32, .09, .006), 'black', .002)
            for turn_, long, wide in ((hour, .080, .011), (minute, .120, .007)): a = np.radians(turn_); k.box((np.sin(a) * long * .42, np.cos(a) * long * .42, .031), (wide, long, .003), 'black', 0, roll=-turn_)
    coil(.45, 0, -1.55, .17, 'wire_red', 5); coil(.62, .0, -1.75, .13, 'black', 4); k.tube([(.3, .02, -1.5), (0, .02, -1.2), (-.3, .02, -.6), (-.3, .3, -.42)], .008, 'wire_red', 5, 2)


def cables():
    """Cables on hooks: red, blue, black, all of them labeled, all of them wrong."""
    k.box((L + .02, 1.95, -3.55), (.03, .10, 1.5), 'planks', .004, 'z')
    for i, (c, r) in enumerate((('wire_red', .17), ('black', .21), ('wire_blue', .15), ('black', .18), ('wire_yellow', .13), ('wire_red', .16))):
        z = -2.95 - i * .24; k.tube([(L + .03, 1.96, z), (L + .15, 1.95, z), (L + .16, 1.99, z)], .008, 'steel+', 5)
        for j in range(6): q = r * rng.uniform(.85, 1.12); k.tube([(L + .06 + .016 * j, 1.95 - q * 1.7 * (1 - np.cos(t)) , z + q * .42 * np.sin(t) * (1 - .35 * np.cos(t)) + .012 * np.sin(t * 2 + j) + .006 * (j - 3)) for t in np.linspace(0, 6.2, 15)], .010, c, 5)
        k.box((L + .10, 1.95 - r * 1.2, z), (.12, .035, r * 1.10), 'grey', .008)
    with put(L + .30, 0, -4.45, 90, -11):                                  # a ladder against the wall
        for s in (-1, 1): k.box((s * .22, 1.55, 0), (.035, 3.1, .07), 'planks', .004)
        for y in np.arange(.30, 3.0, .30): k.box((0, y, 0), (.42, .035, .035), 'planks', .004, 'x')
    k.solid((L + .22, 1, -4.45), (.4, 2, .5))


def leftovers():
    """Behind the control room: scenery of shows that were closed before this one."""
    with put(W - .34, 0, -8.55, -90, -9):
        k.box((0, 1.0, 0), (2.4, 2.0, .03), 'planks', .004); k.card('flat_sun', (0, 1.0, .0165), (2.36, 1.96))
    k.solid((W - .25, 1, -8.55), (.5, 2, 2.4))
    with put(8.2, 0, -10.62, 4, -6): k.box((0, 1.15, 0), (1.3, 2.3, .03), 'set_blue', .004); k.box((-.35, 1.15, -.05), (1.3, 2.3, .03), 'plywood', .004)
    k.solid((8.0, 1, -10.7), (1.7, 2, .45))
    for i in range(3):
        with put(6.75, i * .16, -10.35, 24 + i * 3): visitor_chair('wine')
    with put(7.55, 0, -7.45, 8): carton('box0', .60, .50, .50)
    with put(8.2, 0, -7.42, -6): carton('box2', .50, .36, .44)
    with put(7.6, .50, -7.45, -10): carton('box1', .44, .30, .40, True)
    k.solid((7.85, .4, -7.44), (1.3, .8, .55)); k.push((6.1, .13, -9.6), [(.13 * np.cos(a), .13 * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 13)[:-1]], 1.9, 'carpet', (14, 0, 0), 60); k.solid((6.1, .13, -9.6), (.3, .3, 1.9), 14)


def makeup():
    with put(L + .27, 0, -1.1, 90):
        k.box((0, .725, 0), (1.12, .03, .50), 'laminate', .005, 'x'); [k.box((s * .54, .355, 0), (.03, .71, .48), 'laminate', .004) for s in (-1, 1)]; k.box((0, .62, -.02), (1.05, .16, .42), 'laminate', .004, 'x'); [k.lathe((s * .26, .62, .19), [(.012, 0), (.014, .018), (0, .022)], 'brass+', 10, (0, 90, 0)) for s in (-1, 1)]; k.box((0, .62, .1915), (.006, .15, .003), 'black', 0)
        k.solid((0, .37, 0), (1.12, .74, .50))
        for x, r, h, c in ((-.42, .026, .10, 'white+'), (-.36, .020, .07, 'clay+'), (-.47, .018, .13, 'wine+'), (.40, .03, .05, 'ivory+'), (.47, .022, .09, 'teal+')): k.lathe((x, .74, -.10 + (x * 7 % .1)), [(0, 0), (r, 0), (r, h * .72), (r * .7, h * .76), (r * .7, h), (0, h)], c, 14)
        with k.at(.22, .74, .04, 20): k.box((0, .012, 0), (.13, .024, .09), 'black+', .004); k.box((0, .055, -.045), (.13, .085, .008), 'black+', .003, pitch=-12); [k.box((-.04 + i * .04, .025, 0), (.032, .003, .07), ('flower', 'clay', 'ivory')[i], 0) for i in range(3)]
        with k.at(-.17, .74, .06): k.cushion((0, .018, 0), (.09, .035, .09), 'pillow', .016, .003, .002, 3)
        with k.at(-.30, .74, .09, 30): pens('umber')
        with k.at(.02, .742, .10, -14): sheets('form1', spread=.01)
    with put(L, 1.36, -1.1, 90):
        k.box((0, 0, .012), (.78, .88, .024), 'cabinet', .006); k.card('mirror', (0, 0, .0255), (.60, .70))
        for s in (-1, 1): k.box((s * .335, 0, .03), (.07, .84, .026), 'cabinet', .006); k.box((0, s * .385, .03), (.74, .07, .026), 'cabinet', .006, 'x')
        for i in range(10): s = -1 if i < 5 else 1; y = -.30 + (i % 5) * .15; k.lathe((s * .335, y, .043), [(.016, 0), (.017, .014), (.013, .016)], 'brass+', 12, (0, 90, 0)); i not in (1, 7) and k.lathe((s * .335, y, .058), [(.012, 0), (.024, .018), (.022, .036), (0, .046)], 'grey+' if i in (3, 5, 9) else 'bulb_booth', 12, (0, 90, 0))
        with k.at(.43, -.20, 0): pinned('note_makeup', .10, -5)
    with put(L + .95, 0, -1.1, -80): visitor_chair('wine')
    # The screen to change clothes behind.
    for i, (x, z, yaw) in enumerate(((.42, -2.02, 14), (.92, -2.03, -14), (1.42, -2.02, 14))):
        with put(L + x, 0, z, yaw): [k.box((s * .235, .90, 0), (.03, 1.72, .03), 'planks', .004) for s in (-1, 1)]; [k.box((0, y, 0), (.44, .03, .03), 'planks', .004, 'x') for y in (.08, 1.74)]; [k.sheet([(-.22 * s, .09, s * .004), (.22 * s, .09, s * .004), (.22 * s, 1.73, s * .004), (-.22 * s, 1.73, s * .004)], 'plaid' if i == 1 else 'linen') for s in (-1, 1)]
    k.solid((L + .92, .9, -2.02), (1.5, 1.8, .12)); k.cushion((L + .44, 1.76, -2.0), (.40, .05, .16), 'navy', .024, .004, .012, 4, (14, 0, 0)); k.cushion((L + .44, 1.55, -1.95), (.38, .42, .035), 'navy', .016, .004, .012, 5, (14, 0, 0))


def costume(material, w=.44, h=.80, deep=.10, second=None):
    """Hangs on the rail, the shoulders go across it. Zero is the hook."""
    k.tube([(0, .02, 0), (.02, .0, 0), (0, -.03, 0), (0, -.06, 0)], .003, 'steel+', 5, 1); k.tube([(-w * .42, -.13, 0), (0, -.06, 0), (w * .42, -.13, 0)], .006, 'pine', 6); k.cushion((0, -.10 - h / 2, 0), (w, h, deep), material, .045, .010, .012, 6); [k.cushion((s * w * .48, -.42, .01), (.10, .58, .09), material, .04, .006, .010, 4, (0, 0, s * 4)) for s in (-1, 1)]
    if second: k.cushion((0, -.27, deep / 2 + .002), (.13, .32, .012), second, .005, .002, .002, 3)


def costumes():
    with put(-2.95, 0, -.38):
        for s in (-1, 1): k.tube([(s * .56, .06, 0), (s * .56, 1.62, 0)], .014, 'chrome+', 8); k.tube([(s * .56, .06, -.22), (s * .56, .06, .22)], .013, 'chrome+', 8); [k.lathe((s * .56, 0, z), [(0, .0), (.022, .008), (.022, .04), (0, .048)], 'rubber+', 10) for z in (-.22, .22)]
        k.tube([(-.60, 1.62, 0), (.60, 1.62, 0)], .014, 'chrome+', 8); k.tube([(-.56, .14, 0), (.56, .14, 0)], .010, 'chrome+', 8); k.solid((0, .8, 0), (1.2, 1.6, .5))
        for x, m, h, two in ((-.45, 'navy', .78, 'paper'), (-.31, 'wine', .84, None), (-.17, 'plaid', .72, None), (.10, 'mustard_dark', .80, 'white'), (.24, 'umber', .95, None)):
            with k.at(x, 1.61, 0, 84 + x * 14): costume(m, .42, h, .085, two)
        with k.at(.44, 1.61, .0, 78):                                       # the zucchini nobody wants to be
            k.tube([(0, .02, 0), (.02, 0, 0), (0, -.05, 0)], .003, 'steel+', 5, 1); k.cushion((0, -.62, 0), (.36, 1.10, .22), 'green', .10, .02, .008, 7); [k.box((x, -.62, .112), (.018, .92, .004), 'leaf', 0) for x in (-.10, .0, .10)]; k.lathe((0, -.08, 0), [(.05, 0), (.032, .05), (.04, .085), (0, .09)], 'mustard_dark', 10); [k.cushion((s * .07, -.30, .118), (.055, .07, .012), 'white', .005, .0, 0, 2) for s in (-1, 1)]; [k.cushion((s * .065, -.31, .127), (.022, .03, .008), 'black', .003, .0, 0, 2) for s in (-1, 1)]; k.tube([(-.09, -.42, .122), (-.04, -.455, .126), (.04, -.455, .126), (.09, -.42, .122)], .006, 'black', 6, 1)
        with k.at(-.30, 0, .02, 10): [k.push((s * .055, .045, 0), [(-.04, -.045), (.04, -.045), (.035, .03), (-.035, .03)], .27, 'black+', soft=30) for s in (-1, 1)]
        with k.at(.18, 0, .04, -14): [k.push((s * .055, .045, 0), [(-.04, -.045), (.04, -.045), (.035, .03), (-.035, .03)], .27, 'clay+', soft=30) for s in (-1, 1)]


def boxes():
    with put(3.42, 0, -.33, 182): carton('box0', .60, .50, .50)
    with put(3.40, .50, -.33, 170): carton('box2', .46, .32, .40)
    with put(3.93, 0, -.28, 186): carton('box1', .40, .34, .40, True)
    with put(3.93, .28, -.28): [k.tube([(.12 * np.cos(t), .02 + .010 * i + .004 * np.sin(3 * t), .12 * np.sin(t)) for t in np.linspace(0, 6.1, 18)], .010, ('black', 'wire_red', 'dark', 'black')[i], 6) for i in range(4)]
    k.solid((3.6, .4, -.32), (1.0, .8, .55))
    # The sign from the first year. It has moved from the wall to the floor.
    with put(4.48, 0, -.10, 180, -9): k.box((0, .49, .012), (.80, .90, .024), 'umber', .005); k.card('letters_86', (0, .49, .0255), (.78, .88))
    k.solid((4.48, .45, -.12), (.8, .9, .2))


def editing():
    """The desk of the tape editor. The person sits at the side of the set and looks to the door."""
    with put(5.74, 0, -.82, 90):
        desk(1.42, .72, .74, 'laminate', 'laminate', 1, 'dark')
        with k.at(.0, .74, -.20, 180): k.push((0, 0, 0), [(-.11, 0), (.11, 0), (.11, .022), (-.11, .05)], .40, 'dark', (90, 0, 0), 25); [k.box((-.15 + i * .045, .05, -.03), (.030, .012, .026), ('ivory', 'ivory', 'red', 'grey', 'grey', 'ivory')[i], .003, pitch=8) for i in range(6)]; k.lathe((.145, .045, .0), [(.036, 0), (.036, .018), (.030, .022), (0, .022)], 'steel+', 20)      # the controller with a wheel
        with k.at(.55, .74, -.18, 12): cup('teal')
        with k.at(-.56, .74, -.16, 190): sheets('form2', 'form1', spread=.02, w=.19)
        with k.at(.60, .74, .15, 160): lamp_goose('dark+', 'orange+', 'off')
        with k.at(-.60, .74, .18): [k.box((0, .014 + i * .027, 0), (.187, .025, .103), ('black', 'dark', 'black', 'rubber')[i], .002, yaw=(4, -7, 9, 0)[i]) for i in range(4)]
        with k.at(0, .30, .20): k.box((-.35, 0, 0), (.40, .14, .30), 'rack', .005)
    with put(5.74, 0, -1.83, -90):                                          # the cabinet with the tapes, the numbers look at the desk chair
        k.box((0, .25, 0), (.62, .50, .52), 'cabinet', .006); k.box((0, .505, 0), (.66, .024, .55), 'cabinet', .006, 'x'); k.solid((0, .26, 0), (.66, .52, .55)); [k.box((s * .153, .25, .266), (.296, .44, .012), 'cabinet', .004) for s in (-1, 1)]; [k.lathe((s * .03, .28, .272), [(.010, 0), (.012, .014), (0, .018)], 'brass+', 10, (0, 90, 0)) for s in (-1, 1)]
        k.box((0, .612, .05), (.55, .19, .103), 'black', .002); k.card('cassettes', (0, .612, .103), (.548, .188)); k.box((-.283, .60, .05), (.012, .17, .15), 'grey+', .002); k.box((.283, .60, .05), (.012, .17, .15), 'grey+', .002)
        [k.box((-.10 + i * .19, .531, -.15), (.187, .025, .103), 'dark', .002, yaw=i * 11) for i in range(2)]; k.box((-.09, .557, -.15), (.187, .025, .103), 'black', .002, yaw=-8)
    with put(5.72, 1.72, 0, 180): pinned('schedule', .36, 1.5)
    with put(5.28, 1.62, 0, 180): pinned('note_tape', .11, -6)
    with put(6.10, 1.60, 0, 180): pinned('calendar', .28)
    with put(5.0, .32, 0, 180): socket()


def rest():
    """A sofa, a kettle and hooks for coats: the place where the crew waits."""
    with put(W, 1.86, -2.2, -90): framed('poster', .60, .84, .025, 'dark')
    with put(W, 1.80, -3.05, -90): k.card('pale', (0, 0, .002), (.36, .46)); k.lathe((0, .25, 0), [(.004, 0), (.004, .02), (.007, .022), (0, .024)], 'steel+', 8, (0, 90, 0))
    with put(W, 1.72, -.62, -90):
        k.box((0, 0, .014), (.86, .12, .024), 'varnish', .005, 'x')
        for i in range(4): k.tube([(-.32 + i * .213, .0, .02), (-.32 + i * .213, -.03, .07), (-.32 + i * .213, .01, .09)], .007, 'brass+', 6, 1)
        with k.at(-.32, -.04, .085): k.cushion((0, -.50, 0), (.38, .98, .12), 'umber', .05, .014, .016, 7); [k.cushion((s * .18, -.42, .02), (.10, .66, .09), 'umber', .04, .006, .012, 5, (0, 0, s * 5)) for s in (-1, 1)]
        with k.at(.107, -.03, .08): k.cushion((0, -.32, 0), (.10, .62, .05), 'plaid', .022, .004, .012, 5)
        with k.at(.32, -.02, .10, 0, -20): k.tube([(0, 0, 0), (0, -.78, 0)], .008, 'black+', 6); k.cushion((0, -.42, 0), (.07, .56, .07), 'wine', .03, .003, .010, 4)
    with put(8.73, 0, -3.62, -90):
        k.box((0, .688, 0), (.74, .024, .52), 'laminate', .005, 'x'); [k.box((sx * .34, .34, sz * .23), (.035, .68, .035), 'steel+', .004) for sx in (-1, 1) for sz in (-1, 1)]; k.box((0, .20, 0), (.70, .02, .48), 'laminate', .004, 'x'); k.solid((0, .35, 0), (.74, .70, .52))
        with k.at(-.12, .21, .02): k.lathe((0, 0, 0), [(0, 0), (.13, 0), (.14, .02), (.14, .26), (.05, .33), (.045, .36), (0, .36)], 'bottle+', 18)
        with k.at(.20, .21, .02, 8): carton(None, .26, .20, .30, True)
        with k.at(.31, .70, -.16): k.lathe((0, 0, 0), [(0, 0), (.042, 0), (.045, .10), (.038, .12), (.040, .14), (0, .145)], 'ivory+', 16)
        with k.at(.31, .70, -.03, 20): k.box((0, .035, 0), (.09, .07, .06), 'yellow', .003); k.box((0, .04, .031), (.06, .035, .002), 'wine', 0)
        with k.at(-.29, .70, -.17): cup('orange')
        with k.at(-.30, .70, -.02): k.lathe((0, 0, 0), [(0, .004), (.05, 0), (.088, .014), (.086, .017), (.048, .006), (0, .008)], 'white+', 22); k.cushion((.0, .018, .0), (.06, .022, .05), 'mustard', .010, .002, .003, 3)
    with put(W, 1.32, -3.72, -90): socket()
    with put(DOOR[0] - .26, 1.25, 0, 180): switch()
    with put(8.55, 1.45, 0, 180): k.card('electric', (0, 0, .052), (.26, .35)); k.box((0, 0, .025), (.30, .40, .05), 'grey', .006)
    k.tube([(8.55, 1.65, -.03), (8.55, 2.72, -.03)], .010, 'grey', 6)
    with put(8.72, 0, -.25): bin_('grey')


def booth():
    """Walls of plywood that somebody has put up for one season."""
    x = 6.4; Z = -4.2; B = 7.0; hole = (-6.5, -4.9, 1.0, 1.8)                       # z0, z1, bottom, top
    for a, b, lo, hi in ((-B, hole[0], 0, 2.2), (hole[1], Z, 0, 2.2), (hole[0], hole[1], 0, hole[2]), (hole[0], hole[1], hole[3], 2.2)): k.box((x, (lo + hi) / 2, (a + b) / 2), (.05, hi - lo, b - a), 'plywood', .0, 'y', loose=False)
    for z in (-B + .025, hole[0], hole[1], Z - .02): k.box((x + .045, 1.1, z), (.04, 2.2, .05), 'planks', .004)
    for y in (hole[2], hole[3], 2.18): k.box((x + .045, y, (-B + Z) / 2), (.04, .05, B + Z), 'planks', .004, 'z')
    for z in (hole[0] - .02, hole[1] + .02): k.box((x, 1.4, z), (.075, .88, .04), 'planks', .004)
    for y in (hole[2] - .02, hole[3] + .02): k.box((x, y, -5.7), (.075, .04, 1.68), 'planks', .004, 'z')
    with k.named('Glass'): k.sheet([(x, hole[2], hole[1]), (x, hole[2], hole[0]), (x, hole[3], hole[0]), (x, hole[3], hole[1])], 'glass')
    k.box((8.45, 1.1, Z), (1.1, 2.2, .05), 'plywood', 0, loose=False); [k.box((q, 1.1, Z - .045), (.05, 2.2, .04), 'planks', .004) for q in (7.925, 8.45, 8.975)]; k.box((8.45, 2.18, Z - .045), (1.1, .05, .04), 'planks', .004, 'x')
    k.box((7.7, 1.1, -B - .025), (2.6, 2.2, .05), 'plywood', 0, loose=False); k.solid((7.7, 1.1, -B - .025), (2.6, 2.2, .08)); [k.box((q, 1.1, -B - .07), (.05, 2.2, .04), 'planks', .004) for q in (6.42, 7.27, 8.12, 8.97)]; k.box((7.7, 2.18, -B - .07), (2.6, .05, .04), 'planks', .004, 'x')
    [k.box((7.7, 2.24, z), (2.66, .09, .05), 'planks', .004, 'x') for z in (-6.3, -5.6, -4.9)]                      # beams for a roof that was not paid for
    for z in (-6.57, -5.96, -5.35, -4.74):
        with put(x - .025, .47, z, -90): k.box((0, 0, .012), (.60, .60, .024), 'umber', .004); k.card('egg_tray', (0, 0, .0255), (.59, .59))
    k.solid((x, 1.1, (-B + Z) / 2), (.08, 2.2, B + Z)); k.solid((8.45, 1.1, Z), (1.1, 2.2, .08))
    with put(8.40, 1.62, Z + .025): pinned('no_smoking', .30, 2)
    with put(x - .025, 1.55, -4.55, -90): pinned('quiet', .34, -2)
    with put(x + .025, 2.0, -5.35, 90): pinned('schedule', .24, -3)
    with put(7.25, 1.95, -B): clock(.15)
    with put(8.35, 1.62, -B): pinned('form0', .20, 3)
    with put(8.62, 1.70, -B): pinned('form3', .19, -4)
    with put(W, 2.12, -5.6, -90):
        k.box((0, 0, .13), (1.5, .025, .26), 'planks', .004, 'x'); [k.box((s * .60, -.07, .10), (.02, .12, .18), 'dark+', .003) for s in (-1, 1)]; u = PRINTS['tapes0']; k.box((-.30, .145, .12), (.70, .26, .19), 'black', .003); k.card('tapes0', (-.30, .145, .2165), (.70, .26)); k.box((.33, .10, .12), (.32, .18, .22), 'cardboard', .004)
    with put(8.0, .70, -6.62, 8): stack(.05, 'form2')
    k.tube([(6.55, .02, -6.8), (6.9, .015, -6.75), (7.4, .015, -6.85), (7.7, .10, -6.85)], .010, 'black', 6, 2); k.tube([(6.55, .02, -6.75), (7.0, .015, -6.65), (7.5, .015, -6.75), (7.7, .06, -6.8)], .007, 'wire_red', 6, 2)
    with put(8.7, 0, -4.55): bin_('umber')


def corridor():
    with put(-2.65, 0, Z1, 180): door('varnish', plate='door_notary', flat=True)
    with put(2.2, 0, Z0): door('cabinet', plate='door_storage')
    with put(11.6, 0, Z0): door('varnish', plate='door_insurance', flat=True)
    with put(-1.2, 0, Z1, 180): door('cabinet', plate='door_shoes')
    with put(4.4, 0, Z1, 180): door('varnish', flat=True); k.box((0, 1.60, .026), (.31, .24, .006), 'paper', .001); k.card('for_rent', (0, 1.60, .0305), (.30, .23), (0, 0, -2))
    with put(9.4, 0, Z1, 180): door('cabinet', plate='door_wc')
    with put(X1, 0, 1.2, -90):                                               # two leaves with wired glass, the street is behind them
        frame(1.44, 2.1, 'varnish', .03, .08)
        for s in (-1, 1): k.box((s * .36, 1.04, .012), (.71, 2.08, .04), 'varnish', .005); k.box((s * .36, 1.45, .033), (.40, .80, .006), 'screen_off+', .002); [k.box((s * .36, 1.45 + y, .037), (.40, .004, .002), 'grey', 0) for y in np.arange(-.32, .4, .16)]; [k.box((s * .36 + x, 1.45, .037), (.004, .80, .002), 'grey', 0) for x in (-.12, 0, .12)]; k.box((s * .07, 1.02, .06), (.028, .34, .02), 'steel+', .006); [k.box((s * .07, 1.02 + t * .14, .042), (.02, .02, .03), 'steel+', .003) for t in (-1, 1)]
        k.solid((0, 1.05, 0), (1.5, 2.1, .1)); k.box((0, 2.36, .03), (.50, .17, .06), 'dark', .006); k.card('door_exit', (0, 2.36, .0615), (.46, .11))
    # The lamp above the studio: it says what everybody has learned not to believe.
    with put(sum(DOOR) / 2, 2.32, Z0): k.box((0, 0, .04), (.52, .21, .08), 'dark', .008, 'x'); k.card('quiet', (0, 0, .0815), (.48, .18), material='prints_quiet')
    with put(6.70, 1.55, Z0): k.box((0, 0, .008), (.40, .30, .012), 'umber', .003); k.card('schedule', (0, 0, .0155), (.32, .286))
    with put(8.45, 1.25, Z0): switch()
    with put(9.9, 1.5, Z0):                                                 # the notice board
        k.box((0, 0, .012), (1.2, .8, .018), 'cardboard', .002); [k.box((s * .61, 0, .018), (.03, .86, .03), 'cabinet', .004) for s in (-1, 1)]; [k.box((0, s * .415, .018), (1.25, .03, .03), 'cabinet', .004, 'x') for s in (-1, 1)]
        for n, u, v, w, r in (('cat', -.40, .06, .25, -3), ('slam', .02, .16, .36, 2), ('form0', .42, .12, .20, 4), ('note_roof', -.08, -.22, .13, -7), ('form2', .22, -.17, .17, 3), ('form3', .47, -.24, .13, -5)):
            with k.at(u, v, .022): pinned(n, w, r); k.lathe((0, w * PRINTS[n][3] / PRINTS[n][2] / 2 - .015, .004), [(.007, 0), (.008, .006), (0, .008)], 'red+', 8, (0, 90, 0))
    with put(7.1, 0, 1.92, 180): bench(1.5, 'wine', 3)
    with put(1.02, 0, 1.90, 176): visitor_chair('fabric')
    with put(1.58, 0, 1.92, 190): visitor_chair('teal')
    with put(12.6, 0, 1.93, 180): filing(3, .47, .50, 1.05, 'grey')
    with put(12.6, 1.05, 1.93, 172): stack(.16, 'form1')
    with put(13.3, 1.45, Z1, 180): k.card('electric', (0, 0, .052), (.30, .40)); k.box((0, 0, .025), (.34, .45, .05), 'grey', .006)
    with put(5.75, 1.75, Z1, 180): framed('poster', .46, .64, .022, 'dark')
    with put(2.55, 1.70, Z1, 180): k.card('pale', (0, 0, .002), (.44, .57)); k.lathe((0, .30, 0), [(.004, 0), (.004, .02), (.007, .022), (0, .024)], 'steel+', 8, (0, 90, 0))
    with put(-2.5, 1.75, Z0): framed('pale', .40, .52, .02, 'cabinet')
    with put(10.75, 2.05, Z1, 180): clock(.15)
    with put(4.95, .0, Z0 + .10): k.lathe((0, 0, 0), [(0, 0), (.09, 0), (.09, .42), (.07, .47), (.03, .49), (.03, .54), (0, .55)], 'red+', 18); k.box((.0, .54, .03), (.03, .03, .10), 'black+', .006); k.tube([(.03, .52, .02), (.10, .44, .05), (.10, .2, .06)], .010, 'black', 6, 1)
    k.solid((4.95, .3, Z0 + .10), (.2, .6, .2))
    with put(X0, 0, 1.2, 90): window(1.0, 1.3, .95, 1, .16, True, 'whitewash')
    k.sheet([(X0 - .15, .95, 1.7), (X0 - .15, .95, .7), (X0 - .15, 2.25, .7), (X0 - .15, 2.25, 1.7)], 'bulb_window')     # a milky pane, no street behind it
    with put(-4.55, 0, 1.86): tall_plant('clay', 1.2)
    # Pipes run through the whole house.
    for y, r in ((2.58, .035), (2.48, .022)): k.tube([(X0, y, Z1 - .06), (X1, y, Z1 - .06)], r, 'radiator+', 10)
    for x in np.arange(-4, 14, 3.0): k.box((x, 2.53, Z1 - .03), (.03, .20, .06), 'dark', .003)


def heating():
    k.tube([(L + .10, 0, -.12), (L + .10, 2.72, -.12), (L + .10, 2.76, -.12)], .038, 'radiator+', 12); k.tube([(L + .10, 2.74, -.24), (W, 2.74, -.24)], .038, 'radiator+', 12); k.tube([(L + .10, 2.74, -.12), (L + .10, 2.74, -.24)], .038, 'radiator+', 12)
    for x in (-3.6, -.4, 3.6, 8.2): k.box((x, 2.74, -.12), (.03, .10, .24), 'dark', .003)


def years():
    """Everything that happened to the room since the first show."""
    with wear():
        x, z = PROP; k.box((x, 2.34, z), (.14, 4.60, .14), 'planks', .006); k.box((x, 4.72, z), (1.2, .12, .24), 'planks', .006, 'x'); k.box((x, .03, z), (.40, .06, .32), 'planks', .005, 'x'); [k.box((x + s * .09, .09, z + .06), (.02, .07, .09), 'planks', .003, roll=s * 18) for s in (-1, 1)]; k.solid((x, 1.5, z), (.18, 3, .18)); [k.tube([(x + s * .45, 4.66, z), (x, 4.1, z)], .035, 'planks', 6) for s in (-1, 1)]
        k.box((3.3, 1.28, .42), (.11, 2.52, .11), 'planks', .006); k.box((3.3, 2.62, .62), (.20, .09, .82), 'planks', .006, 'z'); k.solid((3.3, 1.3, .42), (.12, 2.6, .12))
        with put(6.7, HIGH, -1.6, 0, 90): patch(1.5, 1.1, 'ivory', 21, .003); patch(1.05, .74, 'mustard_dark', 21, .005); patch(.62, .44, 'umber', 21, .007); patch(.24, .18, 'black', 21, .009)          # wet ceiling
        k.lathe((6.7, 0, -1.6), [(0, .006), (.105, 0), (.142, .27), (.150, .27), (.150, .285), (.138, .285), (.104, .014), (0, .012)], 'steel+', 24); k.tube([(-.145 + 6.7, .27, -1.6), (6.60, .36, -1.56), (6.7, .39, -1.55), (6.80, .36, -1.56), (6.845, .27, -1.6)], .005, 'dark+', 6, 1); k.lathe((6.7, .17, -1.6), [(.124, 0), (0, .001)], 'screen_off+', 20); k.solid((6.7, .15, -1.6), (.28, .3, .28))
        with put(6.80, .0, -1.52, 0, -90): patch(.40, .40, 'umber', 33, .001); patch(.66, .46, 'screen_off+', 31, .002)                                        # and wet floor
        for x, y, z, yaw, w, h, s in ((W, 2.62, -1.25, -90, 1.2, .72, 41), (W, .62, -1.02, -90, .42, .66, 43), (.75, 3.5, 0, 180, 1.5, 1.1, 47), (-.9, .62, 0, 180, .8, .9, 49), (W, 3.4, -6.6, -90, 1.7, 1.1, 52)):
            with put(x, y, z, yaw): old_wall(w, h, s)
        for x, y, z, yaw, w, h, s in ((13.05, 2.15, Z0, 0, .9, .62, 53), (.2, .62, Z0, 0, .7, .8, 55), (3.25, 1.95, Z1, 180, .62, .8, 57), (-3.9, .75, Z1, 180, .6, .8, 59)):
            with put(x, y, z, yaw): fallen_paint(w, h, s)
        with put(L, 0, -2.45, 90): k.box((0, 3.2, .004), (.95, 1.5, .008), 'brick_black', 0, loose=False); k.cushion((.05, 2.40, .07), (.98, .34, .10), 'foam_black', .05, .02, .02, 5, (0, 0, -7)); k.cushion((-.08, 2.20, .10), (.90, .30, .09), 'foam_black', .045, .02, .02, 5, (0, 0, 4))     # a mat has come down
        for x in (1.4, 6.3): k.lathe((x, 2.74, -.24), [(.041, 0), (.043, .03), (.043, .16), (.041, .19)], 'cardboard', 12, (90, 90, 0))                      # rags around the pipe
        # Tiles have come down from the ceiling of the corridor.
        for x, z in ((2.7, .82), (3.3, 1.42), (-.3, .82)): k.box((x, LOW - .002, z), (.58, .006, .58), 'black', 0); k.tube([(x - .29, LOW - .012, z + .1), (x, LOW - .03, z + .05), (x + .29, LOW - .012, z - .05)], .010, 'grey', 6, 1)
        with put(2.72, 0, .52, 20, 0): k.box((0, .012, 0), (.56, .018, .40), 'ivory', .004)
        k.box((PROP[0], 1.45, PROP[1] + .072), (.12, .17, .003), 'paper', 0, roll=4)


def shadows():
    """Boxes in the place of the furniture of the game."""
    with k.named('Proxy'):
        shadow((3.42, 1.37, -6.04), (4.65, 2.62, .10), 'orange'); shadow((.03, 1.5, -5.85), (.04, 3, 1.9), 'black'); shadow((1.2, 1.5, -6.88), (2.2, 3, .04), 'black')
        shadow((3.3, .725, -4.65), (1.66, .05, .74), 'brown'); shadow((3.3, .35, -4.335), (1.6, .68, .03), 'brown'); [shadow((3.3 + s * .765, .35, -4.65), (.03, .68, .66), 'brown') for s in (-1, 1)]
        shadow((.55, .27, -3.3), (.72, .40, .72), 'umber', 16); shadow((.45, .62, -3.62), (.74, .60, .14), 'umber', 16); shadow((.35, .52, -4.05), (.36, .03, .36), 'umber')
        shadow((6.80, .80, -5.7), (.62, .10, 2.05), 'brown'); [shadow((6.80, .38, -5.7 + s), (.60, .76, .06), 'brown') for s in (-.98, 0, .98)]; shadow((8.8, .95, -5.6), (.34, 1.88, 1.56), 'brown'); shadow((7.95, .35, -6.7), (.48, .68, .40), 'dark')
        shadow((8.50, .30, -2.2), (.80, .28, 1.66), 'wine'); shadow((8.86, .58, -2.2), (.20, .56, 1.66), 'wine'); [shadow((8.50, .42, -2.2 + s * .78), (.78, .40, .14), 'wine') for s in (-1, 1)]
        for x, z in ((3.3, -2.1), (5.1, -2.9)): shadow((x, .60, z), (.09, 1.1, .09)); shadow((x, 1.30, z), (.26, .28, .46)); [shadow((x + .24 * np.sin(a), .05, z + .24 * np.cos(a)), (.05, .05, .45), 'dark', np.degrees(a)) for a in np.radians((0, 120, 240))]
        for z in (-1.18, -.46): shadow((5.82, .94, z), (.36, .34, .40), 'grey')


walls(); lights(); ducts(); set_floor(); white_wall(); interview(); direction(); cables(); leftovers(); makeup(); costumes(); boxes(); editing(); rest(); booth(); corridor(); heating(); years(); shadows()
with k.named('Stands'): stand(1.5, -2.9, 145); stand(5.3, -4.3, 255); crane(); boom(); small_screens()
TUBE, WARM, CLEAN, DAY = (1, .95, .83), (1, .74, .48), (1, .90, .77), (.80, .90, 1); on = [q for q in HALL_TUBES if q[3]]; along = lambda yaw, s: (s * np.cos(np.radians(yaw)), -s * np.sin(np.radians(yaw)))
finish({'studio': (3.0, [('AREA', (x + along(yaw, s)[0], TUBES - .12, z + along(yaw, s)[1]), TUBE, 75, .35) for x, z, yaw, _ in on for s in (-.38, .38)]),
        'set': (3.0, [('SPOT', (1.5 + .16, 1.92, -2.9 - .24), WARM, 150, .16, (3.3, .9, -5.4)), ('SPOT', (5.3 - .26, 1.92, -4.3 - .08), WARM, 90, .16, (3.3, .9, -5.2))] + [('SPOT', (2.6, 3.22, -3.12), WARM, 200, .30, (3.3, .8, -5.2))] + [('SPOT', (x, 3.24, -7.45), CLEAN, 170, .40, aim) for x, aim in ((-1.0, (-3.4, 1.5, -8.2)), (-1.0, (-1.9, 1.3, -9.9)), (-.8, (.6, 1.5, -10.3)), (3.2, (2.2, 1.6, -10.3)), (3.2, (4.6, 1.6, -9.9)))]),
        'corridor': (3.0, [('AREA', (x + s, LOW - .12, 1.2), TUBE, 16, .35) for x in (-3, 7, 11.5) for s in (-.38, .38)] + [('SPOT', (X0 + .02, 1.7, 1.2), DAY, 60, .4, (0, .6, 1.2))]),
        'booth': (3.0, [('POINT', (7.12, 1.12, z), (.62, .78, 1), 3.0, .10) for z in (-6.5, -5.0)] + [('POINT', (5.42, 1.05, z), (.62, .78, 1), 2.2, .10) for z in (-1.18, -.46)] + [('POINT', (1.40, 1.45, -1.62), (.62, .78, 1), 3.4, .16), ('POINT', (7.6, 2.38, -.22), (.4, 1, .62), 1.6, .08)] + [('POINT', (L + .16, 1.36 + y, -1.1 + s * .335), WARM, 1.9, .03) for s, y in ((1, -.30), (1, 0), (1, .30), (-1, 0), (-1, .15))])},
       ground=(X0 - .3, -D - .3, X1 + .3, Z1 + .3))
