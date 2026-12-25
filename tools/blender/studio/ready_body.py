"""The body of a person from a ready model. The clothes are cut along this body: see wear.py, man_wear.py and the files *_wear.py of the people.

The models are "Body Female - Realistic" and "Body Male - Realistic" by Dan Ulrich from the Human Base Meshes
of Blender Studio, license CC0: https://download.blender.org/demo/asset-bundles/human-base-meshes/

Points are (to the side, up, forward) in meters from the base of the neck, like everywhere in the game.
"""
import sys
from dataclasses import dataclass
from pathlib import Path

import bmesh
import bpy
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import studio


@dataclass
class Size:
    """What a model is like when it comes, and the skeleton of the game that it goes to."""
    model: str
    scale: float
    # Joints of the model, arms a little to the sides: to the side and over the floor.
    shoulder: tuple
    elbow: tuple
    wrist: tuple
    hip: tuple
    knee: tuple
    ankle: tuple
    # The line between the arm and the body: heights and distances to the side.
    armpit: tuple
    # Heights where the legs begin, and where the neck begins to stand over the hips and how far it goes back.
    legs_from: tuple
    back: tuple
    # Joints of the skeleton in the game.
    floor: float
    arm_x: float
    arm_top: float
    elbow_y: float
    wrist_y: float
    leg_x: float
    hip_y: float
    knee_y: float
    ankle_y: float
    # The hand, compared to the hand of the woman.
    hand: float = 1.0
    # The fingers are apart from here, and one of them reaches further than that, from the wrist.
    knuckles: float = .080
    finger: float = .118
    # How much the fingers come together, how much of their way forward they keep, and how far the thumb turns to them, radians.
    together: float = .72
    forward: float = 1.0
    thumb: float = 0.0
    # How far the feet turn to look forward, radians.
    feet: float = 0.0


WOMAN = Size(model='GEO-body_female_realistic', scale=1.0,
             shoulder=(.163, 1.322), elbow=(.222, 1.045), wrist=(.338, .815), hip=(.088, .81), knee=(.112, .45), ankle=(.128, .075),
             armpit=((.6, 1.10, 1.21, 1.27, 1.33, 1.38), (.20, .158, .148, .146, .150, .156)), legs_from=(.86, .74), back=(.95, 1.4, .032),
             floor=-1.423, arm_x=.166, arm_top=-.094, elbow_y=-.364, wrist_y=-.614, leg_x=.078, hip_y=-.6, knee_y=-.972, ankle_y=-1.344)
MAN = Size(model='GEO-body_male_realistic', scale=1.05,
           shoulder=(.180, 1.430), elbow=(.298, 1.155), wrist=(.394, .905), hip=(.095, .925), knee=(.137, .504), ankle=(.187, .084),
           armpit=((.3, .6, 1.16, 1.22, 1.26, 1.33, 1.40, 1.46), (.50, .24, .196, .190, .180, .166, .163, .170)), legs_from=(.93, .80), back=(1.0, 1.48, .030),
           floor=-1.535, arm_x=.192, arm_top=-.105, elbow_y=-.405, wrist_y=-.670, leg_x=.092, hip_y=-.612, knee_y=-1.032, ankle_y=-1.452,
           hand=1.1, knuckles=.0915, finger=.105, together=.85, forward=.6, thumb=.42, feet=.20)


def fade(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def ramp(x, start, end):
    return fade((x - start) / (end - start))


def load(blend, size):
    """Points and faces of the model."""
    with bpy.data.libraries.load(str(blend)) as (_, wanted):
        wanted.objects = [size.model]
    o = wanted.objects[0]
    m = np.array(o.matrix_world)
    p = np.empty(len(o.data.vertices) * 3)
    o.data.vertices.foreach_get('co', p)
    p = p.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]
    p[:, 0] -= (p[:, 0].min() + p[:, 0].max()) / 2
    p[:, 2] -= p[:, 2].min()
    p *= size.scale
    faces = [tuple(f.vertices) for f in o.data.polygons]
    # The model itself is heavy and stays out of our files.
    bpy.data.objects.remove(o, do_unlink=True)
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    return studio.from_blender(p), faces


def links(count, faces):
    """For every point its neighbours, as pairs."""
    e = np.array([(f[i], f[(i + 1) % len(f)]) for f in faces for i in range(len(f))])
    e = np.unique(np.sort(e, 1), axis=0)
    return np.concatenate([e, e[:, ::-1]])


