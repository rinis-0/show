"""The studio of the show: a dark hall with a round stage in it, and the common corridor of the house.
The stage itself is baked on its own, see stage.py. Here it only throws shadows, together with the cameras, the control desk and the sofa, which belong to the game.
Usage: Blender -b --factory-startup --python-exit-code 1 --python studio.py -- ../../../game/assets studio.blend
What has gone bad with the years is in the part Wear: the memory of the first year hides it.
"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
from stage_parts import *

kit.TILES.update(paint_green=.5, plaster=.5, linoleum=1.0, terrazzo=1.0, plywood=.8, planks=1.0, varnish=.9, rust=1.2, concrete=.6, carpet=1.0, fabric=1.4, metal_dark=2.0)
kit.TILES.update(duct=1.04)
STAGE = (3.3, HIGH, -9.0); HALL, LOW = 4.8, 2.7; L, W, D = -4.5, 9.0, 11.0; GRID, TUBES = 3.75, 4.0; X0, X1, Z0, Z1 = -5.0, 14.0, .2, 2.2; DOOR = (7.15, 8.05); LINE = 1.5; PROP = (-2.35, -6.3)
HALL_TUBES = ((.6, -3.3, 0, 1), (5.2, -2.9, 0, 1), (7.7, -2.0, 0, 1), (7.4, -5.7, 0, 0), (-2.9, -8.4, 90, 0), (7.4, -9.2, 90, 1), (-2.9, -2.6, 90, 0))        # x, z, turn, on
DEAD = ((-1.5, 3.3, -4.4, 150, 30), (4.4, 3.34, -3.1, 188, 36))                          # lamps nobody has bought bulbs for: x, y, z, turn, tilt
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
    floor(L, -D, W, 0, 'concrete_floor'); ceiling(L, -D, W, 0, HALL, 'case_black'); hole = (W - DOOR[1], W - DOOR[0], 0, 2.05)
    for a, b in (((L, -D), (W, -D)), ((W, -D), (W, 0)), ((W, 0), (L, 0)), ((L, 0), (L, -D))): q = [hole] if a == (W, 0) else (); k.wall(a, b, 'wall_plate', 0, HALL, q); board(a, b, 'dark', holes=[h[:2] for h in q])
    for z in (-2.3, -4.95, -7.6): k.box(((L + W) / 2, HALL - .13, z), (W - L, .26, .16), 'dark', .006, 'x')       # beams
    for x, z, w, d in ((-2.2, -.09, .38, .18), (2.4, -.09, .38, .18), (6.42, -4.12, .46, .46), (L + .12, -5.6, .24, .5), (-1.15, -D + .12, .5, .24)): k.box((x, HALL / 2, z), (w, HALL, d), 'wall_plate', .012, loose=False); k.solid((x, 1.5, z), (w, 3, d))
    floor(X0, Z0, X1, Z1, 'terrazzo'); ceiling(X0, Z0, X1, Z1, LOW, 'ceiling_tiles')
    room([(X0, Z0), (X1, Z0), (X1, Z1), (X0, Z1)], 'whitewash', LOW, {0: [(DOOR[0] - X0, DOOR[1] - X0, 0, 2.05)], 3: [(.5, 1.5, .95, 2.25)]}, 'cabinet', lower=('paint_green', LINE))
    doorway(DOOR[0], 0, DOOR[1], Z0, 2.05, 'varnish', 'concrete_floor')
    for z, yaw in ((0, 180), (Z0, 0)):
        with put(sum(DOOR) / 2, 0, z, yaw): frame(.9, 2.05, 'varnish')
    door_c = [(DOOR[0] - X0 - .08, DOOR[1] - X0 + .08)]       # the painted line between the two colors
    for a, b, q in (((X0, Z0), (X1, Z0), door_c), ((X1, Z0), (X1, Z1), ()), ((X1, Z1), (X0, Z1), ()), ((X0, Z1), (X0, Z0), [(.45, 1.55)])): board(a, b, 'umber', LINE - .008, .018, q, .003)
    with put(sum(DOOR) / 2, 2.42, 0, 180): exit_sign()
    # The other exit. Behind it there is a wall.
    with put(-2.75, 0, -D):
        door('grey', flat=True); k.box((0, 1.45, .035), (.20, .72, .012), 'dark', .003); k.box((0, 1.45, .040), (.15, .66, .008), 'screen_off+', .002); k.box((0, 1.0, .07), (.62, .035, .03), 'steel+', .006)
        with k.at(0, 2.40, 0): exit_sign()
        with k.at(.72, 1.25, 0): switch()
        k.box((.72, 1.5, .03), (.12, .16, .06), 'wine', .006)
        with k.at(-.80, 1.5, 0): pinned('note_seat', .16, 4)


def exit_sign(): k.box((0, 0, .03), (.50, .20, .06), 'dark', .006); k.card('exit_green', (0, 0, .0615), (.46, .16), material='prints_exit')


def blinder(x, y, z, yaw, pitch, on):
    """A wide lamp with doors on a chain: a grid of small bulbs."""
    k.tube([(x, y + .24, z), (x, GRID, z)], .008, 'steel+', 6); k.box((x, GRID, z), (.07, .10, .07), 'dark+', .006); k.tube([(x + .1, y + .1, z), (x + .22, y + .45, z + .05), (x + .1, GRID - .02, z)], .008, 'black', 5, 2)
    with put(x, y, z, yaw):
        for s in (-1, 1): k.box((s * .36, .09, 0), (.014, .30, .03), 'steel+', .002)
        k.box((0, .24, 0), (.734, .014, .03), 'steel+', .002, 'x')
        with k.at(0, 0, 0, 0, pitch):
            k.box((0, 0, -.06), (.66, .32, .18), 'dark+', .012, 'x'); [k.box((0, .165, -.12 + i * .04), (.5, .012, .02), 'dark', 0) for i in range(4)]; k.sheet([(-.31, -.14, .034), (.31, -.14, .034), (.31, .14, .034), (-.31, .14, .034)], 'honeycomb' if on else 'case_black')
            for s in (-1, 1):
                k.box((s * .325, 0, .04), (.03, .34, .03), 'black', .004); k.box((0, s * .155, .04), (.66, .03, .03), 'black', .004, 'x')
                with k.at(0, s * .17, .05, 0, -s * 38): k.box((0, 0, .11), (.60, .008, .22), 'black', .002, 'x')
                with k.at(s * .335, 0, .05, s * 34): k.box((0, 0, .09), (.008, .28, .18), 'black', .002)


def lights():
    for x, z, yaw, lit in HALL_TUBES:
        with put(x, TUBES, z, yaw): tube_light(1.25, 'tube_studio' if lit else 'grey+'); [k.tube([(s * .5, 0, 0), (s * .5, HALL - TUBES, 0)], .005, 'steel', 4) for s in (-1, 1)]
    for x, lit in ((-3, 1), (2, 0), (7, 1), (11.5, 1)):
        with put(x, LOW, 1.2): tube_light(1.25, 'tube_corridor' if lit else 'grey+')
    # A grid of pipes under the ceiling. It carries more than the show has.
    for z in (-2.6, -5.0, -7.4, -9.7): k.tube([(-3.7, GRID, z), (6.1, GRID, z)], .025, 'metal_dark', 10); [k.tube([(x, GRID, z), (x, HALL, z)], .010, 'dark+', 6) for x in (-3.5, .3, 5.9)]
    for x in (-3.2, .9, 5.7): k.tube([(x, GRID + .05, -1.5), (x, GRID + .05, -10.4)], .025, 'metal_dark', 10)
    for q in DEAD: blinder(*q, 0)
    for _, at, _, _, _, aim in stage_lamps(*STAGE)[:3]: way = unit(np.subtract(aim, at)); x, y, z = np.array(at) - way * .20; blinder(x, y, z, np.degrees(np.arctan2(way[0], way[2])), np.degrees(np.arcsin(-way[1])), 1)
    for a in (100, 80, -30, -54, -78, -102):                                 # small lamps right above the curtain
        x, z = on(a, ROUND - .75); u, w = on(a, ROUND)
        with put(STAGE[0] + x, HIGH + 3.24, STAGE[2] + z, np.degrees(np.arctan2(u - x, w - z)), 62): k.lathe((0, 0, -.10), [(0, 0), (.05, 0), (.06, .04), (.06, .16), (.052, .16), (.05, .06), (0, .05)], 'black+', 14, (0, 90, 0))
        k.tube([(STAGE[0] + x, HIGH + 3.26, STAGE[2] + z), (STAGE[0] + x, GRID, STAGE[2] + z)], .008, 'dark+', 5)
    for a in (118, 95, 72, 45, -12, -40, -68, -95, -118): x, z = on(a, ROUND); k.tube([(STAGE[0] + x, HIGH + TOP + .03, STAGE[2] + z), (STAGE[0] + x, HALL, STAGE[2] + z)], .005, 'steel', 4)
    k.tube([(-3.6, GRID + .04, -5.0), (-2, 3.62, -5.02), (-.6, GRID + .04, -5.0), (1.4, 3.60, -5.02), (3.2, GRID + .04, -5.0), (5.4, 3.64, -5.05), (6.1, 3.2, -4.5), (6.18, 2.2, -4.3)], .012, 'black', 6, 2); k.tube([(-3.2, 3.84, -7.4), (-1.4, 3.6, -7.4), (.4, 3.82, -7.4), (2.4, 3.62, -7.42), (4.6, 3.84, -7.4), (6.1, 3.3, -7.2), (6.45, 2.2, -6.9)], .010, 'wire_red', 6, 2)


def ducts():
    """Air for sixty people. Eight work here."""
    for x, y, r, z0 in ((-1.7, 4.22, .27, 0), (4.55, 4.28, .21, 0)):
        k.tube([(x, y, z0), (x, y, -D / 2), (x, y, -D)], r, 'duct', 20); [k.lathe((x, y, z + .03), [(r, 0), (r + .03, 0), (r + .03, .05), (r, .05)], 'steel+', 20, (0, -90, 0)) for z in (-1.2, -3.9, -6.6, -9.3)]; [k.tube([(x + s * (r + .02), y, z), (x + s * (r + .02), HALL, z)], .006, 'dark', 4) for z in (-1.2, -3.9, -6.6, -9.3) for s in (-1, 1)]
        for z in (-2.6, -5.8): k.box((x, y - r - .01, z), (.34, .05, .22), 'grey', .004); [k.box((x, y - r - .037, z - .08 + i * .04), (.30, .006, .012), 'black', 0) for i in range(5)]
    k.tube([(L, 4.0, -9.55), (0, 4.0, -9.55), (W, 4.0, -9.55)], .13, 'duct', 16); k.tube([(L, 4.42, -1.0), (W, 4.42, -1.0)], .05, 'rust', 10); k.tube([(L, 4.52, -1.14), (W, 4.52, -1.14)], .03, 'wine', 8)


def flight_case(x, z, yaw, w=.9, h=.6, d=.55, y=0, wheels=True):
    """A black box with steel edges. Things travel in it, but nobody has gone anywhere for years."""
    with put(x, y, z, yaw):
        lift = .09 if wheels else 0; k.solid((0, (h + lift) / 2, 0), (w, h + lift, d))
        if wheels: [(k.lathe((a * (w / 2 - .09) - .015, .04, b * (d / 2 - .08)), [(0, 0), (.04, 0), (.04, .03), (0, .03)], 'rubber+', 12, (0, 0, -90)), k.box((a * (w / 2 - .09), .075, b * (d / 2 - .08)), (.06, .03, .06), 'steel+', .003)) for a in (-1, 1) for b in (-1, 1)]
        with k.at(0, lift, 0):
            k.box((0, h / 2, 0), (w - .02, h - .02, d - .02), 'case_black', .004)
            for a in (-1, 1):
                for b in (-1, 1): k.box((a * (w / 2 - .014), h / 2, b * (d / 2 - .014)), (.032, h, .032), 'steel+', .006); k.box((0, h / 2 + a * (h / 2 - .014), b * (d / 2 - .014)), (w, .032, .032), 'steel+', .006, 'x'); k.box((a * (w / 2 - .014), h / 2 + b * (h / 2 - .014), 0), (.032, .032, d), 'steel+', .006, 'z'); [k.cushion((a * (w / 2 - .012), h / 2 + b * (h / 2 - .012), c * (d / 2 - .012)), (.07, .07, .07), 'chrome+', .02, 0, 0, 2) for c in (-1, 1)]
            for b in (-1, 1):
                k.box((0, h * .68, b * (d / 2 - .004)), (w - .06, .03, .012), 'steel+', .002, 'x')
                for a in (-1, 1): k.box((a * w * .26, h * .66, b * (d / 2)), (.10, .13, .012), 'steel+', .004); k.box((a * w * .26, h * .66, b * (d / 2 + .006)), (.05, .07, .014), 'dark+', .003)
            for a in (-1, 1): k.box((a * (w / 2 - .002), h * .42, 0), (.012, .11, .17), 'steel+', .004); k.box((a * (w / 2 + .006), h * .42, 0), (.012, .025, .12), 'black+', .004)


def big_camera(x, z, yaw):
    """Camera 2 on its pedestal: it weighs as much as three operators, so it has stood here since the last of them."""
    with put(x, 0, z, yaw):
        k.push((0, .17, 0), [(-.34, -.36), (.34, -.36), (.42, -.26), (.42, .30), (.32, .40), (-.32, .40), (-.42, .30), (-.42, -.26)], .09, 'plastic_dark', (0, 90, 0), 20); k.box((0, .235, 0), (.60, .05, .56), 'grey', .012); k.solid((0, .5, 0), (.84, 1.0, .80)); k.solid((0, 1.4, .1), (.4, .6, 1.0))
        for a, b in ((-.30, -.26), (.30, -.26), (-.30, .30), (.30, .30)): k.box((a, .11, b), (.05, .08, .07), 'steel+', .004); k.lathe((a - .03, .075, b), [(0, 0), (.075, 0), (.078, .015), (.078, .045), (.075, .06), (0, .06)], 'rubber+', 20, (0, 0, -90)); k.lathe((a - .034, .075, b), [(0, 0), (.035, 0), (.035, .068), (0, .068)], 'steel+', 12, (0, 0, -90))
        k.lathe((0, .25, 0), [(.17, 0), (.17, .20), (.15, .23), (.15, .30), (.115, .32), (.115, .62), (.10, .64), (0, .64)], 'dark+', 24); k.lathe((0, .88, 0), [(.075, 0), (.075, .16), (.06, .18), (0, .18)], 'steel+', 20)
        ring = [(.27 * np.sin(t), .86, .27 * np.cos(t)) for t in np.linspace(0, 2 * np.pi, 33)]; k.tube(ring, .016, 'black+', 8); [k.tube([(0, .86, 0), (.27 * np.sin(t), .86, .27 * np.cos(t))], .010, 'steel+', 6) for t in np.radians((30, 150, 270))]
        k.box((0, 1.10, 0), (.20, .10, .24), 'dark+', .015); k.lathe((-.13, 1.14, 0), [(0, 0), (.075, 0), (.075, .26), (0, .26)], 'black+', 20, (0, 0, -90)); k.tube([(.09, 1.10, -.10), (.20, 1.03, -.36), (.24, .98, -.62)], .013, 'steel+', 8, 1); k.tube([(.236, .985, -.58), (.25, .97, -.70)], .020, 'rubber+', 8); k.tube([(-.09, 1.10, -.10), (-.18, 1.05, -.34)], .013, 'steel+', 8)
        with k.at(0, 1.21, 0, 0, 2):
            k.box((0, .17, -.02), (.26, .30, .62), 'plastic_dark', .02); k.box((0, .335, -.06), (.20, .05, .46), 'plastic_dark', .015); k.box((0, .015, 0), (.22, .03, .5), 'dark+', .004); k.box((0, .17, -.345), (.24, .28, .04), 'dark+', .008); [k.box((-.06 + i * .04, .24, -.367), (.022, .022, .008), ('red', 'ivory', 'ivory', 'steel')[i] + '+', .003) for i in range(4)]
            for s in (-1, 1):                                              # the number of the camera
                k.box((s * .132, .18, -.02), (.004, .24, .52), 'grey', .001)
                with k.at(s * .136, .18, -.02, s * 90): k.tube([(-.045, .045, 0), (-.03, .075, 0), (.01, .085, 0), (.043, .06, 0), (.035, .02, 0), (-.045, -.075, 0)], .010, 'black', 6, 1); k.tube([(-.05, -.078, 0), (.05, -.078, 0)], .010, 'black', 6)
            k.box((0, .17, .36), (.22, .24, .14), 'black+', .015); k.lathe((0, .17, .42), [(.085, 0), (.085, .10), (.095, .11), (.095, .16), (.078, .16), (.07, .05), (0, .04)], 'black+', 28, (0, 90, 0))
            hood = [(-.105, .06, .52), (.105, .06, .52), (.105, .28, .52), (-.105, .28, .52)]; wide = [(-.19, -.02, .80), (.19, -.02, .80), (.19, .36, .80), (-.19, .36, .80)]
            for i in range(4): j = (i + 1) % 4; m = k.spot('black')[1](np.zeros((2, 2, 2))); k.grid('matte', [[hood[i], hood[j]], [wide[i], wide[j]]], m); k.grid('matte', [[hood[j], hood[i]], [wide[j], wide[i]]], m)
            with k.at(-.02, .40, -.20): k.box((0, .10, 0), (.24, .20, .24), 'dark+', .015); k.box((0, .10, -.125), (.22, .17, .02), 'black+', .006); k.card('screen_studio', (0, .10, -.1365), (.17, .125), (180, 0, 0), material='prints_screen'); k.box((0, .215, -.17), (.24, .015, .12), 'black+', .004); k.tube([(.10, .02, .10), (.14, -.05, .16), (.12, -.10, .2)], .008, 'black', 6, 1)
        for i, (a, c, r) in enumerate(((-.05, 'black', .016), (.05, 'black', .014), (.0, 'dark', .012))): k.tube([(a, 1.30, -.36), (a * 2, 1.12, -.56), (a * 3 - .06, .55, -.62), (a * 4 - .2, .05, -.66), (-.75 - i * .15, .016, -.9 - i * .12), (-1.7, .016, -.62 - i * .2)], r, c, 7, 3)


def folding_chair(x, z, yaw, name):
    """A chair for a person who has not come today either."""
    with put(x, 0, z, yaw):
        for zz in (-.19, .19):
            for s in (-1, 1): k.push((0, .36, zz + s * .012), [(-.012, -.018), (.012, -.018), (.012, .018), (-.012, .018)], .84, 'black+', (90 * s, 58.5, 0))
        for s in (-1, 1):
            k.box((s * .235, .02, 0), (.03, .03, .46), 'black+', .004, 'z'); k.box((s * .235, .715, 0), (.035, .025, .46), 'black+', .004, 'z'); k.box((s * .235, .90, .02), (.05, .022, .44), 'black+', .006, 'z'); k.box((s * .235, .81, .17), (.028, .19, .028), 'black+', .004); k.box((s * .235, .95, -.19), (.028, .48, .028), 'black+', .004)
        k.box((0, .30, .20), (.40, .02, .05), 'black+', .004, 'x'); t = np.linspace(-1, 1, 9); mat, uv = k.spot('black'); [k.grid(mat, [[(u * .235, .715 - .045 * (1 - u * u) - d, zz) for u in t] for zz in (.19, -.19)][::o], uv(np.zeros((2, 9, 2)))) for d, o in ((0, 1), (.004, -1))]
        k.box((0, 1.09, -.195), (.48, .17, .012), 'black', .004, 'x'); k.card(name, (0, 1.09, -.2025), (.46, .148), (180, 0, 0)); k.solid((0, .6, 0), (.5, 1.2, .46))


def jacket():
    """Hangs over the back of a chair. The owner went to call home."""
    k.cushion((0, 1.02, -.215), (.50, .46, .07), 'jacket', .03, .012, .022, 7); k.cushion((0, 1.00, -.145), (.46, .40, .05), 'jacket', .022, .008, .020, 7); k.cushion((0, 1.215, -.18), (.44, .07, .13), 'jacket', .03, .006, .012, 5); [k.cushion((s * .25, .92, -.19), (.10, .56, .11), 'jacket', .045, .006, .020, 6, (0, 0, s * 5)) for s in (-1, 1)]


def seats():
    """The chairs of the two people who decide, right in front of the stage."""
    folding_chair(1.45, -2.70, 172, 'chair_director'); folding_chair(4.55, -2.45, 196, 'chair_producer')
    with put(4.55, 0, -2.45, 196): jacket()
    k.tube([(1.45, .012, -3.2), (2.4, .012, -3.6), (3.6, .012, -3.4), (5.0, .012, -3.9), (6.1, .012, -4.9), (6.5, .012, -5.2)], .010, 'black', 6, 3); k.tube([(3.3, .012, -4.5), (3.0, .012, -3.9), (1.6, .012, -3.9), (.4, .012, -4.4), (-1.0, .012, -4.3), (-2.4, .012, -3.5)], .010, 'dark', 6, 3); k.tube([(5.75, .012, -5.5), (5.9, .012, -5.0), (6.3, .012, -4.6), (6.5, .012, -4.9)], .009, 'black', 6, 2); coil(5.45, 0, -3.95, .15, 'black', 4)


def cases():
    flight_case(.50, -1.95, 14, .86, .52, .52); flight_case(-3.75, -6.75, 86, 1.0, .72, .62); flight_case(-3.78, -6.72, 92, .72, .40, .55, .81, False); flight_case(-3.72, -7.95, 95, .86, .86, .60); flight_case(-1.55, -9.9, 20, .8, .5, .5)
    with put(.55, .612, -1.95, 24): sheets('form0', 'form2', spread=.03, w=.20)
    for i, z in enumerate((-8.9, -9.2)): k.push((L + .22, 1.25, z), [(-.03, -.6), (.03, -.6), (.03, .6), (-.03, .6)], 2.4 - i * .3, 'plywood', (0, 90, 8), 10)
    k.solid((L + .3, 1, -9.05), (.5, 2, 1.6)); coil(L + .5, .0, -5.0, .20, 'black', 5)


def coil(x, y, z, r, color, n=4, pitch=0, yaw=0):
    with put(x, y, z, yaw, pitch): [k.tube([((r + .01 * np.sin(5 * t + i)) * np.cos(t), .012 + .012 * i + .005 * np.sin(3 * t + i), (r + .01 * np.sin(5 * t + i)) * np.sin(t)) for t in np.linspace(0, 6.2, 18)], .009, color, 5) for i in range(n)]


def direction():
    """The place of the people who decide. Chairs, a table and nobody."""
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
    with put(8.2, 0, -10.62, 4, -6): k.box((0, 1.15, 0), (1.3, 2.3, .03), 'panel_felt', .004); k.box((-.35, 1.15, -.05), (1.3, 2.3, .03), 'plywood', .004)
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
    """The control room: walls of thin plates that somebody has put up for one season."""
    x = 6.4; Z = -4.2; B = 7.0; hole = (-6.5, -4.9, 1.0, 1.8)                       # z0, z1, bottom, top
    for a, b, lo, hi in ((-B, hole[0], 0, 2.2), (hole[1], Z, 0, 2.2), (hole[0], hole[1], 0, hole[2]), (hole[0], hole[1], hole[3], 2.2)): k.box((x, (lo + hi) / 2, (a + b) / 2), (.05, hi - lo, b - a), 'wall_plate', .0, 'y', loose=False)
    for z in (-B + .025, hole[0], hole[1], Z - .02): k.box((x + .045, 1.1, z), (.04, 2.2, .05), 'dark', .004)
    for y in (hole[2], hole[3], 2.18): k.box((x + .045, y, (-B + Z) / 2), (.04, .05, B + Z), 'dark', .004, 'z')
    for z in (hole[0] - .02, hole[1] + .02): k.box((x, 1.4, z), (.075, .88, .04), 'dark', .004)
    for y in (hole[2] - .02, hole[3] + .02): k.box((x, y, -5.7), (.075, .04, 1.68), 'dark', .004, 'z')
    with k.named('Glass'): k.sheet([(x, hole[2], hole[1]), (x, hole[2], hole[0]), (x, hole[3], hole[0]), (x, hole[3], hole[1])], 'glass')
    k.box((8.45, 1.1, Z), (1.1, 2.2, .05), 'wall_plate', 0, loose=False); [k.box((q, 1.1, Z - .045), (.05, 2.2, .04), 'dark', .004) for q in (7.925, 8.45, 8.975)]; k.box((8.45, 2.18, Z - .045), (1.1, .05, .04), 'dark', .004, 'x')
    k.box((7.7, 1.1, -B - .025), (2.6, 2.2, .05), 'wall_plate', 0, loose=False); k.solid((7.7, 1.1, -B - .025), (2.6, 2.2, .08)); [k.box((q, 1.1, -B - .07), (.05, 2.2, .04), 'dark', .004) for q in (6.42, 7.27, 8.12, 8.97)]; k.box((7.7, 2.18, -B - .07), (2.6, .05, .04), 'dark', .004, 'x')
    [k.box((7.7, 2.24, z), (2.66, .09, .05), 'dark', .004, 'x') for z in (-6.3, -5.6, -4.9)]                      # beams for a roof that was not paid for
    for z in (-6.57, -5.96, -5.35, -4.74):
        with put(x - .025, .47, z, -90): k.box((0, 0, .012), (.60, .60, .024), 'umber', .004); k.card('egg_tray', (0, 0, .0255), (.59, .59))
    k.solid((x, 1.1, (-B + Z) / 2), (.08, 2.2, B + Z)); k.solid((8.45, 1.1, Z), (1.1, 2.2, .08))
    with put(8.40, 1.62, Z + .025): pinned('no_smoking', .30, 2)
    with put(6.42, 1.55, -4.12 + .23): pinned('quiet', .30, -2)
    with put(6.19, 1.62, -4.05, -90): pinned('form0', .22, 2)
    with put(6.19, 1.50, -4.25, -90): pinned('schedule', .17, -4)
    with put(6.50, 1.18, -3.89): pinned('form2', .19, 3)
    with put(x + .025, 2.0, -5.35, 90): pinned('schedule', .24, -3)
    with put(7.25, 1.95, -B): clock(.15)
    with put(8.35, 1.62, -B): pinned('form0', .20, 3)
    with put(8.62, 1.70, -B): pinned('form3', .19, -4)
    with put(W, 2.12, -5.6, -90):
        k.box((0, 0, .13), (1.5, .025, .26), 'dark', .004, 'x'); [k.box((s * .60, -.07, .10), (.02, .12, .18), 'dark+', .003) for s in (-1, 1)]; u = PRINTS['tapes0']; k.box((-.30, .145, .12), (.70, .26, .19), 'black', .003); k.card('tapes0', (-.30, .145, .2165), (.70, .26)); k.box((.33, .10, .12), (.32, .18, .22), 'cardboard', .004)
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
        with put(6.7, HALL, -1.6, 0, 90): patch(1.5, 1.1, 'ivory', 21, .003); patch(1.05, .74, 'mustard_dark', 21, .005); patch(.62, .44, 'umber', 21, .007); patch(.24, .18, 'black', 21, .009)          # wet ceiling
        k.lathe((6.7, 0, -1.6), [(0, .006), (.105, 0), (.142, .27), (.150, .27), (.150, .285), (.138, .285), (.104, .014), (0, .012)], 'steel+', 24); k.tube([(-.145 + 6.7, .27, -1.6), (6.60, .36, -1.56), (6.7, .39, -1.55), (6.80, .36, -1.56), (6.845, .27, -1.6)], .005, 'dark+', 6, 1); k.lathe((6.7, .17, -1.6), [(.124, 0), (0, .001)], 'screen_off+', 20); k.solid((6.7, .15, -1.6), (.28, .3, .28))
        with put(6.80, .0, -1.52, 0, -90): patch(.40, .40, 'umber', 33, .001); patch(.66, .46, 'screen_off+', 31, .002)                                        # and wet floor
        for x, y, z, yaw, w, h, s in ((W, 2.62, -1.25, -90, 1.2, .72, 41), (W, .62, -1.02, -90, .42, .66, 43), (.75, 3.5, 0, 180, 1.5, 1.1, 47), (-.9, .62, 0, 180, .8, .9, 49), (W, 3.4, -6.6, -90, 1.7, 1.1, 52)):
            with put(x, y, z, yaw): old_wall(w, h, s)
        for x, y, z, yaw, w, h, s in ((13.05, 2.15, Z0, 0, .9, .62, 53), (.2, .62, Z0, 0, .7, .8, 55), (3.25, 1.95, Z1, 180, .62, .8, 57), (-3.9, .75, Z1, 180, .6, .8, 59)):
            with put(x, y, z, yaw): fallen_paint(w, h, s)
        for x in (1.4, 6.3): k.lathe((x, 2.74, -.24), [(.041, 0), (.043, .03), (.043, .16), (.041, .19)], 'cardboard', 12, (90, 90, 0))                      # rags around the pipe
        # Tiles have come down from the ceiling of the corridor.
        for x, z in ((2.7, .82), (3.3, 1.42), (-.3, .82)): k.box((x, LOW - .002, z), (.58, .006, .58), 'black', 0); k.tube([(x - .29, LOW - .012, z + .1), (x, LOW - .03, z + .05), (x + .29, LOW - .012, z - .05)], .010, 'grey', 6, 1)
        with put(2.72, 0, .52, 20, 0): k.box((0, .012, 0), (.56, .018, .40), 'ivory', .004)
        k.box((PROP[0], 1.45, PROP[1] + .072), (.12, .17, .003), 'paper', 0, roll=4)


def shadows():
    """The stage and boxes in the place of the furniture of the game."""
    kept = len(k.solids)
    with k.named('Proxy'):
        with put(*STAGE): stage()
        shadow((6.80, .80, -5.7), (.62, .10, 2.05), 'brown'); [shadow((6.80, .38, -5.7 + s), (.60, .76, .06), 'brown') for s in (-.98, 0, .98)]; shadow((8.8, .95, -5.6), (.34, 1.88, 1.56), 'brown'); shadow((7.95, .35, -6.7), (.48, .68, .40), 'dark')
        shadow((8.50, .30, -2.2), (.80, .28, 1.66), 'wine'); shadow((8.86, .58, -2.2), (.20, .56, 1.66), 'wine'); [shadow((8.50, .42, -2.2 + s * .78), (.78, .40, .14), 'wine') for s in (-1, 1)]
        for x, z in ((3.3, -4.8), (5.75, -5.6)): shadow((x, .60, z), (.09, 1.1, .09)); shadow((x, 1.30, z), (.26, .28, .46)); [shadow((x + .24 * np.sin(a), .05, z + .24 * np.cos(a)), (.05, .05, .45), 'dark', np.degrees(a)) for a in np.radians((0, 120, 240))]
        for z in (-1.18, -.46): shadow((5.82, .94, z), (.36, .34, .40), 'grey')
    del k.solids[kept:]                                    # the stage brings its own


walls(); lights(); ducts(); direction(); cables(); cases(); leftovers(); makeup(); costumes(); boxes(); editing(); rest(); booth(); corridor(); heating(); years(); shadows()
with k.named('Stands'): big_camera(-.35, -3.75, 152); seats()
TUBE, DAY = (1, .84, .60), (.80, .90, 1); lit = [q for q in HALL_TUBES if q[3]]; along = lambda yaw, s: (s * np.cos(np.radians(yaw)), -s * np.sin(np.radians(yaw)))
finish({'studio': (3.0, [('AREA', (x + along(yaw, s)[0], TUBES - .12, z + along(yaw, s)[1]), TUBE, 42, .35) for x, z, yaw, _ in lit for s in (-.38, .38)]),
        'set': (3.0, stage_lamps(*STAGE)),
        'corridor': (3.0, [('AREA', (x + s, LOW - .12, 1.2), TUBE, 16, .35) for x in (-3, 7, 11.5) for s in (-.38, .38)] + [('SPOT', (X0 + .02, 1.7, 1.2), DAY, 60, .4, (0, .6, 1.2))]),
        'booth': (3.0, [('POINT', (7.12, 1.12, z), (.62, .78, 1), 3.0, .10) for z in (-6.5, -5.0)] + [('POINT', (5.42, 1.05, z), (.62, .78, 1), 2.2, .10) for z in (-1.18, -.46)] + [('POINT', (7.6, 2.38, -.22), (.4, 1, .62), 1.6, .08), ('POINT', (-2.75, 2.36, -D + .25), (.4, 1, .62), 2.4, .08)] + [('POINT', (L + .16, 1.36 + y, -1.1 + s * .335), WARM, 1.9, .03) for s, y in ((1, -.30), (1, 0), (1, .30), (-1, 0), (-1, .15))])},
       ground=(X0 - .3, -D - .3, X1 + .3, Z1 + .3))
