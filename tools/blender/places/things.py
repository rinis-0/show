"""Furniture and small things for the places. Zero is on the floor (or on the table) in the middle, the front looks to +z."""
import numpy as np
from base import PRINTS, frame, k, rng

put = lambda x=0, y=0, z=0, yaw=0, pitch=0, roll=0: k.at(x, y, z, yaw, pitch, roll)


def around(n, r, start=0): return [(r * np.sin(a), r * np.cos(a), np.degrees(a)) for a in np.linspace(0, 2 * np.pi, n + 1)[:-1] + start]


# ---- Parts of a room ---------------------------------------------------------------------------

def door(material='cabinet', w=.86, high=2.04, plate=None, framed=True, flat=False, handle='steel+'):
    """A closed door in a wall."""
    if framed: frame(w + .04, high + .02, material, .025, .07)
    k.box((0, high / 2, .008), (w, high, .03), material, .004)
    if not flat:
        for y, h in ((.52, .72), (1.45, .92)):
            for s in (-1, 1): k.box((s * (w / 2 - .16), y, .026), (.03, h, .014), material, .005); k.box((0, y + s * (h / 2 - .015), .026), (w - .30, .03, .014), material, .005, 'x')
    k.box((w / 2 - .065, 1.0, .026), (.035, .16, .008), handle, .003); k.tube([(w / 2 - .065, 1.03, .025), (w / 2 - .065, 1.03, .062), (w / 2 - .09, 1.03, .070), (w / 2 - .17, 1.03, .070)], .009, handle, 8, 1)
    if plate: u = PRINTS[plate]; k.card(plate, (0, 1.62, .038), (.42, .42 * u[3] / u[2]))
    k.solid((0, 1, 0), (w, 2, .08))


def framed(name, w, h, wide=.022, material='dark'):
    k.box((0, 0, .006), (w, h, .010), 'paper', .001, skip='-z')
    for s in (-1, 1): k.box((s * (w / 2 + wide / 2), 0, .010), (wide, h + wide * 2, .020), material, .004); k.box((0, s * (h / 2 + wide / 2), .010), (w, wide, .020), material, .004, 'x')
    k.card(name, (0, 0, .0125), (w, h))


def pinned(name, w, roll=0.0): u = PRINTS[name]; k.card(name, (0, 0, .003), (w, w * u[3] / u[2]), (0, 0, roll), bend=.006)


def clock(r=.17):
    k.lathe((0, 0, 0), [(r, 0), (r + .012, .012), (r + .008, .034), (r - .012, .036), (r - .014, .024)], 'grey+', 32, (0, 90, 0)); u, v, du, dv = PRINTS['clock']; a = np.linspace(0, 2 * np.pi, 33)[:-1]; q = r - .012
    k.mesh('prints', [(q * np.cos(t), q * np.sin(t), .026) for t in a], [list(range(32))], [np.array([(u + du * (.5 + .5 * np.cos(t)), v + dv * (.5 - .5 * np.sin(t))) for t in a])], 10)


def panel_light(x, z, high, material='panel', size=.6):
    """A lamp in the ceiling. The picture on it shines when the group of its material is on."""
    k.sheet([(x - size / 2 + .02, high - .004, z - size / 2 + .02), (x + size / 2 - .02, high - .004, z - size / 2 + .02), (x + size / 2 - .02, high - .004, z + size / 2 - .02), (x - size / 2 + .02, high - .004, z + size / 2 - .02)], 'white')
    with k.at(x, high - .006, z): k.card('panel', (0, 0, 0), (size - .06, size - .06), (0, 90, 0), 'prints_' + material)
    for s in (-1, 1): k.box((x + s * (size / 2 - .012), high - .008, z), (.024, .016, size), 'frame+', .003); k.box((x, high - .008, z + s * (size / 2 - .012)), (size, .016, .024), 'frame+', .003, 'x')


def tube_light(long=1.25, material='tube'):
    """A long lamp under the ceiling, zero is on the ceiling."""
    k.box((0, -.03, 0), (long, .05, .16), 'enamel', .008, 'x')
    for s in (-1, 1):
        k.box((s * (long / 2 - .02), -.065, 0), (.03, .05, .14), 'enamel', .004)
        with k.at(0, -.068, s * .038): k.push((0, 0, 0), [(.013 * np.cos(a), .013 * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 9)[:-1]], long - .08, 'bulb' if not material else material, (90, 0, 0))


