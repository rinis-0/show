"""What all places have in common: the kit of shapes from the flat, rooms with doors and windows, and the way to Blender.
A place is a script like office.py: it builds everything with `k` and calls finish().
Space is like in the game: x right, y up, z to the viewer, in meters.
"""
import json
import sys; sys.dont_write_bytecode = True
from pathlib import Path
HERE = Path(__file__).parent; sys.path[:0] = [str(HERE), str(HERE.parent / 'home')]
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
import kit
from kit import Kit, PRINTS, newell, pack, unit

args = sys.argv[sys.argv.index('--') + 1:]; GAME, OUT = Path(args[0]).resolve(), Path(args[1]).resolve(); NAME = Path(sys.argv[sys.argv.index('--python') + 1]).stem
kit.COLORS[:] = list(json.loads((HERE / 'colors.json').read_text())); PRINTS.clear(); PRINTS.update(json.loads((HERE / f'prints_{NAME}.json').read_text()))
# Material: how many times its texture repeats in one meter. The first ones are from the flat.
HOME = ('cabinet', 'linen', 'leather', 'floor_planks', 'pine_panel', 'carpet_beige', 'wallpaper', 'pine', 'plaid', 'ceiling')
OURS = dict(vinyl_check=.5, office_wall=.45, ceiling_tiles=1 / 1.2, raised_floor=1 / 1.2, mint_wall=.5, mint_light=.5, hospital_tile=1.25, plaster_warm=.6, laminate=1.1, door_red=.9, carpet_dark=.8, cloth_blue=2.6, cardboard=2.0, blanket_brown=1.6, punched=5.0, whitewash=.5)
kit.TILES.update(OURS); k = Kit(); rng = k.rng
# The parts that get baked light. Wear and Stands can be hidden by the game. Proxy only throws shadows: it stands for furniture that belongs to the game.
LIT = ('Room', 'Tulle', 'Wear', 'Ruin', 'Stands')


def floor(x0, z0, x1, z1, material): k.sheet([(x0, 0, z1), (x1, 0, z1), (x1, 0, z0), (x0, 0, z0)], material)
def ceiling(x0, z0, x1, z1, high, material): k.sheet([(x0, high, z0), (x1, high, z0), (x1, high, z1), (x0, high, z1)], material)


def board(a, b, material, low=0.0, tall=.08, holes=(), deep=.014):
    a, b = np.array(a, float), np.array(b, float); long = np.linalg.norm(b - a); way = (b - a) / long; at = 0.0
    for h in [*sorted(holes), (long, long)]:
        if h[0] - at > .02: m = a + way * (at + h[0]) / 2; k.box((m[0] - way[1] * deep / 2, low + tall / 2, m[1] + way[0] * deep / 2), (h[0] - at, tall, deep), material, .004, 'x', yaw=np.degrees(np.arctan2(-way[1], way[0])))
        at = h[1]


def room(points, material, high, holes={}, skirting='skirting', skip=(), lower=None):
    """Walls through the points (x, z), clockwise from above. Holes: number of a wall -> (from, to, bottom, top) along it.
    Lower: (material, height) for a wall painted in two colors."""
    for i, (a, b) in enumerate(zip(points, points[1:] + points[:1])):
        if i in skip: continue
        q = holes.get(i, ())
        if lower:
            cut = lower[1]; k.wall(a, b, lower[0], 0, cut, [(*h[:2], min(h[2], cut), min(h[3], cut)) for h in q if h[2] < cut]); k.wall(a, b, material, cut, high, [(*h[:2], max(h[2], cut), max(h[3], cut)) for h in q if h[3] > cut], solid=False)
        else: k.wall(a, b, material, 0, high, q)
        if skirting: board(a, b, skirting, holes=[h[:2] for h in q if h[2] <= .3])


def doorway(x0, z0, x1, z1, high, wall, below):
    """The inner sides of a hole in a wall. The box of air goes from one corner to the other."""
    if abs(x1 - x0) > abs(z1 - z0): k.sheet([(x0, 0, z1), (x0, 0, z0), (x0, high, z0), (x0, high, z1)], wall); k.sheet([(x1, 0, z0), (x1, 0, z1), (x1, high, z1), (x1, high, z0)], wall)
    else: k.sheet([(x0, 0, z0), (x1, 0, z0), (x1, high, z0), (x0, high, z0)], wall); k.sheet([(x1, 0, z1), (x0, 0, z1), (x0, high, z1), (x1, high, z1)], wall)
    ceiling(x0, z0, x1, z1, high, wall); floor(x0, z0, x1, z1, below)


def frame(w, high, material, depth=.02, wide=.075):
    for s in (-1, 1): k.box((s * (w / 2 + wide / 2), high / 2, depth / 2), (wide, high, depth), material, .005)
    k.box((0, high + wide / 2, depth / 2), (w + wide * 2, wide, depth), material, .005, 'x')


# ---- To Blender ----------------------------------------------------------------------------------
to_blender = lambda p: np.stack([p[:, 0], -p[:, 2], p[:, 1]], 1)


