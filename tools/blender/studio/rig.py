"""Skeleton: bones with given joints, soft weights, and movements computed from a few numbers per moment."""
import bpy
import numpy as np
from mathutils import Matrix, Quaternion
from studio import to_blender, only, points_of

C = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)            # our axes to the axes of Blender


def spin(axis, degrees):
    a = np.array(axis, float); a = a / np.linalg.norm(a); t = np.radians(degrees); k = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); return np.eye(3) + np.sin(t) * k + (1 - np.cos(t)) * k @ k


def nod(down=0, left=0, tilt=0):
    """Turns a head or a back: down, to the left of the person, to the left shoulder. Degrees."""
    return spin((0, 1, 0), left) @ spin((1, 0, 0), down) @ spin((0, 0, 1), -tilt)


class Rig:
    def __init__(self, name, bones):
        """bones: name -> (parent, joint, end). The order is from the hips to the fingers."""
        self.bones = {k: (p, np.array(a, float), np.array(b, float)) for k, (p, a, b) in bones.items()}
        d = bpy.data.armatures.new(name); self.o = bpy.data.objects.new(name, d); bpy.context.collection.objects.link(self.o); only(self.o); bpy.ops.object.mode_set(mode='EDIT')
        for k, (p, a, b) in self.bones.items():
            e = d.edit_bones.new(k); e.head, e.tail = to_blender(a), to_blender(b)
            if p: e.parent = d.edit_bones[p]
        bpy.ops.object.mode_set(mode='OBJECT'); self.rest = {k: np.array(d.bones[k].matrix_local.to_3x3()) for k in self.bones}
        for b in self.o.pose.bones: b.rotation_mode = 'QUATERNION'

    def skin(self, o, names, weights):
        """Gives every point of the mesh to its bones, four at most."""
        weights = np.array(weights); few = np.sort(weights, 1)[:, -4:-3] if weights.shape[1] > 4 else 0; weights = np.where(weights >= few, weights, 0); weights = np.where(weights < .02, 0, weights); weights /= weights.sum(1, keepdims=True)
        for i, n in enumerate(names):
            g = o.vertex_groups.new(name=n)
            for v in np.nonzero(weights[:, i])[0]: g.add([int(v)], float(weights[v, i]), 'REPLACE')
        o.parent = self.o; m = o.modifiers.new('skeleton', 'ARMATURE'); m.object = self.o

    def joint(self, name, turns, shift):
        """Where a joint is after the turns of the bones above it."""
        p, a, _ = self.bones[name]
        if not p: return a + shift
        return self.joint(p, turns, shift) + self.whole(p, turns) @ (a - self.bones[p][1])

    def whole(self, name, turns):
        """The turn of a bone together with everything above it."""
        if name is None: return np.eye(3)
        return turns[name][1] if isinstance(turns.get(name), tuple) else self.whole(self.bones[name][0], turns) @ turns.get(name, np.eye(3))

    def reach(self, turns, shift, side, wrist, elbow_to, hand=None):
        """Bends an arm so that the wrist comes to the point. elbow_to: where the elbow looks. hand: the turn of the hand in the world."""
        up, low, end = f'upper_arm_{side}', f'forearm_{side}', f'hand_{side}'; s, e, w = (self.bones[n][1] for n in (up, low, end)); a, b = np.linalg.norm(e - s), np.linalg.norm(w - e)
        def frame(x, pole): x = x / np.linalg.norm(x); y = pole - x * (pole @ x); y = y / np.linalg.norm(y); return np.stack([x, y, np.cross(x, y)], 1)
        at = self.joint(up, turns, shift); v = np.array(wrist, float) - at; far = min(np.linalg.norm(v), (a + b) * .999); x = v / np.linalg.norm(v); along = (a * a + far * far - b * b) / (2 * far); f = frame(x, np.array(elbow_to, float)); el = at + x * along + f[:, 1] * np.sqrt(max(a * a - along * along, 0)); to = at + x * far
        rest_pole = (e - s) - (w - s) * ((e - s) @ (w - s)) / ((w - s) @ (w - s)); pole = f[:, 1]
        turns[up] = ('world', frame(el - at, pole) @ frame(e - s, rest_pole).T); turns[low] = ('world', frame(to - el, pole) @ frame(w - e, rest_pole).T); turns[end] = ('world', np.eye(3) if hand is None else hand)

    def movement(self, name, seconds, pose, step=3):
        """pose(t) with t from 0 to 1 gives the turns and the shift of the hips. The last moment is the first one again."""
        action = bpy.data.actions.new(name); self.o.animation_data_create(); self.o.animation_data.action = action; count = round(seconds * 30 / step); last = {}
        for i in range(count + 1):
            turns, shift = pose(i / count)
            for k, (p, _, _) in self.bones.items():
                local = self.whole(p, turns).T @ self.whole(k, turns); r = self.rest[k]; q = Matrix(r.T @ C @ local @ C.T @ r).to_quaternion(); b = self.o.pose.bones[k]
                if k in last and last[k].dot(q) < 0: q.negate()
                last[k] = q.copy(); b.rotation_quaternion = q; b.keyframe_insert('rotation_quaternion', frame=i * step)
                if not p: b.location = r.T @ C @ shift; b.keyframe_insert('location', frame=i * step)
        track = self.o.animation_data.nla_tracks.new(); track.name = name; track.strips.new(name, 0, action); self.o.animation_data.action = None
        for b in self.o.pose.bones: b.rotation_quaternion = (1, 0, 0, 0); b.location = (0, 0, 0)


def save(path, objects):
    """One .glb for the game."""
    only(*objects); bpy.ops.export_scene.gltf(filepath=str(path), export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_optimize_animation_size=True, export_image_format='NONE', export_materials='EXPORT', export_normals=True, export_def_bones=False)
