"""What the clothes of men have in common: trousers, the collar of a shirt, the weights of the bones. See wear.py for all people."""
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ready_body as body
import studio
from ready_body import MAN, fade, ramp
from wear import Clothes, paint, skin_hand, skin_shoe, twin

TROUSERS_TOP, TROUSERS_HEM = -.52, MAN.floor + .040


def shoe_edge(d):
    """The height of the edge of the shoe along the foot."""
    return MAN.floor + np.interp(d, (-.10, -.06, .0, .04, .075, .11, .16), (.088, .090, .086, .088, .080, .062, .05))


class ManClothes(Clothes):
    def trousers(self, front=.020):
        """Straight and soft: they hang from the seat and the thighs and break over the shoes. front: how much shorter they are in front."""
        p, y = self.p.copy(), self.p[:, 1]
        s = self.size
        p = body.smooth(p, self.pairs, 14, y < -.60)
        p += body.normals_of(p, self.faces) * (.008 + .004 * ramp(-y, .6, .75))[:, None]
        side = np.where(self.p[:, 0] < 0, -1., 1.)
        x, d = p[:, 0] * side - s.leg_x - .004, p[:, 2]
        middle = np.interp(y, (-1.45, -1.03, -.75), (-.012, -.008, .0))
        d = d - middle
        far = np.hypot(x, d)
        # The width of a leg from the thigh down to the hem.
        wide = np.interp(y, (TROUSERS_HEM - .05, -1.40, -1.03, -.80, -.70), (.069, .068, .073, .083, .0))
        wide = wide * (1 + .10 * np.abs(np.cos(np.arctan2(x, d))) ** 2)
        wide = wide + .004 * np.sin(y * 95) * ramp(-y, 1.30, 1.42)
        k = ramp(-y, .74, .92)
        new = far + (np.maximum(far, wide) - far) * k
        # Between the legs the cloth stays on its own side.
        nx = x * new / np.maximum(far, 1e-6)
        p[:, 0] = side * np.maximum(nx + s.leg_x + .004, .006 * k)
        p[:, 2] = d * new / np.maximum(far, 1e-6) + middle
        p = body.smooth(p, self.pairs, 6, y < -.72)
        o = self.mesh('trousers', p, (self.arm < .4) & (y < TROUSERS_TOP) & (y > TROUSERS_HEM - .04))
        body.cut(o, TROUSERS_HEM, False)
        # They lie on the shoes in front and reach lower behind.
        for v in o.data.vertices:
            v.co.z += front * float(ramp(-v.co.y, -.02, .06) * ramp(-v.co.z, -TROUSERS_HEM - .10, -TROUSERS_HEM))
        body.islands_smaller_than(o, 200)
        return o

    def collar(self, around, across, upper, fold, low):
        """The collar of the shirt. fold and low: the angle and the height of the fold and of the lower edge from the front to the back, as points for np.interp."""
        tree = BVHTree.FromPolygons([v.co[:] for v in upper.data.vertices], [f.vertices[:] for f in upper.data.polygons])
        neck = self.mesh('neck', self.p, (self.p[:, 1] < .10) & (self.p[:, 1] > -.12) & (self.arm < .2))
        skin_tree = BVHTree.FromPolygons([v.co[:] for v in neck.data.vertices], [f.vertices[:] for f in neck.data.polygons])
        bpy.data.objects.remove(neck, do_unlink=True)
        axis = np.array([0, 0, -.030])

        def hit(t, angle, y, ease):
            way = np.array([np.sin(angle), 0, np.cos(angle)])
            start = axis + (0, y, 0) + way * .30
            at = t.ray_cast(studio.to_blender(start).tolist(), studio.to_blender(-way).tolist())[0]
            return studio.from_blender(np.array(at)) + way * ease if at else axis + (0, y, 0) + way * (.07 + ease)
        points, faces, w = [], [], across + 1
        for sign in (-1, 1):
            base = len(points)
            for i in range(around + 1):
                u = i / around                                   # from the front to the back
                (fold_angle, fold_y), (low_angle, low_y) = [[np.interp(u, *line_) for line_ in edge] for edge in (fold, low)]
                a = hit(skin_tree, sign * fold_angle, fold_y, .009)
                b = hit(tree, sign * low_angle, low_y, .009)
                for j in range(across + 1):
                    v = j / across
                    q = a * (1 - v) + b * v
                    q = q + (q - axis) * (1, 0, 1) / max(np.hypot(*(q - axis)[[0, 2]]), 1e-6) * .010 * np.sin(np.pi * v) ** .8
                    points.append(q)
            for i in range(around):
                for j in range(across):
                    q = [base + i * w + j, base + i * w + j + 1, base + (i + 1) * w + j + 1, base + (i + 1) * w + j]
                    faces.append(q if sign > 0 else q[::-1])
        o = studio.mesh_object('collar', np.array(points), faces)
        uv = o.data.uv_layers.new().data
        for f in o.data.polygons:
            for loop, v in zip(f.loop_indices, f.vertices):
                half, v = divmod(v, (around + 1) * w)
                uv[loop].uv = (.02 + .96 * (v // w) / around, .01 + .5 * half + .48 * (v % w) / across)
        self.thick(o, .0022)
        return o

    @staticmethod
    def thick(o, much):
        """A sheet gets a back side."""
        studio.only(o)
        m = o.modifiers.new('thick', 'SOLIDIFY')
        m.thickness, m.offset = much, -1
        bpy.ops.object.modifier_apply(modifier='thick')
        o.data.shade_smooth()


TRUNK = ['Spine', 'Hips', 'LegLeft', 'LegRight']


def trunk_weights(x, y, d, legs):
    """legs: how much goes with the thighs."""
    chest = fade((y + .58) / .42)
    right = fade((x + .05) / .10)
    return [chest * (1 - legs), (1 - chest) * (1 - legs), legs * (1 - right), legs * right]


def skin_upper(rig, o, legs):
    """legs: how much of the hem goes with the thighs, for a place on the cloth."""
    x, y, d = studio.points_of(o).T
    arm = np.array([v.groups[0].weight if v.groups else 0 for v in o.data.vertices])
    o.vertex_groups.clear()
    low = fade((-y + MAN.elbow_y + .06) / .12)
    trunk = [w * (1 - arm) for w in trunk_weights(x, y, d, legs(x, y, d))]
    names, weights = list(TRUNK), trunk
    for side, mine in (('Left', x < 0), ('Right', x >= 0)):
        names += ['Arm' + side, 'Arm' + side + 'Bend']
        weights += [arm * (1 - low) * mine, arm * low * mine]
    rig.skin(o, names, np.stack(weights, 1))


def skin_trousers(rig, o):
    x, y, d = studio.points_of(o).T
    # In front the cloth bends higher than on the seat.
    thigh = fade((-y - .545 - .03 * ramp(-d, -.02, .06)) / .13)
    low = fade((-y + MAN.knee_y + .07) / .14)
    trunk = trunk_weights(x, y, d, thigh)
    knees = [trunk[2] * low, trunk[3] * low]
    weights = trunk[:2] + [trunk[2] * (1 - low), trunk[3] * (1 - low)] + knees
    rig.skin(o, TRUNK + ['LegLeftBend', 'LegRightBend'], np.stack(weights, 1))


def dress(rig, person, high, low, makers, sizes, legs, on_chest=('collar',)):
    """Paints the clothes and puts them on the skeleton. legs: see skin_upper. on_chest: the parts that only go with the chest."""
    paint(high, low, person, makers, sizes, MAN)
    for o in high.values():
        bpy.data.objects.remove(o, do_unlink=True)
    skin_upper(rig, low['upper'], legs)
    skin_trousers(rig, low['trousers'])
    for name in on_chest:
        rig.skin(low[name], ['Spine'], np.ones((len(low[name].data.vertices), 1)))
    for name, put in (('hand', skin_hand), ('shoe', skin_shoe)):
        left = twin(low[name], name + '_left')
        low[name].name = name + '_right'
        for o in (left, low[name]):
            o.vertex_groups.clear()
        put(rig, low[name], 'Right', MAN)
        put(rig, left, 'Left', MAN)
