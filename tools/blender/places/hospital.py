"""The hospital: a long corridor and one ward.
Usage: Blender -b --factory-startup --python-exit-code 1 --python hospital.py -- ../../../game/assets hospital.blend
The references: a mint corridor with pipes, heaters and one red door, and an old ward with iron beds, a small TV set and a garden behind the window.
"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
from base import *
from things import *

HIGH = 3.0; W, D = 2.5, 24.0; X0, X1, Z0, Z1 = 2.64, 7.2, 10.6, 15.8; WARD = (14.3, 15.3)
NICHES = (19.6, 16.0, 12.4, 8.8, 5.2, 1.8); LOW, TALL, WIDE, DEEP = .95, 1.70, 1.30, .46
VIEW = (13.1, 2.0, .92, 1.75)                                         # the window of the ward: middle, width, bottom, height


def walls():
    floor(0, 0, W, D, 'hospital_tile'); ceiling(0, 0, W, D, HIGH, 'whitewash'); floor(X0, Z0, X1, Z1, 'floor_planks'); ceiling(X0, Z0, X1, Z1, HIGH, 'whitewash')
    room([(0, 0), (W, 0), (W, D), (0, D)], 'mint_wall', HIGH, {1: [(*WARD, 0, 2.12)], 3: [(D - z - WIDE / 2, D - z + WIDE / 2, LOW, LOW + TALL) for z in NICHES]}, None)
    for a, b, q in (((0, 0), (W, 0), [(.65, 1.85)]), ((W, 0), (W, D), [WARD, (18.1, 19.1), (7.1, 8.1), (3.4, 4.4)]), ((W, D), (0, D), [(.5, 2.0)]), ((0, D), (0, 0), [])): board(a, b, 'hospital_tile', 0, .11, q, .012)
    z, w, low, h = VIEW; room([(X0, Z0), (X1, Z0), (X1, Z1), (X0, Z1)], 'plaster_warm', HIGH, {1: [(z - w / 2 - Z0, z + w / 2 - Z0, low, low + h)], 3: [(Z1 - WARD[1], Z1 - WARD[0], 0, 2.12)]}, 'brown')
    doorway(W, WARD[0], X0, WARD[1], 2.12, 'mint_light', 'hospital_tile')
    for x, yaw in ((W, -90), (X0, 90)):
        with put(x, 0, sum(WARD) / 2, yaw): frame(1.0, 2.12, 'enamel+', .025, .08)
    for z in NICHES:
        with put(0, 0, z, 90): window(WIDE, TALL, LOW, 2, DEEP, True, 'mint_light', 'enamel+', .16)
    with put(X1, 0, VIEW[0], -90): window(VIEW[1], VIEW[3], VIEW[2], 2, .24, True, 'whitewash', 'enamel+', .34)
    for z in np.arange(21.9, 0, -3.0): panel_light(W / 2, z, HIGH, 'panel')
    with put(4.9, HIGH, 13.2, 90): tube_light(1.25, 'tube')


def pipes():
    """Painted together with the walls, many times."""
    for x, z, r in ((.06, 21.35, .035), (.06, 21.16, .022), (.06, 17.8, .030), (.06, 10.6, .030), (.06, 3.5, .030)): k.tube([(x, 0, z), (x, HIGH, z)], r, 'mint_dark+', 10)
    for z in (20.95, 16.4, 9.2, 2.6): k.tube([(W - .055, 0, z), (W - .055, HIGH, z)], .034, 'mint_dark+', 10)
    k.box((W - .014, 2.02, 11.9), (.028, .055, 23.7), 'white', .003, 'z'); k.box((.014, 1.86, 22.6), (.028, .055, 2.6), 'white', .003, 'z')
    for x in (.62, .78): k.tube([(x + 1.0, HIGH - .03, .1), (x + 1.0, HIGH - .03, D - .1)], .013, 'white', 6)
    for z in (20.95, 9.2): k.box((W - .05, 2.02, z), (.10, .09, .12), 'white', .006)


def bay_door(z, plate=None, number=None, material='mint_light', side=1):
    with put(W if side > 0 else 0, 0, z, -90 * side):
        door(material, .92, 2.10, plate)
        if number: k.card(f'number{number}', (0, 1.72, .038), (.15, .0875))


def corridor():
    with put(W, 0, 18.6, -90):
        door('door_red', .92, 2.10, 'door_doctor'); k.card('form3', (.02, 1.36, .038), (.17, .24), (0, 0, 2))
    with put(W, 1.58, 20.05, -90): k.box((0, 0, .008), (.98, 1.63, .016), 'white', .003); k.card('board', (0, 0, .0175), (.96, 1.60))
    bay_door(7.6, number=2); bay_door(3.9, number=1)
    with put(W, 1.72, 15.62, -90): k.card('number3', (0, 0, .004), (.15, .0875))
    with put(X0 + .02, 0, WARD[0] + .02, 0):                             # the door of the ward stands open
        k.box((.48, 1.04, 0), (.96, 2.07, .04), 'mint_light', .004); k.tube([(.88, 1.03, .02), (.88, 1.03, .06), (.76, 1.03, .065)], .009, 'steel+', 8, 1); k.solid((.48, 1, 0), (.96, 2, .06))
    with put(W / 2, 0, 0): frame(1.2, 2.12, 'mint_light', .03, .09); [k.box((s * .30, 1.05, .012), (.59, 2.10, .034), 'mint_light', .004) for s in (-1, 1)]; [k.box((s * .30, 1.55, .031), (.30, .55, .006), 'screen_off+', .002) for s in (-1, 1)]; [k.tube([(s * .06, .92, .03), (s * .06, .92, .07), (s * .06, 1.18, .07), (s * .06, 1.18, .03)], .010, 'steel+', 8, 1) for s in (-1, 1)]
    with put(W / 2, 0, D, 180): frame(1.5, 2.12, 'mint_light', .03, .09); [k.box((s * .375, 1.05, .012), (.74, 2.10, .034), 'mint_light', .004) for s in (-1, 1)]; [k.box((s * .375, 1.5, .031), (.36, .75, .006), 'screen_off+', .002) for s in (-1, 1)]; [k.tube([(s * .08, .92, .03), (s * .08, .92, .07), (s * .08, 1.18, .07), (s * .08, 1.18, .03)], .010, 'steel+', 8, 1) for s in (-1, 1)]
    with put(0, 1.55, 22.2, 90): k.box((0, 0, .06), (.30, .40, .12), 'mint_dark+', .006); k.card('electric', (0, 0, .1215), (.27, .36)); k.box((.13, 0, .125), (.02, .05, .02), 'steel+', .003)
    with put(.42, 0, 22.75, 90): k.cushion((0, .48, 0), (1.5, .10, .62), 'grey+', .03, .006, .002, 6); k.box((0, .41, 0), (1.44, .04, .56), 'steel', .004, 'x'); [k.tube([(x, 0, z), (x, .40, z)], .014, 'steel+', 8) for x in (-.66, .66) for z in (-.24, .24)]; k.solid((0, .3, 0), (1.5, .6, .62))
    for i, z in enumerate(NICHES):
        if i in (0, 1, 3): 
            with put(-.10, LOW + .015, z + (.34, -.20, .30)[i % 3]): plant((1, 0, 0, 1)[i], ('white', 'clay', 'clay', 'ivory')[i], (1.5, 1.2, 1, 1.4)[i])
    for z in (14.2, 10.6, 7.0):
        with put(.36, 0, z, 90): bench(1.4, 'black', 3) if z < 14 else visitor_chair()
    with put(.32, 0, 3.4, 90): tall_plant('clay', 1.5)
    # A trolley that waits for somebody.
    with put(W - .42, 0, 11.2, 0):
        k.cushion((0, .80, 0), (.60, .09, 1.9), 'sheet', .035, .004, .003, 6); k.box((0, .73, 0), (.62, .04, 1.92), 'chrome+', .006, 'z'); k.cushion((0, .87, -.72), (.44, .09, .30), 'sheet', .04, .015, .004, 4)
        for x in (-.26, .26):
            for z in (-.8, .8): k.tube([(x, .12, z), (x, .72, z)], .015, 'chrome+', 8); k.lathe((x + .012, .06, z), [(0, -.014), (.058, -.012), (.062, 0), (.058, .012), (0, .014)], 'rubber', 14, (0, 0, 90))
        k.tube([(-.26, .30, -.8), (-.26, .30, .8)], .010, 'chrome+', 6); k.tube([(.26, .30, -.8), (.26, .30, .8)], .010, 'chrome+', 6); k.solid((0, .45, 0), (.64, .9, 1.94))
    with put(W, 1.45, 12.9, -90): pinned('hands', .42)
    with put(W, 1.55, 17.4, -90): framed('notice_quiet', .64, .28)
    with put(W, 1.45, 5.7, -90): pinned('hands', .42)
    with put(W, 2.42, 9.9, -90): clock(.17)
    for z in (17.0, 5.9):
        with put(W, 1.25 if z < 17 else 1.1, z, -90): switch()
    with put(2.2, 0, 21.5): bin_('enamel')


def iron_bed(made=True, seed=1):
    """The head is at -z."""
    w, d = .92, 1.98; p = 'bed_paint+'
    for z, h in ((-d / 2, 1.12), (d / 2, .88)):
        k.tube([(-w / 2, 0, z), (-w / 2, h - .12, z), (-w / 2 + .03, h - .03, z), (-w / 2 + .12, h, z), (w / 2 - .12, h, z), (w / 2 - .03, h - .03, z), (w / 2, h - .12, z), (w / 2, 0, z)], .021, p, 10, 1); k.tube([(-w / 2, h * .62, z), (w / 2, h * .62, z)], .011, p, 8); k.tube([(-w / 2, .34, z), (w / 2, .34, z)], .014, p, 8)
        for i in range(1, 6): x = -w / 2 + w * i / 6; k.tube([(x, .34, z), (x, h * .62 if z > 0 else h - .01, z)], .008, p, 6)
    [k.box((s * (w / 2 - .01), .36, 0), (.03, .05, d - .03), 'grey', .004, 'z') for s in (-1, 1)]; k.box((0, .37, 0), (w - .06, .02, d - .04), 'dark', .002); r = np.random.default_rng(seed)
    k.cushion((0, .47, 0), (w - .03, .17, d - .07), 'sheet', .05, .012, .006, 7, sag=.02); k.cushion((.02, .60, -d / 2 + .27), (.66, .13, .42), 'sheet' if made else 'pillow', .06, .03, .010, 6, (r.uniform(-8, 8), 12, 0))
    if made: k.cushion((0, .555, .22), (w + .04, .06, d - .62), 'blanket_brown', .027, .006, .004, 8); k.cushion((0, .585, -.36), (w + .02, .035, .24), 'sheet', .016, .003, .004, 5)
    else:                                                             # somebody has just been here
        for x, y, z, sx, sy, sz, yaw, roll in ((.06, .60, .30, .92, .15, 1.05, 6, 3), (-.10, .66, .05, .62, .16, .60, -18, -6), (.20, .64, .58, .55, .14, .52, 24, 5), (-.32, .52, .52, .34, .20, .80, 4, 24)): k.cushion((x, y, z), (sx, sy, sz), 'blanket_brown', .065, .030, .022, 8, (yaw, 0, roll))
    k.solid((0, .35, 0), (w + .05, .7, d + .05))


BED = (5.95, 13.05)
CUPBOARD = (5.75, 11.0, 42)                                           # the TV set stands on it, the scene of the game knows its place too


def ward():
    with put(BED[0], 0, BED[1], -90): iron_bed(False)
    with put(BED[0], 0, 15.12, -90): iron_bed(True, 3)
    with put(3.70, 0, 11.30, 90): iron_bed(True, 5)
    x, z, yaw = CUPBOARD
    with put(x + .1, 0, z, 0):
        k.box((0, .56, 0), (.86, 1.12, .48), 'bed_paint', .006); k.box((0, 1.13, 0), (.90, .025, .52), 'cream', .005, 'x'); k.box((0, .98, .245), (.80, .20, .02), 'bed_paint', .005, 'x'); [k.box((s * .205, .46, .245), (.395, .80, .02), 'bed_paint', .005) for s in (-1, 1)]; k.box((0, .98, .262), (.12, .016, .018), 'steel+', .004, 'x'); [k.box((s * .05, .56, .262), (.016, .10, .018), 'steel+', .004) for s in (-1, 1)]; k.solid((0, .56, 0), (.86, 1.12, .48)); [k.box((u, v, .2565), (w_, h_, .002), 'brown', 0) for u, v, w_, h_ in ((-.30, .70, .06, .03), (.22, .33, .09, .02), (.33, .92, .05, .03))]
    with put(x, 1.143, z, yaw):                                          # a small portable set
        k.box((0, .14, -.08), (.36, .27, .22), 'enamel', .015, skip='+z'); [k.box((s * .165, .14, .035), (.030, .27, .03), 'enamel', .008) for s in (-1, 1)]; [k.box((0, .14 + s * .12, .035), (.36, .030, .03), 'enamel', .008, 'x') for s in (-1, 1)]; k.box((.115, .14, .035), (.08, .22, .028), 'plastic_dark', .004); [k.lathe((.118, .19 - i * .05, .049), [(.016, 0), (.014, .014), (0, .015)], 'dark+', 12, (0, 90, 0)) for i in range(2)]; k.tube([(-.05, .27, -.10), (-.24, .62, -.14)], .003, 'chrome+', 6); k.box((-.05, .275, -.10), (.10, .02, .05), 'dark', .005)
    with put(6.86, 0, 14.10, -90):                                       # the bedside table
        k.box((0, .36, 0), (.50, .72, .44), 'cream', .006); k.box((0, .725, 0), (.54, .02, .48), 'enamel', .005, 'x'); k.box((0, .55, .225), (.44, .22, .014), 'cream', .004); k.box((0, .55, .236), (.10, .014, .012), 'steel+', .003); k.solid((0, .36, 0), (.5, .72, .44))
        with k.at(-.06, .737, .02): sheets('chart', 'form1', spread=.05, w=.20)
        with k.at(.16, .737, .08): k.lathe((0, 0, 0), [(0, 0), (.034, 0), (.034, .11), (.030, .115), (0, .116)], 'wine+', 16)
        with k.at(-.17, .737, -.12): cup('white')
    with put(X1 + .06, VIEW[2] + .015, 13.92): plant(1, 'teal', 2.3)
    with put(X1 + .04, VIEW[2] + .015, 12.62): k.cushion((0, .05, 0), (.16, .10, .20), 'bag', .04, .02, .02, 5)
    with put(6.98, 0, 13.72, -90, -9): k.tube([(0, .02, 0), (0, .72, 0)], .012, 'steel+', 8); [k.tube([(0, .30, 0), (s * .055, .70, 0), (s * .075, 1.22, 0)], .010, 'steel+', 8, 1) for s in (-1, 1)]; k.cushion((0, 1.24, 0), (.19, .05, .05), 'black', .022, 0, 0, 3); k.tube([(-.065, .92, 0), (.065, .92, 0)], .012, 'black', 8)
    with put(5.05, 0, 12.18, 30): k.cushion((0, .17, 0), (.40, .34, .30), 'black', .09, .03, .03, 6)      # bags, slippers, a chair
    with put(5.25, 0, 11.62, -20): k.cushion((0, .14, 0), (.28, .28, .22), 'bag', .07, .03, .03, 6)
    for x_, z_, a in ((4.70, 12.62, 40), (4.62, 12.86, 62)):
        with put(x_, 0, z_, a): k.cushion((0, .015, 0), (.10, .028, .26), 'rubber', .012, 0, 0, 3); k.cushion((0, .045, .05), (.10, .05, .13), 'navy', .024, .004, .002, 4)
    with put(4.70, 0, 11.10, 20): k.cushion((0, .43, 0), (.44, .07, .42), 'orange', .034, .006, .001, 4); k.cushion((0, .72, -.20), (.44, .44, .05), 'orange', .024, .010, .001, 5, (0, -9, 0)); [k.tube([(x_ * .18, .40, z_ * .16), (x_ * .22, 0, z_ * .21)], .011, 'dark+', 8) for x_ in (-1, 1) for z_ in (-1, 1)]; k.solid((0, .4, 0), (.42, .8, .42))
    with put(4.35, 0, 15.45, 180): visitor_chair('wine')
    with put(6.6, 0, 11.55):                                             # a stand for a dropper, nobody is connected
        k.tube([(0, .05, 0), (0, 1.85, 0)], .010, 'chrome+', 8); [k.box((x_ / 2, .05, z_ / 2), (.02, .02, .26), 'chrome+', .004, 'z', yaw=a) for x_, z_, a in around(5, .24)]; k.tube([(-.10, 1.80, 0), (-.08, 1.86, 0), (.08, 1.86, 0), (.10, 1.80, 0)], .005, 'chrome+', 6, 1); k.lathe((.09, 1.58, 0), [(0, 0), (.02, .01), (.034, .04), (.034, .17), (.012, .20), (0, .205)], 'bag+', 14); k.tube([(.09, 1.58, 0), (.10, 1.2, .03), (.02, .9, .06), (.0, 1.15, .02)], .0025, 'bag', 5, 2); k.solid((0, .6, 0), (.2, 1.2, .2))
    with put(X0, 1.62, 12.55, 90): pinned('chart', .24, 2)
    with put(X0, 1.25, 14.05, 90): switch()
    with put(4.6, 1.75, Z0): pinned('calendar', .42)
    with put(3.4, 1.60, Z1, 180): framed('notice_quiet', .64, .28)


walls(); pipes(); corridor(); ward()
COOL, LAMP = (.94, 1, .95), (1, .90, .72); zs = [float(z) for z in np.arange(21.9, 0, -3.0)]
finish({'day': (6.0, [('SKY', (.80, .88, .92), 17), ('SUN', (0, 0, 0), (1, .80, .54), 46, .10, (-1, -.52, .10))]),
        'lamps': (3.0, [('AREA', (W / 2, HIGH - .02, z), COOL, 24, .55) for z in zs]),
        'ward': (3.0, [('AREA', (4.9, HIGH - .10, 13.2 + s * .36), LAMP, 20, .3) for s in (-1, 1)]),
        'night': (.5, [('SKY', (.16, .22, .42), .14), ('SPOT', (15, -4, 14.5), (1, .56, .24), 2600, .3, (X1, 1.9, 13.1)), *[('SPOT', (-8, -4, z + 1.4), (1, .56, .24), 2200, .3, (0, 1.9, z)) for z in (19.6, 12.4, 5.2)]])},
       [((0, LOW + TALL / 2, z), (1, 0, 0), WIDE, TALL) for z in NICHES] + [((X1, VIEW[2] + VIEW[3] / 2, VIEW[0]), (-1, 0, 0), VIEW[1], VIEW[3])], ground=(-.3, -.3, X1 + .3, D + .3))
