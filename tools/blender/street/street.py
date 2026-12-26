"""The street around the cafe: houses, trees, a bus stop, and the cars that stand there.
blender -b --factory-startup --python-exit-code 1 --python street.py -- ../../../game/assets/street
Space is like in the game: x right, y up, z to the viewer, in meters. The cafe is x 0..6.4, z -13..0, the road goes along z.
The soft shadow of the corners is counted here and lies in the colors of the mesh, so the sun of the game can move.
"""
import json
import sys
from pathlib import Path
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).parent; sys.path.insert(0, str(HERE.parent / 'home'))
import kit as shapes
from kit import Kit, newell, unit

OUT = Path(sys.argv[sys.argv.index('--') + 1]).resolve(); PRINTS = json.loads((HERE / 'prints.json').read_text())
shapes.PRINTS.clear(); shapes.PRINTS.update(PRINTS); shapes.COLORS[:] = list(json.loads((HERE / 'colors.json').read_text()))
shapes.TILES.clear(); shapes.TILES.update(wall_brick=1 / 3, wall_light=1 / 3, wall_panel=1 / 3, wall_plaster=1 / 3, roof_iron=.5, roof_tar=.4, lawn=.4, yard=.3, asphalt=.4, pavement=.5, leaves=1)
LEAVES = dict(yellow=(1.0, .74, .26), orange=(.96, .47, .17), green=(.52, .60, .24), rust=(.72, .33, .16), bush=(.46, .54, .24), birch=(1.0, .82, .34))


class Town(Kit):
    def sheet(self, corners, material, chart=None):
        """The texture is laid from the corner of the house, so bricks lie flat on houses that are turned."""
        p = np.array(corners, float); n = unit(np.cross(p[1] - p[0], p[2] - p[0])); mat, uv = self.spot(material, 99); axis = int(np.abs(n).argmax()); a, b = {0: (2, 1), 1: (0, 2), 2: (0, 1)}[axis]
        self.new(); self.face(mat, p, [n] * len(p), uv(np.stack([p[:, a], p[:, b] if axis == 1 else -p[:, b]], -1)), chart)