def window(w, high, low, sashes=2, deep=.16, radiator=True, wall='office_wall', sill='frame+', wide=.24):
    y = low + high / 2; bar = .05
    with k.at(0, 0, -deep + .03):
        for s in (-1, 1): k.box((s * (w / 2 - bar / 2), y, 0), (bar, high, .05), 'frame+', .006); k.box((0, y + s * (high / 2 - bar / 2), 0), (w, bar, .05), 'frame+', .006, 'x')
        step = w / sashes; [k.box((-w / 2 + step * i, y, 0), (.075, high - .09, .046), 'frame+', .006) for i in range(1, sashes)]
        for i in range(sashes):
            x = -w / 2 + step * (i + .5); a, b = step / 2 - .03, high / 2 - .045
            k.box((x + step / 2 - .05, y - .02, .034), (.014, .10, .014), 'steel+', .003)
            with k.named('Glass'): k.sheet([(x - a, y - b, .01), (x + a, y - b, .01), (x + a, y + b, .01), (x - a, y + b, .01)], 'glass')
    for s in (-1, 1): k.sheet([(s * w / 2, low, 0), (s * w / 2, low, -deep), (s * w / 2, low + high, -deep), (s * w / 2, low + high, 0)][::-s], wall)
    k.sheet([(-w / 2, low + high, -deep), (w / 2, low + high, -deep), (w / 2, low + high, 0), (-w / 2, low + high, 0)], wall); k.box((0, low - .015, wide / 2 - deep / 2 - .02), (w + .08, .032, wide + deep - .04), sill, .008, 'x')
    if radiator: heater(min(11, int(w / .085)), low - .12, riser=w / 2 + .10)


def heater(n=9, top=.75, color='radiator+', riser=0):
    """The riser goes up beside the window, not in front of the glass."""
    h = top - .16; w = n * .082; side = max(w / 2 + .12, riser)
    for i in range(n): k.cushion(((i - (n - 1) / 2) * .082, .14 + h / 2, .085), (.074, h, .09), color, .03, .0, 0, 1)
    for y in (.20, top - .06): k.tube([(-w / 2, y, .085), (side - .04, y, .085), (side, y, .05), (side, 0 if y < .3 else 3.05, .045)], .014, color, 8)
    k.solid((0, top / 2, .09), (w + .1, top, .18))


def blinds(w, top, bottom, open_=.62, step=.055):
    """Slats across the window. Open: 0 lies flat, 1 is closed."""
    k.box((0, top + .02, .02), (w + .04, .04, .05), 'frame+', .005, 'x'); tilt = 90 - open_ * 78
    for y in np.arange(top - .03, bottom, -step):
        with k.at(0, y, .02, 0, tilt - 32 + rng.normal(0, .8), rng.normal(0, .12)): k.box((0, 0, 0), (w, .003, .048), 'frame', .0, 'x')
    k.box((0, bottom, .02), (w, .016, .05), 'frame+', .004, 'x'); [k.tube([(x, top, .046), (x, bottom, .046)], .0014, 'white', 4) for x in (-w * .38, w * .38)]; k.tube([(w / 2 - .06, top, .055), (w / 2 - .055, (top + bottom) / 2, .06)], .004, 'white', 5)


# ---- Office --------------------------------------------------------------------------------------

def desk(w=1.45, d=.74, h=.75, top='laminate', panel='desk_blue', drawers=1, side='steel+'):
    """Steel legs, a dark top, a blue panel in front. The person sits at -z, the panel looks to +z."""
    k.box((0, h - .016, 0), (w, .032, d), top, .005, 'x')
    for x in (-w / 2 + .03, w / 2 - .03):
        for z in (-d / 2 + .03, d / 2 - .03): k.box((x, (h - .032) / 2, z), (.038, h - .032, .038), side, .004)
        k.box((x, h - .055, 0), (.034, .04, d - .08), side, .003, 'z')
    k.box((0, h - .27, d / 2 - .035), (w - .09, .44, .014), panel, .003, 'x'); k.box((0, h - .052, d / 2 - .03), (w - .06, .04, .03), side, .003, 'x')
    if drawers:
        x = drawers * (w / 2 - .27); k.box((x, h - .28, -.02), (.40, .46, d - .14), panel, .005)
        for i in range(3): k.box((x, h - .125 - i * .150, -d / 2 + .042), (.385, .140, .016), panel, .005, 'x'); k.box((x, h - .125 - i * .150, -d / 2 + .030), (.10, .016, .014), 'steel+', .004, 'x')
    k.solid((0, h / 2, 0), (w, h, d))


