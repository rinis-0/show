"""The study of Orlov, as Anton imagines it: he has never been there. Dark wood, an armchair, one television.
Usage: Blender -b --factory-startup --python-exit-code 1 --python study.py -- ../../../game/assets study.blend
The picture on the screen of the television belongs to the game.
"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
from base import *
from things import *

HIGH = 2.7; W, D = 4.6, 5.2
CHAIR = (2.35, 2.55); TV = (2.35, .46)


def walls():
    floor(0, 0, W, D, 'floor_planks'); ceiling(0, 0, W, D, HIGH, 'whitewash')
    room([(0, 0), (W, 0), (W, D), (0, D)], 'wallpaper', HIGH, lower=('cabinet', 1.15))
    for a, b_, yaw in (((0, 0), W, 0), ((W, 0), D, -90), ((W, D), W, 180), ((0, D), D, 90)):
        with put(a[0], 0, a[1], yaw): k.box((b_ / 2, 1.16, .016), (b_, .04, .032), 'pine', .006, 'x')
    k.sheet([(.9, .006, 3.9), (3.8, .006, 3.9), (3.8, .006, 1.1), (.9, .006, 1.1)], 'carpet_dark')
    with put(3.55, 0, D, 180): door('cabinet')
    with put(1.45, 0, D, 180): door('cabinet')


def armchair():
    """High back to the door: the first thing to be seen of him is his head over it."""
    with put(*(CHAIR[0], 0, CHAIR[1]), 180):
        k.cushion((0, .27, .02), (.62, .30, .62), 'leather', .06, .010, .004, 5); k.cushion((0, .43, .05), (.56, .13, .56), 'leather', .05, .02, .004, 5)
        k.cushion((0, .74, -.27), (.66, .72, .17), 'leather', .07, .02, .005, 6, (0, -9, 0))
        for s in (-1, 1):
            k.cushion((s * .36, .42, .02), (.15, .44, .66), 'leather', .06, .012, .004, 5)
            for z in (-.24, .28): k.box((s * .30, .06, z), (.05, .12, .05), 'cabinet', .006)
        k.solid((0, .42, -.02), (.86, .84, .72))


def television():
    with put(TV[0], 0, TV[1]):
        k.box((0, .26, 0), (1.05, .52, .52), 'cabinet', .008, 'x'); k.box((0, .26, .262), (.98, .44, .012), 'pine', .004, 'x'); k.solid((0, .5, 0), (1.05, 1.0, .52))
        with k.at(0, .52, .02): crt(None, .52, 'umber', stand=False)
        with k.at(.42, .52, .06, 20): stack(.05, 'hand2')


def desk_with_papers():
    with put(.62, 0, 2.55, 90):
        desk(1.60, .78, top='cabinet', panel='cabinet', drawers=1, side='cabinet')
        with k.at(.55, .75, -.12, 160): lamp_goose('brass+', 'green+', 'lamp')
        with k.at(-.05, .75, .10, 176): k.card('hand0', (0, .003, 0), (.21, .30), (6, -90, 0)); k.card('hand1', (.24, .005, .03), (.21, .30), (-9, -90, 0)); k.card('hand2', (-.25, .004, .02), (.21, .30), (12, -90, 0))
        with k.at(-.58, .75, .0, 170): stack(.16, 'hand1')
        with k.at(.30, .75, .26): pens('brown')
        with k.at(-.30, .75, -.24): cup('ivory')


def room_things():
    for z in (1.15, 2.45, 3.75):
        with put(W - .20, 0, z, -90): shelf_of(('books0', 'books1', 'books2') if z < 2 else ('books2', 'books0', 'books1'), 1.26, 2.25, .34, 6, 'cabinet', gaps=(3,) if z > 3 else ())
    with put(.95, 1.72, 0): framed('landscape', .74, .49, .04, 'brass')
    with put(3.75, 1.75, 0): framed('thanks', .46, .32)
    with put(0, 1.75, 1.35, 90): framed('still_life', .42, .585, .04, 'cabinet')
    with put(0, 1.78, 2.55, 90): framed('page0', .36, .50)
    with put(0, 1.80, 3.75, 90): clock(.17)
    with put(3.35, 0, 1.75, 12):
        k.lathe((0, 0, 0), [(0, .0), (.14, .0), (.145, .018), (.03, .04), (.012, .05)], 'brass+', 22); k.tube([(0, .03, 0), (0, 1.42, 0)], .010, 'brass+', 8); k.lathe((0, 1.36, 0), [(.19, 0), (.115, .24)], 'shade', 26); k.lathe((0, 1.36, 0), [(.186, .001), (.112, .238)], 'shade', 26, flip=True); k.lathe((0, 1.44, 0), [(0, 0), (.03, .02), (.03, .05), (0, .08)], 'bulb_lamp', 12); k.solid((0, .7, 0), (.2, 1.4, .2))
    with put(1.45, 0, 2.05, 8): k.lathe((0, 0, 0), [(0, 0), (.13, 0), (.14, .02), (.03, .04), (.025, .50), (.0, .50)], 'cabinet', 18); k.lathe((0, .50, 0), [(0, 0), (.21, 0), (.215, .012), (.21, .024), (0, .024)], 'cabinet', 26); k.solid((0, .27, 0), (.4, .54, .4))
    with put(1.40, .525, 2.02): cup('ivory')
    with put(.45, 0, 4.70, 160): carton(None, .50, .34, .40, True)
    with put(.40, 0, .45): tall_plant('clay', 1.2)


walls(); armchair(); television(); desk_with_papers(); room_things()
WARM = (1, .66, .34); COLD = (.50, .62, 1)
finish({'lamp': (3.0, [('POINT', (3.35, 1.50, 1.75), WARM, 24, .04), ('POINT', (.62 - .02 + .13, .75 + .38, 2.55 - .55 + .02), WARM, 9, .03)]),
        'tv': (1.5, [('POINT', (TV[0], .80, TV[1] + .34), COLD, 9, .16)]),
        'night': (.5, [('SKY', (.16, .22, .42), .10), ('POINT', (2.3, 2.45, 2.6), (.5, .6, .9), 2.2, .3)])},
       thin={'shade': (.42, .31, .19)}, ground=(-.3, -.3, W + .3, D + .3), size=1024)
