"""The head of a man: the head of the ready body, changed into an invented person, with hair, glasses and paint of our own.

Places on the face are (to the side, up, forward) in meters from the middle between the eyes. See ready_body.py for the model.
"""
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import studio
from wear import PEOPLE
from paint import color, mix, noise
from ready_body import links, normals_of, ramp, smooth

# unwrap_head of studio.py wants the eyes at this depth.
MAP = np.array([0, 0, .0685])
# Triangles of the light meshes.
FACE, HAIR = 1700, 900


def bell(d, width):
    return np.exp(-(np.asarray(d) / width) ** 2)


def spot(q, at, size):
    """1 in the middle of a soft spot, 0 outside of it."""
    return np.exp(-(((q - at) / size) ** 2).sum(-1))


def along(xy, points):
    """The distance to a broken line, and the place on it from 0 to 1."""
    points = np.array(points, float)
    best, place = np.full(xy.shape[:-1], 9.), np.zeros(xy.shape[:-1])
    for i, (a, b) in enumerate(zip(points, points[1:])):
        t = np.clip(((xy - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1)
        d = np.linalg.norm(xy - a - t[..., None] * (b - a), axis=-1)
        place = np.where(d < best, (i + t) / (len(points) - 1), place)
        best = np.minimum(best, d)
    return best, place


class ManHead:
    """Loads the head and gives it the features of a person. The look is a class with numbers and painters, see tape_editor_head.py."""
    def __init__(self, blend, size, look):
        self.size, self.look = size, look
        names = [size.model] + [f'{size.model}.eye.{s}' for s in 'LR']
        with bpy.data.libraries.load(str(blend)) as (_, wanted):
            wanted.objects = names
        head, *eyes = wanted.objects
        for o in wanted.objects:
            bpy.context.collection.objects.link(o)
        middle = np.array(head.matrix_basis.translation)
        for m in head.modifiers:
            m.levels = 2
        bpy.context.view_layer.update()
        graph = bpy.context.evaluated_depsgraph_get()
        floor = min(v.co.z for v in head.data.vertices)

        def read(o):
            x = o.evaluated_get(graph)
            p = np.array([o.matrix_world @ v.co for v in x.data.vertices]) - (middle if o is head else 0)
            if o is not head:
                p -= np.array(head.matrix_world.translation) - 0
            return self.placed(p, floor), [tuple(f.vertices) for f in x.data.polygons]
        self.skin, faces = read(head)
        keep = self.skin[:, 1] > -.16
        keep &= np.abs(self.skin[:, 0]) < .16
        faces = [f for f in faces if all(keep[i] for i in f)]
        used = np.unique([i for f in faces for i in f])
        number = np.full(len(keep), -1)
        number[used] = np.arange(len(used))
        self.skin, self.faces = self.skin[used], [tuple(number[list(f)]) for f in faces]
        self.balls = [read(e) for e in eyes]
        centers = [(p.min(0) + p.max(0)) / 2 for p, _ in self.balls]
        self.ball = float(np.ptp(self.balls[0][0][:, 0]) / 2)
        self.zero = np.array([0, centers[0][1], centers[0][2]])
        self.eye = np.array([abs(centers[0][0]), 0, 0])
        for o in wanted.objects:
            bpy.data.objects.remove(o, do_unlink=True)
        bpy.ops.outliner.orphans_purge(do_recursive=True)
        self.pairs = links(len(self.skin), self.faces)
        self.skin = look.shape(self, self.skin - self.zero) + self.zero

    def placed(self, p, floor):
        """The same way that ready_body.py moves the trunk."""
        p = studio.from_blender(p - (0, 0, floor)) * self.size.scale
        p[:, 2] -= self.size.back[2] * ramp(p[:, 1], *self.size.back[:2])
        p[:, 1] += self.size.floor
        return p

    def detailed(self):
        """The skin and the eyes in one mesh."""
        p, f = [self.skin], list(self.faces)
        for q, faces in self.balls:
            f += [tuple(i + sum(map(len, p)) for i in g) for g in faces]
            p.append(q)
        o = studio.mesh_object('face_high', np.concatenate(p), f)
        o.data.shade_smooth()
        return o

    def simple(self, high, triangles):
        """One closed skin with the eyes in it, made of few faces."""
        o = high.copy()
        o.data = high.data.copy()
        o.name = 'face_solid'
        bpy.context.collection.objects.link(o)
        # Closed from below, or it would have no inside.
        b = bmesh.new()
        b.from_mesh(o.data)
        rim = [e for e in b.edges if e.is_boundary and max(v.co.z for v in e.verts) < 0]
        bmesh.ops.triangulate(b, faces=bmesh.ops.edgeloop_fill(b, edges=rim)['faces'])
        b.to_mesh(o.data)
        b.free()
        studio.only(o)
        m = o.modifiers.new('solid', 'REMESH')
        m.mode, m.voxel_size, m.use_smooth_shade = 'VOXEL', .0016, True
        bpy.ops.object.modifier_apply(modifier='solid')
        # Only the outer skin: without the inside of the mouth.
        b = bmesh.new()
        b.from_mesh(o.data)
        left, largest = set(b.verts), []
        while left:
            stack = [left.pop()]
            group = list(stack)
            while stack:
                for e in stack.pop().link_edges:
                    for v in e.verts:
                        if v in left:
                            left.discard(v)
                            stack.append(v)
                            group.append(v)
            largest = max(largest, group, key=len)
        outer = set(largest)
        bmesh.ops.delete(b, geom=[v for v in b.verts if v not in outer], context='VERTS')
        b.to_mesh(o.data)
        b.free()
        # The face keeps more points than the back of the head, which is under the hair.
        q = studio.points_of(o) - self.zero
        # Small hollows would only make sharp corners, they are in the texture: the line of the mouth, the lids, the nostrils, the ears.
        a = np.stack([np.abs(q[:, 0]), q[:, 1], q[:, 2]], 1)
        deep = np.clip(spot(a, (0, -.0735, .01), (.036, .013, .03)) + spot(a, self.eye + (0, 0, .012), (.022, .013, .016)) + spot(a, (.011, -.046, .018), (.010, .006, .016))
                       + ramp(a[:, 0], .070, .078) * (np.abs(a[:, 1] + .01) < .06) * .8, 0, 1)
        pairs = links(len(q), [tuple(f.vertices) for f in o.data.polygons])
        q = smooth(smooth(q, pairs, 30, deep), pairs, 5)
        o.data.vertices.foreach_set('co', studio.to_blender(q + self.zero).astype(np.float32).ravel())
        k = ramp(q[:, 2], -.10, -.02) * ramp(q[:, 1], -.16, -.11) * (1 - ramp(q[:, 1], .035, .07))
        k = np.maximum(k, .9 * in_ear(q))
        group = o.vertex_groups.new(name='keep')
        for i in range(len(k)):
            group.add([i], float(1 - .8 * k[i]), 'REPLACE')
        low = o.copy()
        low.data = o.data.copy()
        low.name = 'face'
        bpy.context.collection.objects.link(low)
        studio.only(low)
        m = low.modifiers.new('few', 'DECIMATE')
        m.ratio, m.vertex_group, m.vertex_group_factor = triangles / (2 * len(low.data.polygons)), 'keep', 1.0
        bpy.ops.object.modifier_apply(modifier='few')
        low.vertex_groups.clear()
        # The end of the neck is under the collar.
        b = bmesh.new()
        b.from_mesh(low.data)
        bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=(0, 0, -.058), plane_no=(0, .35, .94), clear_inner=True)
        bmesh.ops.triangulate(b, faces=b.faces[:])
        # And a little inside of the shirt.
        for v in b.verts:
            k = 1 - .16 * float(ramp(-v.co.z, .0, .05))
            v.co.x, v.co.y = v.co.x * k, (v.co.y - .03) * k + .03
        b.to_mesh(low.data)
        b.free()
        return low, o

    def unwrap(self, low):
        """The face gets most of the picture."""
        p = studio.points_of(low)
        move = lambda q: low.data.vertices.foreach_set('co', studio.to_blender(q).astype(np.float32).ravel())
        move(p - self.zero + MAP)
        studio.unwrap_head(low)
        move(p)
        low.data.update()


def survey(o, high, size, reach):
    """The place, the direction, the openness and the relief of every pixel, see studio.py."""
    s = bpy.context.scene
    s.render.engine, s.cycles.device = 'CYCLES', 'CPU'
    s.render.bake.margin = 8
    if not s.world:
        s.world = bpy.data.worlds.new('World')
    return studio.survey(o, high, size, reach, .10)[:4]


def halve(c):
    """Smooth edges: the picture is painted twice as large."""
    h, w = c.shape[0] // 2, c.shape[1] // 2
    return c.reshape(h, 2, w, 2, 3).mean((1, 3))


def round_head(q):
    """The angle around the head: 0 is the face, pi is the back."""
    return np.arctan2(np.abs(q[..., 0]), q[..., 2] + .070)


def in_ear(q):
    return ((np.abs(q[..., 0]) - .086) / .013) ** 2 + ((q[..., 1] + .018) / .036) ** 2 + ((q[..., 2] + .083) / .026) ** 2 < 1


def hair(head, solid, triangles):
    """A shell over the scalp: the detailed one with locks and the light one. The look says where the hair grows and how thick it is."""
    look = head.look
    q = studio.points_of(solid) - head.zero
    faces = [tuple(f.vertices) for f in solid.data.polygons]
    pairs = links(len(q), faces)
    q = smooth(q, pairs, 12)
    n = smooth(normals_of(q, faces), pairs, 30)
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    grows = look.hairline(q)
    grows = np.where(in_ear(q), -1, grows)
    lift, comb = look.volume(q, grows)
    p = q + n * lift[:, None] + comb
    keep = grows > -.0015
    faces = [f for f in faces if all(keep[i] for i in f)]
    used = np.unique([i for f in faces for i in f])
    number = np.full(len(q), -1)
    number[used] = np.arange(len(used))
    high = studio.mesh_object('hair_high', p[used] + head.zero, [tuple(number[list(f)]) for f in faces])
    high.data.shade_smooth()
    low = high.copy()
    low.data = high.data.copy()
    low.name = 'hair'
    bpy.context.collection.objects.link(low)
    studio.only(low)
    m = low.modifiers.new('few', 'DECIMATE')
    m.ratio = triangles / (2 * len(low.data.polygons))
    bpy.ops.object.modifier_apply(modifier='few')
    low.data.shade_smooth()
    studio.unwrap(low, .01, 80)
    return high, low


def rods(name, lines):
    """Frames from thin rods. lines: points, half thickness to the side and up, closed or not."""
    points, faces = [], []
    for line_, wide, tall, closed in lines:
        line_ = np.array(line_, float)
        count = len(line_)
        rings = []
        for i, at in enumerate(line_):
            a = line_[i - 1] if i or closed else at
            b = line_[(i + 1) % count] if i < count - 1 or closed else at
            way = (b - a) / np.linalg.norm(b - a)
            # The rim looks forward, the arms go back: the cut stays square to both.
            flat = np.array([0, 0, 1.]) if abs(way[2]) < .7 else np.array([1., 0, 0])
            flat = flat - way * (flat @ way)
            flat /= np.linalg.norm(flat)
            up = np.cross(way, flat)
            rings.append([len(points) + k for k in range(4)])
            points += [at + flat * wide * s + up * tall * t for s, t in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
        for i in range(count if closed else count - 1):
            a, b = rings[i], rings[(i + 1) % count]
            faces += [(a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]) for k in range(4)]
        if not closed:
            faces += [tuple(rings[0]), tuple(rings[-1][::-1])]
    o = studio.mesh_object(name, np.array(points), faces)
    b = bmesh.new()
    b.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(b, faces=b.faces[:])
    b.to_mesh(o.data)
    b.free()
    studio.unwrap(o, .01)
    return o


def put_on(rig, person, blend, size, look):
    """Makes the head of a person, paints it and puts it on the skeleton. Saves <person>_face, _face_open, _face_wide, _hair and _glasses."""
    head = ManHead(blend, size, look)
    high = head.detailed()
    face, solid = head.simple(high, FACE)
    head.unwrap(face)
    locks, cap = hair(head, solid, HAIR)
    bpy.data.objects.remove(solid, do_unlink=True)
    glasses = rods('glasses', [(np.array(p) + head.zero, *rest) for p, *rest in look.frame()]) if hasattr(look, 'frame') else None
    maps = survey(face, high, 1024, .012)
    closed = look.paint_face(head, *maps)
    for tail, gap in (('', 0), ('_open', .0045), ('_wide', .0095)):
        c = talk(closed, maps[0], head.zero, look.line_of_mouth, .0265, -.121, gap, look.MOUTH) if gap else closed
        studio.save_picture(halve(c), PEOPLE / f'{person}_face{tail}.png')
    studio.save_picture(halve(look.paint_hair(head, *survey(cap, locks, 512, .012))), PEOPLE / f'{person}_hair.png')
    if glasses:
        studio.save_picture(halve(look.paint_frame(survey(glasses, None, 128, .01)[0])), PEOPLE / f'{person}_glasses.png')
    for o in (high, locks):
        bpy.data.objects.remove(o, do_unlink=True)
    for o in filter(None, (face, cap, glasses)):
        y = studio.points_of(o)[:, 1]
        # The neck bends between the collar and the jaw.
        follow = ramp(y, -.045, .055) if o is face else np.ones(len(y))
        rig.skin(o, ['Spine', 'Head'], np.stack([1 - follow, follow], 1))
        o.data.materials.clear()
        o.data.materials.append(bpy.data.materials.get(o.name) or bpy.data.materials.new(o.name))


def wrinkles(c, q, lines, front, tone):
    """Dark lines with a lit edge. lines: points on the right half of the face, half width, strength."""
    xy = np.stack([np.abs(q[..., 0]), q[..., 1]], -1)
    for points, thin, strong in lines:
        wave = .0007 * noise(q, .008, 12)
        d, t = along(xy + wave[..., None], points)
        k = strong * np.sin(np.pi * np.clip(t * .88 + .06, 0, 1)) * front * (1 + .35 * noise(q, .006, 13))
        c = mix(c, tone * (.56, .42, .38), bell(d, thin) * k)
        up, _ = along(xy + (0, thin * 1.9), points)
        c = mix(c, tone * (1.12, 1.10, 1.06), bell(up, thin * 1.2) * k * .18)
    return c


def lips(c, q, line_of_mouth, tone):
    """Thin pale lips. Returns the picture and the height of the line of the mouth."""
    x, y, z = q[..., 0], q[..., 1], q[..., 2]
    ax = np.abs(x)
    mouth = line_of_mouth(x)
    upper, lower = .0056 * (1 - (ax / .0265) ** 2) - .0010 * bell(ax, .004), .0068 * (1 - (ax / .0245) ** 2)
    k = np.where(y > mouth, ramp(upper - (y - mouth), -.0010, .0014), ramp(lower - (mouth - y), -.0014, .0018)) * (ax < .027) * ramp(z, -.005, .003)
    return mix(c, tone * (.80, .60, .57) * (1 + .06 * noise(q / (1, 6, 1), .0016, 17))[..., None], k * .66), mouth


def eyes(head, c, q, side, iris_tone):
    """The white, the iris, the spark and the lashes on the balls of the eyes."""
    r = head.ball
    v = q - np.stack([head.eye[0] * side, q[..., 1] * 0, q[..., 2] * 0], -1)
    far = np.linalg.norm(v, axis=-1)
    ball = (np.abs(far - r) < .0007) & (v[..., 2] > .002) & (np.abs(v[..., 1]) < .010)
    # He looks a little down, like people do who look at a monitor.
    gaze = np.stack([-.0006 * side, np.full_like(side, -.0007), np.full_like(side, r)], -1)
    away = np.linalg.norm(v - gaze, axis=-1)
    iris = .0060
    w = color(188, 176, 164) * (1 - .30 * ramp(np.abs(v[..., 0]), .004, .0105) - .42 * ramp(v[..., 1], -.0005, .0042) - .10 * ramp(-v[..., 1], .002, .005))[..., None]
    w = mix(w, color(178, 120, 108), .30 * ramp(np.abs(v[..., 0]), .0065, .011))
    ring = np.arctan2(v[..., 1], v[..., 0])
    rays = 1 + .16 * noise(np.stack([np.cos(ring) * 5, np.sin(ring) * 5, away * 0], -1), 1.0, 18)
    tone = iris_tone * (rays * (.62 + .55 * ramp(-v[..., 1], -.002, .005)))[..., None]
    tone = mix(tone, iris_tone * .34, ramp(away, iris - .0014, iris - .0002) * .85)
    w = mix(w, tone, ramp(-away, -iris - .0003, -iris + .0004))
    w = mix(w, color(13, 11, 10), ramp(-away, -.0027, -.0021))
    w = mix(w, w * .55, ramp(v[..., 1], .0018, .0040) * .8)
    w = mix(w, color(238, 234, 226), ramp(-np.hypot(v[..., 0] + .0019, v[..., 1] - .0016), -.0011, -.0006))
    c = np.where(ball[..., None], w, c)
    lid = (far > r + .0005) & (far < r + .0042) & (v[..., 2] > .001) & (np.abs(v[..., 1]) < .012)
    near = 1 - ramp(far - r, .0006, .0026)
    c = mix(c, color(38, 25, 21), lid * (v[..., 1] > -.0008) * near * .85)
    return mix(c, color(112, 66, 58), lid * (v[..., 1] < -.0008) * near * .50)


def talk(c, at, zero, line_y, half, chin, gap, tone):
    """Moves the lower lip and the chin down by the gap and shows the dark inside, column after column of the picture.
    c: the picture, at: the place of every pixel, line_y: the line of the mouth for a place to the side."""
    out = c.copy()
    q = at - zero
    front = (q[..., 2] > -.03) & (np.abs(q[..., 0]) < half) & (q[..., 1] < .0) & (q[..., 1] > chin - .012)
    for i in np.nonzero(front.any(0))[0]:
        rows = np.nonzero(front[:, i])[0]
        x, y = q[rows, i, 0], q[rows, i, 1]
        top = line_y(x)
        drop = gap * np.maximum(0, 1 - np.abs(x / half) ** 2.4) ** .8
        # Where the color comes from: the skin between the lip and the chin is pressed together.
        source = np.where(y > top - drop, top, chin + (y - chin) * (top - chin) / np.maximum(top - drop - chin, 1e-6))
        order = np.argsort(y)
        new = np.stack([np.interp(source, y[order], c[rows, i, k][order]) for k in range(3)], 1)
        below = (y < top) & (y > chin)
        inside = below & (y > top - drop)
        depth = np.clip((top - y) / np.maximum(drop, 1e-6), 0, 1)
        new = np.where(inside[:, None], tone['dark'], new)
        if gap > .006:
            teeth = inside & (depth < .34) & (np.abs(x) < half * .62)
            new = np.where(teeth[:, None], tone['teeth'] * (1 - .5 * (np.abs(x) / half)[:, None]), new)
            tongue = inside & (depth > .66) & (np.abs(x) < half * .5)
            new = np.where(tongue[:, None], tone['tongue'], new)
        out[rows, i] = np.where(below[:, None], new, c[rows, i])
    return out
