"""The cable company: the hall with the equipment, the storage and the room of the man on duty.
Usage: Blender -b --factory-startup --python-exit-code 1 --python cable.py -- ../../../game/assets cable.blend
The references: a wall of light cabinets with rows of cards and cables above it, and steel shelves with old computers.
"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
from base import *
from things import *

HIGH = 2.85; W, D = 4.4, 8.0; X0, X1, CUT = 4.54, 8.4, 4.47; TO_STORAGE, TO_DUTY = (2.5, 3.4), (5.7, 6.6); WINDOW = (2.35, 1.2, .95, 1.35)
FACE, LOW, N, WIDE, FIRST = .78, .10, 9, .62, .95                     # the cabinets: their front, plinth, number, width, where they begin


def walls():
    floor(0, 0, W, D, 'raised_floor'); ceiling(0, 0, W, D, HIGH, 'ceiling_tiles')
    for a, m in (((X0, 0, X1, CUT - .07), 'lino'), ((X0, CUT + .07, X1, D), 'floor_planks')): floor(*a, m); ceiling(*a, HIGH, 'whitewash')
    x, w, low, h = WINDOW
    room([(0, 0), (W, 0), (W, D), (0, D)], 'whitewash', HIGH, {0: [(x - w / 2, x + w / 2, low, low + h)], 1: [(*TO_STORAGE, 0, 2.08), (*TO_DUTY, 0, 2.08)]}, 'rack_edge')
    room([(X0, 0), (X1, 0), (X1, CUT - .07), (X0, CUT - .07)], 'whitewash', HIGH, {3: [(CUT - .07 - TO_STORAGE[1], CUT - .07 - TO_STORAGE[0], 0, 2.08)]})
    room([(X0, CUT + .07), (X1, CUT + .07), (X1, D), (X0, D)], 'office_wall', HIGH, {3: [(D - TO_DUTY[1], D - TO_DUTY[0], 0, 2.08)]}, lower=('mint_light', 1.2))
    for a, b in (TO_STORAGE, TO_DUTY):
        doorway(W, a, X0, b, 2.08, 'whitewash', 'raised_floor')
        for x_, yaw in ((W, -90), (X0, 90)):
            with put(x_, 0, (a + b) / 2, yaw): frame(.9, 2.08, 'rack_edge')
    with put(X0 + .02, 0, TO_STORAGE[0] + .02, 0):                      # both doors stand open
        k.box((.43, 1.02, 0), (.86, 2.03, .04), 'mint_light', .004); k.card('door_storage', (.43, 1.62, .0215), (.30, .108)); k.tube([(.80, 1.03, .02), (.80, 1.03, .06), (.68, 1.03, .065)], .009, 'steel+', 8, 1); k.solid((.43, 1, 0), (.86, 2, .06))
    with put(W - .02, 0, TO_DUTY[0] + .02, 180): k.box((.43, 1.02, 0), (.86, 2.03, .04), 'mint_light', .004); k.card('door_hall', (.43, 1.62, -.0215), (.40, .092), (180, 0, 0)); k.tube([(.80, 1.03, -.02), (.80, 1.03, -.06), (.68, 1.03, -.065)], .009, 'steel+', 8, 1); k.solid((.43, 1, 0), (.86, 2, .06))
    with put(x, 0, 0):
        window(w, h, low, 1, radiator=False, wall='whitewash'); blinds(w + .04, low + h + .03, low + .45, .30)
    for z in (1.5, 3.9, 6.3):
        with put(2.6, HIGH, z, 90): tube_light(1.25, 'tube')
    with put(6.45, HIGH, 2.2): tube_light(1.25, 'tube_rooms')
    with put(6.45, HIGH, 6.2): tube_light(1.25, 'tube_rooms')
    k.lathe((3.5, HIGH, 2.6), [(.055, 0), (.055, -.012), (.035, -.045), (0, -.05)], 'white', 20, flip=True); k.lathe((3.5, HIGH - .049, 2.6), [(.012, 0), (0, -.008)], 'led_red', 10, flip=True)


def cabinets():
    """One long wall of the same cabinets, like in the reference. Nobody remembers what the seventh one is for."""
    for i in range(N):
        z = FIRST + WIDE * (i + .5)
        with put(FACE, 0, z, 90):
            k.box((0, LOW / 2, -.36), (WIDE, LOW, .62), 'dark', .003); k.box((0, LOW + 1.10, -.345), (WIDE - .003, 2.20, .69), 'rack_light', .005, skip='-z')
            for s in (-1, 1): k.box((s * (WIDE / 2 - .014), LOW + 1.10, .010), (.026, 2.20, .022), 'rack_light+', .004); [k.lathe((s * (WIDE / 2 - .014), y, .021), [(.006, 0), (.004, .003), (0, .003)], 'grey+', 8, (0, 90, 0)) for y in (.25, 1.0, 1.75, 2.2)]
            k.card(f'cabinet{(i * 2 + i // 3) % 3}', (0, LOW + 1.10, .0025), (WIDE - .055, 2.17)); r = np.random.default_rng(i)
            for y in (.62, 1.06, 1.50, 1.92): k.box((0, y + r.uniform(-.03, .03), .012), (WIDE - .07, .016, .020), 'dark', .003, 'x')
            if i in (1, 4, 6): k.tube([(-.12, 2.12, .01), (-.12, 2.10, .07), (.0, 1.98 - .1 * (i % 3), .10), (.13, 2.06, .07), (.13, 2.10, .01)], .011, 'black+', 8, 2)
            if i in (0, 2, 3, 5, 8): u = r.uniform(-.2, .2); k.tube([(u, 2.31, -.05), (u, 2.40, .05), (u + .04, 2.25, .07), (u + .05, 2.02, .03), (u + .05, 2.0, .005)], .010, 'black+', 8, 2)
            if i in (2, 5, 7): k.box((r.uniform(-.2, .2), r.uniform(.9, 1.6), .022), (.030, .12, .030), ('steel+', 'wire_yellow', 'dark+')[i % 3], .005)
            k.box((WIDE / 2 - .06, 1.02, .034), (.018, .14, .014), 'steel+', .004) if i % 3 == 2 else None
    long = N * WIDE; k.solid((FACE - .36, 1.15, FIRST + long / 2), (.76, 2.3, long))
    # The tray with cables over the cabinets, down to the last one.
    for x in (.18, .66): k.box((x, 2.56, 3.9), (.024, .06, 7.6), 'steel', .004, 'z')
    for z in np.arange(.3, 7.8, .42): k.box((.42, 2.54, z), (.48, .018, .03), 'steel', .003, 'x')
    r = np.random.default_rng(3); z = np.linspace(.12, 7.7, 26)
    for i in range(18): x = .22 + .40 * (i % 9) / 8; k.tube([(x + r.normal(0, .012), 2.575 + .022 * (i // 9) + r.normal(0, .006), q) for q in z], r.uniform(.008, .014), ('black', 'black', 'grey', 'wire_yellow', 'dark', 'wire_blue', 'black', 'ivory', 'wire_red')[i % 9], 6)
    for i in range(12): q = FIRST + .2 + i * .47; k.tube([(.58, 2.60, q - .16), (.72, 2.62, q - .05), (.74, 2.48, q), (.66, 2.31, q)], r.uniform(.007, .012), ('black', 'wire_yellow', 'grey', 'black')[i % 4], 6, 2)
    with put(.0, 0, FIRST + long + .55, 90): k.box((0, 1.35, .09), (.46, .62, .18), 'grey+', .008); k.box((0, 1.35, .184), (.42, .58, .01), 'rack_edge+', .004); k.box((.15, 1.35, .195), (.02, .08, .02), 'black+', .003); [k.tube([(u, 1.66, .08), (u, 2.5, .08), (u, 2.6, .20)], .014, 'grey', 7, 1) for u in (-.12, 0, .12)]
    with put(0, 1.86, FIRST + long + .55, 90): pinned('net_map', .5)


def trolley():
    """A meter on wheels that has been left connected."""
    with put(1.62, 0, 4.55, 62):
        k.box((0, .42, 0), (.30, .62, .44), 'rack+', .012); k.box((0, .74, -.02), (.32, .03, .46), 'rack_edge+', .006); [k.lathe((x, 0, z), [(0, 0), (.02, .01), (.028, .05), (.02, .09), (0, .1)], 'rubber', 10) for x in (-.12, .12) for z in (-.17, .17)]
        with k.at(0, .77, 0, 0, -28): k.box((0, .07, 0), (.30, .15, .26), 'rack_light', .008); k.card('screen_scope', (-.045, .075, .1315), (.17, .12), material='prints_screen'); [k.lathe((.09 + .035 * (i % 2 * 2 - 1) * .5, .035 + .034 * (i // 2), .13), [(.011, 0), (.009, .012), (0, .013)], 'dark+', 10, (0, 90, 0)) for i in range(6)]
        k.solid((0, .42, 0), (.34, .84, .46)); k.tube([(-.13, .70, .23), (-.13, .74, .30), (.13, .74, .30), (.13, .70, .23)], .010, 'dark+', 8, 1)
    r = np.random.default_rng(12)
    for i in range(4): k.tube([(1.55, .55 - i * .05, 4.75), (1.85, .16, 4.85 + i * .05), (2.0 + .1 * i, .012, 5.05), (1.75 - .1 * i, .012, 5.5 + .06 * i), (1.35, .012, 5.2 + i * .10), (1.05, .012, 5.05 - i * .1), (.85, .05, 4.9), (.80, .5 + i * .1, 4.75 + i * .03)], .007, ('black', 'dark', 'black', 'grey')[i], 6, 2)
    k.box((1.32, .03, 6.35), (.16, .05, .10), 'ivory', .008, yaw=30); k.tube([(1.32, .03, 6.3), (1.5, .012, 5.9), (1.3, .012, 5.4), (.85, .012, 5.6)], .006, 'dark', 6, 2)


def hall_things():
    with put(W - .36, 0, 1.15, -90):
        desk(1.3, .62, .75, 'laminate', 'rack', 0)
        with k.at(-.30, .75, .05, 8): crt(None, .32)
        with k.at(.30, .75, .05): stack(.05, 'form0')
        with k.at(.06, .75, .12): cup('teal')
    with put(3.35, 0, 1.3, 95): task_chair('black')
    with put(W, 1.62, 4.5, -90): framed('net_map', 1.0, .777)
    with put(W - .32, 0, 4.42, -90): carton('box0', .5, .34, .42)
    with put(W - .30, .34, 4.45, -84): carton('box1', .44, .28, .36)
    with put(W, 1.95, 7.35, -90): clock()
    with put(W, 1.25, 6.88, -90): switch()
    with put(3.2, 0, D - .30, 180): filing(4, .47, .58, 1.5, 'grey')
    with put(2.4, 0, D - .34): coil(.24, .05, 9)


def coil(r=.17, thick=.02, turns=5, color='black', y=0.0): q = np.random.default_rng(turns); k.tube([((r + q.normal(0, .008)) * np.cos(a), y + thick * .3 + a / (2 * np.pi) * thick * .42 + q.normal(0, .002), (r + q.normal(0, .008)) * np.sin(a)) for a in np.linspace(0, turns * 2 * np.pi, turns * 14)], thick * .28, color, 5)


def steel_shelf(w=1.25, d=.52, h=2.25, rows=(.12, .58, 1.04, 1.52, 1.98)):
    """Angle steel with holes, like a big construction set."""
    for sx in (-1, 1):
        for sz in (-1, 1): k.box((sx * (w / 2 - .02), h / 2, sz * (d / 2)), (.042, h, .004), 'punched', 0); k.box((sx * w / 2, h / 2, sz * (d / 2 - .02)), (.004, h, .042), 'punched', 0)
    for y in rows: k.box((0, y, 0), (w - .01, .035, d - .01), 'rack_light', .004, 'x')
    k.solid((0, h / 2, 0), (w, h, d))


def tower(kind='tower', color='plastic'): k.box((0, .21, 0), (.19, .42, .42), color, .008); q = PRINTS['device_tower']; k.box((0, .345, .212), (.15, .05, .006), 'plastic_dark', .003); k.box((0, .285, .212), (.15, .05, .006), 'plastic_dark', .003); k.box((0, .10, .212), (.12, .05, .004), 'wire_blue' if kind != 'tower' else 'grey', .002)
def flat_case(): k.box((0, .055, 0), (.42, .11, .40), 'plastic', .008); k.card('device_tower', (0, .055, .2015), (.40, .098))
def modem(): k.box((0, .021, 0), (.24, .040, .17), 'enamel', .005); k.card('device_modem', (0, .021, .0855), (.225, .034))


def storage():
    r = np.random.default_rng(17)
    with put(5.42, 0, .34):
        steel_shelf()
        with k.at(-.30, .14, 0): flat_case()
        with k.at(-.30, .25, .02, 4): flat_case()
        with k.at(.22, .14, .05, -12): k.box((0, .05, 0), (.34, .10, .28), 'enamel', .008); [k.tube([(-.05 + .07 * np.cos(a * 1.7 + i), .11 + .012 * i, .03 + .06 * np.sin(a * 2.1 + i)) for a in np.linspace(0, 6, 22)], .005, 'white', 5) for i in range(2)]
        for i in range(3):
            with k.at(-.36, .60 + .042 * i, .10): modem()
            with k.at(-.08, .60 + .042 * i, .10): modem()
        with k.at(.34, .60, .05): coil(.15, .05, 6, 'grey')
        with k.at(.30, .60, .02): coil(.10, .05, 5, 'white', .03)
        with k.at(-.40, 1.06, .06, 6): k.box((0, .012, 0), (.26, .02, .20), 'white', .004); k.tube([(.0, .03, .05), (.10, .03, .12), (.16, .02, .02)], .005, 'white', 5, 2)
        with k.at(.0, 1.06, .05, -4): k.box((0, .012, 0), (.34, .018, .30), 'mustard', .003)
        with k.at(.36, 1.06, .02, 5): k.box((0, .055, 0), (.40, .11, .32), 'white', .005, skip='+y'); [k.box((0, .10, -.12 + i * .03), (.34, .06, .006), 'folder', .001) for i in range(8)]
        with k.at(-.22, 1.54, .02): k.box((0, .075, 0), (.62, .13, .40), 'black+', .008); k.card('device_switch', (0, .075, .2015), (.60, .12)); k.box((.0, .165, .06), (.40, .045, .22), 'enamel', .005)
        with k.at(.42, 1.54, .04): coil(.13, .06, 7, 'black')
        for i, (x, y, n) in enumerate(((-.36, 0, 'box0'), (.10, 0, 'box1'), (-.30, .2, 'box2'), (.12, .2, 'box0'))):
            with k.at(x, 2.0 + y, .02, r.uniform(-5, 5)): carton(n, .44, .20, .36)
        k.tube([(-.62, 1.9, .27), (-.66, 1.4, .30), (-.60, .95, .32), (-.56, 1.3, .29), (-.58, 1.72, .27)], .006, 'white', 6, 2)
    with put(6.92, 0, .34):
        steel_shelf(1.35, .56, 2.35, (.12, .66, 1.06, 1.56, 2.04))
        for i, u in enumerate((-.50, -.27, -.04, .22, .48)):
            with k.at(u, .14, .02, r.uniform(-4, 4)): tower('blue' if i in (2, 3) else 'tower', 'plastic' if i != 4 else 'enamel')
        for i, u in enumerate((-.42, .0, .40)):
            with k.at(u, .68, .02, (6, 0, -5)[i]): crt(None, .24, 'plastic', stand=False)
            with k.at(u, .68, .20, 2): k.box((0, .012, .03), (.36, .02, .13), 'plastic', .004, 'x', pitch=6)
        with k.at(-.34, 1.08, -.02, 5): crt(None, .38, 'plastic', stand=False)
        with k.at(.30, 1.08, -.02, -4): crt(None, .40, 'plastic', stand=False)
        with k.at(-.40, 1.58, .02, 4): flat_case()
        with k.at(-.38, 1.69, .02, -3): k.box((0, .04, 0), (.38, .08, .30), 'plastic_dark', .008)
        with k.at(.26, 1.58, .04, 175): printer()
        with k.at(-.30, 2.06, 0, 3): keyboard(); k.box((0, .05, 0), (.42, .04, .15), 'plastic', .006)
        with k.at(.32, 2.06, .02): coil(.16, .06, 6, 'dark')
    with put(X1 - .30, 0, 1.95, -90):
        steel_shelf(1.5, .50, 2.2, (.12, .62, 1.12, 1.62))
        for i, (x, y, n, w) in enumerate(((-.42, .14, 'box2', .56), (.30, .14, 'box0', .60), (-.36, .64, 'box1', .62), (.40, .64, 'box2', .48), (-.40, 1.14, 'box0', .50), (.24, 1.14, 'box2', .56), (-.10, 1.64, 'box1', .60))):
            with k.at(x, y, .0, r.uniform(-4, 4)): carton(n, w, .36, .42, i == 5)
    with put(X1 - .42, 0, 3.55, -84): carton('box1', .60, .42, .46)
    with put(X1 - .40, .42, 3.52, -96): carton('box2', .46, .30, .40, True)
    with put(6.15, 0, .66, 8, -13):                                   # a folded chair
        for s in (-1, 1): k.tube([(s * .19, .01, .0), (s * .20, .92, .0), (s * .15, 1.0, .0)], .011, 'dark+', 8, 1); k.tube([(s * .17, .02, .045), (s * .17, .80, .03)], .010, 'dark+', 8)
        k.box((0, .55, .035), (.32, .36, .02), 'black', .008); k.box((0, .88, .0), (.34, .16, .018), 'black', .008)
    with put(5.3, 0, CUT - .40, 180): carton('box0', .52, .40, .44)
    with put(X0, 1.25, 3.75, 90): switch()


def duty_room():
    """One man, one monitor, one channel that waits for a customer."""
    with put(7.2, 0, CUT + .52, 0):
        desk(1.7, .74, .75, 'laminate', 'rack', 1)
        with k.at(-.10, .75, .02, 178): crt('screen_card17', .42)
        with k.at(.30, .75, -.14, 186): k.box((0, .012, 0), (.32, .022, .23), 'wine', .004); k.card('form0', (0, .0245, 0), (.29, .21), (0, -90, 0))
        with k.at(.62, .75, .10, 160): phone('ivory')
        with k.at(-.56, .75, .10, 184): lamp_goose('dark+', 'dark+', 'rooms')
        with k.at(-.36, .75, -.24, 190): k.card('note17', (0, .003, 0), (.10, .10), (0, -90, 0))
        with k.at(-.66, .75, -.16): cup('wine')
    with put(7.12, 0, CUT + 1.42, 172): task_chair()
    with put(7.2, 1.62, CUT + .07): framed('net_map', .72, .56)
    with put(X1, 0, 6.72, -90): door('mint_light', .92, handle='steel+')
    with put(6.1, 0, D, 180): door('mint_light', .92)
    with put(X1 - .22, 0, 5.55, -90): shelf_of(('binders0',), .9, 1.9, .34, 4, 'laminate', gaps=(1,))
    with put(X0 + .30, 0, 7.45, 90): k.box((0, .30, 0), (.80, .60, .46), 'laminate', .006, 'x'); k.solid((0, .3, 0), (.8, .6, .46))
    with put(X0 + .30, .60, 7.62): radio_set()
    with put(X0 + .28, .60, 7.20): plant(1, 'ivory', 1.3)
    with put(7.2, 1.58, D, 180): framed('notice_window', .80, .45)
    with put(7.5, 0, D - .36, 180): bench(1.1, 'cloth_blue', 2)
    with put(X0, 1.55, 5.2, 90): pinned('calendar', .42)
    with put(X0, 1.98, 5.2, 90): clock(.14)
    with put(X0, 1.25, 6.85, 90): switch()


walls(); cabinets(); trolley(); hall_things(); storage(); duty_room()
COOL, LAMP, WARM = (.88, .97, 1), (1, .92, .76), (1, .70, .40); x, w, low, h = WINDOW
finish({'tubes': (3.0, [('AREA', (2.6, HIGH - .10, z + s * .36), COOL, 21, .35) for z in (1.5, 3.9, 6.3) for s in (-1, 1)]),
        'rooms': (3.0, [('AREA', (6.45 + s * .36, HIGH - .10, z), LAMP, 15, .30) for z in (2.2, 6.2) for s in (-1, 1)] + [('POINT', (7.2 - .56, 1.13, CUT + .52 + .10 - .13), WARM, 7, .03)]),
        'screens': (3.0, [('POINT', (7.12, 1.02, CUT + .52 - .42), (.36, .46, 1), 7, .10), ('POINT', (1.80, .95, 4.70), (.4, 1, .6), 1.6, .06), *[('POINT', (FACE + .22, y, z), (.5, 1, .6), .5, .08) for y, z in ((1.6, 1.7), (.8, 3.1), (1.8, 4.3), (1.1, 5.7))]]),
        'night': (.5, [('SKY', (.16, .22, .42), .12), ('SPOT', (4.5, -3.5, -8.0), (1, .56, .24), 2600, .3, (2.35, 1.7, 0))])},
       [((x, low + h / 2, 0), (0, 0, 1), w, h)], ground=(-.3, -.3, X1 + .3, D + .3))