def task_chair(cloth='cloth_blue', arms=False):
    """On a star with little wheels. The person looks to +z."""
    for x, z, a in around(5, .26): k.box((x / 2, .085, z / 2), (.035, .028, .27), 'black+', .006, 'z', yaw=a); k.lathe((x, .0, z), [(0, .002), (.024, .012), (.026, .034), (.018, .056), (0, .062)], 'rubber+', 10)
    k.lathe((0, 0, 0), [(.036, .07), (.036, .12), (.020, .13), (.020, .40)], 'black+', 12); k.box((0, .41, 0), (.22, .025, .22), 'black', .004); k.cushion((0, .46, 0), (.47, .085, .45), cloth, .04, .012, .002, 5); k.tube([(0, .42, -.16), (0, .44, -.27), (0, .62, -.27), (0, .80, -.245)], .016, 'black+', 8, 1); k.cushion((0, .80, -.215), (.42, .36, .07), cloth, .034, .014, .002, 5, (0, -7, 0))
    if arms: [k.tube([(s * .22, .43, .05), (s * .29, .46, .05), (s * .29, .66, .05), (s * .29, .68, -.02), (s * .29, .66, -.16)], .014, 'black+', 8, 1) for s in (-1, 1)]
    k.solid((0, .45, 0), (.44, .9, .44))


def visitor_chair(cloth='black', turn=0):
    for s in (-1, 1): k.tube([(s * .21, .008, .20), (s * .21, .44, .20), (s * .21, .45, .17), (s * .21, .45, -.18), (s * .20, .82, -.24)], .011, 'chrome+', 8, 1); k.tube([(s * .21, .008, -.24), (s * .21, .44, -.16)], .011, 'chrome+', 8)
    k.cushion((0, .475, .0), (.45, .055, .42), cloth, .025, .008, .002, 4); k.cushion((0, .73, -.215), (.42, .20, .04), cloth, .018, .006, .001, 4, (0, -8, 0)); k.solid((0, .42, 0), (.44, .84, .44))


def crt(picture='sheet_screen', size=.36, color='plastic', lit='prints_screen', stand=True):
    """A monitor. The picture shines."""
    h = size * .80; y = (.075 if stand else 0) + h / 2 + .03
    if stand: k.lathe((0, 0, 0), [(.0, .002), (.115, .002), (.12, .014), (.06, .035), (.05, .070)], color + '+', 20)
    for s in (-1, 1): k.box((s * (size / 2 + .012), y, .0), (.040, h + .07, .05), color, .010); k.box((0, y + s * (h / 2 + .012), .0), (size + .06, .040 + (.016 if s < 0 else 0), .05), color, .010, 'x')
    k.box((0, y, -.07), (size + .02, h + .02, .11), color, .02, skip='+z'); k.push((0, y, -.20), [(-size * .40, -h * .40), (size * .40, -h * .40), (size * .36, h * .36), (-size * .36, h * .36)], .18, color, soft=30); [k.box((0, y + h * .2 - i * .022, -.292), (size * .5, .006, .004), 'dark', .0) for i in range(5)]
    k.card(picture, (0, y, .012), (size - .012, h - .012), material=lit, bend=-.010) if picture else k.box((0, y, .006), (size, h, .004), 'screen_off+', .001); k.box((size / 2 - .02, y - h / 2 - .014, .027), (.012, .008, .004), 'led_green', .001)


def keyboard(): k.box((0, .012, 0), (.45, .022, .165), 'plastic', .006, 'x', pitch=4); k.card('keyboard', (0, .0245, 0), (.44, .158), (0, -86, 0))
def mouse(): k.cushion((0, .016, 0), (.06, .032, .10), 'plastic', .015, .003, 0, 3); k.box((0, .002, .0), (.21, .004, .18), 'navy', .002)


def computer_case(standing=True): k.box((0, .20, 0), (.18, .40, .42), 'plastic', .008) if standing else k.box((0, .07, 0), (.42, .14, .40), 'plastic', .008); standing and ([k.box((0, .345 - i * .045, .212), (.145, .036, .006), 'plastic_dark', .003, 'x') for i in range(3)], k.box((-.05, .10, .212), (.025, .025, .008), 'grey', .004), k.box((.03, .10, .212), (.01, .006, .005), 'led_green', .001))