# ---- Cars ----------------------------------------------------------------------------------------------
class Car:
    """One car around zero, the front looks to -z. The skin of the body is painted for these exact sizes, see street_textures.py."""
    def __init__(self, name, seed):
        self.k = Kit(seed); self.name = name; self.c = json.loads((HERE / 'cars.json').read_text())[name]; self.long, self.wide, self.high = self.c['size']; self.skin = f'car_{name}'; self.van = self.high > 1.8; self.tall = 1.6 if self.van else 1.05
        self.body(); self.cabin(); self.wheels(); self.front_and_back()

    def top(self, z): return np.interp(z, *np.array(self.c['top']).T)

    def half(self, z):
        """Half of the width: the corners of the car are round from above."""
        t = np.clip((self.long / 2 - abs(z)) / .42, 0, 1); return self.wide / 2 * (.86 + .14 * (1 - (1 - t) ** 2.4))

    def on_side(self, p): return np.stack([p[..., 2] / self.long + .5, (1 - p[..., 1] / self.tall) * .5 * .996 + .002], -1)
    def on_top(self, p): return np.stack([p[..., 2] / self.long + .5, (264 + 2 + (p[..., 0] / self.wide + .5) * 220) / 512], -1)

    def under(self, z):
        """The lower edge of the side: straight, with a round cut over every wheel."""
        low = self.c['sill']; r = self.c['wheel'] + .075
        for w in self.c['wheels']:
            if abs(z - w) < r: low = max(low, self.c['wheel'] + (r * r - (z - w) ** 2) ** .5)
        return low

    def body(self):
        k, L = self.k, self.long / 2; r = self.c['wheel'] + .075; zs = {-L, -L + .05, -L + .16, -L + .34, L - .34, L - .16, L - .05, L, 0.0, *[z for z, _ in self.c['top']]}
        for w in self.c['wheels']: zs |= {w + r * np.cos(a) for a in np.linspace(0, np.pi, 13)} | {w - r - .002, w + r + .002}
        zs = sorted(z for z in zs if -L <= z <= L); zs = np.array([z for i, z in enumerate(zs) if i == 0 or z - zs[i - 1] > .0015]); side, top = [], []
        for z in zs:
            w, t, low = self.half(z), self.top(z), self.under(z); end = max(0, 1 - (L - abs(z)) / .05) * .05; belt = t - .045
            levels = [low, max(low, .43 if not self.van else .62), max(low, t - .24), belt, t]; out = [.955, .992, 1.0, .985, .945]
            side.append([(w * o - end, y, z) for o, y in zip(out, levels)]); top.append([(x * (w * .945 - end), t + .022 * (1 - x * x) * min(1, (L - abs(z)) / .2), z) for x in np.linspace(1, -1, 7)])
        side, top = np.array(side), np.array(top); k.grid(self.skin, side, self.on_side(side), flip=False, angle=42); other = side * (-1, 1, 1); k.grid(self.skin, other, self.on_side(other), flip=True, angle=42); k.grid(self.skin, top, self.on_top(top), flip=False, angle=42)
        for i, s in ((0, -1), (-1, 1)):                          # the front and the back
            ring = np.concatenate([side[i], top[i][1:-1], other[i][::-1]]); q = np.full((len(ring), 2), (.5, .97)); k.mesh(self.skin, ring, [list(range(len(ring)))[::-s]], [q], 10)
        k.box((0, self.c['sill'] + .10, 0), (self.wide * .80, .24, self.long * .93), 'black', 0)
        for w in self.c['wheels']: k.box((0, self.c['wheel'] + .18, w), (self.wide * .84, .50, r * 2.1), 'black', 0)

    def cabin(self):
        """Walls of glass between the belt and the roof."""
        k, c = self.k, self.c; z0, z1 = c['cabin']; r0, r1 = c['roof']; wb, wr = self.wide / 2 * .90, self.wide / 2 * (.90 if self.van else .76); y0, y1 = self.top(z0) - .01, self.high - .05; yb = self.top(z1) - .01
        a, b, d, e = (np.array(v, float) for v in ((wb, y0, z0), (wb, yb, z1), (wr, y1, r0), (wr, y1, r1)))
        def side(s, t, sign=1, out=0.0): p = (a * (1 - s) + b * s) * (1 - t) + (d * (1 - s) + e * s) * t; p = p + np.array((1, .25, 0)) * (out + .018 * np.sin(np.pi * t)); return p * (sign, 1, 1)
        ss, ts = np.linspace(0, 1, 6), np.linspace(0, 1, 4); plain = lambda p: np.full((*p.shape[:-1], 2), (.45, .02))
        for sign in (1, -1):
            net = np.array([[side(s, t, sign) for t in ts] for s in ss]); k.grid(self.skin, net, plain(net), flip=sign < 0, angle=40)
            for s0, s1 in c['panes']:
                net = np.array([[side(s, t, sign, .006) for t in (.10, .5, .90)] for s in np.linspace(s0, s1, 3)]); self.pane('glass_side', net, sign < 0, mirror=sign < 0)
        for (za, ya, zb, name, sign) in ((z0, y0, r0, 'glass_front', -1), (z1, yb, r1, 'glass_back', 1)):
            def end(s, t, out=0.0): bow = .05 * (1 - s * s); return np.array((s * (wb * (1 - t) + wr * t), ya * (1 - t) + y1 * t + out * .5, za * (1 - t) + zb * t + sign * (bow + out)))
            net = np.array([[end(s, t) for t in ts] for s in np.linspace(-1, 1, 7)]); k.grid(self.skin, net, plain(net), flip=sign > 0, angle=40)
            net = np.array([[end(s, t, .006) for t in (.08, .5, .92)] for s in np.linspace(-.93, .93, 7)]); self.pane(name, net, sign > 0, mirror=sign > 0)
        roof = []                                                # a soft edge, then almost flat
        for u, up in ((0, 0), (.05, .030), (.14, .044), (.5, .055)):
            x = wr * (1 - 2 * u * .98); za, zb = r0 + (r1 - r0) * u * .6, r1 - (r1 - r0) * u * .6; roof.append([(x, y1 + up, za), (x, y1 + up, (za + zb) / 2), (x, y1 + up, zb)])
        rows = roof + [[(-x, y, z) for x, y, z in row] for row in roof[::-1]]; net = np.array(rows); k.grid(self.skin, net, self.on_top(net), flip=True, angle=50)
        for z, s in ((0, 1), (2, -1)):                           # the narrow gaps in front of the roof and behind it
            line = net[:, z]; edge = np.stack([line[:, 0], np.full(len(line), y1), np.full(len(line), r0 if z == 0 else r1) - s * .05 * (1 - (line[:, 0] / wr) ** 2)], -1); strip = np.stack([edge, line], 1); k.grid(self.skin, strip, plain(strip), flip=s < 0, angle=50)

    def pane(self, name, net, flip, mirror):
        u, v, du, dv = PRINTS[name]; n, m = net.shape[:2]; s = np.linspace(0, 1, n)[:, None] * np.ones(m); t = np.linspace(1, 0, m)[None] * np.ones((n, 1)); s = 1 - s if mirror else s; self.k.grid('glass', net, np.stack([u + du * s, v + dv * t], -1), flip=flip, angle=60)

    def wheels(self):
        k, r = self.k, self.c['wheel']; w = .17
        for z in self.c['wheels']:
            for s in (-1, 1):
                x = s * (self.wide / 2 - .115); k.lathe((x - w / 2, r, z), [(r * .6, 0), (r * .92, 0), (r, .03), (r, w - .03), (r * .92, w), (r * .64, w - .004)], 'rubber', 18, (0, 0, -90), angle=35)
                k.lathe((x - w / 2, r, z), [(r * .64, 0), (0, .001)], 'black', 12, (0, 0, -90)); at = (x + s * (w / 2 + .003), r, z); turn = np.linspace(0, 2 * np.pi, 17)[:-1]; u, v, du, dv = PRINTS['wheel']; k.new(); k.face('prints', [(at[0], r + np.sin(q) * r * .64, z + np.cos(q) * r * .64) for q in turn], [(s, 0, 0)] * 16, [(u + du * (.5 + .46 * np.cos(q)), v + dv * (.5 - .46 * np.sin(q))) for q in turn])
                if s < 0: k.lathe((x + w / 2, r, z), [(r * .64, 0), (0, .001)], 'black', 12, (0, 0, -90))

    def front_and_back(self):
        k, L, w = self.k, self.long / 2, self.wide; low = .40 if not self.van else .52; metal = self.name in ('sedan', 'wagon', 'van'); stuff = 'chrome+gloss' if metal else 'dark'
        for s in (-1, 1):
            z = s * (L + .045); path = [(-w * .485, low, s * (L - .30)), (-w * .475, low, s * (L - .06)), (-w * .40, low, z), (w * .40, low, z), (w * .475, low, s * (L - .06)), (w * .485, low, s * (L - .30))]
            for y in (-.034, 0, .034): k.tube([(a, b + y, c) for a, b, c in path], .030, stuff, 6)
            for x in (-.42, .42): k.box((x, low - .01, z + s * .032), (.07, .13, .03), 'rubber', .006)
            k.card(f'plate{sum(map(ord, self.name)) % 4}', (0, low + (.0 if s < 0 else .16), z + s * .036 if s < 0 else L + .012), (.46, .10), (180 if s < 0 else 0, 0, 0))
        top = self.top(-L); y = (top + low) / 2 + .02 if not self.van else .86; tall = min(.16, top - low - .12) if not self.van else .2; round_ = self.name in ('sedan', 'van'); lamp = 'lamp_round' if round_ else 'lamp_square'; face = -L - .008
        k.card('grille', (0, y, face), (w * .52, tall), (180, 0, 0)); d = tall * 1.12
        for s in (-1, 1): k.card(lamp, (s * w * .345, y, face - .002), (d * 1.5, d), (180, 0, 0)); k.box((s * w * .33, y - tall * .62, face), (.22, .028, .02), 'amber', .004)
        back = self.top(L); y = (back + low) / 2 + .03 if not self.van else .84
        for s in (-1, 1): k.card('lamp_back', (s * w * .36, y, L + .010), (.30, .17) if not self.van else (.14, .26), (0, 0, 0))
        hood = self.c['cabin'][0]
        for s in (-1, 1): k.box((s * (w / 2 + .07), self.top(hood) + .10, hood + .30), (.15, .09, .05), 'dark', .016); k.box((s * (w / 2 - .02), self.top(hood) + .05, hood + .29), (.08, .03, .03), 'dark', 0)
        for x in (-.32, .22): k.tube([(x, self.top(hood) + .012, hood - .055), (x + .30, self.top(hood) + .07, hood + .035)], .007, 'black', 4)
        k.tube([(w * .30, .21, L - .25), (w * .30, .19, L + .03)], .025, 'rust', 6)
        if self.name == 'wagon':                                 # things on the roof
            for z in (-.0, 1.2): k.box((0, self.high + .035, z), (w * .68, .025, .035), 'steel', .004)
            for x in (-.42, -.14, .14, .42): k.box((x, self.high + .06, .6), (.03, .022, 1.7), 'steel', .004)
        a, b = w / 2 + .16, L + .20; k.sheet([(-a, .012, b), (a, .012, b), (a, .012, -b), (-a, .012, -b)], 'shadow'); k.parts['Room'][-1] = (*k.parts['Room'][-1][:3], np.array([(0, 1), (1, 1), (1, 0), (0, 0.)]), *k.parts['Room'][-1][4:])
        if self.name != 'van': k.tube([(w * .30, self.high - .02, self.c['roof'][0] + .10), (w * .31, self.high + .52, self.c['roof'][0] + .42)], .005, 'dark', 4)


