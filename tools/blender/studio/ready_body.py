"""The body of a person from a ready model. The clothes are cut along this body, see nina_wear.py for the paint.

The model is "Body Female - Realistic" by Dan Ulrich from the Human Base Meshes of Blender Studio, license CC0:
https://download.blender.org/demo/asset-bundles/human-base-meshes/

Points are (to the side, up, forward) in meters from the base of the neck, like everywhere in the game.
"""
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import studio

MODEL = 'GEO-body_female_realistic'
FLOOR = -1.423
# Joints of the model as it comes: arms a little to the sides. Height is from the floor.
SHOULDER, ELBOW, WRIST = (.163, 1.322), (.222, 1.045), (.338, .815)
HIP, KNEE, ANKLE = (.088, .81), (.112, .45), (.128, .075)
# Joints of the skeleton in the game.
ARM_X, ARM_TOP, ELBOW_Y, WRIST_Y = .166, -.094, -.364, -.614
LEG_X, HIP_Y, KNEE_Y, ANKLE_Y = .078, -.6, -.972, -1.344


def fade(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def ramp(x, start, end):
    return fade((x - start) / (end - start))


def load(blend):
    """Points and faces of the model."""
    with bpy.data.libraries.load(str(blend)) as (_, wanted):
        wanted.objects = [MODEL]
    o = wanted.objects[0]
    m = np.array(o.matrix_world)
    p = np.empty(len(o.data.vertices) * 3)
    o.data.vertices.foreach_get('co', p)
    p = p.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]
    p[:, 0] -= (p[:, 0].min() + p[:, 0].max()) / 2
    p[:, 2] -= p[:, 2].min()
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


def arm_of(p, pairs):
    """How much a point belongs to the arm, from 0 to 1. The arm hangs to the side of a slanted line under the armpit."""
    x, h = np.abs(p[:, 0]), p[:, 1]
    line = np.interp(h, (.6, 1.10, 1.21, 1.27, 1.33, 1.38), (.20, .158, .148, .146, .150, .156))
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


def to_game(p, faces):
    """The model in the rest pose of our skeleton: arms and legs straight down. Returns the points and the share of the arm."""
    pairs = links(len(p), faces)
    arm = arm_of(p, pairs)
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
    shoulder, elbow, wrist = at(SHOULDER, arm > .3), at(ELBOW, arms, True), at(WRIST, arms, True)
    hip, knee, ankle = (*HIP, .0), at(KNEE, legs), at(ANKLE, legs)
    up = lambda y: y - FLOOR
    fingers = (arm > .9) & (h < WRIST[1] - .11)
    tip = np.array([q[fingers, 0].mean(), q[fingers, 1].mean(), wrist[2] + .5 * (depth(fingers) - wrist[2])])
    in_arm = bend(q, (shoulder, elbow, wrist), ((ARM_X, up(ARM_TOP), 0), (ARM_X, up(ELBOW_Y), 0), (ARM_X, up(WRIST_Y), 0)), .04, tip)
    in_leg = bend(q, (hip, knee, ankle), ((LEG_X, up(HIP_Y), 0), (LEG_X, up(KNEE_Y), 0), (LEG_X, up(ANKLE_Y), -.012)), .05)
    trunk = q.copy()
    trunk[:, 2] -= .032 * ramp(h, .95, 1.4)                      # the neck stands over the hips
    leg = ramp(-h, -.86, -.74)[:, None]
    body = trunk * (1 - leg) + in_leg * leg
    whole = body * (1 - arm[:, None]) + in_arm * arm[:, None]
    # Around the armpit the two poses meet: evens it out.
    seam = np.clip(4 * arm * (1 - arm), 0, 1) * (h > 1.1)
    whole = smooth(whole, pairs, 10, seam)
    whole[:, 1] += FLOOR
    whole = rest_fingers(whole, arm, pairs, side)
    whole[:, 0] *= side
    return whole, smooth(arm, pairs, 2), pairs


def turned(v, axis, angle):
    """Points v turned around an axis, every one by its own angle."""
    c, s = np.cos(angle)[:, None], np.sin(angle)[:, None]
    return v * c + np.cross(axis, v) * s + axis * (v @ axis)[:, None] * (1 - c)


def rest_fingers(p, arm, pairs, side, together=.72, curl=.22):
    """The model spreads its fingers. In rest they lie next to each other and bend a little to the palm."""
    p = p.copy()
    wrist = np.array([ARM_X, WRIST_Y, 0])
    far = np.linalg.norm(p - wrist, axis=1)
    for half in (-1, 1):
        loose = (arm > .5) & (p[:, 1] < WRIST_Y) & (far > .080) & (side == half)
        number = np.where(loose, np.arange(len(p)), -1)
        inside = pairs[loose[pairs[:, 0]] & loose[pairs[:, 1]]]
        for _ in range(400):                                    # every finger gets one number
            before = number.copy()
            np.maximum.at(number, inside[:, 0], number[inside[:, 1]])
            if (before == number).all():
                break
        groups = [number == n for n in np.unique(number[loose]) if (number == n).sum() > 24]
        fingers = [g for g in groups if far[g].max() > .118]
        ways = []
        for g in fingers:
            root, end = p[g & (far < far[g].min() + .012)].mean(0), p[g & (far > far[g].max() - .012)].mean(0)
            ways.append((root, np.arctan2(end[2] - root[2], root[1] - end[1])))
        middle = np.median([w for _, w in ways])
        for g, (root, way) in zip(fingers, ways):
            t = ramp(far[g], far[g].min(), far[g].min() + .018)
            v = turned(p[g] - root, np.array([1., 0, 0]), (way - middle) * together * t)
            p[g] = root + turned(v, np.array([0, 0, 1.]), -curl * t * (1 + ramp(far[g], .10, .125)))
    return p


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
