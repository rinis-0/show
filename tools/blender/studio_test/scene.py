"""Build the low-poly studio test frame, export it as GLB and render it."""
import sys, os
import numpy as np
from math import sin, cos, radians, pi
import bpy, bmesh
from mathutils import Vector
TEX, OUT = sys.argv[1], sys.argv[2]
rng = np.random.default_rng(3)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

def mat(name, tex, emit=0, two=False):
    m = bpy.data.materials.new(name); m.use_nodes = True
    n = m.node_tree; b = n.nodes['Principled BSDF']; t = n.nodes.new('ShaderNodeTexImage')
    t.image = bpy.data.images.load(os.path.abspath(f'{TEX}/{tex}.png')); t.interpolation = 'Closest'
    n.links.new(t.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .85
    b.inputs['Specular IOR Level'].default_value = .15
    if emit:
        n.links.new(t.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = emit
    return m
M = {k: mat(k, k) for k in 'face skin hair suit lapel shirt tie wall desk metal paper'.split()}
M['city'] = mat('city', 'city', .75); M['panel'] = mat('panel', 'panel', .22)

def mesh(name, verts, faces, m, uv=None, smooth=False, rot=None):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], faces); me.update()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); me.materials.append(M[m])
    l = me.uv_layers.new()
    for p in me.polygons:
        p.use_smooth = smooth
        n = p.normal
        for li in p.loop_indices:
            i = me.loops[li].vertex_index; v = me.vertices[i].co
            if uv is not None: l.data[li].uv = uv[i]
            else:  # box projection, 0.4 m per tile
                a = (v.y, v.z) if abs(n.x) > max(abs(n.y), abs(n.z)) else (v.x, v.z) if abs(n.y) > abs(n.z) else (v.x, v.y)
                l.data[li].uv = (a[0] / .4, a[1] / .4)
    return o

def loft(rings, close=True):
    k = len(rings[0]); f = []
    for r in range(len(rings) - 1):
        for i in range(k if close else k - 1):
            j = (i + 1) % k; f.append((r * k + i, r * k + j, (r + 1) * k + j, (r + 1) * k + i))
    return [v for r in rings for v in r], f

def fix(o):
    b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(o.data); b.free()