def printer():
    """An ink printer of the nineties: a long box with a tray."""
    k.push((0, 0, 0), [(-.13, 0), (.15, 0), (.15, .05), (.08, .125), (-.09, .13), (-.13, .09)], .44, 'plastic', (90, 0, 0), 25, swell=.012); k.box((0, .025, .19), (.26, .012, .16), 'plastic_dark', .004); k.box((0, .034, .18), (.21, .006, .20), 'paper', .001); k.box((0, .19, -.09), (.23, .16, .008), 'paper', .001, pitch=-16); k.box((.19, .10, .09), (.05, .012, .05), 'plastic_dark', .004, pitch=38)


def phone(color='enamel'):
    k.push((0, .0, 0), [(-.095, 0), (.095, 0), (.080, .05), (-.080, .05)], .20, color + '+', soft=30, swell=.012); k.card('phone_keys', (.028, .0514, .025), (.085, .100), (0, -90, 0)); k.tube([(-.062, .078, -.09), (-.062, .092, -.05), (-.062, .092, .05), (-.062, .078, .09)], .015, color + '+', 10, 1)
    for s in (-1, 1): k.lathe((-.062, .046, s * .085), [(.020, 0), (.027, .010), (.025, .030), (.012, .038)], color + '+', 14)
    k.tube([(-.085 - .012 + .010 * np.cos(t), .012 + .010 * np.sin(t) + .004, .10 - t * .0040) for t in np.linspace(0, 42, 130)], .0022, color, 4)


def lamp_goose(color='steel+', shade='chrome+', bulb='desk'):
    """A desk lamp. The light is at (0, .40, .13)."""
    k.lathe((0, 0, 0), [(0, .0), (.085, .0), (.088, .012), (.03, .026), (.012, .03)], color, 22); k.tube([(0, .02, 0), (0, .24, 0)], .008, color, 8); k.tube([(0, .24, 0), (0, .44, .04), (0, .47, .10)], .007, color, 8, 1); k.lathe((0, .24, 0), [(0, -.016), (.016, 0), (0, .016)], color, 10)
    k.lathe((0, .375, .13), [(.105, 0), (.096, .03), (.062, .068), (.026, .085), (.024, .115), (0, .12)], shade, 24, (0, -12, 0)); k.lathe((0, .375, .13), [(.102, .001), (.093, .030), (.058, .066), (0, .072)], 'white', 24, (0, -12, 0), flip=True); k.lathe((0, .385, .13), [(0, 0), (.026, .015), (.026, .035), (0, .055)], 'bulb_' + bulb, 12)


def cup(color='white'): k.lathe((0, 0, 0), [(0, .002), (.032, 0), (.040, .008), (.041, .088), (.038, .090), (.036, .086), (.035, .012), (0, .010)], color + '+', 16); k.tube([(.038, .072, 0), (.062, .072, 0), (.072, .052, 0), (.062, .028, 0), (.038, .024, 0)], .006, color + '+', 6, 1); k.lathe((0, 0, 0), [(.0355, .07), (0, .0701)], 'tea+', 16)
def pens(color='green'): k.lathe((0, 0, 0), [(0, .002), (.036, 0), (.038, .10), (.034, .10), (.032, .01), (0, .01)], color, 16); [k.tube([(.012 * np.sin(i * 2), .012, .012 * np.cos(i * 2)), (.032 * np.sin(i * 2), .15 + .01 * (i % 3), .032 * np.cos(i * 2))], .0036, ('navy', 'red', 'black', 'yellow', 'navy')[i], 5) for i in range(5)]


def sheets(*names, spread=.04, w=.21):
    """Papers on a table, one over another."""
    for i, n in enumerate(names): k.card(n, (rng.uniform(-spread, spread), .002 + i * .002, rng.uniform(-spread, spread)), (w, w * 1.41), (rng.uniform(-24, 24), -90, 0))


