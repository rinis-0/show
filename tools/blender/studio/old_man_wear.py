"""The old man: a good suit of a director, a shirt, a tie and polished shoes, cut along a ready body, and their paint.
Called from cast.py, the common parts are in wear.py and man_wear.py, the head is in old_man_head.py."""
import sys
from pathlib import Path

import numpy as np
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ready_body as body
import studio
from man_wear import TROUSERS_HEM, ManClothes, dress, shoe_edge
from paint import clouds, color, crease, line, lit, mix, noise, skin
from ready_body import MAN, fade, ramp
from wear import light, paint_hand

# The sleeve of the shirt looks out from under the sleeve of the jacket.
HEM, CUFF, SLEEVE = -.755, -.655, -.640
BUTTONS = -.405, -.505
# Triangles of the light meshes.
UPPER, HAND, TROUSERS = 2700, 560, 1500
NECK = .012
# The collar of the shirt is closed. Angles and heights from the front to the back.
FOLD = ((0, .25, 1), (.05, .66, np.pi)), ((0, .3, .6, 1), (-.058, -.014, .022, .032))
LOW = ((0, .12, .25, 1), (.24, .46, .80, np.pi)), ((0, .12, .3, .6, 1), (-.102, -.080, -.040, -.008, .004))


def opening(p):
    """Distance to the edge of the jacket on the chest: above zero is the jacket, below is the shirt."""
    x, y, d = np.abs(p[..., 0]), p[..., 1], p[..., 2]
    front = (x - np.interp(y, (-.80, BUTTONS[0] - .004, -.30, -.20, -.10, -.03, .02), (-.80, -.004, .030, .054, .072, .082, .105))) * .93
    back = .002 - y + .25 * np.maximum(x - .06, 0)
    k = ramp(d, -.035, .005)
    return front * k + back * (1 - k)


def fronts(p):
    """Below zero is the gap between the two halves of the jacket under the lower button."""
    x, y, d = np.abs(p[..., 0]), p[..., 1], p[..., 2]
    gap = np.interp(y, (HEM - .03, HEM, HEM + .03, HEM + .08, BUTTONS[1] - .015, BUTTONS[1] + .02), (.115, .078, .046, .026, .0, -.03))
    return np.where(d > .0, x - gap, 1.)


