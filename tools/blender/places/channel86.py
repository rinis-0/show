"""Channel 86: the control room and the small hall in front of it.
Usage: Blender -b --factory-startup --python-exit-code 1 --python channel86.py -- ../../../game/assets channel86.blend
The reference: a control room of the eighties, a column of big monitors, racks full of machines, a desk with papers, darkness behind it.
"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
from base import *
from things import *

HIGH = 2.65; W, D = 6.4, 5.0; Z0, Z1 = 5.14, 8.4; GLASS = (1.3, 3.3, 1.05, 2.0); DOOR = (4.7, 5.6)
SCREEN = .66                                                          # the front of the racks


def walls():
    floor(0, 0, W, D, 'carpet_dark'); floor(0, Z0, W, Z1, 'floor_planks'); [ceiling(0, a, W, b, HIGH, 'ceiling_tiles') for a, b in ((0, D), (Z0, Z1))]
    room([(0, 0), (W, 0), (W, D), (0, D)], 'office_wall', HIGH, {2: [(W - DOOR[1], W - DOOR[0], 0, 2.08), (W - GLASS[1], W - GLASS[0], *GLASS[2:])]})
    room([(0, Z0), (W, Z0), (W, Z1), (0, Z1)], 'office_wall', HIGH, {0: [(*DOOR, 0, 2.08), GLASS]}, lower=('laminate', .95)); [board(a, b, 'cabinet', .93, .05, q, .02) for a, b, q in (((0, Z0), (W, Z0), [DOOR]), ((W, Z0), (W, Z1), [(1.75, 2.75)]), ((W, Z1), (0, Z1), []), ((0, Z1), (0, Z0), [(.55, 1.55)]))]
    doorway(DOOR[0], D, DOOR[1], Z0, 2.08, 'cabinet', 'floor_planks')
    for z, yaw in ((D, 180), (Z0, 0)):
        with put(sum(DOOR) / 2, 0, z, yaw): frame(.9, 2.08, 'cabinet')
    a, b, c, d = GLASS                                                # the window of the control room
    for x, s in ((a, 1), (b, -1)): k.sheet([(x, c, Z0), (x, c, D), (x, d, D), (x, d, Z0)][::s], 'cabinet'); k.box((x + s * .02, (c + d) / 2, 5.07), (.04, d - c, .07), 'cabinet', .004)
    k.sheet([(a, c, Z0), (b, c, Z0), (b, c, D), (a, c, D)], 'cabinet'); k.sheet([(a, d, D), (b, d, D), (b, d, Z0), (a, d, Z0)], 'cabinet')
    with k.named('Glass'): k.sheet([(a, c, 5.07), (b, c, 5.07), (b, d, 5.07), (a, d, 5.07)], 'glass')
    for z, s in ((Z0 + .01, 1), (D - .01, -1)): [k.box(((a + b) / 2, y, z), (b - a + .14, .07, .02), 'cabinet', .004, 'x') for y in (c - .035, d + .035)]; [k.box((x, (c + d) / 2, z), (.07, d - c, .02), 'cabinet', .004) for x in (a - .035, b + .035)]
    with put(DOOR[1] - .02, 0, Z0 + .02, 0):                            # the door stands open
        with k.at(0, 0, 0, -84): k.box((.43, 1.02, 0), (.86, 2.03, .05), 'cabinet', .005); k.card('door_control', (.43, 1.62, .0265), (.40, .10)); k.card('door_control', (.43, 1.62, -.0265), (.40, .10), (180, 0, 0)); [k.tube([(.80, 1.03, s * .025), (.80, 1.03, s * .07), (.68, 1.03, s * .072)], .009, 'steel+', 8, 1) for s in (-1, 1)]
    k.solid((DOOR[1], 1, Z0 + .45), (.06, 2, .86))
    for x, z in ((1.5, 3.3), (3.9, 3.3), (3.9, 1.5)): panel_light(x, z, HIGH, 'panel')
    for x in (1.5, 4.5): panel_light(x, 6.9, HIGH, 'hall')
    with put(sum(DOOR) / 2, 2.32, Z0): k.box((0, 0, .04), (.34, .14, .08), 'dark', .008, 'x'); k.box((0, 0, .083), (.30, .10, .008), 'bulb_air', .003)


def big_monitor(y, picture):
    """A studio monitor in the rack. The screen without a picture belongs to the scene of the game."""
    w, h = .60, .50; k.box((0, y, -.24), (w, h, .40), 'dark', .004, skip='+z')
    for s in (-1, 1): k.box((s * (w / 2 - .035), y, 0), (.07, h, .05), 'rack', .012); k.box((0, y + s * (h / 2 - .030), 0), (w, .060, .05), 'rack', .012, 'x'); k.box((s * (.225), y, -.014), (.045, .40, .04), 'black', .012); k.box((0, y + s * .18, -.014), (.46, .04, .04), 'black', .012, 'x')
    if picture: k.card(picture, (0, y, -.016), (.415, .325), material='prints_screen', bend=-.012)
    k.box((.0, y - h / 2 + .027, .028), (.30, .012, .006), 'black', .001); [k.box((-.12 + i * .03, y - h / 2 + .027, .032), (.012, .008, .004), 'led_red' if i == 1 else 'steel', .0) for i in range(8)]; k.box((0, y + h / 2 - .012, .027), (.10, .028, .003), 'yellow', .0)


def bay(x, w, high=2.16):
    """The metal frame of one rack."""
    for s in (-1, 1): k.box((x + s * (w / 2 - .018), high / 2, SCREEN - .02), (.036, high, .05), 'rack_light', .004); [k.box((x + s * (w / 2 - .018), y, SCREEN + .0065), (.010, .016, .003), 'dark', 0) for y in np.arange(.12, high - .05, .17)]
    k.box((x, high / 2, .32), (w - .004, high, .60), 'rack', .004, skip='+z'); k.box((x, high - .03, SCREEN - .02), (w - .07, .06, .05), 'rack_light', .004, 'x'); k.box((x, .05, SCREEN - .02), (w - .07, .10, .05), 'rack_light', .004, 'x')


def machines(x, names, top=2.09):
    """Fronts from the top to the bottom. A tuple is a row of small screens."""
    y = top
    for n in names:
        if isinstance(n, tuple):
            h = .165 if len(n) == 3 else .215; s = .47 / len(n); k.box((x, y - h / 2, SCREEN - .16), (.48, h - .004, .30), 'dark' if len(n) == 2 else 'rack_edge', .003)
            for i, p in enumerate(n):
                u = x - .235 + s * (i + .5); k.box((u, y - h / 2, SCREEN - .005), (s - .008, h - .014, .03), 'black' if len(n) == 2 else 'rack', .008); k.card(p, (u, y - h / 2 + .004, SCREEN + .0125), (s - .040, h - .055), material='prints_small', bend=-.004)
        else: q = PRINTS['rack_' + n]; h = .48 * q[3] / q[2]; k.box((x, y - h / 2, SCREEN - .16), (.48, h - .004, .30), 'rack', .003); k.card('rack_' + n, (x, y - h / 2, SCREEN - .008), (.478, h - .006)); n in ('audio', 'tuner') and [k.lathe((x + .08 + i * .055, y - h * .5, SCREEN - .008), [(.012, 0), (.010, .014), (0, .015)], 'black+', 10, (0, 90, 0)) for i in range(3) if n == 'tuner']
        y -= h + .006
    return y


def racks():
    bay(.84, .68, 2.22)
    for i, p in enumerate(('screen_studio', 'screen_card', None, 'screen_snow')):
        with k.at(.84, 0, SCREEN): big_monitor(.36 + i * .515, p)
    x = 1.47
    for names in (('tuner', 'vtr', 'vtr', ('screen_bars', 'screen_studio', 'screen_weather'), 'router', 'meters', 'buttons', 'buttons', 'blank', 'vent', 'patch', 'audio', 'vent', 'blank'),
                  ('blank', 'vent', ('screen_snow', 'screen_card'), 'audio', 'patch', 'patch', ('screen_fish', 'screen_bars', 'screen_studio'), 'buttons', 'blank', 'router', 'vtr', 'vent', 'blank'),
                  ('vent', 'blank', ('screen_weather', 'screen_scope'), 'tuner', ('screen_scope', 'screen_fish', 'screen_card'), 'buttons', 'meters', 'blank', 'router', 'vtr', 'vtr', 'patch', 'vent'),
                  ('meters', 'router', ('screen_card', 'screen_fish'), 'buttons', 'patch', 'router', 'tuner', 'vtr', 'blank', 'vent', 'vtr', 'audio', 'blank')):
        bay(x, .56); machines(x, names); x += .565
    k.solid((1.96, 1.1, .34), (2.95, 2.2, .68))
    # Boxes on top, the clock between them.
    for i, (u, w, h) in enumerate(((1.40, .46, .26), (2.55, .42, .22), (3.05, .40, .20))):
        with put(u, 2.16, .40, (3, -4, 5)[i]): k.box((0, h / 2, 0), (w, h, .3), 'laminate', .006); k.box((0, h / 2, .152), (w - .05, h - .05, .004), 'umber', 0)
    with put(2.02, 2.38, .56): clock(.19)
    for i in range(7): u = 1.3 + i * .33; k.tube([(u, 2.2, .1), (u + .05, 2.42, .16 + .02 * i), (u + .10, 2.66, .12)], .010, ('black', 'wire_blue', 'black', 'grey', 'wire_red', 'black', 'grey')[i], 6, 1)
    # Papers and yellow notes: the real instruction of this room.
    for n, u, y, w, r in (('note0', 1.36, .93, .10, 3), ('note2', 1.62, .86, .09, -5), ('note1', 1.79, 1.42, .09, 6), ('form1', 2.33, 1.02, .16, -3), ('form2', 2.95, 1.15, .15, 4), ('note1', 2.36, 1.28, .08, -8), ('schedule', 2.83, .92, .20, 2)):
        with put(u, y, SCREEN + .012): pinned(n, w, r)
    with put(1.72, 1.02, SCREEN + .02): k.box((0, .10, 0), (.06, .24, .05), 'ivory+', .015); [k.box((0, .10 + s * .10, .025), (.066, .06, .05), 'ivory+', .018) for s in (-1, 1)]; k.tube([(.0 + .03 * np.sin(t * 1.3), -.02 - t * .0105, .03 + .012 * np.cos(t * 6)) for t in np.linspace(0, 26, 150)], .0035, 'ivory', 5)


def desk_of_operator():
    with put(2.62, 0, 1.12, 180):
        desk(2.0, .78, .74, 'laminate', 'dark', 0, 'dark')
        with k.at(.72, .74, -.14, 172): stack(.035, 'form0'); k.card('screen_card', (0, .038, 0), (.20, .15), (6, -90, 0))
        with k.at(.42, .74, .02): cup('yellow')
        with k.at(.10, .74, .14, 180): k.push((0, 0, 0), [(-.20, 0), (.16, 0), (.16, .13), (.02, .15), (-.20, .045)], .44, 'plastic', (90, 0, 0), 25, swell=.01); k.card('keyboard', (0, .086, .088), (.36, .12), (0, -58, 0)); k.card('screen_text', (0, .146, -.06), (.30, .14), (0, -80, 0), 'prints_small')
        with k.at(-.22, .74, -.14, 168): sheets('form2', 'form3', 'form1', spread=.05)
        with k.at(-.62, .74, -.06, 178): k.box((0, .012, 0), (.44, .022, .31), 'wine', .004); k.box((0, .025, 0), (.42, .006, .29), 'paper', .002); k.card('form1', (-.105, .0285, 0), (.20, .28), (0, -90, 0)); k.card('schedule', (.105, .0285, 0), (.20, .18), (0, -90, 0))      # the journal
        with k.at(-.84, .74, .22, 200): lamp_goose('orange+', 'orange+')
    with put(2.50, 0, 1.95, 186): task_chair('leather', True)
    with put(2.56, 0, 2.16, 8): k.cushion((0, .84, -.02), (.50, .42, .10), 'navy', .04, .01, .012, 6); k.cushion((0, .52, .02), (.46, .30, .05), 'navy', .024, .01, .012, 6)      # a jacket on the back
    with put(3.95, 0, 1.0): bin_('grey')


def shelving(w, names, h=2.1, d=.42, rows=5):
    """Metal shelves with tapes."""
    for sx in (-1, 1):
        for sz in (-1, 1): k.box((sx * (w / 2 - .015), h / 2, sz * (d / 2 - .015)), (.03, h, .03), 'dark+', .003)
    step = (h - .12) / (rows - 1)
    for i in range(rows):
        y = .08 + i * step; k.box((0, y, 0), (w, .025, d), 'grey', .003, 'x')
        if i < rows - 1:
            n = names[i % len(names)]
            if n is None: k.box((-.1, y + .10, 0), (.44, .17, .32), 'rack_edge', .006); k.box((-.1, y + .10, .162), (.40, .02, .004), 'black', 0); continue
            q = PRINTS[n]; tall = .26; wide = min(w - .10, tall * 70 / 26); x = -(w - .08 - wide) / 2 * (1 if i % 2 else -1); k.box((x, y + .0135 + tall / 2, -.02), (wide, tall, .26), 'black', .003); k.card(n, (x, y + .0135 + tall / 2, .1115), (wide, tall))
    k.solid((0, h / 2, 0), (w, h, d))


def back_of_the_room():
    with put(4.55, 0, .24): shelving(1.0, ('tapes0', 'tapes1', None, 'tapes2'))
    with put(5.65, 0, .24): shelving(1.0, ('tapes2', None, 'tapes0', 'tapes1'))
    with put(W - .24, 0, 1.55, -90): shelving(1.1, ('tapes1', 'tapes2', 'tapes0', None))
    with put(W - .40, 0, 3.05, -90):
        desk(1.4, .70, .74, 'laminate', 'dark', 0, 'dark')
        for i, n in enumerate(('vtr', 'vtr')): q = PRINTS['rack_vtr']; k.box((-.28, .74 + .075 + i * .15, -.05), (.48, .145, .40), 'rack', .006); k.card('rack_vtr', (-.28, .815 + i * .15, .1515), (.474, .138))
        with k.at(-.28, 1.045, -.04, 8): crt('screen_bars', .30, 'dark', 'prints_small', False)
        with k.at(.35, .74, .05, 10): stack(.06, 'form2')
        with k.at(.18, .74, .20): cup('teal')
        for i in range(3): k.box((.45, .74 + .10 + i * .03, -.18), (.19, .028, .11), ('black', 'dark', 'black')[i], .003, yaw=i * 7)
    with put(5.35, 0, 3.05, 78): task_chair('black')
    with put(W, 1.75, 4.25, -90): pinned('calendar', .42)
    with put(.10, 0, 3.9, 90): filing(4, .47, .58, 1.5, 'grey')
    with put(.36, 1.5, 3.9, 90): carton(None, .40, .24, .3)
    with put(0, 1.6, 2.6, 90): pinned('schedule', .42)
    with put(.36, 0, 2.95, 84): carton(None, .5, .36, .42, True)
    with put(DOOR[0] - .22, 1.25, D, 180): switch()
    k.tube([(3.55, .012, .7), (3.9, .012, 1.4), (3.7, .012, 2.2), (4.4, .012, 2.8), (5.3, .012, 2.5), (5.7, .012, 2.6)], .009, 'black', 6, 2)
    k.tube([(3.55, .012, .72), (4.0, .012, 1.3), (3.9, .012, 2.3), (4.6, .012, 2.95), (5.7, .012, 2.75)], .007, 'wire_blue', 6, 2)


def hall():
    with put(2.20, 0, 7.05, 180):                                      # the table of the guard, the journal of visitors is open
        desk(1.5, .68, .76, 'laminate', 'laminate', 1, 'dark')
        with k.at(-.1, .76, .0, 180): k.box((0, .012, 0), (.44, .022, .31), 'teal', .004); [k.card('form0', (s * .105, .0245, 0), (.20, .28), (0, -90, 0)) for s in (-1, 1)]
        with k.at(.55, .76, .05, 200): phone('ivory')
        with k.at(-.52, .76, .08, 170): lamp_goose('umber', 'green+', 'hall')
        with k.at(.24, .76, .14): cup('white')
    with put(2.20, 0, 7.72, 176): visitor_chair('wine')
    for x, n in ((2.55, 'host0'), (3.15, 'host1'), (3.75, 'pale'), (4.35, 'host2')):
        with put(x, 1.62, Z1, 180): framed(n, .40, .527, .02, 'cabinet') if n != 'pale' else (k.card('pale', (0, 0, .002), (.44, .57)), k.lathe((0, .30, 0), [(.004, 0), (.004, .02), (.007, .022), (0, .024)], 'steel+', 8, (0, 90, 0)))      # somebody has been taken off the wall
    with put(W, 0, Z0 + 2.25, -90): door('door_red', .92)
    with put(0, 0, Z1 - 1.05, 90): door('door_red', .92)
    with put(0, 1.65, 5.95, 90): framed('poster', .60, .84, .025, 'dark')
    with put(3.9, 0, Z0 + .34): bench(1.05, 'wine', 2)
    with put(6.05, 0, 8.05): tall_plant('clay', 1.4)
    with put(W, 1.62, 5.85, -90): framed('poster', .60, .84, .025, 'dark')
    with put(DOOR[1] + .28, 1.25, Z0): switch()
    with put(5.3, 1.98, Z1, 180): clock(.15)


walls(); racks(); desk_of_operator(); back_of_the_room(); hall()
BLUE, WARM, LAMP = (.52, .68, 1), (1, .60, .28), (1, .90, .74)
finish({'screens': (3.0, [('POINT', (.84, .36 + i * .515, SCREEN + .30), c, p, .12) for i, (c, p) in enumerate((((1, .62, .5), 3.0), ((.35, .45, 1), 5.0), ((.62, .84, 1), 7.0), ((.8, .88, 1), 7.0)))] + [('POINT', (x, y, SCREEN + .16), c, 2.0, .08) for x, y, c in ((1.47, 1.72, BLUE), (2.04, 1.80, BLUE), (2.04, 1.02, (.6, .8, .8)), (2.6, 1.85, (.5, .9, .8)), (3.16, 1.78, BLUE))] + [('POINT', (5.55, 1.2, 3.35), (.9, .8, .9), 2.0, .08)]),
        'desk': (3.0, [('POINT', (2.62 + .84, 1.10, 1.12 - .22 + .13), WARM, 13, .03), ('SPOT', (4.4, 2.5, 1.6), WARM, 40, .05, (5.0, .8, .2))]),
        'panel': (3.0, [('AREA', (x, HIGH - .02, z), LAMP, 26, .55) for x, z in ((1.5, 3.3), (3.9, 3.3), (3.9, 1.5))]),
        'hall': (3.0, [('AREA', (x, HIGH - .02, 6.9), LAMP, 20, .55) for x in (1.5, 4.5)] + [('POINT', (2.20 + .52, 1.12, 7.05 - .21), (1, .72, .42), 7, .03), ('POINT', (5.15, 2.32, Z0 + .22), (1, .12, .06), 2.2, .04)])},
       ground=(-.3, -.3, W + .3, Z1 + .3))
