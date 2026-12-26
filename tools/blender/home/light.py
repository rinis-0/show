"""Bakes the light of the flat, every group of lamps on its own, and writes the model for the game.
The other places (tools/blender/places) bring their own lamps inside of the .blend file.
Usage: Blender -b home.blend --python-exit-code 1 --python light.py -- ../../../game/assets/home [samples] [groups]
The game adds the pictures together: a lamp that is off is simply not added, so every lamp can be switched
and still gives soft light from all walls. A picture keeps the square root of the light divided by its scale.
"""
import json
import shutil
import sys
import tempfile
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector

args = sys.argv[sys.argv.index('--') + 1:]; OUT = Path(args[0]).resolve(); SAMPLES = int(args[1]) if len(args) > 1 else 512; SIZE = 2048
WARM, WHITE = (1, .66, .34), (1, .80, .56)
# Group: scale of the picture, then the lamps: (kind, place in the game, color, power, size) or a sky (color, strength).
GROUPS = {
    'lamp': (3.0, [('POINT', (3.30, .985, .28), WARM, 34, .035)]),
    'ceiling': (3.0, [('POINT', (3.05 + .13 * np.sin(a), 2.075, 2.70 + .13 * np.cos(a)), WHITE, 15, .03) for a in np.radians((10 + 90, 130 + 90, 250 + 90))]),
    'rooms': (3.0, [('POINT', (2.45, 1.86, -.70), WARM, 26, .03), ('AREA', (1.21, 1.585, -2.60), WHITE, 3.5, .12), ('POINT', (6.74, .815, 2.37), WARM, 14, .03)]),   # the kitchen and the bed
    'hall': (3.0, [('POINT', (2.5, 2.19, 6.0), WHITE, 22, .035)]),
    'night': (.5, [('SKY', (.16, .22, .42), .10), ('SPOT', (-7.0, -4.5, 4.6), (1, .56, .24), 2600, .3, (0, 2.2, 3.2)), ('SPOT', (1.4, -5.0, -9.5), (1, .56, .24), 1700, .3, (2.3, 2.2, -2.6)), ('SPOT', (15, -5, 4.4), (1, .56, .24), 2000, .3, (8.0, 2.2, 3.6))]),
    'morning': (6.0, [('SKY', (.70, .82, 1.0), 26), ('SUN', (0, 0, 0), (1, .72, .44), 90, .02, (-1, -.36, .13))]),
}
# Thin things: how much light goes through.
THIN = {'shade_ceiling': (.62, .55, .44), **{'shade_' + n: (.42, .31, .19) for n in ('lamp', 'bed', 'hall')}, 'tulle': (.62, .60, .56)}
WINDOWS = [((0, 1.5, 3.35), (1, 0, 0), 1.6, 1.3), ((2.35, 1.57, -2.9), (0, 0, 1), .8, .9), ((8.3, 1.5, 3.65), (-1, 0, 0), 1.3, 1.3)]     # the middle, where it looks, width, height
# The eye gets used to the dark, a picture does not: this power lifts the corners and holds back the walls next to a lamp.
SOFT = .46
NAME = 'home'
if 'lights' in bpy.data.texts: q = json.loads(bpy.data.texts['lights'].as_string()); NAME, SIZE, GROUPS, WINDOWS, THIN = q['name'], q['size'], q['groups'], q['windows'], q['thin']
place = lambda p: Vector((p[0], -p[2], p[1]))
scene = bpy.context.scene; parts = [bpy.data.objects[n] for n in ('Room', 'Tulle', 'Wear', 'Ruin', 'Stands') if n in bpy.data.objects]


def export():
    bpy.ops.object.select_all(action='DESELECT')
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.name != 'Proxy': o.select_set(True); [setattr(l, 'active_render', l.name == 'UVMap') for l in o.data.uv_layers]
    bpy.ops.export_scene.gltf(filepath=str(OUT / f'{NAME}.glb'), export_format='GLB', use_selection=True, export_yup=True, export_image_format='NONE', export_materials='EXPORT', export_normals=True)


