"""The Blender side: turns clay into a light model, bakes the details of the clay into its texture, saves for the game.
Points are x right, y up, z forward in the scripts and in Godot. Blender has z up: (x, -z, y).
"""
import math
from pathlib import Path
from mathutils import Matrix, Vector
import bpy, bmesh, openvdb
import numpy as np


def to_blender(p): p = np.asarray(p); return np.stack([p[..., 0], -p[..., 2], p[..., 1]], -1)
def from_blender(p): p = np.asarray(p); return np.stack([p[..., 0], p[..., 2], -p[..., 1]], -1)


def start():
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = 48; s.cycles.use_denoising = False
    p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices()
    for d in p.devices: d.use = d.type == 'METAL'
    s.cycles.device = 'CPU'; s.render.bake.margin = 8; s.render.bake.margin_type = 'EXTEND'; s.world = bpy.data.worlds.new('World'); return s


def mesh_object(name, points, faces):
    m = bpy.data.meshes.new(name); m.from_pydata(to_blender(points).tolist(), [], faces.tolist() if hasattr(faces, 'tolist') else faces); m.update(); o = bpy.data.objects.new(name, m); bpy.context.collection.objects.link(o); return o


def from_clay(name, clay, voxel):
    """The detailed mesh of the clay."""
    d, low = clay.grid(voxel); g = openvdb.FloatGrid(.03); g.copyFromArray(d.astype(np.float32)); points, quads = g.convertToQuads(0.0)
    o = mesh_object(name, points * voxel + low, quads); o.data.shade_smooth(); print(name, 'clay', len(quads)); return o


def points_of(o):
    a = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', a); return from_blender(a.reshape(-1, 3)).astype(float)


def only(o, *more):
    bpy.ops.object.select_all(action='DESELECT')
    for x in (o, *more): x.select_set(True)
    bpy.context.view_layer.objects.active = o


def light_copy(high, name, faces, halves=True):
    """A copy with few faces. Halves: cut along the middle, so that the seam of the texture can go down the back."""
    o = high.copy(); o.data = high.data.copy(); o.name = name; bpy.context.collection.objects.link(o); only(o)
    m = o.modifiers.new('few', 'DECIMATE'); m.ratio = faces / (2 * len(o.data.polygons)); m.use_symmetry = halves; m.symmetry_axis = 'X'; bpy.ops.object.modifier_apply(modifier='few')
    b = bmesh.new(); b.from_mesh(o.data)
    if halves: bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=(0, 0, 0), plane_no=(1, 0, 0), dist=.0005)
    bmesh.ops.triangulate(b, faces=b.faces[:]); bmesh.ops.dissolve_degenerate(b, dist=.0004, edges=b.edges[:]); b.to_mesh(o.data); b.free(); o.data.shade_smooth(); print(name, 'faces', len(o.data.polygons)); return o


def unwrap(o, margin=.006, angle=66):
    only(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(angle), island_margin=margin, area_weight=.3); bpy.ops.object.mode_set(mode='OBJECT')


def unwrap_head(o, middle=(0, -.022, .0)):
    """The head like a map of the world with the face in the middle of it: the face gets most of the picture. The neck is a strip below."""
    p = points_of(o); uv = (o.data.uv_layers.active or o.data.uv_layers.new()).data
    wide = lambda t: np.interp(np.abs(t), (0, 60, 100, 180), (0, .31, .43, .495)) * np.sign(t); tall = lambda t: np.interp(t, (-90, -62, -40, 38, 60, 90), (.135, .20, .32, .80, .90, .995))
    for f in o.data.polygons:
        q = p[list(f.vertices)]; c = q.mean(0); n = np.cross(q[1] - q[0], q[2] - q[0])
        if n @ (c - middle) < 0 and c[1] > -.075:                  # behind the ears and under the nose: seen from inside, these lie over other faces, so they get a corner of their own
            for loop, v in zip(f.loop_indices, q): uv[loop].uv = (.70 + (v[2] + .055) * .9 if c[0] < 0 else .87 + (v[2] + .055) * .9, .060 + (v[1] + .010) * 1.1) if c[2] < .03 else (.675 + v[0], .06 + (v[1] + .04) * 1.1)
            continue
        neck = c[1] < -.118 + c[2] * -.10 + (c[2] < -.02) * .035
        for loop, v in zip(f.loop_indices, q):
            d = v - middle; back = .03 if neck else 0; around = np.degrees(np.arctan2(d[0], d[2] + back)); face = np.degrees(np.arctan2(c[0], c[2] + back)); around = around - 360 if around - face > 180 else around + 360 if around - face < -180 else around
            if neck: at = (.32 + around / 360 * .60, np.interp(v[1], (-.20, -.075), (.006, .118)))
            else: at = (.5 + wide(around), tall(np.degrees(np.arctan2(d[1], np.hypot(d[0], d[2])))))
            uv[loop].uv = at