def box(name, c, s, m):
    v = [(c[0] + x * s[0] / 2, c[1] + y * s[1] / 2, c[2] + z * s[2] / 2) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    return mesh(name, v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m)

# ---------------- head: z = 0 is the chin, the face looks to -Y
TH = [radians(a) for a in (0, 13, 28, 47, 70, 94, 120, 150, 180, -150, -120, -94, -70, -47, -28, -13)]
ROWS = [(.000, .020, .074, .020), (.010, .034, .087, .040), (.030, .051, .089, .056), (.053, .060, .089, .070), (.070, .065, .087, .078),
        (.081, .068, .086, .083), (.100, .072, .084, .090), (.122, .073, .080, .096), (.143, .0745, .086, .099), (.172, .074, .084, .099),
        (.202, .066, .070, .087), (.226, .044, .044, .057)]
NOSE = {4: .007, 5: .024, 6: .016, 7: .008, 8: .002, 3: .004}
def hp(z, w, f, b, t): return Vector((w * sin(t), -f * cos(t) ** (.85) if cos(t) > 0 else -b * cos(t), z))
rings = []
for r, (z, w, f, b) in enumerate(ROWS):
    ring = [hp(z, w, f, b, t) for t in TH]
    ring[0].y -= NOSE.get(r, 0)
    for i in (1, 15): ring[i].y -= {5: .004}.get(r, 0)
    if r == 7:
        for i in (2, 14): ring[i].y += .005
    rings.append(ring)
v, f = loft(rings); n = len(v); v += [Vector((0, .005, .238)), Vector((0, -.02, .004))]
k = len(TH); last = n - k
f += [(last + i, last + (i + 1) % k, n) for i in range(k)] + [((i + 1) % k, i, n + 1) for i in range(k)]
def fuv(p): return (.5 + (p[0] + np.sign(p[0]) * .35 * max(0, p[1] + .045)) / .24, p[2] / .24)
head = [mesh('head', v, f, 'face', [fuv(p) for p in v], True)]
for s in (1, -1):
    e = [(s * .070, -.004, .082), (s * .077, .014, .080), (s * .086, .022, .100), (s * .089, .020, .126), (s * .077, .004, .134), (s * .070, -.006, .118), (s * .080, .008, .105)]
    head.append(mesh('ear', e + [(s * .070, .02, .105)], [(0, 1, 6), (1, 2, 6), (2, 3, 6), (3, 4, 6), (4, 5, 6), (5, 0, 6), (1, 7, 2), (2, 7, 3), (3, 7, 4)], 'skin'))
# hair: a chunky shell with a side part
LOW = {0: .204, 13: .203, 28: .199, 47: .176, 70: .120, 94: .112, 120: .055, 150: .036, 180: .030}
def radius(z):
    zs = [r[0] for r in ROWS]; return [np.interp(z, zs, [r[c] for r in ROWS]) for c in (1, 2, 3)]
HR = []
STEPS = [0, .16, .4, .68, 1]
for si, s in enumerate(STEPS):
    ring = []
    for i, t in enumerate(TH):
        a = round(abs(np.degrees(t))); lo = LOW[a]; z = lo + (.222 - lo) * s; w, ff, b = radius(z)
        th = ([.002, .013, .021, .026, .026] if a < 60 else [.001, .004, .008, .014, .019])[si]
        if a < 60 and sin(t) < -.2: th *= .75  # the parted side lies flatter
        p = hp(z, w + th, ff + th + (.006 if a < 50 and si in (1, 2) else 0), b + th, t)
        p.z += ((.012 if a < 100 else .006) if sin(t) > -.3 else .001) * (si > 2) + rng.normal(0, .0022)
        if i in (1, 3, 14, 6, 10) and si == 0: p.z -= .007
        ring.append(p + Vector((*rng.normal(0, .0015, 2), 0)))
    HR.append(ring)
v, f = loft(HR); n = len(v); v.append(Vector((.012, .004, .256))); last = n - k
f += [(last + i, last + (i + 1) % k, n) for i in range(k)]
head.append(mesh('hair', v, f, 'hair', [(i % k / k * 2, STEPS[i // k] * .9) for i in range(n)] + [(.5, 1)], False))
for o in head: fix(o)
piv = bpy.data.objects.new('head_pivot', None); sc.collection.objects.link(piv); piv.location = (0, .01, -.024)
for o in head:
    o.parent = piv; o.matrix_parent_inverse = piv.matrix_world.inverted(); 
for o in head: o.location = (0, -.01, .01); o.matrix_parent_inverse.identity()
piv.rotation_euler = (radians(3), radians(-5), radians(7))

# ---------------- neck and torso
def ering(z, w, f, b, n=10, y=0, p=.8):
    return [Vector((w * np.sign(sin(t)) * abs(sin(t)) ** p, y - (f if cos(t) > 0 else -b) * abs(cos(t)) ** p * 1, z)) for t in [2 * pi * i / n for i in range(n)]]
fix(mesh('neck', *loft([ering(.045, .050, .040, .055, 10, .012, 1), ering(-.04, .050, .044, .055, 10, .014, 1), ering(-.12, .060, .055, .06, 10, .014, 1)]), 'skin', smooth=True))
TR = [(-.050, .068, .052, .075), (-.078, .125, .064, .088), (-.108, .200, .082, .098), (-.150, .222, .102, .108), (-.28, .208, .128, .11), (-.45, .188, .130, .11), (-.72, .182, .13, .11)]
fix(mesh('torso', *loft([ering(*r, 16) for r in TR]), 'suit'))
def surf(x, z):
    zs = [-r[0] for r in TR]; w, f = (np.interp(-z, zs, [r[c] for r in TR]) for c in (1, 2))
    s = min(abs(x) / w, .98) ** (1 / .8); return -f * (1 - s * s) ** (.4)
def overlay(name, pts, m, off, thick=0):
    b = bmesh.new(); b.faces.new([b.verts.new((x, 0, z)) for x, z in pts]); bmesh.ops.triangulate(b, faces=b.faces[:])
    bmesh.ops.subdivide_edges(b, edges=b.edges[:], cuts=2, use_grid_fill=True)
    if thick:
        r = bmesh.ops.extrude_face_region(b, geom=b.faces[:]); back = [e for e in r['geom'] if isinstance(e, bmesh.types.BMVert)]
    else: back = []
    bs = set(back)
    for q in b.verts: q.co.y = surf(q.co.x, q.co.z) - (off - thick if q in bs else off)
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    v = [q.co.copy() for q in b.verts]; b.verts.index_update(); f = [[q.index for q in p.verts] for p in b.faces]; b.free()
    return mesh(name, v, f, m)
overlay('shirt', [(-.060, -.052), (.060, -.052), (.066, -.10), (.004, -.43), (-.004, -.43), (-.066, -.10)], 'shirt', .017)
overlay('tie', [(-.014, -.088), (.014, -.088), (.030, -.34), (0, -.42), (-.030, -.34)], 'tie', .025, .008)
overlay('knot', [(-.021, -.052), (.021, -.052), (.012, -.092), (-.012, -.092)], 'tie', .036, .018)
for s in (1, -1):
    overlay('lapel', [(s * x, z) for x, z in [(.058, -.050), (.088, -.062), (.112, -.150), (.090, -.162), (.128, -.178), (.022, -.44), (.003, -.44), (.064, -.150)]], 'lapel', .029, .024)
    # shirt collar wings
    c = [(s * .054, -.022, -.018), (s * .004, -.058, -.052), (s * .040, -.078, -.098), (s * .070, -.040, -.056), (s * .060, .03, -.012), (s * .074, .03, -.05)]
    fix(mesh('collar', c, [(0, 1, 2, 3), (0, 3, 5, 4)], 'shirt'))
    # sleeve: shoulder, elbow, wrist hidden under the desk
    path = [((.160, .010, -.122), .022), ((.196, .008, -.150), .048), ((.236, .002, -.250), .058), ((.285, -.010, -.43), .056), ((.275, -.05, -.50), .052), ((.20, -.17, -.54), .046)]
    R = []
    for j, (p, r) in enumerate(path):
        d = Vector(path[min(j + 1, 5)][0]) - Vector(path[max(j - 1, 0)][0]); d.normalize()
        u = d.cross(Vector((0, 1, 0))).normalized(); w = d.cross(u)
        R.append([(lambda q: Vector((s * q.x, q.y, q.z)))(Vector(p) + u * r * cos(2 * pi * i / 8) + w * r * 1.1 * sin(2 * pi * i / 8)) for i in range(8)])
    v, f = loft(R); f.append(tuple(range(8))); fix(mesh('sleeve', v, f, 'suit'))
box('lav_mic', (.034, surf(.034, -.21) - .032, -.21), (.009, .010, .022), 'metal')

# ---------------- desk with a few props
D = -.43
box('desk_top', (0, -.46, D - .02), (2.4, .62, .04), 'desk')
def quad(name, x0, x1, z0, z1, y, m): return mesh(name, [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], [(0, 1, 2, 3)], m, [(0, 0), (1, 0), (1, 1), (0, 1)])
for i, (x, y, a) in enumerate(((-.05, -.40, 4), (.02, -.41, -9), (-.02, -.39, -2))):
    c, s = cos(radians(a)), sin(radians(a)); z = D + .003 + i * .003
    mesh('paper', [(x + c * p - s * q, y + s * p + c * q, z) for p, q in ((-.105, -.14), (.105, -.14), (.105, .14), (-.105, .14))], [(0, 1, 2, 3)], 'paper', [(0, 0), (1, 0), (1, 1), (0, 1)])
def tube(name, pts, m, n=6):
    R = []
    for j, (p, r) in enumerate(pts):
        d = (Vector(pts[min(j + 1, len(pts) - 1)][0]) - Vector(pts[max(j - 1, 0)][0])).normalized(); u = d.cross(Vector((0, 1, .01))).normalized(); w = d.cross(u)
        R.append([Vector(p) + (u * cos(2 * pi * i / n) + w * sin(2 * pi * i / n)) * r for i in range(n)])
    v, f = loft(R); f += [tuple(range(n)), tuple(range(len(v) - n, len(v)))]; o = mesh(name, v, f, m); fix(o)
tube('mic_base', [((.30, -.36, D), .045), ((.30, -.36, D + .018), .038)], 'metal', 8)
tube('mic_neck', [((.30, -.36, D + .015), .006), ((.295, -.355, D + .10), .005), ((.265, -.34, D + .165), .005)], 'metal', 5)
tube('mic_head', [((.268, -.341, D + .160), .011), ((.255, -.335, D + .178), .017), ((.232, -.324, D + .205), .017), ((.224, -.320, D + .214), .010)], 'metal', 7)
tube('mug', [((-.36, -.36, D), .036), ((-.36, -.36, D + .085), .039)], 'shirt', 8)

# ---------------- set
quad('city', -1.35, -.34, -.62, .80, 1.55, 'city')
box('column', (-.29, 1.12, .1), (.20, .22, 1.9), 'wall')
quad('panel', -.19, 1.12, -.30, .6825, 1.20, 'panel')
box('ledge', (.62, 1.12, -.335), (1.62, .20, .07), 'wall')
box('low_wall', (.62, 1.20, -.75), (1.62, .06, .8), 'suit')
box('sill', (-.88, 1.25, -.42), (1.0, .34, .06), 'wall'); box('sill_low', (-.88, 1.30, -.80), (1.0, .1, .7), 'suit')
box('mullion', (-.86, 1.45, .1), (.030, .03, 1.6), 'metal')
box('floor', (0, .4, -1.2), (6, 4, .02), 'metal')

bpy.context.view_layer.update()
bpy.ops.object.select_all(action='DESELECT')
tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in sc.objects if o.type == 'MESH')
man = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in sc.objects if o.type == 'MESH' and o.name.split('.')[0] in ('head', 'ear', 'hair', 'neck', 'torso', 'shirt', 'tie', 'knot', 'lapel', 'collar', 'sleeve', 'lav_mic'))
print('TRIANGLES scene', tris, 'host', man)
bpy.ops.export_scene.gltf(filepath=os.path.abspath(f'{OUT}/studio_test.glb'), export_format='GLB')

# ---------------- light and camera
def area(name, loc, target, size, power, col):
    l = bpy.data.lights.new(name, 'AREA'); l.size = size; l.energy = power; l.color = col
    o = bpy.data.objects.new(name, l); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
area('key', (-1.0, -1.5, 1.0), (0, 0, .05), .5, 38, (1, .87, .72))
area('fill', (1.3, -1.4, .3), (0, 0, 0), 1.0, 8, (.66, .76, 1))
area('rim', (.75, .85, .9), (0, 0, 0), .4, 16, (.62, .74, 1))
area('panel_light', (.7, .1, 1.3), (.6, 1.2, .2), .6, 11, (.85, .9, 1))
area('column_light', (-.6, .3, .9), (-.3, 1.1, 0), .4, 5, (1, .82, .62))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (.10, .11, .17, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .7
cam = bpy.data.cameras.new('cam'); co = bpy.data.objects.new('cam', cam); sc.collection.objects.link(co); sc.camera = co
cam.lens = 54; co.location = (.05, -1.90, .08); co.rotation_euler = (Vector((.05, 0, -.15)) - co.location).to_track_quat('-Z', 'Y').to_euler()
r = sc.render; r.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 400; sc.cycles.use_denoising = False
sc.cycles.pixel_filter_type = 'BOX'; r.filter_size = .01; sc.cycles.filter_width = .01  # hard pixel edges
r.resolution_x, r.resolution_y, r.resolution_percentage = 400, 300, 100
sc.view_settings.view_transform = 'Standard'
r.filepath = os.path.abspath(f'{OUT}/raw.png'); bpy.ops.render.render(write_still=True)
