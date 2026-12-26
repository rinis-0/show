"""The tape editor: an old sweater over a shirt, corduroys and worn shoes, cut along a ready body, and their paint.
Called from cast.py, the common parts are in wear.py and man_wear.py, the head is in man_head.py."""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ready_body as body
import studio
from man_wear import TROUSERS_HEM, ManClothes, dress, shoe_edge
from paint import clouds, color, crease, line, lit, mix, noise, skin
from ready_body import MAN, ramp
from wear import light, paint_hand

HEM, CUFF = -.665, -.638
# Triangles of the light meshes.
UPPER, HAND, TROUSERS = 2500, 560, 1500
# The end of the neck in this mesh. The head has a neck of its own that goes over it.
NECK = .012
# The collar of the shirt lies over the neck of the sweater, the upper button is open. Angles and heights from the front to the back.
FOLD = ((0, .25, 1), (.17, .72, np.pi)), ((0, .3, .6, 1), (-.052, -.012, .020, .030))
LOW = ((0, .25, 1), (.38, .86, np.pi)), ((0, .12, .3, .6, 1), (-.112, -.090, -.052, -.024, -.016))


def opening(p):
    """Distance to the edge of the sweater: above zero is the sweater, below is the shirt in the neck."""
    x, y, d = np.abs(p[..., 0]), p[..., 1], p[..., 2]
    front = (x - np.interp(y, (-.70, -.185, -.17, -.10, -.03, .02), (-.70, -.012, .004, .040, .072, .105))) * .9
    back = -.012 - y + .25 * np.maximum(x - .06, 0)
    k = ramp(d, -.035, .005)
    return front * k + back * (1 - k)


class Outfit(ManClothes):
    def __init__(self, blend):
        super().__init__(blend, MAN)
        p, arm = self.p, self.arm
        # An ordinary man sits a lot: less chest, a little belly.
        trunk = (1 - ramp(arm, .1, .6)) * ramp(-p[:, 1], .02, .10)
        q = body.smooth(p, self.pairs, 26, trunk * (p[:, 1] > -.75))
        q[:, 2] += .026 * np.exp(-((p[:, 1] + .46) / .13) ** 2) * ramp(p[:, 2], .0, .09) * trunk
        self.p = q
        self.drape = body.Drape(q, arm, -.10, HEM - .02, .17, .016)

    def upper(self):
        p, y = self.p.copy(), self.p[:, 1]
        cloth = ramp(opening(p), -.004, .010)
        sleeve = self.arm
        p = body.smooth(p, self.pairs, 14, sleeve * cloth)
        n = body.normals_of(p, self.faces)
        # The neck goes into the neck of the head.
        p += n * (.013 * cloth + (.005 - .015 * ramp(y, -.066, -.045)) * (1 - cloth))[:, None]
        # Wide sleeves: the cloth gathers over the cuff.
        full = sleeve * (.008 * ramp(-y, .20, .34) + .006 * np.exp(-((y - CUFF - .075) / .035) ** 2))
        p += n * full[:, None]
        # The trunk hangs from the shoulders and the hem holds it at the hips.
        angle, far = np.arctan2(p[:, 0], p[:, 2]), np.hypot(p[:, 0], p[:, 2])
        hang = self.drape.at(angle, y) - .009 * (1 - cloth)
        hang += .016 * np.exp(-((y - HEM - .080) / .035) ** 2) - .005 * ramp(-y, -HEM - .055, -HEM - .03)
        k = ramp(-y, .13, .23) * (1 - ramp(sleeve, .15, .7))
        wide = far * (1 - k) + np.maximum(hang, far * .9) * k
        p[:, [0, 2]] *= (wide / np.maximum(far, 1e-6))[:, None]
        p = body.smooth(p, self.pairs, 5, ramp(-y, .12, .2) * cloth)
        o = self.mesh('upper', p, (y < NECK + .03) & (y > HEM - .05))
        body.cut(o, NECK, True)
        body.cut(o, CUFF, False, lambda arm: arm > .5)
        body.cut(o, HEM, False, lambda arm: arm <= .5)
        body.islands_smaller_than(o, 200)
        return o

