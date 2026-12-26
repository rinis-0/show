"""The office of the lawyer: one small room, a desk between two people and many binders of other people's trouble.
Usage: Blender -b --factory-startup --python-exit-code 1 --python lawyer.py -- ../../../game/assets lawyer.blend
"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
from base import *
from things import *

HIGH = 2.6; W, D = 4.4, 4.6; WINDOW = 1.75; LOW, TALL, WIDE = .92, 1.35, 1.5


def walls():
    floor(0, 0, W, D, 'floor_planks'); ceiling(0, 0, W, D, HIGH, 'whitewash')
    room([(0, 0), (W, 0), (W, D), (0, D)], 'office_wall', HIGH, {3: [(D - WINDOW - WIDE / 2, D - WINDOW + WIDE / 2, LOW, LOW + TALL)]}, lower=('pine_panel', .92))
    with put(0, 0, WINDOW, 90): window(WIDE, TALL, LOW, 2)
    with put(3.45, 0, D, 180): door('cabinet', plate='door_lawyer')
    with put(2.80, 1.25, D, 180): switch()
    panel_light(2.2, 2.4, HIGH)


def desk_of_lawyer():
    """He sits with his back to the binders, the front of the desk looks to the door."""
    with put(2.05, 0, 1.45, 0):
        desk(1.70, .82, top='cabinet', panel='pine_panel', drawers=1, side='cabinet')
        with k.at(-.62, .75, .02, 170): phone('black')
        with k.at(.64, .75, -.20, 186): lamp_goose('brass+', 'green+', 'desk')
        with k.at(.60, .75, .18, 6): stack(.10, 'form2')
        with k.at(-.34, .75, -.24, 4): tray()
        with k.at(.36, .75, .28): cup('white')
        with k.at(-.62, .75, .30): pens('wine')
    with put(2.05, 0, .62, 2): task_chair('black', True)
    with put(1.65, 0, 2.38, 172): visitor_chair('wine')
    with put(2.62, 0, 2.44, 194): visitor_chair('wine')


def room_things():
    for i, x in enumerate((1.15, 2.35)):
        with put(x, 0, .20): shelf_of(('binders0', 'binders1', 'binders2') if i else ('binders2', 'binders0', 'binders1'), 1.18, 2.1, .36, 5, 'cabinet', gaps=(4,) if i else (1,))
    with put(3.45, 0, .36): filing(3, color='mustard_dark')
    with put(4.03, 0, .36): filing(3, color='mustard_dark')
    with put(3.45, 1.34, .36, 5): stack(.14, 'form0')
    with put(4.03, 1.34, .36, -6): carton('box1', .42, .26, .34)
    with put(W, 1.62, 1.55, -90): framed('diploma', .30, .43)
    with put(W, 1.62, 2.35, -90): framed('landscape', .62, .41)
    with put(W, 1.60, 3.35, -90): framed('notice_price', .70, .48)
    with put(W - .26, 0, 2.85, -90): k.box((0, .28, 0), (1.10, .56, .46), 'cabinet', .008, 'x'); k.solid((0, .28, 0), (1.10, .56, .46))
    with put(W - .26, .56, 2.62, -86): stack(.05, 'form3')
    with put(W - .26, .56, 3.15, -70): cup('teal')
    with put(W - .32, 0, 3.95, -90): carton('box0', .48, .32, .38)
    with put(W - .32, .32, 3.93, -98): carton('box0', .42, .26, .34)
    with put(2.05, 1.98, D, 180): clock(.15)
    with put(1.45, 1.55, D, 180): pinned('calendar', .42)
    with put(.45, 0, D - .42): tall_plant('clay', 1.35)
    with put(.10, .955, 1.45): plant(2, 'clay', .9)
    with put(3.05, 0, .92): bin_('grey')
    with put(0, 1.62, 3.55, 90): [k.box((i * .16 - .24, 0, .02), (.03, .03, .05), 'brass+', .004) for i in range(4)]; k.box((0, 0, .006), (.66, .07, .012), 'cabinet', .003, 'x'); k.cushion((-.08, -.42, .08), (.40, .84, .10), 'grey', .05, .02, .02, 5)


walls(); desk_of_lawyer(); room_things()
LAMP = (1, .90, .74); WARM = (1, .70, .40); STREET = (1, .56, .24)
finish({'day': (6.0, [('SKY', (.72, .82, 1.0), 9)]),
        'lamps': (3.0, [('AREA', (2.2, HIGH - .02, 2.4), LAMP, 30, .55)]),
        'desk': (3.0, [('POINT', (2.05 + .64 - .02, .75 + .38, 1.45 - .20 - .13), WARM, 13, .03)]),
        'night': (.5, [('SKY', (.16, .22, .42), .12), ('SPOT', (-9.0, -4.0, WINDOW + 1.6), STREET, 3000, .3, (0, 2.0, WINDOW))])},
       [((0, LOW + TALL / 2, WINDOW), (1, 0, 0), WIDE, TALL)], ground=(-.3, -.3, W + .3, D + .3), size=1024)
