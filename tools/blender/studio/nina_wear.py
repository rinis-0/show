"""Nina: the clothes cut along a ready body, and their paint. Called from cast.py, the common part is in wear.py."""
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ready_body as body
import studio
from paint import clouds, color, crease, line, lit, mix, noise, skin
from ready_body import WOMAN, fade, ramp
from wear import Clothes, light, paint, paint_hand, skin_hand, skin_leg, skin_shoe, twin

HEM, CUFF, SKIRT_TOP, SKIRT_HEM = -.605, -.572, -.42, -.955
# Triangles of the light meshes.
UPPER, HAND, LEG = 3000, 560, 520
# How much lower the head sits than on the other bodies, and how much wider the neck of the model is made.
LOWER_HEAD, WIDE_NECK = .057, 1.15
BUST = body.Bust(side=.066, height=-.232, reach=.181, wide=.066, rise=.100, falls=.070, stretch=.130)
# How much shorter the hair is under the jaw, so that it still lies on the shoulders.
SHORTER_HAIR = .015


def opening(p):
    """Distance to the edge of the cardigan: above zero is the cardigan, below is what it leaves open."""
    x, y, d = np.abs(p[..., 0]), p[..., 1], p[..., 2]
    front = x - np.interp(y, (-.60, -.33, -.20, -.05), (.036, .038, .058, .083))
    back = np.maximum(x - .083, -.028 - y)
    k = ramp(d, -.02, .02)
    return front * k + back * (1 - k)


def neckline(p):
    """Below zero is the skin over the top. A soft V for the evening, down to the chest."""
    return -.207 + 1.25 * np.sqrt(p[..., 0] ** 2 + .0004) - p[..., 1]