def shapes(blend):
    """The detailed meshes and the light ones."""
    outfit = Outfit(blend)
    upper = outfit.upper()
    high = {'upper': upper, 'hand': outfit.hand(), 'trousers': outfit.trousers(), 'shoe': outfit.shoe(40, 40, shoe_edge, .008, .01),
            'collar': outfit.collar(40, 8, upper, FOLD, LOW)}
    for o in high.values():
        o.data.shade_smooth()
        o.name += '_high'
    low = {'upper': light(high['upper'], 'upper', UPPER, True), 'hand': light(high['hand'], 'hand', HAND),
           'trousers': light(high['trousers'], 'trousers', TROUSERS, True), 'shoe': outfit.shoe(14, 12, shoe_edge, .008, .01),
           'collar': outfit.collar(9, 2, high['upper'], FOLD, LOW)}
    for name in ('upper', 'hand', 'trousers'):
        studio.unwrap(low[name], .008)
    return high, low


def wear(rig, blend):
    """Puts the body and the clothes on the skeleton. blend: the file of Human Base Meshes."""
    high, low = shapes(blend)
    makers = {'upper': paint_upper, 'trousers': paint_trousers, 'hand': lambda *a: paint_hand(*a, MAN, SKIN), 'shoe': paint_shoe, 'collar': paint_collar}
    # The hem stays on the hips: when he sits, it lies down on the lap.
    dress(rig, NAME, high, low, makers, SIZES, lambda x, y, d: .22 * ramp(-y, .56, .66))


# The paint, see paint.py.

# Who wears it.
NAME = 'tape_editor'
SKIN = color(166, 134, 117)
WOOL, WOOL_EDGE = color(76, 73, 64), color(66, 63, 56)
CREAM, RUST = color(136, 126, 110), color(100, 66, 56)
SHIRT, STRIPE = color(150, 148, 146), color(98, 99, 112)
CORD = color(68, 58, 50)
SHOE = color(56, 42, 34)
SIZES = {'upper': 512, 'trousers': 256, 'hand': 256, 'shoe': 128, 'collar': 128}


def shirt(u, v, at):
    """A thin check. u, v: meters across and along the cloth."""
    c = SHIRT * (1 + .05 * clouds(at, .05, 31) + .02 * noise(at, .004, 32))[..., None]
    for w, size, power in ((u, .016, .55), (v, .016, .45)):
        c = mix(c, STRIPE, power * line((w / size) % 1 - .5, .10))
        c = mix(c, color(128, 96, 92), power * .5 * line((w / size + .5) % 1 - .5, .06))
    return c


def pattern(s, y):
    """The band across the chest: rows of diamonds between two stripes. Returns how much is cream and how much is rust."""
    h = (y + .262) / .046                                        # -1 to 1 over the band
    inside = (np.abs(h) < 1) * 1.0
    cell = np.abs((s / .040) % 1 - .5) * 2
    # Steps of the knitting, not a smooth line.
    step = np.round(np.abs(h) * 7) / 7
    cell = np.round(cell * 8) / 8
    diamond = (cell + step * 1.25 < .92) * inside
    heart = (cell + step * 1.25 < .42) * inside
    edges = ((np.abs(np.abs(h) - .90) < .09)) * 1.0
    dots = (np.abs(np.abs(h) - .90) < .06) * (np.abs((s / .010) % 1 - .5) < .22)
    return np.clip(diamond - heart + edges - dots, 0, 1), np.clip(heart + dots + inside * (1 - diamond) * (cell > .86) * (step < .3), 0, 1)


