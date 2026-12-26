"""The town newspaper: one room with two desks, and behind it the archive with the volumes of all years.
Usage: Blender -b --factory-startup --python-exit-code 1 --python newspaper.py -- ../../../game/assets newspaper.blend
A small poor office, but the warmest place of the town: plants, a kettle, a lamp on the desk of Nina.
"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
from base import *
from things import *

HIGH = 2.65; W, D = 5.4, 5.6; X0, X1, CUT = 5.54, 8.6, 4.2; TO_ARCHIVE = (1.6, 2.5); WINDOWS = (1.35, 3.75); LOW, TALL, WIDE = .90, 1.40, 1.5


def walls():
    floor(0, 0, W, D, 'floor_planks'); ceiling(0, 0, W, D, HIGH, 'whitewash'); floor(X0, 0, X1, CUT, 'carpet_dark'); ceiling(X0, 0, X1, CUT, HIGH, 'whitewash')
    room([(0, 0), (W, 0), (W, D), (0, D)], 'office_wall', HIGH, {1: [(*TO_ARCHIVE, 0, 2.06)], 3: [(D - z - WIDE / 2, D - z + WIDE / 2, LOW, LOW + TALL) for z in WINDOWS]}, lower=('pine_panel', .86))
    room([(X0, 0), (X1, 0), (X1, CUT), (X0, CUT)], 'plaster_warm', HIGH, {3: [(CUT - TO_ARCHIVE[1], CUT - TO_ARCHIVE[0], 0, 2.06)]})
    a, b_ = TO_ARCHIVE; doorway(W, a, X0, b_, 2.06, 'office_wall', 'floor_planks')
    for x, yaw in ((W, -90), (X0, 90)):
        with put(x, 0, (a + b_) / 2, yaw): frame(.9, 2.06, 'cabinet')
    with put(X0 + .02, 0, a + .02, 0): k.box((.43, 1.02, 0), (.86, 2.03, .036), 'cabinet', .004); k.card('door_archive', (.43, 1.62, .0195), (.30, .09)); k.tube([(.80, 1.03, .018), (.80, 1.03, .06), (.68, 1.03, .065)], .009, 'steel+', 8, 1); k.solid((.43, 1, 0), (.86, 2, .06))
    with put(3.6, 0, D, 180): door('cabinet', plate='door_paper')
    for z in WINDOWS:
        with put(0, 0, z, 90): window(WIDE, TALL, LOW, 2)
    for z in (1.6, 4.0): panel_light(2.7, z, HIGH)
    k.lathe((7.0, HIGH, 2.2), [(.03, 0), (.03, -.03), (.006, -.03), (.006, -.42), (.17, -.56), (.165, -.56), (.0, -.44)], 'green+', 24, flip=True)
    for x, z, yaw in ((W, 2.75, -90), (X0, 2.75, 90)):
        with put(x, 1.25, z, yaw): switch()
    with put(3.05, 1.25, D, 180): switch()


def desk_of_nina():
    """At the window, the front of it looks into the room."""
    with put(1.35, 0, 1.30, 0):
        desk(1.55, .78, drawers=-1)
        with k.at(-.50, .75, .10, 168): crt('sheet_screen', .34)
        with k.at(-.48, .75, -.22, 180): keyboard()
        with k.at(.08, .75, .12, 186): sheets('page1', 'form2', spread=.06)
        with k.at(.18, .75, -.18, 184): k.card('crossed', (0, .004, 0), (.21, .30), (0, -90, 0))
        with k.at(.42, .75, .20, 160): phone('red')
        with k.at(.62, .75, -.10, 190): lamp_goose('brass+', 'green+', 'desk')
        with k.at(.36, .75, -.04): cup('yellow')
        with k.at(-.10, .75, .28): pens('wine')
        with k.at(.52, .75, -.26, 172): k.card('note_nina', (0, .003, 0), (.09, .09), (0, -90, 0))
    with put(1.30, 0, .62, 4): task_chair('cloth_blue')
    with put(1.55, 0, 2.15, 186): visitor_chair('cloth_blue')
    with put(.28, .0, 2.42): tall_plant('clay', 1.4)
    with put(.10, .945, 1.10): plant(0, 'ivory', .9)
    with put(.10, .945, 1.62): plant(2, 'clay', .9)
    with put(.62, 0, .32): bin_()


def desk_of_editor():
    """The other desk belongs to somebody who has always just left."""
    with put(4.35, 0, .62, 0):
        desk(1.35, .70, drawers=1)
        with k.at(-.35, .75, .08): stack(.16, 'page0')
        with k.at(.10, .75, .06, 8): tray()
        with k.at(.46, .75, .02, 180): k.card('note_editor', (0, .003, 0), (.10, .10), (0, -90, 0))
        with k.at(.42, .75, .20): cup('white')
    with put(4.35, 0, 1.24, 176): task_chair('black')


def room_things():
    with put(W, 1.55, 3.45, -90): framed('page2', .42, .588)
    with put(W, 1.55, 4.05, -90): framed('page0', .42, .588)
    with put(W - .24, 0, 4.75, -90): shelf_of(('binders0',), 1.2, 1.9, .36, 4, 'cabinet', gaps=(1,))
    with put(2.55, 1.62, 0): framed('notice_price', .74, .51)
    with put(1.35, 1.95, 0): clock(.15)
    with put(3.45, 1.55, 0): pinned('calendar', .44)
    with put(1.25, 0, D - .30, 180): k.box((0, .40, 0), (1.3, .80, .50), 'laminate', .008, 'x'); k.solid((0, .4, 0), (1.3, .8, .5))
    with put(1.25, .80, D - .30, 180):
        with k.at(-.42, 0, .0, 14): k.lathe((0, 0, 0), [(0, .003), (.075, 0), (.085, .05), (.078, .13), (.045, .165), (.015, .175), (.018, .19), (0, .197)], 'enamel+', 22); k.tube([(.07, .07, 0), (.12, .10, 0), (.145, .145, 0)], .012, 'enamel+', 8, 1); k.tube([(-.05, .15, 0), (-.05, .23, 0), (.05, .23, 0), (.05, .15, 0)], .007, 'black+', 8, 1)
        with k.at(-.16, 0, .06): cup('teal')
        with k.at(-.04, 0, -.05, 40): cup('wine')
        with k.at(.36, 0, 0, 6): radio_set()
    with put(1.25, 1.62, D, 180): framed('still_life', .40, .557)
    with put(4.75, 0, D - .42, 200): carton('box0', .46, .32, .38, True)
    with put(2.35, 0, D - .28): bin_('grey')


def archive():
    """Shelves up to the ceiling. A table with a lamp, where the volumes are compared page by page."""
    for i, x in enumerate((6.18, 7.36)):
        with put(x + .62, 0, .22): shelf_of(('volumes0', 'volumes1', 'volumes2') if i else ('volumes2', 'volumes0', 'volumes1'), 1.14, 2.2, .40, 5, 'pine', gaps=(4,) if i else ())
    with put(X1 - .22, 0, 2.05, -90): shelf_of(('volumes1', 'volumes2', 'volumes0'), 1.8, 2.2, .40, 5, 'pine', gaps=(2,))
    with put(6.75, 0, CUT - .22, 180): shelf_of(('volumes0', 'volumes2'), 1.3, 2.2, .40, 5, 'pine')
    with put(6.55, 0, 2.55):
        desk(1.30, .72, drawers=0)
        with k.at(-.30, .75, -.04, 4): k.box((0, .02, 0), (.46, .04, .34), 'folder', .004); k.card('page1', (-.105, .0415, 0), (.205, .287), (0, -90, 0)); k.card('page0', (.105, .0415, 0), (.205, .287), (0, -90, 0))
        with k.at(.34, .75, .0, -8): stack(.10, 'page2')
        with k.at(.50, .75, -.24, 20): lamp_goose('brass+', 'green+', 'desk')
    with put(6.45, 0, 3.12, 176): visitor_chair('cloth_blue')
    with put(8.05, 0, 3.55, -90): carton('box0', .50, .36, .40)
    with put(8.03, .36, 3.52, -98): carton('box0', .42, .26, .34)
    with put(X0, 1.62, 3.35, 90): framed('net_map', .56, .40)


walls(); desk_of_nina(); desk_of_editor(); room_things(); archive()
LAMP = (1, .90, .74); WARM = (1, .70, .40); STREET = (1, .56, .24)
finish({'day': (6.0, [('SKY', (.76, .84, 1.0), 13), ('SUN', (0, 0, 0), (1, .80, .56), 70, .008, (1, -.52, .22))]),
        'lamps': (3.0, [('AREA', (2.7, HIGH - .02, z), LAMP, 24, .55) for z in (1.6, 4.0)] + [('POINT', (7.0, HIGH - .60, 2.2), LAMP, 30, .05)]),
        'desk': (3.0, [('POINT', (1.35 + .62 - .02, .75 + .38, 1.30 - .10 - .13), WARM, 11, .03), ('POINT', (6.55 + .46, .75 + .38, 2.55 - .13), WARM, 11, .03)]),
        'night': (.5, [('SKY', (.16, .22, .42), .12), *[('SPOT', (-9.0, -4.0, z + 1.6), STREET, 3000, .3, (0, 2.0, z)) for z in WINDOWS]])},
       [((0, LOW + TALL / 2, z), (1, 0, 0), WIDE, TALL) for z in WINDOWS], ground=(-.3, -.3, X1 + .3, D + .3))