def prepare():
    """What light goes through: shades, thin curtains. The glass and the walls for walking are not needed."""
    for name in [o.name for o in bpy.data.objects if 'colonly' in o.name or o.name == 'Glass']: bpy.data.objects.remove(bpy.data.objects[name])
    for name in ('Wear', 'Ruin'):                                   # the game can hide them, so they leave no shadows behind
        if name in bpy.data.objects: o = bpy.data.objects[name]; o.visible_diffuse = o.visible_shadow = False
    for m in bpy.data.materials:
        if not m.use_nodes: continue
        t = m.node_tree; out = next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL'); body = t.nodes['Principled BSDF']; clear = None
        if m.name in THIN:                                          # straight through and dimmer: scattered light would need a hundred times more samples
            see, dim, both = t.nodes.new('ShaderNodeBsdfTransparent'), t.nodes.new('ShaderNodeMixShader'), t.nodes.new('ShaderNodeAddShader'); see.inputs[0].default_value = (*THIN[m.name], 1); dim.inputs[0].default_value = .5
            t.links.new(body.outputs[0], dim.inputs[2]); t.links.new(dim.outputs[0], both.inputs[0]); t.links.new(see.outputs[0], both.inputs[1]); t.links.new(both.outputs[0], out.inputs[0])
        if m.name.startswith('bulb'): see = t.nodes.new('ShaderNodeBsdfTransparent'); t.links.new(see.outputs[0], out.inputs[0])
        target = t.nodes.new('ShaderNodeTexImage'); target.name = 'Target'; target.image = image; t.nodes.active = target; uv = t.nodes.new('ShaderNodeUVMap'); uv.uv_map = 'Light'; t.links.new(uv.outputs[0], target.inputs[0])


def lamps(things):
    for o in [o for o in bpy.data.objects if o.type == 'LIGHT']: bpy.data.objects.remove(o)
    world = scene.world or bpy.data.worlds.new('World'); scene.world = world; world.use_nodes = True; back = world.node_tree.nodes['Background']; back.inputs[1].default_value = 0
    if any(t[0] == 'SKY' for t in things):                          # portals: the sky is looked for only in the windows
        for at, way, w, h in WINDOWS: d = bpy.data.lights.new('Portal', 'AREA'); d.shape = 'RECTANGLE'; d.size = w; d.size_y = h; d.cycles.is_portal = True; o = bpy.data.objects.new('Portal', d); scene.collection.objects.link(o); o.location = place(np.array(at) - np.array(way) * .14); o.rotation_euler = place(way).to_track_quat('-Z', 'Y').to_euler()
    for kind, *rest in things:
        if kind == 'SKY': back.inputs[0].default_value = (*rest[0], 1); back.inputs[1].default_value = rest[1]; continue
        at, color, power, size, *aim = rest; d = bpy.data.lights.new('Lamp', kind); d.energy = power; d.color = color; o = bpy.data.objects.new('Lamp', d); scene.collection.objects.link(o); o.location = place(at)
        if kind == 'SUN': d.angle = size; o.rotation_euler = place(aim[0]).to_track_quat('-Z', 'Y').to_euler()
        elif kind == 'AREA': d.size = size
        else: d.shadow_soft_size = size
        if kind == 'SPOT': d.spot_size = 1.0; d.spot_blend = .4; o.rotation_euler = (place(aim[0]) - place(at)).to_track_quat('-Z', 'Y').to_euler()


def write(name, px):
    """A picture with exact numbers for the compositor: any other color space would change them."""
    full = np.ones((SIZE, SIZE, 4), np.float32); full[..., :3] = px; i = bpy.data.images.new(name, SIZE, SIZE, alpha=False, float_buffer=True); i.colorspace_settings.name = 'Non-Color'; i.pixels.foreach_set(full.ravel()); i.update(); i.filepath_raw = path = str(TMP / f'{name}.exr'); i.file_format = 'OPEN_EXR'; i.save(); bpy.data.images.remove(i); return path