def stack(h=.06, top='form0'): n = max(2, int(h / .02)); [k.box((rng.uniform(-.008, .008), (i + .5) * h / n, rng.uniform(-.008, .008)), (.22, h / n, .30), ('paper', 'news', 'folder', 'white')[i % 4], .002, yaw=rng.uniform(-6, 6)) for i in range(n)]; k.card(top, (0, h + .002, 0), (.205, .29), (3, -90, 0))
def tray(paper=True): k.box((0, .004, 0), (.26, .008, .34), 'dark', .002); [k.box((s * .128, .03, 0), (.006, .06, .34), 'dark', .002) for s in (-1, 1)]; k.box((0, .03, -.168), (.26, .06, .006), 'dark', .002); paper and stack(.035, 'form1')
def bin_(color='green'): k.lathe((0, 0, 0), [(0, .004), (.115, 0), (.150, .33), (.158, .33), (.158, .345), (.146, .345), (.110, .012), (0, .010)], color + '+', 22); [k.cushion((.05 * np.sin(i * 2.4), .10 + i * .03, .05 * np.cos(i * 2.4)), (.09, .08, .08), 'paper', .03, .0, .012, 3) for i in range(5)]; k.solid((0, .17, 0), (.28, .34, .28))


def filing(n=3, w=.47, d=.62, h=1.34, color='mustard'):
    k.box((0, h / 2, 0), (w, h, d), color, .006); step = (h - .06) / n
    for i in range(n): y = .04 + step * (i + .5); k.box((0, y, d / 2 + .006), (w - .03, step - .025, .018), color, .006); k.box((0, y - .02, d / 2 + .024), (.13, .014, .018), 'steel+', .004, 'x'); k.box((0, y + step * .24, d / 2 + .017), (.09, .045, .004), 'paper', .001); k.box((0, y + step * .24, d / 2 + .0185), (.075, .003, .003), 'grey', 0)
    k.solid((0, h / 2, 0), (w, h, d))


def shelf_of(names, w=1.25, h=2.15, d=.36, rows=5, material='cabinet', gaps=()):
    """A bookcase with rows of printed binders. Gaps: rows that are half empty."""
    for s in (-1, 1): k.box((s * (w / 2 - .012), h / 2, 0), (.024, h, d), material, .004)
    k.box((0, h / 2, -d / 2 + .008), (w, h, .012), material, .002); step = (h - .08) / rows
    for i in range(rows + 1): k.box((0, .06 + i * step, 0), (w - .04, .022, d - .01), material, .003, 'x')
    k.box((0, .03, d / 2 - .03), (w - .04, .06, .02), material, .002, 'x')
    for i in range(rows):
        y = .071 + i * step; tall = min(.315, step - .05); u, v, du, dv = PRINTS[names[i % len(names)]]; share = .55 if i in gaps else 1; wide = (w - .06) * share; part = (u, v, du * min(1, wide / (tall * 3.28)), dv); k.box((-(w - .06 - wide) / 2, y + tall / 2, -.02), (wide, tall, d - .10), 'navy', .003); k.card(part, (-(w - .06 - wide) / 2, y + tall / 2, d / 2 - .0685), (wide, tall))
        if i in gaps: k.box((w * .28, y + .05, .0), (.24, .10, .28), ('teal', 'dark', 'wine')[i % 3], .006, yaw=7)
    k.solid((0, h / 2, 0), (w, h, d))


def leaf(color, dark, points, tip):
    """A leaf is seen from below too, so it has two sides."""
    mat, uv = k.spot(color, dark); rows = [np.stack(p, -1) for p in points]; n = len(rows[0]); t = np.linspace(0, 1, n); on = [np.stack([np.full(n, e * .05), t * tip], -1) for e in (-1, 0, 1)]
    k.grid(mat, rows, uv(np.stack(on)), angle=80); k.grid(mat, [r - (0, .0015, .0015) for r in rows[::-1]], uv(np.stack(on[::-1])), angle=80)