def smooth(values, pairs, times, mask=None, strength=.5):
    """Pulls every value to the middle of its neighbours."""
    v = np.array(values, float)
    count = np.maximum(np.bincount(pairs[:, 0], minlength=len(v)), 1)
    k = strength if mask is None else strength * np.asarray(mask, float)
    if v.ndim == 2 and np.ndim(k):
        k = k[:, None]
    for _ in range(times):
        if v.ndim == 1:
            middle = np.bincount(pairs[:, 0], v[pairs[:, 1]], len(v)) / count
        else:
            middle = np.stack([np.bincount(pairs[:, 0], v[pairs[:, 1], i], len(v)) for i in range(v.shape[1])], 1) / count[:, None]
        v += (middle - v) * k
    return v


def arm_of(p, pairs, size):
    """How much a point belongs to the arm, from 0 to 1. The arm hangs to the side of a slanted line under the armpit."""
    x, h = np.abs(p[:, 0]), p[:, 1]
    line = np.interp(h, *size.armpit)
    return smooth(ramp(x, line - .006, line + .022), pairs, 6)


def bend(p, joints, targets, width, tip=None):
    """Moves a limb from its joints to the joints of the game. Every part turns and stretches along itself."""
    a, b, c = (np.array(j, float) for j in joints)
    ta, tb, tc = (np.array(j, float) for j in targets)

    def part(start, end, new_start, new_end):
        old, new = end - start, new_end - new_start
        lo, ln = np.linalg.norm(old), np.linalg.norm(new)
        u, w = old / lo, new / ln
        axis = np.cross(u, w)
        s, co = np.linalg.norm(axis), u @ w
        k = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]])
        turn = np.eye(3) + k + k @ k * ((1 - co) / max(s * s, 1e-9))
        v = p - start
        t = v @ u
        t = np.where((t > 0) & (t < lo), t * ln / lo, np.where(t >= lo, t - lo + ln, t))
        return new_start + (v - (v @ u)[:, None] * u) @ turn.T + t[:, None] * w

    low = ramp(-(p[:, 1] - b[1]), -width, width)[:, None]
    end = ramp(-(p[:, 1] - c[1]), -.02, .03)[:, None]
    straight = p - c + tc                                       # a foot is only carried
    if tip is not None:                                         # a hand hangs down
        straight = part(c, np.array(tip, float), tc, tc - (0, np.linalg.norm(np.array(tip) - c), 0))
    moved = part(a, b, ta, tb) * (1 - low) + part(b, c, tb, tc) * low
    return moved * (1 - end) + straight * end


def to_game(p, faces, size):
    """The model in the rest pose of our skeleton: arms and legs straight down. Returns the points and the share of the arm."""
    pairs = links(len(p), faces)
    arm = arm_of(p, pairs, size)
    x, h, d = p.T
    side = np.where(x < 0, -1., 1.)
    q = p * (side[:, None] * np.array([1, 0, 0]) + np.array([0, 1, 1]))        # both halves as one

    def depth(mask):
        return float((d[mask].min() + d[mask].max()) / 2)

    def at(joint, limb, own=False):
        near = (np.abs(h - joint[1]) < .015) & (np.abs(q[:, 0] - joint[0]) < .06) & limb
        x = float((q[near, 0].min() + q[near, 0].max()) / 2) if own else joint[0]
        return (x, joint[1], depth(near))

    arms, legs = arm > .6, arm < .2
    shoulder, elbow, wrist = at(size.shoulder, arm > .3), at(size.elbow, arms, True), at(size.wrist, arms, True)
    hip, knee, ankle = (*size.hip, .0), at(size.knee, legs), at(size.ankle, legs)
    up = lambda y: y - size.floor
    fingers = (arm > .9) & (h < size.wrist[1] - .11 * size.hand)
    tip = np.array([q[fingers, 0].mean(), q[fingers, 1].mean(), wrist[2] + .5 * (depth(fingers) - wrist[2])])
    in_arm = bend(q, (shoulder, elbow, wrist), ((size.arm_x, up(size.arm_top), 0), (size.arm_x, up(size.elbow_y), 0), (size.arm_x, up(size.wrist_y), 0)), .04, tip)
    in_leg = bend(q, (hip, knee, ankle), ((size.leg_x, up(size.hip_y), 0), (size.leg_x, up(size.knee_y), 0), (size.leg_x, up(size.ankle_y), -.012)), .05)
    if size.feet:
        v = in_leg - (size.leg_x, 0, -.012)
        in_leg = (size.leg_x, 0, -.012) + turned(v, np.array([0, 1., 0]), -size.feet * ramp(-h, -size.ankle[1] - .02, -size.ankle[1] + .03))
    trunk = q.copy()
    trunk[:, 2] -= size.back[2] * ramp(h, *size.back[:2])                     # the neck stands over the hips
    leg = ramp(-h, -size.legs_from[0], -size.legs_from[1])[:, None]
    body = trunk * (1 - leg) + in_leg * leg
    whole = body * (1 - arm[:, None]) + in_arm * arm[:, None]
    # Around the armpit the two poses meet: evens it out.
    seam = np.clip(4 * arm * (1 - arm), 0, 1) * (h > 1.1)
    whole = smooth(whole, pairs, 10, seam)
    whole[:, 1] += size.floor
    whole = rest_fingers(whole, arm, pairs, side, size)
    whole[:, 0] *= side
    return whole, smooth(arm, pairs, 2), pairs