def _bake(o, high, size, kind, reach, material):
    im = bpy.data.images.new('bake', size, size, alpha=True, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; im.generated_color = (0, 0, 0, 0)
    n = material.node_tree.nodes.new('ShaderNodeTexImage'); n.image = im; material.node_tree.nodes.active = n
    if high: only(high, o); bpy.context.view_layer.objects.active = o
    else: only(o)
    bpy.ops.object.bake(type=kind, use_selected_to_active=bool(high), cage_extrusion=reach, max_ray_distance=reach * 2.2 if high else 0, normal_space='OBJECT', use_clear=True)
    a = np.empty(size * size * 4, np.float32); im.pixels.foreach_get(a); material.node_tree.nodes.remove(n); bpy.data.images.remove(im); return a.reshape(size, size, 4)[..., :3]


def _shining(name, attribute=None):
    """Shines with its own coordinates, or with a stored value, so a bake tells the place of every pixel."""
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); e = t.nodes.new('ShaderNodeEmission'); o = t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(e.outputs[0], o.inputs[0])
    if attribute: g = t.nodes.new('ShaderNodeAttribute'); g.attribute_name = attribute; t.links.new(g.outputs['Color'], e.inputs[0])
    else: g = t.nodes.new('ShaderNodeNewGeometry'); add = t.nodes.new('ShaderNodeVectorMath'); add.inputs[1].default_value = (10, 10, 10); t.links.new(g.outputs['Position'], add.inputs[0]); t.links.new(add.outputs[0], e.inputs[0])
    return m


def _openness(o, shadow):
    """How much light comes to every point of a mesh, stored in the mesh itself. Shadow: how far a neighbour still counts."""
    s = bpy.context.scene; s.world.light_settings.distance = shadow; s.cycles.samples = 14; others = [x for x in bpy.data.objects if x.type == 'MESH' and x != o and not x.get('keeps_shadow')]; seen = [x.hide_render for x in others]
    for x in others: x.hide_render = True
    a = o.data.color_attributes.new('open', 'FLOAT_COLOR', 'POINT'); o.data.color_attributes.active_color = a; only(o)
    if not o.data.materials: o.data.materials.append(bpy.data.materials.new('clay'))
    s.render.bake.target = 'VERTEX_COLORS'; bpy.ops.object.bake(type='AO', use_selected_to_active=False); s.render.bake.target = 'IMAGE_TEXTURES'
    for x, h in zip(others, seen): x.hide_render = h


def survey(o, high, size, reach=.012, shadow=.25):
    """For every pixel of the texture: the place, the direction of the surface, how open it is to the light,
    and the relief: how much the clay is turned to the light from above more than the light model is."""
    s = bpy.context.scene; place, light = _shining('place'), _shining('light', 'open'); low = bpy.data.materials.new('low'); low.use_nodes = True
    def bake(kind, source, material):
        (source or o).data.materials.clear(); (source or o).data.materials.append(material)
        if source: o.data.materials.clear(); o.data.materials.append(low)
        a = _bake(o, source, size, kind, reach, o.data.materials[0]); return from_blender(a - 10) if material is place and kind == 'EMIT' else from_blender(a * 2 - 1) if kind == 'NORMAL' else a[..., 0]
    unit = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-6)
    _openness(high or o, shadow); s.cycles.samples = 4; at, normal = bake('EMIT', None, place), unit(bake('NORMAL', None, place)); relief = np.zeros(at.shape[:2])
    if high:
        at2, normal2, open_ = bake('EMIT', high, place), unit(bake('NORMAL', high, place)), bake('EMIT', high, light); found = (np.linalg.norm(at2 - at, axis=-1) < reach * 2.5) & ((normal2 * normal).sum(-1) > .25)
        relief = np.where(found, (normal2 - normal) @ np.array((0, .8, .6)), 0).clip(-.6, .6); at, normal = np.where(found[..., None], at2, at), np.where(found[..., None], normal2, normal); open_ = np.where(found, open_, .8)
    else: open_ = bake('EMIT', None, light)
    if 'parts' in o: ids = np.rint(bake('EMIT', None, _shining('part', 'part'))).astype(int); return at, normal, open_, {n: (ids == i) * 1.0 for i, n in enumerate(o['parts'])}
    return at, normal, open_, relief