def paint_upper(at, normal, open_, relief, arm):
    x, y, d = at[..., 0], at[..., 1], at[..., 2]
    side = np.abs(x)
    sleeve = ramp(arm, .42, .58)
    trunk = 1 - sleeve
    edge = opening(at)
    # The arms move away from the sides, so they leave no shadow there.
    beside = np.maximum(ramp(side, .09, .13) * trunk, sleeve) * ramp(-y, .14, .22)
    open_ = 1 - (1 - open_) * (1 - .72 * beside)
    # Thick knitting: columns of stitches like small letters V.
    around_arm = np.arctan2(side - MAN.arm_x, d) * .062
    around_body = np.arctan2(x, d) * .165
    way = np.where(sleeve > .5, around_arm, around_body)
    column = (way / .0088) % 1 - .5
    stitch = np.cos(2 * np.pi * (y / .0075 + np.abs(column) * 1.1))
    knit = (.075 * stitch + .13 * (np.abs(column) * 2 - .5) * -1) * .9
    wool = WOOL * (1 + .08 * clouds(at, .12, 3) + .04 * noise(at, .006, 9))[..., None]
    wool = mix(wool, color(88, 82, 68), .30 * ramp(noise(at, .16, 8), -.2, .9))
    cream, rust = pattern(around_body, y)
    chest = trunk * ramp(side, .0, .001)
    wool = mix(wool, CREAM * (1 + .05 * clouds(at, .05, 14))[..., None], cream * chest * .92)
    wool = mix(wool, RUST, rust * chest * .92)
    wool = wool * (1 + knit)[..., None]
    # Little balls of wool and the rubbed elbows: he has worn it for years.
    balls = ramp(noise(at, .0045, 15), .62, .85) * ramp(noise(at, .05, 16), -.1, .5)
    wool = wool * (1 + .16 * balls)[..., None]
    rubbed = np.exp(-((y - MAN.elbow_y) / .05) ** 2) * ramp(-d, .0, .04) * sleeve
    wool = mix(wool, color(98, 93, 82), rubbed * .40 * (.7 + .5 * noise(at, .015, 4)))

    folds = np.zeros_like(x)
    wave = noise(at, .055, 11) * .014
    for h, slant, power in ((-.335, .18, .7), (-.368, -.12, 1.), (-.400, .14, 1.), (-.434, -.16, .8), (-.20, .25, .5), (-.255, -.20, .45), (-.515, .14, .6), (-.548, -.12, .8), (-.578, .10, .8)):
        folds += sleeve * power * (.45 + .55 * ramp(d, -.03, .04)) * crease(y - h - slant * d + wave, .014)
    for h, slant, power in ((-.36, .5, .35), (-.44, -.32, .5), (-.50, .28, .65), (-.545, -.20, .75), (-.578, .16, .8)):
        folds += trunk * power * ramp(side, .03, .12) * crease(y - h - slant * (side - .1) + wave, .017)
    # From the armpits.
    folds += trunk * .8 * ramp(side, .08, .13) * ramp(d, .0, .04) * crease(y + .20 + 1.0 * (side - .15) + wave * .5, .014) * (y > -.33)
    folds += trunk * .5 * ramp(-d, .02, .05) * crease(side - .11 + .12 * (y + .2) + wave, .019) * ramp(-y, .08, .14) * ramp(y, -.45, -.32)
    wool = wool * (1 + .24 * folds)[..., None]
    seam = line(arm - .42, .07) * ramp(-y, .02, .05) * (1 - ramp(-y, .19, .23))
    wool = wool * (1 - .32 * seam)[..., None]

    # Ribs at the cuffs, the hem and around the neck.
    cuff_from, hem_from = CUFF + .052, HEM + .055
    band = np.cos(2 * np.pi * way / .0085)
    cuff = np.where(sleeve > .5, ramp(cuff_from - y, 0, .003), ramp(hem_from - y, 0, .003))
    wool = mix(wool, WOOL_EDGE * (1 + .20 * band + .06 * clouds(at, .08, 6))[..., None], cuff)
    wool = wool * (1 - .38 * line(np.where(sleeve > .5, y - cuff_from, y - hem_from), .005))[..., None]
    border = (edge > 0) * (1 - ramp(edge, .0225, .0245))
    across = np.where(d > .02, y + side * .6, np.arctan2(x, d) * .08)
    wool = mix(wool, WOOL_EDGE * (1.02 + .18 * np.cos(2 * np.pi * across / .0080))[..., None], border)
    wool = wool * (1 - .42 * line(edge - .0245, .0035))[..., None]

    # The shirt in the neck: a strip with buttons, open at the top.
    cloth = shirt(x, y, at)
    cloth = cloth * (1 - .30 * line(side - .0125, .0016) * (y < -.09))[..., None]
    for h in (-.112, -.158):
        far = np.hypot(x, y - h)
        cloth = cloth * (1 - .35 * np.clip(1 - np.hypot(x, y - h + .002) / .0085, 0, 1))[..., None]
        cloth = mix(cloth, color(176, 170, 160) * (1 - .3 * (np.abs(far - .0038) < .0008))[..., None], (far < .0056) * 1.0)
    bare = skin(at, SKIN)
    bare = bare * (1 - .16 * np.exp(-(x / .012) ** 2 - ((y + .062) / .013) ** 2))[..., None]
    throat = (y + .104) * .42 - side
    under = np.where(((throat > 0) | (y > -.02))[..., None], bare, cloth)
    under = under * (1 - .40 * np.clip(1 - np.abs(throat) / .006, 0, 1) * (y < -.02))[..., None]
    under = under * (1 - .50 * ramp(edge, -.018, .0))[..., None]
    c = np.where((edge > 0)[..., None], wool, under)
    return lit(c, normal, open_, relief)