def turned(v, axis, angle):
    """Points v turned around an axis, every one by its own angle."""
    c, s = np.cos(angle)[:, None], np.sin(angle)[:, None]
    return v * c + np.cross(axis, v) * s + axis * (v @ axis)[:, None] * (1 - c)


def rest_fingers(p, arm, pairs, side, size, curl=.22):
    """The model spreads its fingers. In rest they lie next to each other and bend a little to the palm."""
    p = p.copy()
    wrist = np.array([size.arm_x, size.wrist_y, 0])
    far = np.linalg.norm(p - wrist, axis=1) / size.hand
    for half in (-1, 1):
        if size.thumb:
            mine = (arm > .5) & (p[:, 1] < size.wrist_y) & (side == half)
            root = wrist + np.array([-.012, -.026, .020]) * size.hand
            end = p[np.argmax(np.where(mine, p[:, 2], -1))]
            way = (end - root) / np.linalg.norm(end - root)
            along = (p - root) @ way
            across = np.linalg.norm(p - root - along[:, None] * way, axis=1)
            k = smooth(mine * ramp(along, .012, .045) * (1 - ramp(across, .020, .032)), pairs, 3)
            p = root + turned(p - root, np.array([1., 0, 0]), size.thumb * k)
        loose = (arm > .5) & (p[:, 1] < size.wrist_y) & (far > size.knuckles) & (side == half)
        number = np.where(loose, np.arange(len(p)), -1)
        inside = pairs[loose[pairs[:, 0]] & loose[pairs[:, 1]]]
        for _ in range(400):                                    # every finger gets one number
            before = number.copy()
            np.maximum.at(number, inside[:, 0], number[inside[:, 1]])
            if (before == number).all():
                break
        groups = [number == n for n in np.unique(number[loose]) if (number == n).sum() > 24]
        fingers = [g for g in groups if far[g].max() > size.finger]
        ways = []
        for g in fingers:
            root, end = p[g & (far < far[g].min() + .012)].mean(0), p[g & (far > far[g].max() - .012)].mean(0)
            ways.append((root, np.arctan2(end[2] - root[2], root[1] - end[1])))
        middle = np.median([w for _, w in ways]) * size.forward
        for g, (root, way) in zip(fingers, ways):
            t = ramp(far[g], far[g].min(), far[g].min() + .018)
            v = turned(p[g] - root, np.array([1., 0, 0]), (way - middle) * size.together * t)
            p[g] = root + turned(v, np.array([0, 0, 1.]), -curl * t * (1 + ramp(far[g], .10, .125)))
    return p


@dataclass
class Bust:
    """The chest of a woman under her clothes: two round shapes, the cloth lies on them and is stretched between them."""
    # The roundest place: to the side, up and forward.
    side: float
    height: float
    reach: float
    # How far it goes to the side, up and down from there.
    wide: float
    rise: float
    falls: float
    # How flat the cloth is stretched to the middle, and how thick it is: a thick one has no edges.
    stretch: float
    soft: float = .007
    # Half is a ball, more is a longer slope from the collar bones.
    slope: float = .5


def bust(p, size, depth=None):
    """How far the clothes come forward. depth: where the cloth was before, if it is not at the points themselves."""
    x, y, d = np.abs(p[:, 0]), p[:, 1], p[:, 2]
    depth = d if depth is None else depth
    side = np.where(x > size.side, (x - size.side) / size.wide, (size.side - x) / size.stretch)
    up = y > size.height
    r = np.hypot(side, (y - size.height) / np.where(up, size.rise, size.falls))
    round_ = np.clip(1 - r * r, 0, 1) ** np.where(up, size.slope, .5)
    ball = size.reach - .085 + .085 * round_ - .10 * np.maximum(r - 1, 0)
    # The bigger of the two, with a soft edge.
    more = size.soft * np.logaddexp(0, (ball - depth) / size.soft)
    return more * ramp(d, .02, .07) * (1 - ramp(r, 1.1, 1.8))