def plant(kind=0, pot='clay', size=1.0):
    r = np.random.default_rng(kind + 5); s = size; k.lathe((0, 0, 0), [(0, 0), (.055 * s, 0), (.075 * s, .11 * s), (.082 * s, .11 * s), (.082 * s, .13 * s), (.070 * s, .13 * s), (.066 * s, .115 * s), (0, .115 * s)], pot, 16)
    for i in range(16 if kind != 1 else 9):
        a = i * 137.5; t = np.linspace(0, 1, 6); long = s * r.uniform(.12, .22) * (1.9 if kind == 1 else 1); wide = s * (.020 if kind == 1 else .026) * np.sin(np.pi * np.clip(t * .9 + .08, 0, 1)) ** .7; rise = r.uniform(.8, 1.5) if kind == 1 else r.uniform(.25, 1.0)
        with k.at(0, .115 * s, 0, a): leaf(('leaf', 'cactus', 'leaf')[kind], .3, [(e * wide, long * (rise * t - (.9 if kind == 1 else .55) * t ** 2.4) + np.abs(e) * .006, .008 + long * t * .8) for e in (-1, 0, 1)], .2)
    if kind == 0: [k.cushion((s * .09 * np.sin(i * 1.9), s * (.24 + .02 * (i % 3)), s * .09 * np.cos(i * 1.9)), (.045 * s, .04 * s, .045 * s), 'flower', .018 * s, 0, .002, 2) for i in range(6)]


def tall_plant(pot='clay', h=1.35):
    k.lathe((0, 0, 0), [(0, 0), (.12, 0), (.155, .26), (.165, .26), (.165, .295), (.145, .295), (.14, .26), (0, .26)], pot, 20); r = np.random.default_rng(11); k.solid((0, .3, 0), (.3, .6, .3))
    for i in range(20):
        a = i * 137.5; t = np.linspace(0, 1, 7); long = h * r.uniform(.45, .8); wide = .028 * np.sin(np.pi * np.clip(t * .9 + .08, 0, 1)) ** .6
        with k.at(0, .26, 0, a): leaf('leaf', .4, [(e * wide, long * (1.55 * t - .75 * t ** 2.6) + np.abs(e) * .008, .02 + long * .62 * t ** 1.4) for e in (-1, 0, 1)], .3)


def carton(print_=None, w=.44, h=.28, d=.36, open_=False):
    k.box((0, h / 2, 0), (w, h, d), 'cardboard', .004, skip='+y' if open_ else ''); k.box((0, h + .001, 0), (.05, .003, d), 'ivory', 0) if not open_ else [k.box((s * (w / 2 + .05), h - .02, 0), (.13, .005, d - .02), 'cardboard', .001, roll=-s * 28) for s in (-1, 1)]
    if print_: k.card(print_, (0, h / 2, d / 2 + .002), (w * .72, w * .72 * 26 / 44))
    if open_: k.box((0, h * .6, 0), (w - .02, .01, d - .02), 'news', .001)


def radio_set(): k.box((0, .07, 0), (.34, .14, .09), 'dark+', .01); [k.lathe((s * .11, .065, .045), [(.045, 0), (.045, .006), (.02, .003), (0, .004)], 'grey', 18, (0, 90, 0)) for s in (-1, 1)]; k.box((0, .10, .046), (.10, .02, .006), 'bulb', .001); k.tube([(-.14, .14, 0), (-.14, .17, 0), (.14, .17, 0), (.14, .14, 0)], .006, 'grey+', 6, 1); k.tube([(.15, .14, -.03), (.28, .42, -.05)], .002, 'steel+', 5)


def bench(w=1.5, seat='cloth_blue', n=3):
    """Seats in a row on one beam."""
    k.box((0, .38, 0), (w, .04, .05), 'dark+', .004, 'x')
    for s in (-1, 1): k.box((s * (w / 2 - .2), .19, 0), (.04, .38, .04), 'dark+', .004); k.box((s * (w / 2 - .2), .015, 0), (.05, .03, .46), 'dark+', .006, 'z')
    for i in range(n): x = (i - (n - 1) / 2) * w / n; k.cushion((x, .43, .02), (w / n - .05, .06, .42), seat, .025, .008, .002, 4); k.cushion((x, .69, -.21), (w / n - .05, .36, .05), seat, .022, .008, .002, 4, (0, -9, 0)); k.tube([(x, .40, -.08), (x, .42, -.20), (x, .60, -.235)], .013, 'dark+', 6, 1)
    k.solid((0, .42, 0), (w, .84, .48))


def switch(): k.box((0, 0, .006), (.082, .082, .012), 'enamel+', .005); k.box((0, .004, .014), (.045, .055, .008), 'white+', .004, pitch=6)
def socket(): k.box((0, 0, .006), (.08, .08, .012), 'enamel+', .005); [k.lathe((s * .010, 0, .0125), [(.003, 0), (0, .0002)], 'black', 8, (0, 90, 0)) for s in (-1, 1)]