class Dress(Clothes):
    def __init__(self, blend):
        super().__init__(blend, WOMAN)
        self.skirt_drape = body.Drape(self.p, self.arm, SKIRT_TOP, SKIRT_HEM - .02, .05, .012)
        self.drape = body.Drape(self.p, self.arm, -.10, HEM - .02, .10, .014)

    def upper(self):
        p, y = self.p.copy(), self.p[:, 1]
        cloth = ramp(opening(p), -.004, .010)
        sleeve = self.arm
        # A sleeve does not show the muscles.
        p = body.smooth(p, self.pairs, 9, sleeve * cloth)
        n = body.normals_of(p, self.faces)
        p += n * (.010 * cloth + .003 * (1 - cloth) * (neckline(p) > 0))[:, None]
        # The trunk hangs from the shoulders.
        angle, far = np.arctan2(p[:, 0], p[:, 2]), np.hypot(p[:, 0], p[:, 2])
        hang = np.maximum(self.drape.at(angle, y), np.where(y < SKIRT_TOP, self.skirt_drape.at(angle, y) + .012, 0))
        hang -= .008 * (1 - cloth)
        # The waist: the cloth comes back to the body under the chest.
        hang *= 1 - np.exp(-((y + .395) / .070) ** 2) * (.15 * ramp(np.cos(angle), .0, .8) + .07 * np.abs(np.sin(angle)))
        k = ramp(-y, .11, .20) * (1 - ramp(sleeve, .15, .7))
        wide = far * (1 - k) + np.maximum(hang, far * .9) * k
        p[:, [0, 2]] *= (wide / np.maximum(far, 1e-6))[:, None]
        p = body.smooth(p, self.pairs, 4, ramp(-y, .12, .2) * cloth)
        p[:, 2] += body.bust(p, BUST) * (1 - sleeve)
        # The knitted cuff is a little wider than the wrist.
        cuff = ramp(-y, .53, .555) * (sleeve > .5)
        p += n * (.004 * cuff)[:, None]
        p[:, 0] *= 1 + (WIDE_NECK - 1) * ramp(y, -.06, -.015) * (np.abs(p[:, 0]) < .1)
        # The neck ends under the jaw of the model and goes on straight up into the head of Nina.
        jaw = np.interp(self.p[:, 2], (-.07, -.02, .03, .07), (.06, .035, -.012, -.028))
        o = self.mesh('upper', p, (y < jaw) & (y > HEM - .05))
        self.raise_neck(o)
        # Straight edges at the cuffs and the hem.
        body.cut(o, CUFF, False, lambda arm: arm > .5)
        body.cut(o, HEM, False, lambda arm: arm <= .5)
        body.islands_smaller_than(o, 200)
        return o

    @staticmethod
    def raise_neck(o):
        b = bmesh.new()
        b.from_mesh(o.data)
        rim = [e for e in b.edges if e.is_boundary and min(v.co.z for v in e.verts) > -.1]
        for height, narrow in ((.05, .97), (.09, .97)):
            new = bmesh.ops.extrude_edge_only(b, edges=rim)['geom']
            for v in (g for g in new if isinstance(g, bmesh.types.BMVert)):
                v.co = (v.co.x * narrow, v.co.y * narrow, max(v.co.z, height))
            rim = [g for g in new if isinstance(g, bmesh.types.BMEdge)]
        bmesh.ops.recalc_face_normals(b, faces=b.faces[:])
        b.to_mesh(o.data)
        b.free()

    def leg(self):
        p, y = self.p.copy(), self.p[:, 1]
        p = body.smooth(p, self.pairs, 3, y < -.7)
        p += body.normals_of(p, self.faces) * .002
        # The toes are inside of the shoe, nobody sees them.
        return self.mesh('leg', p, (y < -.80) & (self.p[:, 0] > .002) & (self.p[:, 2] < .10) & (y > WOMAN.floor + .02))

    def skirt(self, around, rows):
        # The rows are closer to each other at the edge of the cardigan, where a sitting person bends.
        y = np.interp(np.linspace(0, 1, rows), (0, .25, .375, .5, 1), (SKIRT_TOP, HEM + .045, HEM - .006, HEM - .04, SKIRT_HEM))
        angle = np.linspace(-np.pi, np.pi, around + 1)
        # Under the cardigan the skirt is narrower, or it would come through when she sits.
        under = .020 * ramp(y, HEM - .04, HEM - .008)
        grid = [(np.sin(a) * r, h, np.cos(a) * r) for h, less in zip(y, under) for a, r in zip(angle, self.skirt_drape.at(angle, np.full(around + 1, h)) - less)]
        # The turned edge under the hem: with points of its own, so the light does not go around it.
        w = around + 1
        grid += grid[-w:]
        grid += [(np.sin(a) * r, SKIRT_HEM + .012, np.cos(a) * r) for a, r in zip(angle, self.skirt_drape.at(angle, np.full(around + 1, SKIRT_HEM)) - .008)]
        faces = [(i * w + k, (i + 1) * w + k, (i + 1) * w + k + 1, i * w + k + 1) for i in range(rows + 1) if i != rows - 1 for k in range(around)]
        o = studio.mesh_object('skirt', np.array(grid), faces)
        uv = o.data.uv_layers.new().data
        for f in o.data.polygons:
            for loop, v in zip(f.loop_indices, f.vertices):
                uv[loop].uv = ((v % w) / around, .99 - .96 * (SKIRT_TOP - y[min(v // w, rows - 1)]) / (SKIRT_TOP - SKIRT_HEM))
        o.data.shade_smooth()
        return o


def shoe_edge(d):
    """The height of the edge of the shoe along the foot. It is cut low, the toe is closed."""
    return np.interp(d, (-.09, -.055, .0, .035, .062, .078), (-1.352, -1.357, -1.379, -1.386, -1.382, -1.33))


def trunk_weights(x, y, d, loose=0):
    """The same as for the other clothes: the hem goes with the thighs and has bones of its own behind.

    loose: how much of it hangs from the hips and does not follow the thighs."""
    chest = fade((y + .56) / .4)
    drape = fade((-y - .48) / .16)
    drape = drape * (1 - .05 * fade((-y - .76) / .16) * fade(d / .06))
    drape = drape * (1 - loose)
    right = .04 + .92 * fade((x + .09) / .18)
    # The game lifts these bones by a fixed way when she sits. Her legs fill the skirt, so the cloth takes less than half of it.
    behind = .42 * fade((.05 - d) / .13) * fade((-y - .56) / .2)
    legs = [drape * (1 - right), drape * right]
    return [chest * (1 - drape), (1 - chest) * (1 - drape)] + [w * (1 - behind) for w in legs] + [w * behind for w in legs]


TRUNK = ['Spine', 'Hips', 'LegLeft', 'LegRight', 'LegLeftHem', 'LegRightHem']


def skin_upper(rig, o):
    x, y, d = studio.points_of(o).T
    arm = np.array([v.groups[0].weight if v.groups else 0 for v in o.data.vertices])
    o.vertex_groups.clear()
    # The front of the cardigan hangs straight, or it would fold into the belly when she sits.
    low = fade((-y + WOMAN.elbow_y + .06) / .12)
    head = fade((y - .005) / .09) * (np.abs(x) < .1)
    trunk = [w * (1 - arm) for w in trunk_weights(x, y, d, .85 * ramp(d, -.03, .06))]
    trunk = [w * (1 - head) for w in trunk]
    names, weights = TRUNK + ['Head'], trunk + [head * (1 - arm)]
    for side, mine in (('Left', x < 0), ('Right', x >= 0)):
        names += ['Arm' + side, 'Arm' + side + 'Bend']
        weights += [arm * (1 - low) * mine, arm * low * mine]
    rig.skin(o, names, np.stack(weights, 1))


def skin_skirt(rig, o):
    rig.skin(o, TRUNK, np.stack(trunk_weights(*studio.points_of(o).T), 1))


def shapes(blend):
    """The detailed meshes and the light ones."""
    dress = Dress(blend)
    high = {'upper': dress.upper(), 'hand': dress.hand(), 'leg': dress.leg(), 'skirt': dress.skirt(72, 40), 'shoe': dress.shoe(40, 40, shoe_edge)}
    for o in high.values():
        o.data.shade_smooth()
        o.name += '_high'
    low = {'upper': light(high['upper'], 'upper', UPPER, True), 'hand': light(high['hand'], 'hand', HAND),
           'leg': light(high['leg'], 'leg', LEG), 'skirt': dress.skirt(26, 9), 'shoe': dress.shoe(14, 11, shoe_edge)}
    low['skirt'].name, low['shoe'].name = 'skirt', 'shoe'
    for name in ('upper', 'hand', 'leg'):
        studio.unwrap(low[name], .008)
    return high, low


def wear(rig, blend):
    """Puts the body and the clothes on the skeleton. blend: the file of Human Base Meshes."""
    high, low = shapes(blend)
    makers = {'upper': paint_upper, 'skirt': paint_skirt, 'leg': paint_leg, 'hand': lambda *a: paint_hand(*a, WOMAN, SKIN), 'shoe': paint_shoe}
    paint(high, low, 'nina', makers, SIZES, WOMAN)
    for o in high.values():
        bpy.data.objects.remove(o, do_unlink=True)
    skin_upper(rig, low['upper'])
    skin_skirt(rig, low['skirt'])
    for name, put in (('hand', skin_hand), ('leg', skin_leg), ('shoe', skin_shoe)):
        left = twin(low[name], name + '_left')
        low[name].name = name + '_right'
        for o in (left, low[name]):
            o.vertex_groups.clear()
        put(rig, low[name], 'Right', WOMAN)
        put(rig, left, 'Left', WOMAN)


# The paint, see paint.py.

SKIN = color(147, 122, 109)
WOOL, WOOL_EDGE = color(63, 55, 60), color(76, 67, 72)
TOP = color(35, 32, 38)
SKIRT = color(50, 50, 60)
STOCKING = color(39, 36, 42)
SHOE = color(52, 40, 40)


def paint_upper(at, normal, open_, relief, arm):
    x, y, d = at[..., 0], at[..., 1], at[..., 2]
    side = np.abs(x)
    sleeve = ramp(arm, .42, .58)
    edge = opening(at)
    # Knitting: ribs go down the body and along the sleeves.
    around_arm = np.arctan2(side - WOMAN.arm_x, d) * .052
    around_body = np.arctan2(x, d) * .15
    way = np.where(sleeve > .5, around_arm, around_body)
    rib = np.cos(2 * np.pi * way / .0125)
    stitch = np.cos(2 * np.pi * y / .0085 + np.pi * (rib > 0))
    wool = WOOL * (1 + .085 * rib + .035 * stitch + .07 * clouds(at, .11, 3) + .03 * noise(at, .006, 9))[..., None]
    # Rubbed elbows and shoulders.
    rubbed = np.exp(-((y - WOMAN.elbow_y) / .045) ** 2) * ramp(-d, .0, .035) * sleeve
    wool = mix(wool, color(88, 78, 82), rubbed * .35 * (.7 + .5 * noise(at, .015, 4)))

    folds = np.zeros_like(x)
    wave = noise(at, .05, 11) * .012
    for h, slant, power in ((-.325, .16, .8), (-.352, -.10, 1.), (-.378, .12, .9), (-.408, -.14, .6), (-.19, .22, .45), (-.235, -.18, .35), (-.50, .12, .5), (-.525, -.10, .45)):
        inner = .45 + .55 * ramp(d, -.03, .04)
        folds += sleeve * power * inner * crease(y - h - slant * d + wave, .0115)
    trunk = 1 - sleeve
    for h, slant, power in ((-.30, .5, .5), (-.36, -.3, .55), (-.41, .28, .7), (-.445, -.22, .6), (-.52, .2, .35)):
        folds += trunk * power * ramp(side, .045, .11) * crease(y - h - slant * (side - .1) + wave, .014)
    # From the armpit to the chest, and down the shoulder blades.
    folds += trunk * .75 * ramp(side, .07, .12) * ramp(d, .0, .04) * crease(y + .185 + 1.1 * (side - .13) + wave * .5, .012) * (y > -.30)
    folds += trunk * .5 * ramp(-d, .02, .05) * crease(side - .095 + .12 * (y + .2) + wave, .016) * ramp(-y, .08, .14) * ramp(y, -.42, -.30)
    wool = wool * (1 + .22 * folds)[..., None]

    # The seam of the sleeve.
    seam = line(arm - .42, .07) * ramp(-y, .02, .05) * (1 - ramp(-y, .17, .21))
    wool = wool * (1 - .35 * seam)[..., None]
    # Ribbed cuffs and hem.
    cuff = np.maximum(ramp(-y, -body_cuff(), -body_cuff() + .003) * (sleeve > .5), ramp(-y, .560, .563) * (sleeve < .5))
    band = np.cos(2 * np.pi * way / .0075)
    ribbed = WOOL_EDGE * (1 + .13 * band + .05 * clouds(at, .08, 6))[..., None]
    wool = mix(wool, ribbed, cuff)
    wool = wool * (1 - .4 * line(np.where(sleeve > .5, y - body_cuff(), y + .5615), .004))[..., None]
    # The edge along the opening, with ribs across it.
    border = (edge > 0) * (1 - ramp(edge, .0215, .0235))
    along = np.cos(2 * np.pi * y / .0075)
    wool = mix(wool, WOOL_EDGE * (1.03 + .10 * along + .05 * clouds(at, .08, 7))[..., None], border)
    wool = wool * (1 - .45 * line(edge - .0235, .0035) - .18 * ramp(edge, .021, .024) * (1 - ramp(edge, .026, .038)))[..., None]

    # Two patch pockets.
    front = ramp(d, .03, .05)
    px, py = side - .098, y + .505
    inside = np.maximum(np.abs(px) - .032, np.abs(py) - .036)
    pocket = (inside < 0) * front * (sleeve < .5)
    wool = wool * (1 + .05 * pocket)[..., None]
    top = pocket * (py > .023)
    wool = mix(wool, WOOL_EDGE * (1 + .13 * np.cos(2 * np.pi * px / .0075))[..., None], top)
    wool = wool * (1 - .42 * line(inside, .003) * front * (sleeve < .5) - .3 * line(py - .023, .003) * pocket
                   - .25 * front * (sleeve < .5) * (np.abs(px) < .034) * np.clip(1 - np.abs(py + .042) / .007, 0, 1))[..., None]

    # Five buttons on one side and holes on the other.
    for i in range(5):
        h = -.305 - i * .062
        c = np.stack([edge - .011, y - h], -1)
        far = np.hypot(c[..., 0], c[..., 1])
        here = (x < 0) & (d > 0) & (sleeve < .5)
        wool = wool * (1 - .5 * np.clip(1 - np.hypot(c[..., 0], c[..., 1] + .003) / .0115, 0, 1) * here)[..., None]
        shine = 1 + .35 * np.clip((c[..., 1] - c[..., 0]) / .007, -1, 1)
        button = color(46, 38, 38) * (shine * (1 - .35 * (np.abs(far - .0052) < .0010)))[..., None]
        wool = mix(wool, button, (far < .0078) * here * 1.0)
        holes = (np.abs(np.abs(c[..., 0]) - .0018) < .0011) & (np.abs(np.abs(c[..., 1]) - .0018) < .0011)
        wool = mix(wool, color(18, 14, 15), holes * here * 1.0)
        slot = (np.abs(c[..., 1]) < .0016) * (np.abs(c[..., 0]) < .0065) * (x > 0) * (d > 0) * (sleeve < .5)
        wool = wool * (1 - .5 * slot)[..., None]

    # The top under the cardigan.
    hem = neckline(at)
    jersey = TOP * (1 + .05 * np.cos(2 * np.pi * x / .005) + .10 * clouds(at, .06, 13))[..., None]
    for h, slant, power in ((-.30, .5, .5), (-.37, -.4, .7), (-.43, .35, .8), (-.49, -.3, .6)):
        jersey = jersey * (1 + .20 * power * crease(y - h - slant * x + wave, .012))[..., None]
    jersey = mix(jersey, TOP * 1.45, (hem < .0085) * (hem > 0) * 1.0)
    jersey = jersey * (1 - .45 * line(hem - .0095, .0025))[..., None]
    # The neck and the collar bones.
    bare = skin(at, SKIN)
    bone = -.052 - .10 * side + .55 * np.maximum(side - .03, 0) * .4
    hollow = np.exp(-((y - bone + .016) / .010) ** 2) * ramp(side, .012, .03) * (1 - ramp(side, .085, .11))
    ridge = np.exp(-((y - bone) / .007) ** 2) * ramp(side, .010, .025) * (1 - ramp(side, .085, .11))
    pit = np.exp(-(x / .012) ** 2 - ((y + .050) / .013) ** 2)
    cords = np.exp(-((side - .020 - .28 * np.maximum(y + .045, 0)) / .007) ** 2) * ramp(y, -.05, -.01)
    front_neck = ramp(d, -.01, .02)
    bare = bare * (1 + front_neck * (-.24 * hollow + .13 * ridge - .11 * pit + .06 * cords) - .34 * ramp(y, -.040, .015))[..., None]
    bare = mix(bare, color(170, 128, 116), .25 * front_neck * ramp(-y, .06, .12))
    bare = bare * (1 - .38 * np.clip(1 - hem * -1 / .012, 0, 1) * (hem < 0))[..., None]
    inner = np.where((hem > 0)[..., None] & (d > 0)[..., None], jersey, bare)
    # The cardigan throws a shadow on what is under it.
    inner = inner * (1 - .55 * ramp(edge, -.020, .0))[..., None]
    c = np.where((edge > 0)[..., None], wool, inner)
    return lit(c, normal, open_, relief)


def body_cuff():
    return CUFF + .045


def paint_leg(at, normal, open_, relief):
    x, y, d = at[..., 0], at[..., 1], at[..., 2]
    # A stretched stocking lets the leg through: more on the knee and the shin.
    thin = .5 * np.exp(-((y + .955) / .05) ** 2) * ramp(d, .0, .05) + .30 * ramp(d, .0, .035) * ramp(-y, 1.0, 1.08) * (1 - ramp(-y, 1.24, 1.3))
    thin = thin + .22 * np.exp(-((y + 1.10) / .07) ** 2) * ramp(-d, .02, .06)
    weave = 1 + .05 * np.cos(2 * np.pi * np.arctan2(x - WOMAN.leg_x, d) * .05 / .006) + .05 * clouds(at, .07, 2)
    c = mix(STOCKING * weave[..., None], color(112, 88, 82), thin * .55)
    for h, power in ((-1.318, .8), (-1.334, 1.), (-1.302, .5), (-.985, .4), (-1.0, .35)):
        c = c * (1 + .22 * power * crease(y - h - .25 * d * np.sign(np.sin(h * 900)) + noise(at, .03, 5) * .004, .005))[..., None]
    return lit(c, normal, open_, relief)


def paint_shoe(at, normal, open_, relief):
    y, d = at[..., 1], at[..., 2]
    top = shoe_edge(d)
    c = SHOE * (1 + .07 * clouds(at, .04, 1) + .04 * noise(at, .004, 2))[..., None]
    c = mix(c, color(98, 80, 76), .45 * np.exp(-((d - .105) / .03) ** 2) * ramp(normal[..., 1], .2, .9))
    # Scuffs on the toe.
    c = mix(c, color(92, 78, 74), .35 * ramp(d, .10, .14) * ramp(noise(at, .012, 8), .0, .8))
    c = mix(c, SHOE * .55, (y > top - .004) * (d < .07) * 1.0)
    # The strap across and its seam.
    c = c * (1 - .45 * line(d - .078, .0025) - .35 * line(y - top + .008, .0018) * (d < .07))[..., None]
    c = mix(c, color(24, 20, 21), (y < WOMAN.floor + .011) * 1.0)
    c = mix(c, color(70, 60, 56), line(y - WOMAN.floor - .012, .0018) * .8)
    return lit(c, normal, open_, relief, .8)


def paint_skirt(at, normal, open_, relief):
    x, y, d = at[..., 0], at[..., 1], at[..., 2]
    angle = np.arctan2(x, d)
    s = angle * .17
    # A herringbone.
    zig = np.abs((s / .016) % 1 - .5) * 2
    twill = np.cos(2 * np.pi * (y / .0085 + zig))
    c = SKIRT * (1 + .055 * twill + .08 * clouds(at, .12, 21) + .03 * noise(at, .005, 22))[..., None]
    c = mix(c, color(60, 54, 63), .25 * (noise(at, .18, 23) + .3))
    low = ramp(-y, .60, .95)
    folds = np.zeros_like(x)
    for a, power, width in ((-2.6, .6, .11), (-1.95, .8, .12), (-1.15, .8, .10), (-.62, .55, .09), (.35, .5, .10), (.85, .8, .11), (1.6, .7, .12), (2.3, .7, .11), (2.95, .5, .1)):
        bend = angle - a + .25 * noise(np.stack([y * 0 + a, y, y * 0], -1), .12, 24)
        folds += power * low * crease(np.mod(bend + np.pi, 2 * np.pi) - np.pi, width)
    for h, power in ((-.66, .35), (-.70, .25)):
        folds += power * (1 - ramp(np.abs(angle), 1.2, 1.7)) * crease(y - h - .05 * np.abs(angle) + noise(at, .06, 25) * .012, .011)
    c = c * (1 + .20 * folds)[..., None]
    seams = np.maximum(line(np.abs(angle) - 1.62, .016), line(np.pi - np.abs(angle), .014))
    c = c * (1 - .38 * seams)[..., None]
    c = c * (1 - .25 * line(y - SKIRT_HEM - .030, .0022) + .10 * line(y - SKIRT_HEM - .026, .0025))[..., None]
    c = c * (1 - .25 * ramp(-y, -SKIRT_HEM - .010, -SKIRT_HEM))[..., None]
    # The shadow of the cardigan.
    c = c * (1 - .5 * (1 - ramp(-y, -HEM, -HEM + .045)))[..., None]
    return lit(c, normal, open_, relief)


SIZES = {'upper': 512, 'skirt': 256, 'leg': 256, 'hand': 256, 'shoe': 128}