def normals_of(p, faces):
    n = np.zeros_like(p)
    for f in faces:
        q = p[list(f)]
        k = np.cross(q[1] - q[0], q[2] - q[0]) + (np.cross(q[2] - q[0], q[3] - q[0]) if len(f) == 4 else 0)
        n[list(f)] += k
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)


class Drape:
    """How far a cloth hangs from the middle of the body: it lies on what sticks out and falls down from there."""
    AROUND = 72

    def __init__(self, p, arm, top, bottom, slope, ease, step=.01):
        self.low, self.step, self.count = bottom, step, round((top - bottom) / step) + 1
        r = np.zeros((self.count, self.AROUND))
        torso = p[arm < .35]
        angles = np.linspace(-np.pi, np.pi, self.AROUND, endpoint=False)
        ways = np.stack([np.sin(angles), np.cos(angles)], 1)
        for i in range(self.count):
            y = bottom + i * step
            c = torso[np.abs(torso[:, 1] - y) < .012][:, [0, 2]]
            # The hull of the slice: the cloth does not go into the hollows between the legs or on the back.
            width = (c @ ways.T).max(0)
            r[i] = np.array([min(width[j] / max(ways[k] @ ways[j], .2) for j in range(self.AROUND) if ways[k] @ ways[j] > .3)
                             for k in range(self.AROUND)])
        r += ease
        for i in range(self.count - 2, -1, -1):
            r[i] = np.maximum(r[i], r[i + 1] - slope * step)
        for _ in range(3):
            r = (np.roll(r, 1, 1) + np.roll(r, -1, 1) + 2 * r) / 4
        self.r = r

    def at(self, angle, y):
        i = np.clip((np.asarray(y) - self.low) / self.step, 0, self.count - 1.001)
        k = (np.asarray(angle) + np.pi) / (2 * np.pi) * self.AROUND
        i0, k0 = i.astype(int), np.floor(k).astype(int)
        fi, fk = i - i0, k - k0
        a, b = k0 % self.AROUND, (k0 + 1) % self.AROUND
        return ((self.r[i0, a] * (1 - fk) + self.r[i0, b] * fk) * (1 - fi) + (self.r[i0 + 1, a] * (1 - fk) + self.r[i0 + 1, b] * fk) * fi)


def cut(o, height, keep_below, middle=None):
    """A straight cut at a height. middle: gets the share of the arm in a face and says if the face may go."""
    b = bmesh.new()
    b.from_mesh(o.data)
    geom = b.verts[:] + b.edges[:] + b.faces[:]
    bmesh.ops.bisect_plane(b, geom=geom, plane_co=(0, 0, height), plane_no=(0, 0, 1))
    arm = b.verts.layers.deform.verify()
    share = lambda f: sum(v[arm].get(0, 0) for v in f.verts) / len(f.verts)
    gone = [f for f in b.faces if (f.calc_center_median().z > height) == keep_below and (middle is None or middle(share(f)))]
    bmesh.ops.delete(b, geom=gone, context='FACES')
    b.to_mesh(o.data)
    b.free()


def trim(o, field):
    """Cuts a mesh along a line of any shape. field: a number for every point, the part below zero goes away."""
    b = bmesh.new()
    b.from_mesh(o.data)
    b.verts.ensure_lookup_table()
    k = {v: float(f) for v, f in zip(b.verts, field)}
    new = []
    for e in b.edges[:]:
        u, w = e.verts
        if (k[u] < 0) != (k[w] < 0):
            v = bmesh.utils.edge_split(e, u, min(max(k[u] / (k[u] - k[w]), .001), .999))[1]
            k[v] = 0.
            new.append(v)
    bmesh.ops.connect_verts(b, verts=new)
    bmesh.ops.delete(b, geom=[f for f in b.faces if sum(k[v] for v in f.verts) < 0], context='FACES')
    b.to_mesh(o.data)
    b.free()


def islands_smaller_than(o, count):
    """Removes loose crumbs."""
    b = bmesh.new()
    b.from_mesh(o.data)
    seen, gone = set(), []
    for v in b.verts:
        if v in seen:
            continue
        group, stack = [], [v]
        seen.add(v)
        while stack:
            w = stack.pop()
            group.append(w)
            for e in w.link_edges:
                n = e.other_vert(w)
                if n not in seen:
                    seen.add(n)
                    stack.append(n)
        if len(group) < count:
            gone += group
    bmesh.ops.delete(b, geom=gone, context='VERTS')
    b.to_mesh(o.data)
    b.free()