def paint_collar(at, normal, open_, relief):
    x, y, d = at[..., 0], at[..., 1], at[..., 2]
    around = np.arctan2(x, d + .03) * .085
    c = shirt(around + y * .25, y - np.abs(around) * .2, at)
    c = c * (1.02 + .05 * clouds(at, .03, 33))[..., None]
    return lit(c, normal, open_, relief, .9)


def paint_trousers(at, normal, open_, relief):
    x, y, d = at[..., 0], at[..., 1], at[..., 2]
    side = np.abs(x)
    angle = np.arctan2(side - MAN.leg_x, d)
    # Corduroy: soft ribs along the leg.
    ribs = np.cos(2 * np.pi * angle * .078 / .0070)
    c = CORD * (1 + .10 * ribs + .08 * clouds(at, .13, 41) + .035 * noise(at, .006, 42))[..., None]
    # Bald knees and a shine on the seat.
    worn = .55 * np.exp(-((y - MAN.knee_y - .01) / .075) ** 2) * ramp(d, .0, .06) + .35 * np.exp(-((y + .80) / .10) ** 2) * ramp(d, .02, .07) + .4 * np.exp(-((y + .70) / .08) ** 2) * ramp(-d, .05, .10)
    c = mix(c, color(100, 87, 76), worn * (.75 + .4 * noise(at, .02, 43)))
    folds = np.zeros_like(x)
    wave = noise(at, .06, 44) * .016
    for h, slant, power in ((-.985, .25, .6), (-1.02, -.22, .8), (-1.055, .20, .8), (-1.09, -.20, .5)):
        folds += power * (.35 + .65 * ramp(-d, -.03, .04)) * crease(y - h - slant * d + wave, .014)
    for h, slant, power in ((-1.33, .2, .4), (-1.375, -.2, .8), (-1.41, .22, 1.), (-1.445, -.16, .9)):
        folds += power * crease(y - h - slant * d * np.sign(x) + wave, .013)
    # Rays from the crotch.
    for slope, power in ((.55, .8), (.95, .9), (1.5, .6)):
        folds += power * ramp(d, -.02, .04) * ramp(-y, .67, .72) * (1 - ramp(side, .06, .13)) * crease(y + .735 - slope * (side - .01) + wave * .6, .012)
    folds += .35 * ramp(d, .03, .07) * crease(side - MAN.leg_x - .012 + wave * .5, .014) * ramp(-y, .74, .82)
    c = c * (1 + .24 * folds)[..., None]
    seams = np.maximum(line(np.abs(angle) - np.pi / 2, .05), line(side, .003) * (y > -.76))
    c = c * (1 - .30 * seams)[..., None]
    c = c * (1 - .28 * line(y - TROUSERS_HEM - .034 - .020 * ramp(d, -.02, .06), .0025))[..., None]
    c = mix(c, c * (.80, .78, .76), ramp(-y, 1.40, 1.50) * .8)
    # The shadow of the sweater.
    c = c * (1 - .5 * (1 - ramp(-y, -HEM, -HEM + .05)))[..., None]
    return lit(c, normal, open_, relief)


def paint_shoe(at, normal, open_, relief):
    x, y, d = at[..., 0] - MAN.leg_x, at[..., 1] - MAN.floor, at[..., 2]
    c = SHOE * (1 + .09 * clouds(at, .04, 1) + .05 * noise(at, .004, 2))[..., None]
    c = mix(c, color(98, 78, 64), .45 * ramp(d, .06, .13) * ramp(normal[..., 1], .1, .9))
    c = mix(c, color(96, 82, 72), .40 * ramp(d, .09, .15) * ramp(noise(at, .012, 8), .0, .8))
    # Where the foot bends.
    for at_, power in ((.052, .6), (.064, .9), (.076, .7)):
        c = c * (1 + .24 * power * crease(d - at_ - .1 * np.abs(x) + noise(at, .02, 5) * .004, .005) * ramp(y, .02, .04))[..., None]
    # The toe cap and the laces.
    c = c * (1 - .40 * line(d - .098 + 2.2 * x ** 2, .0022))[..., None]
    for at_ in (.012, .024, .036, .048):
        c = mix(c, color(34, 27, 24), line(d - at_ - .25 * np.abs(x), .0030) * (np.abs(x) < .021) * ramp(normal[..., 1], .2, .5))
    c = mix(c, color(30, 26, 25), (y < .020) * 1.0)
    c = mix(c, color(104, 86, 68), line(y - .0215, .0022) * .7)
    return lit(c, normal, open_, relief, .8)