def material(name):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; s = t.nodes['Principled BSDF']; s.inputs['Roughness'].default_value = .9; s.inputs['Specular IOR Level'].default_value = .1
    file = GAME / (f'{NAME}/prints.png' if name.startswith('prints') else 'places/colors.png' if name in ('matte', 'gloss') else f'home/{name}.png' if name in HOME else 'home/linen.png' if name in ('tulle', 'shade') else f'places/{name}.png')
    if not file.exists(): file = GAME / f'textures/{name}.png'
    if file.exists(): i = t.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(str(file), check_existing=True); uv = t.nodes.new('ShaderNodeUVMap'); uv.uv_map = 'UVMap'; t.links.new(uv.outputs[0], i.inputs[0]); t.links.new(i.outputs[0], s.inputs['Base Color'])
    elif not name.startswith(('glass', 'bulb_', 'tube')): raise SystemExit('no picture for ' + name)
    return m


def hidden(faces, near=.05):
    """Charts nobody can look at: every way from them ends right there, like the back of a cupboard."""
    points = np.concatenate([f[1] for f in faces]); at = np.cumsum([0] + [len(f[1]) for f in faces]); tree = BVHTree.FromPolygons(points.tolist(), [list(range(a, b)) for a, b in zip(at, at[1:])]); seen = set(); count = {}
    for f in faces:
        chart, p = f[5], f[1]; n = unit(newell(p)); count[chart] = 1
        if chart in seen or not n.any(): continue
        side = unit(np.cross(n, (0, 1, 0) if abs(n[1]) < .9 else (1, 0, 0))); up = np.cross(n, side); n = n if f[2].sum(0) @ n > 0 else -n
        for q in (p.mean(0), *(p * .8 + p.mean(0) * .2)):
            if any(tree.ray_cast((q + n * .0015).tolist(), (n + side * a + up * b).tolist(), near)[0] is None for a, b in ((0, 0), (1.2, 0), (-1.2, 0), (0, 1.2), (0, -1.2))): seen.add(chart); break
    return set(count) - seen


def finish(lights, windows=(), thin={}, ground=None, size=2048):
    """Lights: group -> (scale of its picture, lamps), see home/light.py. Ground: x0, z0, x1, z1 of the floor to walk on."""
    lit = [f for g in LIT for f in k.parts.get(g, ())]; ends = {}; quads = ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)); bpy.ops.wm.read_factory_settings(use_empty=True)
    for f in lit: a, b = ends.get(f[5], (np.full(2, 1e9), np.full(2, -1e9))); ends[f[5]] = np.minimum(a, f[6].min(0)), np.maximum(b, f[6].max(0))
    dark = hidden(lit); charts = pack({c: (b - a) * (.02 if c in dark else 1) for c, (a, b) in ends.items()}, size)

    def on_map(chart, q):
        if chart not in charts: return np.zeros((len(q), 2))
        x, y, w, h, turn = charts[chart]; a, b = ends[chart]; t = (q - a) / np.maximum(b - a, 1e-9); t = t[:, ::-1] if turn else t; return (np.array((x, y)) + .5 - .02 + t * (np.array((w, h)) - 1 + .04)) / size
    for name, parts in k.parts.items():
        ids, verts, faces, uvs, normals, mats, lights_, names = {}, [], [], [], [], [], [], []
        for mat, p, n, q, piece, chart, light in parts:
            f = []
            for v in p:
                key = (piece, *np.round(v, 5))
                if key not in ids: ids[key] = len(verts); verts.append(v)
                f.append(ids[key])
            if len(set(f)) < 3: continue
            if len(set(f)) < len(f): keep = [i for i in range(len(f)) if f[i] not in f[:i]]; f = [f[i] for i in keep]; n, q, light = n[keep], q[keep], light[keep]
            if mat not in names: names.append(mat)
            faces.append(f); mats.append(names.index(mat)); uvs.extend(q); normals.extend(to_blender(n)); lights_.extend(on_map(chart, light))
        me = bpy.data.meshes.new(name); me.from_pydata(to_blender(np.array(verts)).tolist(), [], faces); [me.materials.append(material(m)) for m in names]; me.polygons.foreach_set('material_index', mats); me.polygons.foreach_set('use_smooth', [True] * len(faces)); uv = np.array(uvs); uv[:, 1] = 1 - uv[:, 1]
        me.uv_layers.new(name='UVMap').data.foreach_set('uv', uv.ravel()); me.uv_layers.new(name='Light').data.foreach_set('uv', np.array(lights_).ravel()); assert len(me.loops) == len(normals); me.normals_split_custom_set(np.array(normals).tolist()); bpy.context.collection.objects.link(bpy.data.objects.new(name, me)); print(name, len(faces), 'faces', len(names), 'materials')
    for name, boxes in (('Solid', k.solids), ('WearSolid', k.worn)):
        if boxes: v = np.array([p for box in boxes for p in box]); me = bpy.data.meshes.new(name); me.from_pydata(to_blender(v).tolist(), [], [[i * 8 + a for a in q] for i in range(len(boxes)) for q in quads]); bpy.context.collection.objects.link(bpy.data.objects.new(name + '-colonly', me))
    x0, z0, x1, z1 = ground; me = bpy.data.meshes.new('Ground'); me.from_pydata([(x0, -z0, 0), (x1, -z0, 0), (x1, -z1, 0), (x0, -z1, 0)], [], [[3, 2, 1, 0]]); bpy.context.collection.objects.link(bpy.data.objects.new('Ground-colonly', me))
    for name, data in (('charts', [[int(v) for v in c[:4]] for c in charts.values()]), ('lights', dict(name=NAME, size=size, groups=lights, windows=windows, thin=thin))): text = bpy.data.texts.new(name); text.write(json.dumps(data)); text.use_fake_user = True
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT)); print('saved', OUT)
