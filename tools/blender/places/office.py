"""The administrative part of the building: the open office, the waiting room and the cabinet of the producers.
Usage: Blender -b --factory-startup --python-exit-code 1 --python office.py -- ../../../game/assets office.blend
The reference: a bright office of the nineties, a checkered floor, blinds, blue desks, a column in the middle.
"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
from base import *
from things import *

HIGH = 2.75; W, D = 8.0, 8.0; X0, X1, CUT = 8.14, 11.4, 4.33; WINDOWS = (1.45, 3.95, 6.45); LOW, TALL, WIDE = .95, 1.45, 1.9


def walls():
    for a in ((0, 0, W, D), (X0, 0, X1, CUT - .07), (X0, CUT + .07, X1, D)): floor(*a, 'vinyl_check'); ceiling(*a, HIGH, 'ceiling_tiles')
    room([(0, 0), (W, 0), (W, D), (0, D)], 'office_wall', HIGH, {1: [(5.6, 6.9, 0, 2.2)], 3: [(D - z - WIDE / 2, D - z + WIDE / 2, LOW, LOW + TALL) for z in WINDOWS]})
    room([(X0, 0), (X1, 0), (X1, CUT - .07), (X0, CUT - .07)], 'office_wall', HIGH, {0: [(1.0, 2.6, LOW, LOW + TALL)], 2: [(X1 - 9.9, X1 - 9.0, 0, 2.08)]})
    room([(X0, CUT + .07), (X1, CUT + .07), (X1, D), (X0, D)], 'office_wall', HIGH, {0: [(9.0 - X0, 9.9 - X0, 0, 2.08)], 3: [(D - 6.9, D - 5.6, 0, 2.2)]})
    doorway(W, 5.6, X0, 6.9, 2.2, 'office_wall', 'vinyl_check'); doorway(9.0, CUT - .07, 9.9, CUT + .07, 2.08, 'office_wall', 'vinyl_check')
    for x, yaw in ((W, -90), (X0, 90)):
        with put(x, 0, 6.25, yaw): frame(1.3, 2.2, 'cabinet')
    for z, yaw in ((CUT - .07, 180), (CUT + .07, 0)):
        with put(9.45, 0, z, yaw): frame(.9, 2.08, 'cabinet')
    c = .42; k.box((3.7, HIGH / 2, 2.9), (c, HIGH, c), 'office_wall', .012, skip='-y+y'); k.solid((3.7, 1, 2.9), (c, 2, c)); [k.box((3.7, .04, 2.9 + s * (c / 2 + .006)), (c + .026, .08, .013), 'skirting', .003, 'x') for s in (-1, 1)]; [k.box((3.7 + s * (c / 2 + .006), .04, 2.9), (.013, .08, c), 'skirting', .003, 'z') for s in (-1, 1)]
    for z in WINDOWS:
        with put(0, 0, z, 90):
            window(WIDE, TALL, LOW, 3)
            with k.at(0, 0, .0): blinds(WIDE + .06, LOW + TALL + .04, LOW + .10, .74, .066)
    with put(X0 + 1.8, 0, 0):
        window(1.6, TALL, LOW, 2)
        with k.at(0, 0, 0): blinds(1.66, LOW + TALL + .04, LOW + .55, .75)
    for x in (1.5, 3.9, 6.3):
        for z in (1.5, 3.9, 6.3): panel_light(x, z, HIGH)
    panel_light(9.9, 2.1, HIGH); panel_light(9.9, 6.3, HIGH)
    for x, z in ((2.7, 5.1), (5.1, 2.7), (5.1, 6.9)): k.lathe((x, HIGH, z), [(.20, -.001), (.19, -.012), (.14, -.006), (.13, -.018), (.08, -.010), (.07, -.022), (0, -.014)], 'enamel', 24)


def reception():
    """People wait here. There is nobody to wait for."""
    with put(9.45 - .43, 0, CUT + .06, 0):
        with k.at(0, 0, 0, -78): k.box((.43, 1.02, 0), (.86, 2.03, .036), 'cabinet', .004); k.card('door_producers', (.43, 1.62, .0195), (.40, .10)); k.card('door_producers', (.43, 1.62, -.0195), (.40, .10), (180, 0, 0)); [k.tube([(.80, 1.03, s * .018), (.80, 1.03, s * .06), (.68, 1.03, s * .065)], .009, 'steel+', 8, 1) for s in (-1, 1)]
    with put(X1, 0, 6.6, -90): door('cabinet')
    with put(9.0, 0, D, 180): door('cabinet', plate='door_accounts')
    with put(10.55, 0, D, 180): door('cabinet', plate='door_archive')
    with put(10.68, 0, CUT + .34): bench(1.25, 'cloth_blue', 2)
    with put(10.65, 1.62, CUT + .07): framed('notice_queue', .78, .34)
    with put(X1, 1.55, 5.05, -90): framed('org_chart', .72, .51)
    with put(X1, 1.60, 7.55, -90): pinned('notice_form', .30)
    with put(9.78, 1.55, D, 180): clock(.15)
    with put(8.42, 0, 7.66, 0): tall_plant()
    with put(X0, 0, 5.05, 90):
        k.box((0, .52, .20), (.62, 1.04, .36), 'laminate', .006, 'x'); k.solid((0, .5, .2), (.62, 1, .36))
        with k.at(.06, 1.04, .20): k.box((0, .09, 0), (.24, .18, .20), 'red', .02); k.box((0, .06, .101), (.10, .012, .006), 'black', .001); k.card('number', (0, .035, .112), (.085, .05), (0, -24, 0)); k.box((0, .13, .101), (.14, .05, .004), 'white', .001)
        with k.at(-.2, 1.04, .22): sheets('form0', 'form2', spread=.01, w=.17)
    with put(11.12, 0, 7.6): bin_('grey')
    with put(8.14, 1.25, 7.15, 90): switch()


def open_office():
    # At the windows: two desks that look at the door, like in the reference.
    with put(1.42, 0, 5.05):
        desk(1.55, .80, drawers=-1)
        with k.at(.36, .75, .06, 196): crt()
        with k.at(-.02, .75, -.16, 184): keyboard()
        with k.at(.10, .75, .20, 10): mouse()
        with k.at(-.28, .75, .22): [k.box((-.08 + i * .075, .16, 0), (.07, .32, .27), ('red', 'red', 'navy')[i], .004) for i in range(3)]
        with k.at(-.58, .75, .16, 12): tray()
        with k.at(-.02, .75, .16): pens('yellow')
        with k.at(-.52, .75, -.20): sheets('form1', 'form3')
    with put(1.75, 0, 5.02, 90): computer_case(False)
    with put(2.92, 0, 4.72):
        desk(1.30, .78)
        with k.at(-.36, .75, .12): plant(0, 'clay', 1.25)
        with k.at(.18, .75, .0): sheets('form0', 'form2', 'form1', spread=.09)
        with k.at(.45, .75, .12, 20): stack(.05, 'form3')
        with k.at(-.12, .75, .22): cup('wine')
    with put(1.10, 0, 4.18, -20): task_chair()
    with put(2.75, 0, 3.98, 12): task_chair()
    with put(3.30, 0, 5.62): bin_()
    k.cushion((3.12, .035, 5.84), (.08, .07, .08), 'paper', .03, 0, .014, 3)
    # Deeper in the room.
    with put(1.05, 0, 1.55, 90):
        desk(1.5, .72)
        with k.at(.42, .75, .08, 200): crt(None)
        with k.at(-.42, .75, .16, 12): radio_set()
        with k.at(.0, .75, -.05): sheets('form2', 'form0')
        with k.at(-.1, .75, .22): cup('teal')
    with put(.42, 0, 2.62): bin_()
    with put(1.85, 0, 1.95, -115): task_chair()
    with put(5.05, 0, 1.55):
        desk(1.5, .72)
        with k.at(-.55, .75, .1): plant(1, 'ivory', 1.5)
        with k.at(.15, .75, .0): sheets('form1', 'form3', 'form0', spread=.10)
        with k.at(.52, .75, .05, -8): stack(.14, 'form2')
    with put(5.0, 0, .92, 8): visitor_chair()
    with put(5.55, 0, 2.32, 196): visitor_chair()
    # The far wall: binders, cards, binders.
    with put(4.35, 0, .20): shelf_of(('binders0', 'binders1', 'binders2'), 1.25)
    with put(5.62, 0, .20): shelf_of(('binders2', 'binders0', 'binders1'), 1.10, gaps=(3,))
    for i in range(2):
        with put(6.46 + i * .49, 0, .33): filing()
    with put(6.40, 1.34, .30, 8): k.box((0, .05, 0), (.30, .10, .22), 'wine', .008); k.box((.02, .115, 0), (.24, .03, .2), 'umber', .004)
    with put(6.98, 1.34, .30): plant(2, 'ivory', 1.2)
    with put(6.70, 2.22, 0): clock()
    with put(7.60, 0, .20): shelf_of(('binders1', 'binders2', 'binders0'), .74, gaps=(1,))
    with put(7.62, 0, 2.05, -90):
        desk(1.5, .66)
        with k.at(-.45, .75, 0): stack(.13, 'form3')
        with k.at(-.05, .75, .03): k.box((0, .06, 0), (.34, .12, .25), 'teal', .008); k.box((0, .125, 0), (.35, .02, .26), 'dark', .004)
        with k.at(.42, .75, .02, 14): tray()
    with put(6.95, 0, 2.15, 80): visitor_chair()
    with put(7.62, 0, 3.25, -90): filing(3, .47, .60, 1.34, 'mustard')
    with put(7.60, 1.34, 3.25): carton('form3', .34, .24, .30)
    for z, n, w, h in ((5.20, 'still_life', .42, .585), (2.70, 'landscape', .62, .41)):
        with put(0, 1.72, z, 90): framed(n, w, h)
    for y, n in ((1.72, 'no_smoking'), (1.44, 'no_phone')):
        with put(3.70, y, 3.111): k.box((0, 0, .002), (.25, .25, .004), 'white', .001); k.card(n, (0, 0, .005), (.24, .24))
    with put(3.911, .32, 2.95, 90): socket()
    with put(W, 1.25, 5.42, -90): switch()
    with put(W, 1.55, 4.55, -90): pinned('calendar', .46)
    with put(2.2, 1.6, D, 180): framed('org_chart', .95, .675)
    with put(.75, 0, 7.62, 0): tall_plant('ivory', 1.5)
    with put(5.6, 0, D - .30, 180): filing(3, .47, .58, 1.34, 'mustard')
    with put(5.09, 0, D - .30, 180): filing(3, .47, .58, 1.34, 'mustard')
    with put(4.2, 0, D - .24, 180): shelf_of(('binders0', 'binders2'), 1.0, 1.15, .36, 3, 'laminate')


FRONT = (5.35, 0, 5.75, 180)                                          # the desk next to the entrance, the person sits with the back to us


def front_desk():
    with put(*FRONT):
        desk(1.95, .86, drawers=1)
        with k.at(.62, .75, .06, 150): phone()
        with k.at(.40, .75, -.02): k.box((0, .012, 0), (.06, .024, .09), 'red', .003, yaw=24)
        with k.at(.52, .75, .30, 190): k.push((0, 0, 0), [(-.05, 0), (.05, 0), (0, .12)], .22, 'white', (90, 0, 0), 5); k.card('calendar', (0, .062, .032), (.20, .115), (0, -22, 0))
        with k.at(.06, .75, .17, 176): printer()
        with k.at(.20, .75, -.24, 192): k.box((0, .004, 0), (.22, .008, .29), 'paper', .001); k.card('magazine', (0, .0085, 0), (.218, .288), (0, -90, 0))
        with k.at(.0, .75, -.15): cup('white')
        with k.at(-.22, .75, -.10): pens()
        with k.at(-.33, .75, .14, 180): lamp_goose()
        with k.at(-.33, .75, -.12, 200): k.card('note_call', (0, .003, 0), (.09, .09), (0, -90, 0))
        with k.at(-.36, .75, -.31, 186): keyboard()
        with k.at(-.58, .75, .10, 184): tray()
        with k.at(-.76, .75, -.02, 146): crt()
    with put(5.15, 0, 6.62, 170): task_chair()
    with put(5.05, 0, 4.85, 5): visitor_chair()


def producers():
    """Everything here is bigger, only the chair for a visitor is lower."""
    with put(9.95, 0, 1.35):
        desk(1.9, .90, .77, 'cabinet', 'cabinet', 1, 'umber')
        with k.at(-.70, .77, .10, 30): phone('red')
        with k.at(-.45, .77, .12, 40): phone('ivory')
        with k.at(.12, .77, .0): k.box((0, .003, 0), (.62, .006, .42), 'wine', .002); k.card('form3', (0, .008, 0), (.21, .297), (184, -90, 0))
        with k.at(.62, .77, .12, 180): lamp_goose('brass+', 'green+', 'cabinet')
        with k.at(.42, .77, .28): pens('umber')
        with k.at(-.12, .77, .33): k.box((0, .03, 0), (.24, .06, .05), 'cabinet', .004); k.card('door_producers', (0, .03, .0265), (.22, .055))
    with put(9.95, 0, .72):
        k.lathe((0, .06, 0), [(.035, 0), (.030, .34)], 'black+', 12); [k.box((x / 2, .06, z / 2), (.05, .035, .30), 'black+', .008, 'z', yaw=a) for x, z, a in around(5, .29)]; k.cushion((0, .48, .02), (.58, .15, .54), 'leather', .06, .02, .003, 5); k.cushion((0, .92, -.24), (.58, .78, .14), 'leather', .065, .025, .003, 6, (0, -8, 0)); [k.cushion((s * .31, .66, .0), (.09, .07, .44), 'leather', .033, .004, .002, 3) for s in (-1, 1)]; k.solid((0, .5, 0), (.6, 1, .6))
    with put(9.7, -.10, 2.55, 184): visitor_chair('cloth_blue')
    with put(X1 - .22, 0, 1.2, -90): shelf_of(('binders1', 'binders0', 'binders2'), 1.3)
    with put(X1 - .30, 0, 2.55, -90): k.box((0, .42, 0), (.58, .84, .54), 'grey', .012); k.box((0, .42, .275), (.50, .76, .02), 'grey+', .008); k.lathe((.12, .48, .285), [(.055, 0), (.055, .018), (.02, .022), (.02, .04), (0, .042)], 'chrome+', 20, (0, 90, 0)); k.tube([(-.10, .42, .29), (-.10, .42, .335), (-.10, .32, .335)], .012, 'chrome+', 8); k.solid((0, .42, 0), (.58, .84, .54))
    with put(X1 - .30, .84, 2.55, -90): plant(1, 'clay', 1.6)
    with put(8.48, 0, .42): tall_plant('ivory', 1.45)
    with put(X0, 1.62, 1.6, 90): framed('landscape', .9, .6, .04, 'cabinet')
    with put(X0, 1.62, 2.9, 90): framed('org_chart', .62, .44, .03, 'cabinet')
    with put(X1, 1.95, 3.45, -90): clock(.15)
    with put(X0 + .30, 0, 3.0, 90): k.box((0, .30, 0), (.9, .60, .42), 'cabinet', .008, 'x'); k.solid((0, .3, 0), (.9, .6, .42))
    with put(X0 + .30, .60, 3.0, 90): cup('white'); k.lathe((.22, 0, .02), [(0, 0), (.05, 0), (.055, .16), (.018, .22), (.018, .27), (.022, .27), (0, .275)], 'bottle+', 16)
    with put(X1, 1.25, 4.1, -90): switch()


walls(); reception(); open_office(); front_desk(); producers()
LAMP = (1, .92, .78); STREET = (1, .56, .24)
finish({'day': (6.0, [('SKY', (.74, .84, 1.0), 13), ('SUN', (0, 0, 0), (1, .80, .56), 70, .008, (1, -.56, -.36))]),
        'lamps': (3.0, [('AREA', (x, HIGH - .02, z), LAMP, 24, .55) for x in (1.5, 3.9, 6.3) for z in (1.5, 3.9, 6.3)] + [('AREA', (9.9, HIGH - .02, z), LAMP, 22, .55) for z in (2.1, 6.3)]),
        'desk': (3.0, [('POINT', (FRONT[0] + .33, .75 + .38, FRONT[2] - .14 + .13), (1, .72, .42), 11, .03), ('POINT', (9.95 + .62, .77 + .38, 1.35 + .12 - .13), (1, .70, .40), 11, .03)]),
        'night': (.5, [('SKY', (.16, .22, .42), .12), *[('SPOT', (-9.0, -4.5, z + 1.6), STREET, 3000, .3, (0, 2.0, z)) for z in WINDOWS], ('SPOT', (9.0, -4.5, -9.0), STREET, 2400, .3, (9.9, 2.0, 0))])},
       [((0, LOW + TALL / 2, z), (1, 0, 0), WIDE, TALL) for z in WINDOWS] + [((X0 + 1.8, LOW + TALL / 2, 0), (0, 0, 1), 1.6, TALL)], ground=(-.3, -.3, X1 + .3, D + .3))
