"""What the clothes of all people have in common: a ready body, hands, shoes, weights of the bones and the baking of the paint.

Every mesh is made twice: a detailed one that only casts folds and shadows into the texture, and a light one for the game.
"""
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ready_body as body
import studio
from paint import color, mix, lit, skin
from ready_body import fade, ramp

PEOPLE = HERE.parents[2] / 'game' / 'assets' / 'people'


class Clothes:
    def __init__(self, blend, size):
        self.size = size
        points, self.faces = body.load(blend, size)
        self.p, self.arm, self.pairs = body.to_game(points, self.faces, size)
        self.normal = body.normals_of(self.p, self.faces)
        self.soft_arm = body.smooth(self.arm, self.pairs, 14)

    def mesh(self, name, points, keep):
        """The faces whose points are all kept."""
        chosen = [f for f in self.faces if all(keep[i] for i in f)]
        used = np.unique([i for f in chosen for i in f])
        number = {j: i for i, j in enumerate(used)}
        o = studio.mesh_object(name, points[used], [[number[i] for i in f] for f in chosen])
        # Remembers which points belong to the arm: a sleeve and the side of the body lie close to each other.
        group = o.vertex_groups.new(name='arm')
        for i, j in enumerate(used):
            group.add([i], float(self.soft_arm[j]), 'REPLACE')
        return o

    def hand(self):
        keep = (self.arm > .5) & (self.p[:, 1] < self.size.wrist_y + .094) & (self.p[:, 0] > 0)
        return self.mesh('hand', self.p, keep)

    def shoe(self, around, along, edge, thick=.005, tip=.12):
        """A flat shoe: the hull of the foot, cut along its edge. edge: the height for a place along the foot."""
        foot = self.p[(self.p[:, 0] > 0) & (self.p[:, 1] < self.size.ankle_y + .014)]
        back, front = foot[:, 2].min() - .004, foot[:, 2].max() + .008
        t = (1 - np.cos(np.linspace(0, np.pi, along))) / 2
        angle = np.linspace(-np.pi, np.pi, around + 1)
        ways = np.stack([np.sin(angle), np.cos(angle)], 1)
        rings, middles = [], []
        for d in back + (front - back) * t:
            near = foot[np.abs(foot[:, 2] - np.clip(d, back + .016, front - .020)) < .014]
            middle = np.array([(near[:, 0].min() + near[:, 0].max()) / 2, self.size.floor + .022])
            far = ((near[:, :2] - middle) @ ways.T).max(0)
            r = np.array([min(far[j] / max(ways[k] @ ways[j], .2) for j in range(around + 1) if ways[k] @ ways[j] > .3) for k in range(around + 1)])
            rings.append(r + thick)
            middles.append(middle)
        rings, middles = np.array(rings), np.array(middles)
        for _ in range(2):
            rings[1:-1] = (rings[:-2] + rings[2:] + 2 * rings[1:-1]) / 4
            middles[1:-1] = (middles[:-2] + middles[2:] + 2 * middles[1:-1]) / 4
        # Round at the heel and at the toe.
        end = np.sqrt(np.clip(1 - np.clip(1 - t / .10, 0, 1) ** 2, 0, 1)) * np.sqrt(np.clip(1 - np.clip(1 - (1 - t) / .22, 0, 1) ** 2, 0, 1))
        rings *= (tip + (1 - tip) * end)[:, None]
        grid = []
        for d, r, m in zip(back + (front - back) * t, rings, middles):
            q = np.stack([m[0] + ways[:, 0] * r, m[1] + ways[:, 1] * r, np.full(around + 1, d)], 1)
            q[:, 1] = np.clip(q[:, 1], self.size.floor, edge(d))
            grid.append(q)
        w = around + 1
        faces = [(i * w + k, i * w + k + 1, (i + 1) * w + k + 1, (i + 1) * w + k) for i in range(along - 1) for k in range(around)]
        o = studio.mesh_object('shoe', np.concatenate(grid), faces)
        uv = o.data.uv_layers.new().data
        for f in o.data.polygons:
            for loop, v in zip(f.loop_indices, f.vertices):
                uv[loop].uv = (.01 + .98 * (v // w) / (along - 1), .01 + .98 * (v % w) / around)
        o.data.shade_smooth()
        return o


def twin(o, name):
    """The other hand or leg."""
    t = o.copy()
    t.data = o.data.copy()
    t.name = name
    bpy.context.collection.objects.link(t)
    p = studio.points_of(t) * (-1, 1, 1)
    t.data.vertices.foreach_set('co', studio.to_blender(p).astype(np.float32).ravel())
    b = bmesh.new()
    b.from_mesh(t.data)
    bmesh.ops.reverse_faces(b, faces=b.faces[:])
    b.to_mesh(t.data)
    b.free()
    t.data.shade_smooth()
    return t


def light(high, name, triangles, halves=False):
    o = studio.light_copy(high, name, triangles, halves)
    return o


def skin_hand(rig, o, side, size):
    y = studio.points_of(o)[:, 1]
    hand = fade((-y + size.wrist_y + .03) / .05)
    rig.skin(o, ['Arm' + side + 'Bend', 'Arm' + side + 'End'], np.stack([1 - hand, hand], 1))


def skin_leg(rig, o, side, size):
    y = studio.points_of(o)[:, 1]
    low = fade((-y + size.knee_y + .06) / .12)
    foot = fade((-y + size.ankle_y + .02) / .045)
    rig.skin(o, ['Leg' + side, 'Leg' + side + 'Bend', 'Leg' + side + 'End'], np.stack([1 - low, low * (1 - foot), low * foot], 1))


def skin_shoe(rig, o, side, size):
    rig.skin(o, ['Leg' + side + 'End'], np.ones((len(o.data.vertices), 1)))


def paint_hand(at, normal, open_, relief, size, tone):
    y, d = (at[..., 1] - size.wrist_y) / size.hand, at[..., 2] / size.hand
    c = skin(at, tone, 3)
    reach = ramp(-y, .041, .156)
    c = mix(c, color(172, 122, 110), .38 * reach)
    outer = ramp(normal[..., 0], .1, .6)
    knuckle = np.exp(-((y + .091 + .10 * np.abs(d - .02)) / .008) ** 2) * outer
    c = mix(c, color(176, 118, 106), .35 * knuckle)
    # Tendons on the back of the hand.
    c = c * (1 + .05 * outer * np.cos(2 * np.pi * d / .019) * np.exp(-((y + .061) / .025) ** 2))[..., None]
    return lit(c, normal, open_, relief * 1.2)


def nails(c, at, normal, tips):
    """Short nails without varnish."""
    for tip, way, out in tips:
        v = at - tip
        along, above = v @ way, normal @ out
        across = np.linalg.norm(v - along[..., None] * way - (v @ out)[..., None] * out, axis=-1)
        shape = np.hypot((along + .0075) / .0062, across / .0045)
        k = (shape < 1) * (above > .35)
        c = mix(c, color(190, 148, 138), k * .85)
        c = c * (1 - .22 * (np.abs(shape - 1.08) < .16) * (above > .3))[..., None]
    return c


def finger_tips(o, size):
    """The ends of the fingers: the place, the way of the finger and where the nail looks."""
    p = studio.points_of(o)
    out, taken = [], np.zeros(len(p), bool)
    wrist = np.array([size.arm_x, size.wrist_y, 0])
    far = np.linalg.norm(p - wrist, axis=1) / size.hand
    pairs = np.array([e.vertices[:] for e in o.data.edges])
    peak = np.ones(len(p), bool)
    for a, b in (pairs.T, pairs.T[::-1]):
        peak[a[far[a] < far[b]]] = False
    for i in sorted(np.nonzero(peak & (far > .08))[0], key=lambda i: -far[i]):
        if taken[i]:
            continue
        near = np.linalg.norm(p - p[i], axis=1)
        taken |= near < .014
        ring = p[(near > .012) & (near < .024)]
        way = p[i] - ring.mean(0)
        way /= np.linalg.norm(way)
        thumb = p[i][1] > size.wrist_y - .086 * size.hand
        side = np.array([.45, .1, .9]) if thumb else np.array([1., 0, 0])
        side = side - way * (side @ way)
        out.append((p[i], way, side / np.linalg.norm(side)))
    return out[:5]


def share_of_arm(o, size):
    """For every pixel of the texture: how much it belongs to the arm."""
    a = o.data.color_attributes.new('sleeve', 'FLOAT_COLOR', 'POINT')
    k = np.array([v.groups[0].weight if v.groups else 0 for v in o.data.vertices])
    a.data.foreach_set('color', np.repeat(k, 4).astype(np.float32))
    m = studio._shining('sleeve', 'sleeve')
    o.data.materials.clear()
    o.data.materials.append(m)
    out = studio._bake(o, None, size, 'EMIT', 0, m)[..., 0]
    o.data.color_attributes.remove(o.data.color_attributes['sleeve'])
    return out


def paint(high, low, person, makers, sizes, size):
    """Paints the textures and saves them for the game as <person>_wear_<part>.png. makers: the painter of every part."""
    bpy.context.scene.render.engine = 'CYCLES'
    if not bpy.context.scene.world:
        bpy.context.scene.world = bpy.data.worlds.new('World')
    for name, make in makers.items():
        o = low[name]
        wide = sizes[name] * 2
        at, normal, open_, relief = studio.survey(o, high[name], wide, .014 if name != 'hand' else .006)[:4]
        more = [share_of_arm(o, wide)] if name == 'upper' else []
        c = make(at, normal, open_, relief, *more)
        if name == 'hand':
            c = nails(c, at, normal, finger_tips(high['hand'], size))
        c = c.reshape(wide // 2, 2, wide // 2, 2, 3).mean((1, 3))         # smooth edges
        studio.save_picture(c, PEOPLE / f'{person}_wear_{name}.png')
        o.data.materials.clear()
        m = bpy.data.materials.get('wear_' + name) or bpy.data.materials.new('wear_' + name)
        o.data.materials.append(m)