class Outfit(ManClothes):
    def __init__(self, blend):
        super().__init__(blend, MAN)
        p, arm = self.p, self.arm
        # Not much is left of the muscles: a flat chest, thinner arms, round sloping shoulders.
        trunk = (1 - ramp(arm, .1, .6)) * ramp(-p[:, 1], .02, .10)
        q = body.smooth(p, self.pairs, 34, trunk * (p[:, 1] > -.75))
        q[:, 2] += .018 * np.exp(-((p[:, 1] + .48) / .12) ** 2) * ramp(p[:, 2], .0, .09) * trunk
        q[:, 2] -= .010 * np.exp(-((p[:, 1] + .20) / .10) ** 2) * ramp(p[:, 2], .0, .09) * trunk
        self.p = q
        self.drape = body.Drape(q, arm, -.10, HEM - .02, .10, .020)

    def upper(self):
        p, y = self.p.copy(), self.p[:, 1]
        cloth = ramp(opening(p), -.004, .010)
        sleeve = self.arm
        p = body.smooth(p, self.pairs, 22, sleeve * cloth)
        n = body.normals_of(p, self.faces)
        p += n * (.014 * cloth + (.005 - .015 * ramp(y, -.066, -.045)) * (1 - cloth))[:, None]
        # A little padding in the shoulders, straight sleeves, the cuff of the shirt is narrower.
        p += n * (.005 * np.exp(-((np.abs(p[:, 0]) - .165) / .045) ** 2) * ramp(y, -.12, -.05) * cloth)[:, None]
        p += n * (sleeve * (.009 * ramp(-y, .16, .34) - .009 * ramp(-y, -SLEEVE - .004, -SLEEVE + .004)))[:, None]
        # The trunk hangs from the shoulders, a little narrower at the waist.
        angle, far = np.arctan2(p[:, 0], p[:, 2]), np.hypot(p[:, 0], p[:, 2])
        hang = self.drape.at(angle, y) - .009 * (1 - cloth) - .006 * np.exp(-((y + .40) / .07) ** 2) * np.abs(np.sin(angle))
        hang += .012 * ramp(-y, .54, -HEM)
        k = ramp(-y, .13, .23) * (1 - ramp(sleeve, .15, .7))
        wide = far * (1 - k) + np.maximum(hang, far * .9) * k
        p[:, [0, 2]] *= (wide / np.maximum(far, 1e-6))[:, None]
        p = body.smooth(p, self.pairs, 6, ramp(-y, .12, .2) * cloth * (1 - sleeve))
        o = self.mesh('upper', p, (y < NECK + .03) & (y > HEM - .05))
        body.cut(o, NECK, True)
        body.cut(o, CUFF, False, lambda arm: arm > .5)
        body.cut(o, HEM, False, lambda arm: arm <= .5)
        arm = np.array([v.groups[0].weight if v.groups else 0 for v in o.data.vertices])
        body.trim(o, np.where(arm > .5, 1., fronts(studio.points_of(o))))
        body.islands_smaller_than(o, 200)
        return o

    def lapels(self, around, across, upper):
        """The lapels and the collar of the jacket, one sheet for each side from the upper button to the middle of the back."""
        tree = BVHTree.FromPolygons([v.co[:] for v in upper.data.vertices], [f.vertices[:] for f in upper.data.polygons])
        # The way from the button, the place and the direction where the sheet looks: along the fold and along the outer edge.
        at = (0, .20, .40, .56, .60, .64, .78, .90, 1)
        fold = [(.003, -.402, .15), (.026, -.310, .15), (.050, -.215, .13), (.064, -.142, .10), (.067, -.124, .09), (.070, -.106, .08), (.080, -.022, .0), (.058, .016, -.065), (0, .024, -.085)]
        edge = [(.012, -.410, .15), (.066, -.318, .15), (.108, -.222, .13), (.122, -.146, .10), (.094, -.122, .09), (.116, -.104, .07), (.118, -.040, -.01), (.078, -.026, -.085), (0, -.020, -.105)]
        look = [(0, 0, 1), (0, 0, 1), (.05, 0, 1), (.15, .1, 1), (.2, .15, 1), (.25, .25, 1), (.35, 1, .25), (.45, .6, -.8), (0, .4, -1)]
        us = np.unique(np.concatenate([np.linspace(0, 1, around + 1), at]))
        curve = lambda rows, u: np.array([np.interp(u, at, [r[i] for r in rows]) for i in range(3)])
        points, faces, w = [], [], across + 1
        for sign in (-1, 1):
            base = len(points)
            for u in us:
                a, b, way = curve(fold, u), curve(edge, u), curve(look, u)
                way /= np.linalg.norm(way)
                for j in range(across + 1):
                    v = j / across
                    q = a * (1 - v) + b * v
                    hit = tree.ray_cast(studio.to_blender(q + way * .25).tolist(), studio.to_blender(-way).tolist())[0]
                    q = studio.from_blender(np.array(hit)) if hit else q
                    # Rolls out at the fold and lies down to the edge.
                    q = q + way * (.0045 + .0065 * (1 - v) ** 2 + .0030 * np.sin(np.pi * v))
                    points.append(q * (sign, 1, 1))
            for i in range(len(us) - 1):
                for j in range(across):
                    q = [base + i * w + j, base + i * w + j + 1, base + (i + 1) * w + j + 1, base + (i + 1) * w + j]
                    faces.append(q if sign > 0 else q[::-1])
        o = studio.mesh_object('lapel', np.array(points), faces)
        uv = o.data.uv_layers.new().data
        for f in o.data.polygons:
            for loop, v in zip(f.loop_indices, f.vertices):
                half, v = divmod(v, len(us) * w)
                uv[loop].uv = (.02 + .96 * us[v // w], .01 + .5 * half + .48 * (v % w) / across)
        self.thick(o, .003)
        return o

    def tie(self, along, across, upper):
        """A knot under the collar and a strip that goes under the button."""
        tree = BVHTree.FromPolygons([v.co[:] for v in upper.data.vertices], [f.vertices[:] for f in upper.data.polygons])
        rows = []
        for y in (-.070, -.080, -.098, -.112, -.118, *np.linspace(-.13, BUTTONS[0] + .014, along)):
            half, off = (np.interp(-y, (.070, .080, .098, .112, .118, .20, .43), v) for v in ((.0185, .0195, .0165, .0135, .0130, .0240, .0350), (.006, .013, .016, .013, .006, .005, .004)))
            # Under the lapels it gets narrow, the end is behind the button.
            rows.append((y, min(half, np.interp(y, (BUTTONS[0], -.30, -.20), (.004, .036, .060))), off))
        points = []
        for y, half, off in rows:
            for t in np.linspace(-1, 1, across + 1):
                hit = tree.ray_cast(studio.to_blender(np.array([t * half, y, .4])).tolist(), studio.to_blender(np.array([0, 0, -1.])).tolist())[0]
                z = studio.from_blender(np.array(hit))[2] if hit else .08
                points.append((t * half, y, z + off * (1 - .55 * t * t)))
        w = across + 1
        faces = [(i * w + j, (i + 1) * w + j, (i + 1) * w + j + 1, i * w + j + 1) for i in range(len(rows) - 1) for j in range(across)]
        o = studio.mesh_object('tie', np.array(points), faces)
        uv = o.data.uv_layers.new().data
        for f in o.data.polygons:
            for loop, v in zip(f.loop_indices, f.vertices):
                uv[loop].uv = (.02 + .96 * (v % w) / across, .98 - .96 * (v // w) / (len(rows) - 1))
        o.data.shade_smooth()
        return o


def shapes(blend):
    """The detailed meshes and the light ones."""
    outfit = Outfit(blend)
    upper = outfit.upper()
    high = {'upper': upper, 'hand': outfit.hand(), 'trousers': outfit.trousers(.032), 'shoe': outfit.shoe(40, 40, shoe_edge, .008, .01),
            'collar': outfit.collar(40, 8, upper, FOLD, LOW), 'lapel': outfit.lapels(60, 8, upper), 'tie': outfit.tie(30, 8, upper)}
    for o in high.values():
        o.data.shade_smooth()
        o.name += '_high'
    low = {'upper': light(high['upper'], 'upper', UPPER, True), 'hand': light(high['hand'], 'hand', HAND),
           'trousers': light(high['trousers'], 'trousers', TROUSERS, True), 'shoe': outfit.shoe(14, 12, shoe_edge, .008, .01),
           'collar': outfit.collar(9, 2, upper, FOLD, LOW), 'lapel': outfit.lapels(8, 2, upper), 'tie': outfit.tie(5, 2, upper)}
    for name in ('upper', 'hand', 'trousers'):
        studio.unwrap(low[name], .008)
    return high, low


def with_thighs(x, y, d):
    """The jacket ends on the thighs: in front it lies down on them when he sits, behind it stays on the seat."""
    # In front exactly like the trousers under it, or the thighs would come through.
    return fade((-y - .545 - .03 * ramp(-d, -.02, .06)) / .13) * (1 - .45 * ramp(-d, .0, .08))


def wear(rig, blend):
    """Puts the body and the clothes on the skeleton. blend: the file of Human Base Meshes."""
    high, low = shapes(blend)
    makers = {'upper': paint_upper, 'trousers': paint_trousers, 'hand': paint_old_hand, 'shoe': paint_shoe,
              'collar': paint_collar, 'lapel': paint_lapel, 'tie': paint_tie}
    dress(rig, NAME, high, low, makers, SIZES, with_thighs, ('collar', 'lapel', 'tie'))


# The paint, see paint.py.

# Who wears it, and how much of the badge on the lapel is seen.
NAME, BADGE = 'old_man', 1.0
SKIN = color(166, 137, 122)
SUIT, STRIPE = color(54, 53, 57), color(84, 82, 82)
SHIRT = color(168, 164, 156)
TIE, DOT = color(74, 41, 42), color(138, 116, 92)
HORN = color(44, 36, 32)
SHOE = color(38, 32, 31)
SIZES = {'upper': 512, 'trousers': 256, 'hand': 256, 'shoe': 128, 'collar': 128, 'lapel': 256, 'tie': 128}


def suiting(across, at):
    """Dark wool with a thin pale stripe. across: meters across the cloth."""
    twill = np.sin(2 * np.pi * (across + at[..., 1]) / .0042)
    c = SUIT * (1 + .05 * clouds(at, .10, 3) + .035 * noise(at, .004, 9) + .025 * twill)[..., None]
    return mix(c, STRIPE, .34 * line((across / .019) % 1 - .5, .075) * (.8 + .4 * noise(at, .005, 10)))


def button(c, x, y, r=.0085):
    """A button of horn with four holes, x and y from its middle."""
    far = np.hypot(x, y)
    c = c * (1 - .45 * np.clip(1 - np.hypot(x, y + .002) / (r * 1.45), 0, 1))[..., None]
    c = mix(c, HORN * (1.25 - .25 * (np.abs(far - r * .72) < r * .14) + .25 * ramp(y, -r, r))[..., None], (far < r) * 1.0)
    return mix(c, color(20, 17, 16), (np.hypot(np.abs(x) - r * .22, np.abs(y) - r * .22) < r * .13) * 1.0)


def paint_upper(at, normal, open_, relief, arm):
    x, y, d = at[..., 0], at[..., 1], at[..., 2]
    side = np.abs(x)
    sleeve = ramp(arm, .42, .58)
    trunk = 1 - sleeve
    edge = opening(at)
    # The arms move away from the sides, so they leave no shadow there.
    beside = np.maximum(ramp(side, .09, .13) * trunk, sleeve) * ramp(-y, .14, .22)
    open_ = 1 - (1 - open_) * (1 - .72 * beside)
    front = ramp(d, .0, .03)
    round_arm = np.arctan2(side - MAN.arm_x, d) * .062
    across = np.where(sleeve > .5, round_arm, np.where(d > 0, side, .30 - side) + .0095)
    wool = suiting(across, at)

    folds = np.zeros_like(x)
    wave = noise(at, .06, 11) * .014
    for h, slant, power in ((-.345, .18, .6), (-.378, -.12, .9), (-.408, .14, 1.), (-.440, -.16, .7), (-.22, .25, .35), (-.590, .12, .4)):
        folds += sleeve * power * (.45 + .55 * ramp(d, -.03, .04)) * crease(y - h - slant * d + wave, .015)
    # The cloth is pulled to the button.
    for slope, power in ((.30, .8), (-.25, .7), (.75, .45)):
        folds += trunk * power * front * ramp(side, .012, .04) * (1 - ramp(side, .08, .15)) * crease(y - BUTTONS[0] - slope * side + wave * .5, .013)
    folds += trunk * .7 * ramp(side, .08, .13) * front * crease(y + .21 + 1.0 * (side - .15) + wave * .5, .014) * (y > -.34)
    folds += trunk * .5 * ramp(-d, .02, .05) * crease(side - .11 + .12 * (y + .2) + wave, .019) * ramp(-y, .08, .14) * ramp(y, -.50, -.34)
    wool = wool * (1 + .22 * folds)[..., None]
    # Seams: the sleeve, the middle of the back, the darts, the sides.
    seam = line(arm - .42, .07) * ramp(-y, .02, .05) * (1 - ramp(-y, .19, .23))
    seam = np.maximum(seam, trunk * line(x, .0028) * (d < 0) * .8)
    seam = np.maximum(seam, trunk * line(side - .088 - .06 * np.abs(y + .42), .0024) * front * ramp(-y, .27, .30) * (1 - ramp(-y, .53, .55)) * .7)
    seam = np.maximum(seam, trunk * line(np.arctan2(d, side), .025) * (y < -.25) * .6)
    seam = np.maximum(seam, trunk * line(side - .012, .0030) * front * (y < BUTTONS[0] + .01) * (y > BUTTONS[1] - .02) * (x > 0) * 1.3)
    wool = wool * (1 - .38 * seam)[..., None]
    # Pockets with flaps, and one on the chest with a handkerchief.
    flap = (np.abs(side - .108) < .052) * front * trunk
    top = -.560 + .06 * (side - .108)
    wool = wool * (1 - flap * (.55 * line(y - top, .0032) + .42 * line(y - top + .040, .0045) + .06 * (np.abs(y - top + .020) < .020)))[..., None]
    wool = wool * (1 - .45 * line(np.abs(side - .108) - .052, .003) * (np.abs(y - top + .020) < .021) * front * trunk)[..., None]
    px, py = x - .114, y + .262 + .12 * (x - .114)
    wool = mix(wool, SHIRT * (.98 + .20 * crease(px + .25 * py, .010) + .05 * noise(at, .006, 5))[..., None], (np.abs(px) < .023) * (py > 0) * (py < .010 + .0045 * np.cos(px * 210)) * front * trunk)
    wool = wool * (1 - front * trunk * (np.abs(px) < .027) * (.50 * line(py, .003) + .30 * line(py + .014, .0028)))[..., None]
    for h in BUTTONS:
        done = button(wool, x, y - h)
        wool = np.where((front * trunk > .5)[..., None], done, wool)
    for h in (.012, .027, .042):
        done = button(wool, d + .030, y - SLEEVE - h, .0052)
        wool = np.where(((sleeve > .5) & (side > MAN.arm_x))[..., None], done, wool)
    # Edges of the cloth.
    wool = wool * (1 - .35 * line(np.where(sleeve > .5, y - SLEEVE, 9), .004) - .22 * trunk * line(y - HEM - .004, .006))[..., None]

    # The shirt: on the chest and at the cuffs.
    cloth = SHIRT * (1 + .04 * clouds(at, .05, 31) + .02 * noise(at, .004, 32) + .10 * crease(y + .5 * side + wave, .022) * (side > .02))[..., None]
    cloth = cloth * (1 - .5 * ramp(edge, -.024, .0) * (sleeve < .5))[..., None]
    bare = skin(at, SKIN)
    under = np.where((y > np.interp(side, (0, .03, .06), (-.050, -.034, -.010)))[..., None], bare, cloth)
    c = np.where((edge > 0)[..., None], wool, under)
    band = sleeve * ramp(SLEEVE - y, -.0008, .0008)
    c = mix(c, cloth * (1 - .30 * ramp(y, SLEEVE - .006, SLEEVE))[..., None], band)
    return lit(c, normal, open_, relief)


def paint_lapel(at, normal, open_, relief):
    x, y, d = at[..., 0], at[..., 1], at[..., 2]
    side = np.abs(x)
    # The stripes go along the lapel, on the collar around the neck.
    notch = y + .124 - .30 * (side - .067)
    along_ = side - np.interp(y, (-.41, -.31, -.215, -.142), (.003, .026, .050, .064))
    c = suiting(np.where(notch < 0, along_, np.hypot(side, d + .03) + .004), at) * 1.06
    c = c * (1 - .62 * line(notch, .0035) * (d > .0))[..., None]
    # A small badge of the factory.
    bx, by = x + .092, y + .192
    far = np.hypot(bx, by * .9)
    c = c * (1 - .4 * np.clip(1 - np.hypot(bx, by + .002) / .011, 0, 1))[..., None]
    c = mix(c, color(150, 126, 82) * (1 + .3 * ramp(by, -.006, .006))[..., None], (far < .0072) * BADGE)
    c = mix(c, color(104, 44, 42), (far < .0050) * BADGE)
    c = mix(c, color(160, 140, 98), ((np.abs(bx) < .0010) | (np.abs(by) < .0010)) * (far < .0042) * BADGE)
    return lit(c, normal, open_, relief)


def paint_collar(at, normal, open_, relief):
    c = SHIRT * (1.03 + .04 * clouds(at, .03, 33) + .02 * noise(at, .004, 34))[..., None]
    return lit(c, normal, .35 + .65 * open_, relief * .4, .8)


def paint_tie(at, normal, open_, relief):
    x, y = at[..., 0], at[..., 1]
    c = TIE * (1 + .06 * clouds(at, .03, 35) + .05 * np.sin(2 * np.pi * (x + y) / .0032))[..., None]
    # Small dots in rows, not on the knot.
    u, v = (x + y) / .017, (x - y) / .017
    far = np.hypot(u % 1 - .5, v % 1 - .5)
    c = mix(c, DOT, ramp(-far, -.17, -.11) * .85)
    c = c * (1 - .55 * line(y + .1165, .006) + .22 * crease(x - .25 * (y + .13), .008) * ramp(y, -.21, -.13))[..., None]
    return lit(c, normal, open_, relief)


def paint_old_hand(at, normal, open_, relief):
    c = paint_hand(at, normal, open_, relief, MAN, SKIN)
    # Veins and spots of age on the back of the hand.
    y, d = (at[..., 1] - MAN.wrist_y) / MAN.hand, at[..., 2] / MAN.hand
    outer = ramp(normal[..., 0], .1, .6) * np.exp(-((y + .055) / .035) ** 2)
    vein = np.maximum(line(d - .012 + .10 * (y + .05) + .004 * noise(at, .02, 36), .0032), line(d - .034 - .16 * (y + .05) + .004 * noise(at, .02, 37), .0030))
    c = mix(c, color(118, 108, 112), vein * outer * .42)
    return mix(c, color(116, 84, 66), ramp(noise(at, .0075, 38), .52, .74) * outer * .48)


def paint_trousers(at, normal, open_, relief):
    x, y, d = at[..., 0], at[..., 1], at[..., 2]
    side = np.abs(x)
    angle = np.arctan2(side - MAN.leg_x, d)
    c = suiting(angle * .078 + .0095, at)
    folds = np.zeros_like(x)
    wave = noise(at, .06, 44) * .016
    for h, slant, power in ((-1.00, .25, .5), (-1.04, -.22, .6), (-1.075, .20, .5)):
        folds += power * (.35 + .65 * ramp(-d, -.03, .04)) * crease(y - h - slant * d + wave, .014)
    for h, slant, power in ((-1.40, .2, .5), (-1.435, -.16, .7)):
        folds += power * crease(y - h - slant * d * np.sign(x) + wave, .013)
    for slope, power in ((.55, .7), (.95, .8), (1.5, .5)):
        folds += power * ramp(d, -.02, .04) * ramp(-y, .67, .72) * (1 - ramp(side, .06, .13)) * crease(y + .735 - slope * (side - .01) + wave * .6, .012)
    c = c * (1 + .20 * folds)[..., None]
    # Ironed: a sharp line in front and behind.
    sharp = np.minimum(np.abs(angle), np.pi - np.abs(angle)) * .078
    c = c * (1 + ramp(-y, .74, .86) * (.17 * line(sharp - .0015, .0030) - .14 * line(sharp - .006, .005)))[..., None]
    c = c * (1 - .30 * np.maximum(line(np.abs(angle) - np.pi / 2, .05), line(side, .003) * (y > -.76)))[..., None]
    c = mix(c, c * (.82, .80, .78), ramp(-y, 1.42, 1.50) * .6)
    # The shadow of the jacket.
    c = c * (1 - .30 * (1 - ramp(-y, -HEM, -HEM + .05)) * ramp(side - .02, 0, .05))[..., None]
    return lit(c, normal, open_, relief)


def paint_shoe(at, normal, open_, relief):
    x, y, d = at[..., 0] - MAN.leg_x, at[..., 1] - MAN.floor, at[..., 2]
    c = SHOE * (1 + .06 * clouds(at, .04, 1))[..., None]
    # Polished: a soft spot of light on the toe and on the heel.
    c = c + 46 * (np.exp(-((d - .118) / .020) ** 2 - ((x - .004) / .018) ** 2) * ramp(normal[..., 1], .2, .8))[..., None]
    c = c + 16 * (np.exp(-((d + .055) / .02) ** 2) * ramp(np.abs(normal[..., 0]), .2, .8) * (y > .03))[..., None]
    for at_, power in ((.055, .6), (.068, .8)):
        c = c * (1 + .22 * power * crease(d - at_ - .1 * np.abs(x) + noise(at, .02, 5) * .004, .005) * ramp(y, .02, .04))[..., None]
    c = c * (1 - .45 * line(d - .098 + 2.2 * x ** 2, .0022))[..., None]
    for at_ in (.012, .024, .036, .048):
        c = mix(c, color(22, 19, 19), line(d - at_ - .25 * np.abs(x), .0030) * (np.abs(x) < .021) * ramp(normal[..., 1], .2, .5))
    c = mix(c, color(24, 21, 21), (y < .020) * 1.0)
    return lit(c, normal, open_, relief, .8)