# ---- Trees -------------------------------------------------------------------------------------------------
def leaf_card(k, at, size, color, middle, spread):
    """A branch with leaves that looks nowhere in particular. Its light is the light of the whole crown, so the tree is round."""
    r = k.rng; a = unit(r.normal(size=3)); b = unit(np.cross(a, unit(r.normal(size=3)))); cell = np.array((r.integers(2), r.integers(2))) / 2; at = np.array(at); p = np.array([at + (a * s + b * t) * size / 2 for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); q = np.array([(0, .5), (.5, .5), (.5, 0), (0, 0)]) * .98 + .005 + cell
    n = unit((p - middle) / spread + (0, .25, 0)); inside = np.clip(np.linalg.norm((p - middle) / spread, axis=1), 0, 1); shade = (.40 + .60 * inside ** 1.6) * (.80 + .20 * np.clip((p[:, 1] - middle[1]) / spread[1], -1, 1)) * r.uniform(.84, 1.14); tint = np.array(color) * r.normal(1, .07, 3)
    k.new(); k.face('leaves', p, n, q); k.tints[len(k.parts[k.group]) - 1, k.group] = np.clip(tint * shade[:, None], 0, 1)


def tree(k, x, z, color, high=6.0, wide=1.9, count=80, kind='bark', y=-.12):
    r = k.rng; lean = r.normal(0, .16, 2); fork = high * r.uniform(.32, .40); top = np.array((x + lean[0], high * .84, z + lean[1])); k.tube([(x, y - .1, z), (x + lean[0] * .2, fork * .5, z + lean[1] * .2), (x + lean[0] * .5, fork, z + lean[1] * .5), top], (.15, .12, .10, .02), kind, 8, 1)
    middle = np.array((x + lean[0] * .7, high * .66, z + lean[1] * .7)); spread = np.array((wide, high * .36, wide)); bumps = [(unit(r.normal(size=3)) * spread * r.uniform(.42, .62) + middle, r.uniform(.42, .58)) for _ in range(7)]
    for c, _ in bumps: start = np.array((x + lean[0] * .5, fork * r.uniform(.9, 1.5), z + lean[1] * .5)); k.tube([start, (start + c) / 2 + (0, .15, 0), c], (.05, .035, .012), kind, 5)
    for i in range(count):
        c, s = bumps[i % 7]; d = unit(r.normal(size=3)) * r.uniform(.45, 1) ** .5; leaf_card(k, c + d * spread * s, r.uniform(.95, 1.5) * wide / 1.9, LEAVES[color], middle, spread)


def bush(k, x, z, wide=.55, high=.75, color='bush', y=-.08, count=20):
    middle = np.array((x, y + high * .45, z)); spread = np.array((wide, high * .55, wide))
    for _ in range(count): d = unit(k.rng.normal(size=3)); d[1] = abs(d[1]) * 1.0 - .25; leaf_card(k, middle + d * spread * k.rng.uniform(.5, .85), k.rng.uniform(.5, .75) * wide / .55, LEAVES[color if k.rng.random() < .78 else 'yellow'], middle, spread)


# ---- Houses -----------------------------------------------------------------------------------------------
def windows(k, name, x, y, size, chance=.38, out=.012):
    """A window, and the same one with light for the night."""
    n = f'{name}{k.rng.integers(6 if name == "window" else 3)}'; k.card(n, (x, y, out), size); lit = n.replace('window', 'lit').replace('balcony', 'balcony_lit')
    if k.rng.random() < chance:
        with k.named('Night'): k.card(lit, (x, y, out + .02), size, material='lit')


def block(k, x, z, yaw, bays, floors, wall, bay=3.0, floor=2.8, deep=11.0, base=.7, balconies=(), entrances=(), shops=None, colors=('blue', 'beige', 'teal'), far=False, roof='roof_tar'):
    """A house of flats. Its front looks to +z before the turn, the middle of the front is at x, z."""
    w = bays * bay; h = base + floors * floor
    with k.at(x, -.12, z, yaw):
        step = 1 if not far else 2
        for i in range(0, bays, step):
            a, b = -w / 2 + i * bay, -w / 2 + min(bays, i + step) * bay; k.sheet([(a, 0, .03), (b, 0, .03), (b, base, .03), (a, base, .03)], 'concrete'); k.sheet([(a, base, .03), (b, base, .03), (b, base, 0), (a, base, 0)], 'concrete')
            for f in range(floors): y = base + f * floor; k.sheet([(a, y, 0), (b, y, 0), (b, y + floor, 0), (a, y + floor, 0)], wall)
        for s in (-1, 1):
            for f in range(floors + 1):
                y0, y1 = (0, base) if f == 0 else (base + (f - 1) * floor, base + f * floor); c = [(s * w / 2, y0, 0), (s * w / 2, y0, -deep), (s * w / 2, y1, -deep), (s * w / 2, y1, 0)]; k.sheet(c if s > 0 else c[::-1], wall if f else 'concrete')
        for i in range(bays):                                    # the back is seen only from far away
            a = w / 2 - i * bay; k.sheet([(a, 0, -deep), (a - bay, 0, -deep), (a - bay, h, -deep), (a, h, -deep)], wall)
        k.sheet([(-w / 2, h - .1, 0), (w / 2, h - .1, 0), (w / 2, h - .1, -deep), (-w / 2, h - .1, -deep)], roof); k.box((0, h + .12, .05), (w + .3, .5, .16), 'concrete', 0, skip='-z'); k.box((0, h + .12, -deep - .05), (w + .3, .5, .16), 'concrete', 0)
        for s in (-1, 1): k.box((s * (w / 2 + .05), h + .12, -deep / 2), (.16, .5, deep), 'concrete', 0)
        for i in range(bays):
            c = -w / 2 + (i + .5) * bay
            for f in range(floors):
                y = base + f * floor
                if f == 0 and (i in entrances or (shops and i in shops)): continue
                if i in balconies and f > 0:
                    windows(k, 'balcony', c, y + 1.32, (2.24, 2.1)); k.box((c, y + .06, .52), (bay - .12, .14, 1.04), 'concrete', 0); paint = colors[k.rng.integers(len(colors))]; k.box((c, y + .62, 1.02), (bay - .14, .98, .05), paint, .01)
                    for s in (-1, 1): k.box((c + s * (bay / 2 - .09), y + .62, .52), (.05, .98, 1.0), paint, .01)
                    if k.rng.random() < .42:
                        g = k.rng.integers(2); k.card(f'glazing{g}', (c, y + 1.86, 1.03), (bay - .1, 1.5)); k.box((c, y + 2.66, .52), (bay - .04, .08, 1.12), 'tin', 0)
                        for s in (-1, 1): k.card(f'glazing{g}', (c + s * (bay / 2 - .07), y + 1.86, .52), (1.0, 1.5), (90 * s, 0, 0))
                    elif k.rng.random() < .5: q = k.rng.uniform(-.6, .4); k.box((c + q, y + 1.62, .92), (.6, .62, .015), ('white', 'red', 'blue')[k.rng.integers(3)], 0); k.tube([(c - bay / 2 + .1, y + 1.95, .92), (c + bay / 2 - .1, y + 1.95, .92)], .008, 'steel', 4)
                else: windows(k, 'window', c, y + 1.65, (1.5, 1.5)); k.box((c, y + .87, .07), (1.62, .04, .15), 'tin', 0, skip='-z')
        for i in entrances:
            c = -w / 2 + (i + .5) * bay; k.card(f'door{1 + k.rng.integers(2)}', (c, 1.08, .045), (1.05, 2.12)); k.box((c, 2.42, .75), (2.3, .14, 1.5), 'concrete', .01); k.box((c, .08, .75), (1.9, .16, 1.5), 'concrete', .01); k.box((c + 1.5, .46, .95), (.36, .05, 1.3), 'plank', .006); [k.box((c + 1.5, .22, .95 + q), (.3, .44, .07), 'concrete', 0) for q in (-.5, .5)]; k.card('notices', (c - .95, 1.5, .045), (.62, .40))
            with k.named('Night'): k.lathe((c, 2.32, .5), [(.0, -.05), (.07, -.02), (.07, .02)], 'bulb', 8)
        for s in (-1, 1): k.tube([(s * (w / 2 - .2), .3, .10), (s * (w / 2 - .2), h - .1, .10)], .055, 'tin', 6)
        for _ in range(max(2, bays // 2)):                       # antennas, one for each who still watches
            a, b, up = k.rng.uniform(-w / 2 + 1, w / 2 - 1), k.rng.uniform(-deep * .7, -1), k.rng.uniform(1.6, 3.0); turn = k.rng.uniform(0, 180); k.tube([(a, h - .1, b), (a, h + up, b)], .022, 'dark', 4)
            with k.at(a, h + up - .1, b, turn): k.tube([(-.55, 0, 0), (.55, 0, 0)], .014, 'dark', 4); [k.tube([(q, 0, -.36 + abs(q) * .2), (q, 0, .36 - abs(q) * .2)], .010, 'dark', 4) for q in (-.5, -.25, 0, .25, .5)]
        for q in np.arange(-w / 2 + 4, w / 2 - 2, 7.5): k.box((q, h + .45, -deep * .6), (1.1, 1.3, .8), 'concrete' if wall == 'wall_panel' else wall, .01)
        if shops:
            for i, (name, kind, wide) in shops.items():
                c = -w / 2 + (i + .5) * bay
                if kind == 'door': k.card('door0', (c, 1.32, .045), (1.1, 2.2)); k.box((c, .12, .7), (2.0, .24, 1.4), 'concrete', .01); k.box((c, 2.66, .55), (1.8, .08, 1.1), 'tin', .01)
                else:
                    k.card(f'shop{kind}', (c, 1.65, .045), (2.55, 1.9)); k.box((c, .66, .10), (2.7, .06, .22), 'tin', 0)
                    with k.named('Night'): k.card(f'shop_lit{kind}', (c, 1.65, .062), (2.55, 1.9), material='lit')
                if name: u = PRINTS[name]; tall = .62; k.box((c + (wide or 0), 3.12, .10), (tall * u[2] / u[3] + .08, tall + .08, .14), 'dark', .01); k.card(name, (c + (wide or 0), 3.12, .175), (tall * u[2] / u[3], tall))


def old_house(k, x, z, yaw):
    """Two floors and a roof of iron, older than everything around it. All the shops are here."""
    bay, bays, floor, deep = 3.0, 9, 3.3, 10.0; w = bays * bay; h = .5 + floor * 2
    with k.at(x, -.12, z, yaw):
        for i in range(bays):
            a, b = -w / 2 + i * bay, -w / 2 + (i + 1) * bay; k.sheet([(a, 0, .05), (b, 0, .05), (b, .5, .05), (a, .5, .05)], 'concrete')
            for f in range(2): y = .5 + f * floor; k.sheet([(a, y, 0), (b, y, 0), (b, y + floor, 0), (a, y + floor, 0)], 'wall_plaster')
            c = (a + b) / 2; k.box((a, h / 2 + .25, .05), (.42, h - .5, .12), 'white', .02, skip='-z'); windows(k, 'window', c, .5 + floor + 1.75, (1.45, 1.75), .45); k.box((c, .5 + floor + .82, .09), (1.8, .10, .2), 'white', .02); k.box((c, .5 + floor + 2.78, .08), (1.9, .14, .18), 'white', .03)
        k.box((w / 2, h / 2 + .25, .05), (.42, h - .5, .12), 'white', .02, skip='-z'); k.box((0, .5 + floor, .08), (w + .3, .22, .22), 'white', .04, skip='-z'); k.box((0, h, .14), (w + .7, .34, .5), 'white', .06, skip='-z')
        for s in (-1, 1):
            for q in range(3): z0, z1 = -deep * q / 3, -deep * (q + 1) / 3; c = [(s * w / 2, 0, z0), (s * w / 2, 0, z1), (s * w / 2, h, z1), (s * w / 2, h, z0)]; k.sheet(c if s > 0 else c[::-1], 'wall_plaster')
        a, b, up = w / 2 + .45, .45, 2.5; A, B, C, D = (-a, h + .1, b), (a, h + .1, b), (a, h + .1, -deep - b), (-a, h + .1, -deep - b); m = -deep / 2; E, F = (-a + 5, h + up, m), (a - 5, h + up, m)
        for p in ((A, B, F, E), (B, C, F), (C, D, E, F), (D, A, E)): k.sheet(list(p), 'roof_iron')
        for q in (-6, 1.5, 8): k.box((q, h + 1.9, m + 1.6), (.7, 1.7, .5), 'wall_brick', .01); k.box((q, h + 2.8, m + 1.6), (.86, .1, .66), 'concrete', .01)
        shops = {0: ('sign_repair', 2, None), 1: (None, 'door', None), 2: ('sign_food', 0, 1.5), 3: (None, 0, None), 4: (None, 'door', None), 5: ('sign_drugs', 1, None), 6: (None, 'door', None), 7: ('sign_books', 2, None), 8: ('sign_hair', 2, None)}
        for i, (name, kind, move) in shops.items():
            c = -w / 2 + (i + .5) * bay
            if kind == 'door': k.card('door0', (c, 1.52, .02), (1.2, 2.3)); k.box((c, .2, .7), (2.0, .4, 1.4), 'concrete', .01); k.box((c, .08, 1.6), (2.0, .16, .5), 'concrete', .01); k.box((c, 2.86, .55), (1.7, .08, 1.1), 'tin', .01)
            else:
                k.card(f'shop{kind}', (c, 1.75, .02), (2.3, 1.95)); k.box((c, .75, .10), (2.4, .07, .24), 'white', .01)
                with k.named('Night'): k.card(f'shop_lit{kind}', (c, 1.75, .04), (2.3, 1.95), material='lit')
            if name: u = PRINTS[name]; tall = .56; wide = min(tall * u[2] / u[3], 4.6 if move else 2.5); k.box((c + (move or 0), 3.14, .10), (wide + .1, tall * .92 + .08, .12), 'dark', .01); k.card(name, (c + (move or 0), 3.14, .165), (wide, tall * .92))
        k.card('street_name', (w / 2 - .95, 4.1, .125), (1.3, .26))
        for s in (-1, 1): k.tube([(s * (w / 2 - .32), .3, .17), (s * (w / 2 - .32), h - .1, .17), (s * (w / 2 - .32), h, .36)], .06, 'tin', 6)


# ---- Things on the street ----------------------------------------------------------------------------------
def lamp_post(k, x, z, side=1):
    k.tube([(x, -.15, z), (x, 6.9, z)], (.13, .085), 'post', 8); k.tube([(x, 6.7, z), (x + side * .5, 7.35, z), (x + side * 1.7, 7.5, z)], (.045, .04, .035), 'post', 6, 1); k.box((x + side * 1.85, 7.47, z), (.62, .12, .24), 'tin', .03)
    with k.named('Night'): k.box((x + side * 1.85, 7.40, z), (.44, .04, .18), 'bulb', 0)


def wires(k, x, zs, high, sag=.35):
    for a, b in zip(zs, zs[1:]): t = np.linspace(0, 1, 9); [k.tube(np.stack([np.full(9, x + q), high - sag * 4 * t * (1 - t) + abs(q) * .1, a + (b - a) * t], 1), .013, 'black', 4) for q in (-.1, .1)]


def bus_stop(k, x, z):
    with k.at(x, -.10, z, 90):
        k.box((0, .04, .5), (4.6, .1, 2.4), 'concrete', .01); k.box((0, 1.2, -.55), (4.0, 2.3, .14), 'concrete', .01); k.card('mosaic', (0, 1.32, -.475), (3.6, 1.9)); [k.box((s * 1.95, 1.2, .1), (.14, 2.3, 1.3), 'concrete', .01) for s in (-1, 1)]; k.box((0, 2.42, .3), (4.5, .16, 2.2), 'concrete', .02); k.box((0, .52, -.18), (3.0, .06, .42), 'plank', .01); [k.box((q, .28, -.18), (.12, .46, .36), 'concrete', 0) for q in (-1.2, 1.2)]
        k.tube([(2.7, 0, 1.2), (2.7, 2.7, 1.2)], .035, 'dark', 6); k.box((2.7, 2.42, 1.2), (.44, .64, .03), 'dark', .005); k.card('bus_sign', (2.7, 2.42, 1.22), (.4, .6)); k.card('bus_sign', (2.7, 2.42, 1.18), (.4, .6), (180, 0, 0)); k.lathe((-2.5, .05, .9), [(.13, 0), (.19, .5), (.2, .52), (.17, .5), (.12, .1)], 'concrete', 10)


def kiosk(k, x, z):
    with k.at(x, -.08, z, 90):
        k.box((0, .45, 0), (2.4, .9, 2.0), 'blue', .02); k.card('kiosk', (0, 1.55, 1.005), (2.2, 1.3)); [k.card('kiosk', (s * 1.205, 1.55, 0), (1.8, 1.3), (90 * s, 0, 0)) for s in (-1, 1)]; k.box((0, 1.55, 0), (2.38, 1.36, 1.98), 'dark', 0); [k.box((sx * 1.18, 1.3, sz * .98), (.08, 1.7, .08), 'white', .01) for sx in (-1, 1) for sz in (-1, 1)]; k.box((0, .92, 1.12), (2.3, .05, .3), 'tin', .01)
        k.box((0, 2.42, .1), (2.8, .42, 2.5), 'blue', .03); u = PRINTS['sign_press']; k.card('sign_press', (0, 2.42, 1.36), (.34 * u[2] / u[3], .34)); k.box((0, 2.66, .1), (2.9, .06, 2.6), 'tin', .01)
        with k.named('Night'): k.box((0, 2.18, 1.2), (1.8, .03, .06), 'bulb', 0)


def traffic_light(k, x, z, yaw):
    with k.at(x, -.1, z, yaw):
        k.tube([(0, 0, 0), (0, 3.3, 0)], .05, 'dark', 8); k.box((0, 3.0, .08), (.28, .86, .22), 'dark', .03)
        for i, c in enumerate(('red', 'brown', 'green')): k.lathe((0, 3.26 - i * .26, .19), [(.085, 0), (0, .012)], c, 12, (0, 90, 0)); k.tube([(-.10, 3.30 - i * .26, .2), (0, 3.37 - i * .26, .30), (.10, 3.30 - i * .26, .2)], .012, 'dark', 4)
        k.lathe((0, 2.74, .205), [(.08, 0), (0, .01)], 'glow_go', 12, (0, 90, 0)); k.card('cross_sign', (.0, 2.1, .07), (.55, .55)); k.box((0, 2.1, .055), (.57, .57, .02), 'tin', .004)


def bench(k, x, z, yaw):
    with k.at(x, -.08, z, yaw): [k.box((0, .44, -.15 + i * .13), (1.7, .045, .11), 'plank', .008) for i in range(4)]; [k.box((0, .62 + i * .16, -.27 - i * .03), (1.7, .11, .04), 'plank', .008) for i in range(3)]; [k.box((s * .65, .22, .05), (.07, .44, .5), 'dark', .01) for s in (-1, 1)]


def garages(k, x, z, yaw, count):
    with k.at(x, -.12, z, yaw):
        w = count * 3.1; k.box((0, 1.25, -2.8), (w, 2.5, 5.6), 'wall_brick', 0, skip='-z', loose=False); k.box((0, 2.56, -2.7), (w + .2, .12, 6.0), 'roof_tar', 0)
        for i in range(count): k.card('garage', (-w / 2 + 1.55 + i * 3.1, 1.12, .015), (2.6, 2.1)); k.box((-w / 2 + 1.55 + i * 3.1, 2.24, .04), (2.8, .14, .1), 'concrete', 0)


def ground(k, x0, x1, z0, z1, y, material, step=3.0):
    xs, zs = np.linspace(x0, x1, max(2, round((x1 - x0) / step) + 1)), np.linspace(z0, z1, max(2, round((z1 - z0) / step) + 1)); one = k.chart(); mat, uv = k.spot(material, 9); k.new()
    for a, b in zip(xs, xs[1:]):
        for c, d in zip(zs, zs[1:]): p = [(a, y, d), (b, y, d), (b, y, c), (a, y, c)]; k.face(mat, p, [(0, 1, 0)] * 4, uv(np.array(p)[:, [0, 2]]), (one, [(a, d), (b, d), (b, c), (a, c)]))


def kerb(k, a, b, high=.0, wide=.15):
    a, b = np.array(a, float), np.array(b, float); long = np.linalg.norm(b - a); n = max(1, round(long / 3)); yaw = np.degrees(np.arctan2(-(b - a)[1], (b - a)[0]))
    for i in range(n): m = a + (b - a) * (i + .5) / n; k.box((m[0], high - .10, m[1]), (long / n - .012, .20, wide), 'concrete', .012, yaw=yaw)


# ---- The street ---------------------------------------------------------------------------------------------
ROAD, WALK, LAWN, YARD = -.15, -.07, -.09, -.12
def street():
    k = Town(12); k.tints = {}
    ground(k, -11.2, -4.0, -72, 66, ROAD, 'asphalt'); ground(k, -4.0, -.16, -72, 66, WALK, 'pavement', 2.0); ground(k, -14.6, -11.2, -72, 66, WALK, 'pavement', 2.4); ground(k, -23.0, -14.6, -72, 66, LAWN, 'lawn'); ground(k, -110, -23.0, -100, 90, -.16, 'lawn', 9)
    kerb(k, (-4.0, 66), (-4.0, -72)); kerb(k, (-11.2, 66), (-11.2, -72)); kerb(k, (-14.6, 66), (-14.6, -72), -.03, .1)
    for z in np.arange(-70, 64, 4.0):
        if not -16.4 < z < -10.6: k.box((-7.6, ROAD + .004, z), (.12, .008, 1.9), 'zebra', 0, skip='-y')
    for x in np.arange(-10.7, -4.2, 1.0): k.box((x, ROAD + .004, -13.5), (.5, .008, 2.8), 'zebra', 0, skip='-y')
    for x, z in ((-6.0, 2.4), (-9.4, -9.0), (-5.6, -22.0)): k.lathe((x, ROAD, z), [(.36, 0), (.35, .012), (.30, .014), (0, .012)], 'dark', 16)
    # The other side: what is seen from the tables.
    old_house(k, -22.0, -4.5, 90); block(k, -27.0, 34, 90, 11, 5, 'wall_panel', balconies=(1, 4, 6, 9), entrances=(2, 8)); block(k, -26.0, -39.5, 90, 13, 5, 'wall_brick', balconies=(1, 3, 6, 9, 11), entrances=(4, 8), colors=('beige', 'teal', 'white')); garages(k, -40, 12.5, 90, 3)
    # Far houses of nine floors, a chimney and the tower of the TV.
    for x, z, n, f in ((-64, 26, 9, 9), (-70, -8, 7, 9), (-62, -44, 10, 9), (-76, 48, 8, 12)): block(k, x, z, 90, n, f, 'wall_panel', deep=12, balconies=(1, n - 2), far=True, colors=('beige', 'blue'))
    k.lathe((-84, 0, -26), [(2.0, 0), (1.2, 34), (1.35, 34.4), (1.1, 34.4)], 'wall_brick', 14)
    with k.at(-78, 0, 13):
        for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1)): k.tube([(sx * 3, 0, sz * 3), (sx * 1.2, 22, sz * 1.2), (sx * .5, 46, sz * .5)], .16, 'signal', 5)
        for y in np.arange(4, 46, 4.0):
            r = np.interp(y, (0, 22, 46), (3, 1.2, .5)); r2 = np.interp(y + 4, (0, 22, 46), (3, 1.2, .5)); c = 'white' if int(y / 8) % 2 else 'signal'
            for (a, b), (d, e) in zip(((-1, -1), (1, -1), (1, 1), (-1, 1)), ((1, -1), (1, 1), (-1, 1), (-1, -1))): k.tube([(a * r, y, b * r), (d * r, y, e * r)], .08, c, 4); k.tube([(a * r, y, b * r), (d * r2, y + 4, e * r2)], .07, c, 4)
        k.tube([(0, 45, 0), (0, 56, 0)], .12, 'white', 5)
        with k.named('Night'): [k.lathe((0, y, 0), [(0, -.4), (.42, 0), (0, .4)], 'glow_red', 8) for y in (23, 46, 56)]
    # In front of the door of the cafe: a yard, a lawn and one more house.
    ground(k, -.16, 34, .16, 12.0, WALK, 'pavement', 2.4); ground(k, -.16, 34, 12.0, 18.5, YARD, 'yard'); ground(k, -.16, 34, 18.5, 27.0, LAWN, 'lawn'); kerb(k, (-.1, 12.0), (34, 12.0)); kerb(k, (-.1, 18.5), (34, 18.5)); block(k, 11.0, 27.0, 180, 11, 5, 'wall_light', balconies=(1, 4, 6, 9), entrances=(2, 8), colors=('blue', 'white', 'rust')); ground(k, -.16, 60, 27.0, 66, -.13, 'lawn', 6); ground(k, 34, 60, .16, 27, -.13, 'lawn', 6)
    bench(k, 1.4, 9.6, 180); bench(k, 7.0, 9.6, 180); [k.lathe((x, WALK, 9.7), [(.13, 0), (.19, .5), (.2, .52), (.17, .5), (.12, .1)], 'concrete', 10) for x in (2.7, 8.3)]
    # Behind the cafe: cars and one more house.
    ground(k, -.16, 34, -23.5, -13.1, YARD, 'yard'); ground(k, -.16, 34, -31.5, -23.5, LAWN, 'lawn'); kerb(k, (-.1, -23.5), (34, -23.5)); block(k, 12.5, -31.5, 0, 11, 5, 'wall_brick', balconies=(2, 4, 7, 9), entrances=(1, 6), colors=('white', 'blue', 'beige')); ground(k, -.16, 60, -72, -31.5, -.13, 'lawn', 6); ground(k, 6.6, 60, -13.1, .16, -.13, 'lawn', 6); ground(k, 34, 60, -31.5, -13.1, -.13, 'lawn', 6)
    # Trees. The rows are not even: somebody planted them on a Saturday.
    for x, z, c, h in ((-13.0, 9.5, 'yellow', 6.4), (-12.9, 1.6, 'orange', 5.6), (-13.1, -10.4, 'yellow', 6.6), (-13.0, -27.5, 'orange', 6.0), (-13.0, -36, 'yellow', 6.8), (-13.0, 19, 'green', 6.6), (-2.6, -17.5, 'yellow', 6.0), (-2.6, -28, 'orange', 6.4), (-2.7, 9.0, 'yellow', 6.2), (-2.6, 21, 'orange', 6.4), (-2.6, -40, 'green', 6.4), (-13.0, 30, 'orange', 6.4)): tree(k, x, z, c, h, 1.9)
    for x, z, c, h in ((-18.6, 14.5, 'birch', 8.6), (-19.4, 17.8, 'birch', 9.4), (-17.8, 24, 'rust', 8), (-18.4, 38, 'yellow', 8.4), (-19.2, -20.6, 'birch', 9.6), (-18.0, -23.2, 'birch', 8.8), (-18.6, -33, 'green', 8.4), (-18.2, -46, 'orange', 8.6), (-31, 13.5, 'orange', 9), (-36, 16, 'yellow', 10), (3.8, 21.4, 'yellow', 7.6), (9.2, 22.6, 'birch', 8.4), (16, 21.6, 'orange', 7.6), (22, 22, 'green', 8), (2.0, -26, 'orange', 7.4), (8.6, -27, 'yellow', 7.8), (17, -26, 'green', 7.4)): tree(k, x, z, c, h, 2.3, 90, 'birch' if c == 'birch' else 'bark')
    for i in range(34): x, z = k.rng.uniform(-60, -44), -66 + i * 3.8; tree(k, x, z, ('rust', 'yellow', 'green', 'orange')[k.rng.integers(4)], k.rng.uniform(8, 12), 3.6, 26, y=-.2)
    # A hedge under the window, and bushes along the houses.
    for i, z in enumerate(np.arange(.9, -10.6, -.55)): bush(k, -.76 + k.rng.normal(0, .05), z, .46, k.rng.uniform(.66, .84), count=17)
    k.box((-.76, WALK - .02, -4.8), (.9, .1, 12.2), 'bark', .02)
    for z in (*np.arange(8.2, -17, -3.0), *np.arange(-22, -58, -3.4), *np.arange(18, 50, 3.4)): bush(k, -19.6 + k.rng.normal(0, .5), z + k.rng.normal(0, .5), .8, k.rng.uniform(.8, 1.3), ('bush', 'rust', 'bush')[k.rng.integers(3)], LAWN, 18)
    for x in np.arange(1.0, 27, 2.6): bush(k, x, 24.6 + k.rng.normal(0, .3), .8, k.rng.uniform(.8, 1.2), 'bush', LAWN, 16); bush(k, x, -29.4 + k.rng.normal(0, .3), .8, k.rng.uniform(.8, 1.2), 'bush', LAWN, 16)
    # Poles, wires and small things.
    zs = [-58, -47, -36, -25, -14, -3, 8, 19, 30, 41]; [lamp_post(k, -11.75, z) for z in zs]; wires(k, -11.75, zs, 6.55); bus_stop(k, -13.2, -20.5); kiosk(k, -13.3, 5.6); traffic_light(k, -3.5, -11.6, 0); traffic_light(k, -11.75, -15.6, 180); bench(k, -13.9, -6.6, 90); bench(k, -13.9, -1.6, 90)
    # Leaves nobody sweeps. They lie along the kerbs and under the trees.
    for i in range(620):
        lane = k.rng.integers(6); x, y = ((k.rng.normal(-3.75, .12), WALK), (k.rng.normal(-11.5, .14), WALK), (k.rng.uniform(-3.8, -1.3), WALK), (k.rng.uniform(-14.4, -11.5), WALK), (k.rng.uniform(-3, 12), WALK), (k.rng.uniform(0, 12), WALK))[lane]; z = k.rng.uniform(-30, 18) if lane < 4 else k.rng.uniform(.6, 11.6); a, s = k.rng.uniform(0, 7), k.rng.uniform(.035, .06); c = LEAVES[('yellow', 'orange', 'rust')[k.rng.integers(3)]]
        p = [(x + s * (u * np.cos(a) - v * np.sin(a)), y + .006 + k.rng.uniform(0, .012), z + s * (u * np.sin(a) + v * np.cos(a))) for u, v in ((-1.2, 0), (0, .8), (1.2, 0), (0, -.8))]; k.new(); k.face('leaf', p, [(0, 1, 0)] * 4, np.full((4, 2), .5)); k.tints[len(k.parts[k.group]) - 1, k.group] = np.array([c] * 4) * k.rng.uniform(.6, .95)
    return k


# ---- Soft shadow and the file ------------------------------------------------------------------------------
to_blender = lambda p: np.stack([p[:, 0], -p[:, 2], p[:, 1]], 1)
RAYS = np.random.default_rng(3).normal(size=(40, 3)); RAYS = unit(RAYS)


def shade(parts, reach):
    """How much of the sky every corner sees: 1 is all of it."""
    solid = [f for f in parts if f[0] not in ('leaves', 'leaf', 'lit', 'shadow')]; points = np.concatenate([f[1] for f in solid]); at = np.cumsum([0] + [len(f[1]) for f in solid]); tree = BVHTree.FromPolygons(points.tolist(), [list(range(a, b)) for a, b in zip(at, at[1:])]); known = {}; out = []
    for f in parts:
        row = np.ones(len(f[1]))
        if f[0] not in ('leaves', 'leaf', 'lit', 'shadow'):
            middle = f[1].mean(0)
            for i, (p, n) in enumerate(zip(f[1], f[2])):
                key = (*np.round(p, 2), *np.round(n, 1))
                if key not in known: start = p * .97 + middle * .03 + n * .02; way = RAYS[RAYS @ n > .12]; way = way[:14]; known[key] = 1 - sum(max(0, 1 - h / reach) for h in (tree.ray_cast(start.tolist(), w.tolist(), reach)[3] for w in way) if h is not None) / max(1, len(way))
                row[i] = known[key]
        out.append(.34 + .66 * row ** 1.1)
    return out


def build(name, parts, tints, reach):
    ids = {}; verts, faces, uvs, normals, mats, colors, names = [], [], [], [], [], [], []
    for i, (f, dark) in enumerate(zip(parts, shade(parts, reach))):
        mat, p, n, q, piece = f[:5]; tint = tints.get(i); color = tint if tint is not None else dark[:, None] * np.ones(3); face = []
        for v in to_blender(p):
            key = (piece, *np.round(v, 5))
            if key not in ids: ids[key] = len(verts); verts.append(v)
            face.append(ids[key])
        if len(set(face)) < 3: continue
        if len(set(face)) < len(face): keep = [j for j in range(len(face)) if face[j] not in face[:j]]; face = [face[j] for j in keep]; n, q, color = n[keep], q[keep], color[keep]
        if mat not in names: names.append(mat)
        faces.append(face); mats.append(names.index(mat)); uvs.extend(q); normals.extend(to_blender(n)); colors.extend(np.concatenate([color, np.ones((len(color), 1))], 1))
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); [me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m)) for m in names]; me.polygons.foreach_set('material_index', mats); me.polygons.foreach_set('use_smooth', [True] * len(faces)); uv = np.array(uvs); uv[:, 1] = 1 - uv[:, 1]; me.uv_layers.new(name='UVMap').data.foreach_set('uv', uv.ravel())
    layer = me.color_attributes.new('Shade', 'BYTE_COLOR', 'CORNER'); layer.data.foreach_set('color', np.array(colors).ravel()); assert len(me.loops) == len(normals); me.normals_split_custom_set(np.array(normals).tolist()); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); print(name, len(faces), 'faces', sum(len(f) - 2 for f in faces), 'triangles', names); return o


def write(path, objects):
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in objects]; bpy.ops.export_scene.gltf(filepath=str(path), export_format='GLB', use_selection=True, export_apply=False, export_yup=True, export_materials='EXPORT', export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_animations=False)


bpy.ops.wm.read_factory_settings(use_empty=True); only = sys.argv[-1] if sys.argv[-1] in ('cars', 'street') else ''
if only != 'street':
    for i, name in enumerate(('sedan', 'hatch', 'wagon', 'van')): car = Car(name, i); write(OUT / f'{name}.glb', [build(name, car.k.parts['Room'], {}, .55)])
if only != 'cars': k = street(); objects = {g: build('Street' if g == 'Room' else g, parts, {i: t for (i, group), t in k.tints.items() if group == g}, 3.2) for g, parts in k.parts.items()}; write(OUT / 'street.glb', [objects['Room']]); write(OUT / 'night.glb', [objects['Night']])
print('done')