def save_picture(a, path):
    """Colors from 0 to 255 to a png file."""
    h, w = a.shape[:2]; im = bpy.data.images.new(Path(path).stem, w, h, alpha=False); px = np.ones((h, w, 4), np.float32); px[..., :3] = np.clip(a, 0, 255) / 255; im.pixels.foreach_set(px.ravel()); im.filepath_raw = str(path); im.file_format = 'PNG'; im.save(); return im


def wear(o, picture, name):
    """The final material: only the painted texture."""
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = picture; b = m.node_tree.nodes['Principled BSDF']; m.node_tree.links.new(n.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .9
    o.data.materials.clear(); o.data.materials.append(m); return m


class Texture:
    """A picture of the game laid over a shape from three sides."""
    def __init__(self, path):
        im = bpy.data.images.load(str(path)); a = np.empty(im.size[0] * im.size[1] * 4, np.float32); im.pixels.foreach_get(a); self.a = a.reshape(im.size[1], im.size[0], 4)[..., :3] * 255

    def on(self, at, normal, tiles, turn=False):
        h, w = self.a.shape[:2]; out = 0; k = np.abs(normal) ** 6; k = k / np.maximum(k.sum(-1, keepdims=True), 1e-9)
        for i, (u, v) in enumerate(((2, 1), (0, 2), (0, 1))):
            if turn: u, v = v, u
            x, y = at[..., u] * tiles % 1 * w, at[..., v] * tiles % 1 * h; out = out + self.a[np.clip(y.astype(int), 0, h - 1), np.clip(x.astype(int), 0, w - 1)] * k[..., i:i + 1]
        return out


def preview(path, targets, size=(700, 700), lights=True):
    """Renders the scene for a check. targets: camera place, point it looks at, lens."""
    s = bpy.context.scene; s.render.resolution_x, s.render.resolution_y = size; s.cycles.samples = 24; s.cycles.use_denoising = True
    s.world.use_nodes = True; s.world.node_tree.nodes['Background'].inputs[0].default_value = (.30, .32, .35, 1)
    if lights and 'key' not in bpy.data.objects:
        for n, at, e, c in (('key', (1.2, -1.6, 2.6), 60, (1, .92, .8)), ('fill', (-1.8, -1.2, 1.6), 22, (.8, .9, 1))):
            l = bpy.data.lights.new(n, 'AREA'); l.energy = e; l.size = .7; l.color = c; ob = bpy.data.objects.new(n, l); ob.location = at; ob.rotation_euler = (Vector((0, 0, 1.2)) - ob.location).to_track_quat('-Z', 'Y').to_euler(); bpy.context.collection.objects.link(ob)
    for i, (at, to, lens) in enumerate(targets):
        c = bpy.data.objects.new('eye', bpy.data.cameras.new('eye')); c.data.lens = lens; c.data.clip_start = .01; c.location = to_blender(at); c.rotation_euler = (Vector(to_blender(to)) - c.location).to_track_quat('-Z', 'Y').to_euler(); bpy.context.collection.objects.link(c); s.camera = c
        s.render.filepath = f'{path}_{i}.png'; bpy.ops.render.render(write_still=True); bpy.data.objects.remove(c)


class Kit:
    """Furniture from simple parts with soft edges. Every part has a name, the paint asks for it."""
    def __init__(self): self.b = bmesh.new(); self.names = []; self.layer = self.b.faces.layers.int.new('part')

    def _take(self, geometry, part):
        if part not in self.names: self.names.append(part)
        for f in {f for v in geometry for f in v.link_faces}: f[self.layer] = self.names.index(part); f.smooth = True

    def box(self, part, at, half, edge=.004, turn=None, steps=1):
        turn = np.eye(3) if turn is None else turn; v = bmesh.ops.create_cube(self.b, size=2.0)['verts']; half = np.array(half, float); edge = min(edge, half.min() * .95)
        for x in v: x.co = Vector((np.array(x.co) * half).tolist())
        if edge > 0: v = [x for x in bmesh.ops.bevel(self.b, geom=v + list({e for x in v for e in x.link_edges}), offset=edge, segments=steps, profile=.6, affect='EDGES')['verts']]; v = list({x for y in v for f in y.link_faces for x in f.verts})
        for x in v: x.co = Vector(to_blender(turn @ np.array(x.co) + at).tolist())
        self._take(v, part); return self

    def rod(self, part, a, b, ra, rb=None, sides=12, edge=0.0):
        """A cylinder or a cone between two points."""
        a, b = np.array(a, float), np.array(b, float); d = b - a; long = np.linalg.norm(d); rb = ra if rb is None else rb; z = d / long; x = np.cross(z, (0, 0, 1) if abs(z[2]) < .9 else (1, 0, 0)); x /= np.linalg.norm(x); y = np.cross(z, x)
        rings = [(0, ra), (long, rb)] if not edge else [(0, ra - edge), (edge, ra), (long - edge, rb), (long, rb - edge)]; rows = []
        for h, r in rings: rows.append([self.b.verts.new(to_blender(a + z * h + (x * np.cos(t) + y * np.sin(t)) * r).tolist()) for t in np.linspace(0, 2 * np.pi, sides, endpoint=False)])
        for p, q in zip(rows, rows[1:]):
            for i in range(sides): k = (i + 1) % sides; self.b.faces.new((p[i], p[k], q[k], q[i]))
        self.b.faces.new(rows[0][::-1]); self.b.faces.new(rows[-1]); self._take([v for r in rows for v in r], part); return self

    def pipe(self, part, points, r, sides=8):
        for a, b in zip(points, points[1:]): self.rod(part, a, b, r, None, sides)
        return self

    def done(self, name):
        bmesh.ops.recalc_face_normals(self.b, faces=self.b.faces[:]); bmesh.ops.triangulate(self.b, faces=self.b.faces[:])
        m = bpy.data.meshes.new(name); self.b.to_mesh(m); self.b.free(); o = bpy.data.objects.new(name, m); bpy.context.collection.objects.link(o); only(o)
        bpy.ops.object.shade_auto_smooth(angle=math.radians(38)); bpy.ops.object.convert(target='MESH')
        o['parts'] = self.names; print(name, 'faces', len(o.data.polygons)); return o


def glasses(name, eyes, r, bridge_z, ear):
    """Round frames: two rings, a bridge and two arms to the ears."""
    o = []
    def tube(points, thick, closed=False):
        c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = thick; c.bevel_resolution = 0; s = c.splines.new('POLY'); s.points.add(len(points) - 1); s.use_cyclic_u = closed
        for p, q in zip(s.points, to_blender(np.array(points))): p.co = (*q, 1)
        x = bpy.data.objects.new(name, c); bpy.context.collection.objects.link(x); o.append(x)
    for side in (-1, 1):
        a = np.linspace(0, 2 * np.pi, 15)[:-1]; tube([(side * eyes[0] + r * 1.12 * np.cos(t), eyes[1] + r * .92 * np.sin(t), bridge_z - .010 * (np.cos(t) * side + 1) * .5) for t in a], .0017, True)
        tube([(side * (eyes[0] + r * 1.10), eyes[1] + .006, bridge_z - .010), (side * ear[0], ear[1] + .004, ear[2] + .03), (side * ear[0], ear[1] - .004, ear[2])], .0015)
    tube([(-eyes[0] + r * 1.08, eyes[1] + .004, bridge_z), (0, eyes[1] + .0075, bridge_z + .003), (eyes[0] - r * 1.08, eyes[1] + .004, bridge_z)], .0017)
    only(o[0], *o[1:]); bpy.ops.object.convert(target='MESH'); bpy.ops.object.join(); g = bpy.context.view_layer.objects.active; g.name = name; g.data.shade_smooth(); return g