def denoise(px):
    """The compositor of Blender has a good denoiser. Every chart gets its own color as a guide, so light does not run from one thing to another.
    Charts of a few pixels are too small for it: they are smoothed on their own."""
    s = bpy.data.scenes.new('Clean'); s.use_nodes = True; t = s.node_tree; t.nodes.clear(); clean, end = t.nodes.new('CompositorNodeDenoise'), t.nodes.new('CompositorNodeComposite'); clean.use_hdr = True; clean.prefilter = 'NONE'
    for name, picture in (('Image', px), ('Albedo', GUIDE), ('Normal', NORMAL)): n = t.nodes.new('CompositorNodeImage'); n.image = bpy.data.images.load(write('_' + name, picture)); t.links.new(n.outputs[0], clean.inputs[name])
    t.links.new(clean.outputs[0], end.inputs[0]); s.render.resolution_x = s.render.resolution_y = SIZE; s.render.resolution_percentage = 100; s.render.image_settings.file_format = 'OPEN_EXR'; s.render.image_settings.color_depth = '32'; s.view_settings.view_transform = 'Raw'; s.render.filepath = path = str(TMP / '_clean.exr'); cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera = cam
    bpy.ops.render.render(write_still=True, scene='Clean'); done = bpy.data.images.load(path); out = np.empty(SIZE * SIZE * 4, np.float32); done.pixels.foreach_get(out); bpy.data.scenes.remove(s); out = out.reshape(SIZE, SIZE, 4)[..., :3].copy()
    for x, y, w, h in CHARTS:
        if min(w, h) > 14: continue
        q = px[y:y + h, x:x + w]; q = np.minimum(q, q.mean((0, 1)) * 5 + 1e-3)
        for axis in (0, 1):
            for _ in range(2):
                if q.shape[axis] > 2: m = np.moveaxis(q, axis, 0); e = np.concatenate([m[:1], m, m[-1:]]); q = np.moveaxis(e[:-2] * .25 + e[1:-1] * .5 + e[2:] * .25, 0, axis)
        out[y:y + h, x:x + w] = q
    for x, y, w, h in CHARTS:                                      # one more pixel around for the filter of the game
        x0, x1, y0, y1 = max(x - 1, 0), min(x + w, SIZE - 1), max(y - 1, 0), min(y + h, SIZE - 1); out[y:y + h, x0] = out[y:y + h, x]; out[y:y + h, x1] = out[y:y + h, x + w - 1]; out[y0, x0:x1 + 1] = out[y, x0:x1 + 1]; out[y1, x0:x1 + 1] = out[y + h - 1, x0:x1 + 1]
    return out


export(); [setattr(o.data.uv_layers, 'active', o.data.uv_layers['Light']) for o in parts]; CHARTS = json.loads(bpy.data.texts['charts'].as_string()); TMP = Path(tempfile.mkdtemp())
GUIDE = np.zeros((SIZE, SIZE, 3), np.float32); shades = np.random.default_rng(2).uniform(.15, .95, (len(CHARTS), 3)); NORMAL = np.zeros_like(GUIDE)
for (x, y, w, h), shade in zip(CHARTS, shades): GUIDE[y:y + h, x:x + w] = shade; NORMAL[y:y + h, x:x + w] = (shade - .55) * 2
image = bpy.data.images.new('Light', SIZE, SIZE, alpha=False, float_buffer=True); image.colorspace_settings.name = 'Non-Color'; prepare()
scene.render.engine = 'CYCLES'; c = scene.cycles; c.samples = SAMPLES; c.use_denoising = False; c.max_bounces = 7; c.diffuse_bounces = 6; c.transmission_bounces = 5; c.transparent_max_bounces = 8; c.sample_clamp_indirect = 1.2; c.caustics_reflective = c.caustics_refractive = False; c.device = 'GPU'
prefs = bpy.context.preferences.addons['cycles'].preferences; prefs.compute_device_type = 'METAL'; prefs.get_devices()
for d in prefs.devices: d.use = d.type == 'METAL'
scene.render.bake.margin = 2; scene.render.bake.margin_type = 'EXTEND'
for name in (args[2].split(',') if len(args) > 2 else GROUPS):
    scale, things = GROUPS[name]; lamps(things); bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in parts]; bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, use_clear=True); px = np.empty(SIZE * SIZE * 4, np.float32); image.pixels.foreach_get(px); px = denoise(px.reshape(SIZE, SIZE, 4)[..., :3])
    lit = px[px.max(-1) > 1e-4]; print(name, 'light', np.round(np.percentile(lit.max(-1), (10, 50, 90, 99, 99.9)), 3), flush=True)
    px = np.maximum(px, 0) ** SOFT; code = np.sqrt(np.clip(px / scale, 0, 1)) * 255; out = np.ones((SIZE, SIZE, 4), np.float32); out[..., :3] = np.round(code) / 255
    pic = bpy.data.images.new('out', SIZE, SIZE, alpha=False); pic.colorspace_settings.name = 'Non-Color'; pic.pixels.foreach_set(out.ravel()); pic.file_format = 'PNG'; pic.filepath_raw = str(OUT / f'light_{name}.png'); pic.save(); bpy.data.images.remove(pic)
shutil.rmtree(TMP)
