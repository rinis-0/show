"""Build the walking actors in Blender. Godot drives the bones with moving targets."""
import re
import sys
from pathlib import Path
from math import sin, cos, tau

import bpy
import bmesh
import numpy as np
from mathutils import Matrix, Vector, Quaternion
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent
GAME = HERE.parents[2] / "game"
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
import studio
from rig import Rig, save, nod
import limbs
import man_head
import nina_wear
import old_man_head
import old_man_wear
import other_men
import tape_editor_head
import tape_editor_wear
from ready_body import MAN, Bust, bust

# Original body, face, neck pivot and model scale in the game.
CAST = {
    "host": ("studio_test/studio_test", "host_head/host_head", -.01, -.01, 1.15),
    "reporter": ("reporter/reporter_body", "reporter/reporter_head", .055, -.004, 1.06),
    "nina": ("people/nina_body", "people/nina_head", .05, -.002, 1.06),
    "waitress": ("people/waitress_body", "people/waitress_head", .056, -.002, 1.06),
}
# Men with a ready body: clothes, head and the joint of the neck.
MEN = {"tape_editor": (tape_editor_wear, tape_editor_head, .030, -.020),
       "old_man": (old_man_wear, old_man_head, .030, -.020)}
MEN.update({name: (wear, head, .030, -.020) for name, (wear, head) in other_men.MEN.items()})
# These need the file with the ready bodies.
READY = {"nina", *MEN}


def fade(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def material(name):
    return bpy.data.materials.get(name) or bpy.data.materials.new(name)


def textures(actor):
    scene = (GAME / "scenes" / (actor + ".tscn")).read_text(encoding="utf8")
    files = {key: GAME / path for path, key in re.findall(r'path="res://([^"]+.png)" id="([^"]+)"', scene)}
    for key, ref in re.findall(r'"(\w+)": ExtResource\("(\w+)"\)', scene):
        m = bpy.data.materials.get(key)
        if not m:
            continue
        m.use_nodes = True
        nodes = m.node_tree.nodes
        shader = next(n for n in nodes if n.type == 'BSDF_PRINCIPLED')
        tex = nodes.new('ShaderNodeTexImage')
        tex.image = bpy.data.images.load(str(files[ref]), check_existing=True)
        tex.location = shader.location - Vector((320, 0))
        m.node_tree.links.new(tex.outputs[0], shader.inputs['Base Color'])
        shader.inputs['Roughness'].default_value = .85
    bpy.ops.file.pack_all()


def load_parts(path):
    bpy.ops.import_scene.gltf(filepath=str(GAME / "assets" / (path + ".glb")))
    return list(bpy.context.selected_objects)


# The places are measured on the ready body of a woman, a little higher because her head is higher.
LERA_BUST = Bust(side=.088, height=-.200, reach=.147, wide=.080, rise=.135, falls=.105, stretch=.200, soft=.014, slope=.75)


def torso(rig, actor):
    body, _, y, _, _ = CAST[actor]
    # The old set GLB contains the studio as well as the host.
    keep = {'neck','torso','shirt','tie','knot','lapel','collar','lav_mic'}
    parts = load_parts(body)
    coat = None
    if actor == 'reporter':
        m = next(o for o in parts if o.name == 'coat')
        coat = BVHTree.FromPolygons([m.matrix_world @ v.co for v in m.data.vertices], [f.vertices[:] for f in m.data.polygons])
    for o in parts:
        if actor == 'host' and o.name.split('.')[0] not in keep:
            bpy.data.objects.remove(o, do_unlink=True)
            continue
        studio.only(o)
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        # Weld the triangle soup, preserving UV corners and separate clothing layers.
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=.00005)
        if o.name in {'dress','apron','coat','skirt','torso'}:
            bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=2, use_grid_fill=True)
            for v in bm.verts:
                x, back, h = v.co
                if o.name == 'apron':
                    v.co.y -= .012
        if coat and o.name != 'neck':
            # More points over the chest, or it would have corners.
            for longest in (.030, .016, .011):
                near = [e for e in bm.edges if e.calc_length() > longest and all(-.38 < v.co.z < -.04 and v.co.y < -.02 for v in e.verts)]
                bmesh.ops.subdivide_edges(bm, edges=near, cuts=1, use_grid_fill=True)
            bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
        bm.to_mesh(o.data)
        bm.free()
        o.data.shade_smooth()
        if actor == 'reporter' and o.name != 'neck':
            # Her coat is made to measure: it follows the chest and the waist.
            p = studio.points_of(o)
            # The lapels move together with the coat under them.
            hits = [coat.ray_cast(Vector((x, -1, h)), Vector((0, 1, 0)))[0] for x, h, _ in p]
            p[:, 2] += bust(p, LERA_BUST, np.array([-hit.y if hit else d for hit, d in zip(hits, p[:, 2])]))
            p[:, [0, 2]] *= 1 - .13 * np.exp(-((p[:, 1:2] + .395) / .085) ** 2)
            o.data.vertices.foreach_set('co', studio.to_blender(p).astype(np.float32).ravel())
        x, h, depth = studio.points_of(o).T
        chest = fade((h + .56) / .4)
        # A jacket only gives way to the thighs, a skirt and a coat go with them.
        drape = fade((-h - .48) / .16) if actor != 'host' else .6 * fade((-h - .58) / .14)
        # Leave some weight on the hips so the hem hangs over the knees.
        drape *= 1 - .05 * fade((-h - .76) / .16) * fade(depth / .06)
        # In the middle the cloth is stretched between the legs, on the sides it goes with its own leg.
        right = .04 + .92 * fade((x + .09) / .18)
        if o.name == 'neck':
            follow = fade((h - y + .045) / .09)
            rig.skin(o, ['Spine','Head'], np.stack([1-follow,follow], 1))
            continue
        names = ['Spine','Hips','LegLeft','LegRight']
        weights = [chest, 1-chest-drape, drape*(1-right), drape*right]
        if actor != 'host':
            # The back of the hem has bones of its own: the game lifts it when the person sits.
            behind = fade((.05 - depth) / .13) * fade((-h - .56) / .2)
            names += ['LegLeftHem','LegRightHem']
            weights = weights[:2] + [w*(1-behind) for w in weights[2:]] + [w*behind for w in weights[2:]]
        rig.skin(o, names, np.stack(weights, 1))


def head(rig, actor):
    _, file, y, z, scale = CAST[actor]
    # The face over the joint of the neck.
    lift = (y + .126, z + .012) if actor == 'host' else (y + .103, z + .008)
    if actor == 'nina':
        # Her new shoulders are lower than the old ones: the head goes down to them.
        lift = (lift[0] - nina_wear.LOWER_HEAD, lift[1])
    for o in load_parts(file):
        if actor == 'reporter':
            o.data.materials[0] = material('reporter_head')
        o.scale *= scale
        o.location += Vector((0, -lift[1], lift[0]))
        studio.only(o)
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        if actor == 'nina' and not o.name.startswith('face'):
            for v in o.data.vertices:
                v.co.z += nina_wear.SHORTER_HAIR * float(np.clip((.02 - v.co.z) / .15, 0, 1))
        rig.skin(o, ['Head'], np.ones((len(o.data.vertices), 1)))


def sizes(actor):
    """The hips and the neck, then the arms and the legs: to the side, the upper joint, two lengths."""
    if actor in MEN:
        s = MAN
        return s.hip_y, MEN[actor][2:], (s.arm_x, s.arm_top, s.arm_top - s.elbow_y, s.elbow_y - s.wrist_y), (s.leg_x, s.hip_y, s.hip_y - s.knee_y, s.knee_y - s.ankle_y)
    if actor == 'host':
        return -.64, CAST[actor][2:4], (.2, -.165, .3, .27), (.092, -.64, .422, .422)
    return -.6, CAST[actor][2:4], (.166, -.094, .27, .25), (.078, -.6, .372, .372)


def preview_walk(rig):
    # A looping in-place study for the Blender timeline. Gameplay uses target IK.
    def pose(t):
        turns = {'Spine': nod(1,4*sin(tau*t)), 'Head':nod(0,-3*sin(tau*t))}
        for name, shift in [('Left',0),('Right',.5)]:
            angle = tau*(t+shift)
            swing = cos(angle)
            bend = 5 + 44*max(0,-sin(angle))**2
            turns['Leg'+name] = nod(-18*swing - bend*.42)
            turns['Leg'+name+'Bend'] = nod(bend)
            turns['Leg'+name+'End'] = nod(18*swing - bend*.58)
            turns['Arm'+name] = nod(16*swing + 6,0,-12 if name=='Right' else 12)
            turns['Arm'+name+'Bend'] = nod(-14 + 5*swing)
        return turns, np.array([.015*sin(tau*t),-.018*cos(tau*t)**2,0])
    rig.movement('Walk',1.0,pose,step=2)
    scene = bpy.context.scene
    scene.render.fps = 30
    scene.frame_start, scene.frame_end = 0,29
    scene.frame_set(6)


def build(actor, ready=None):
    """ready: the file of Human Base Meshes, for the actors from READY."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    trousers = actor == 'host' or actor in MEN
    hip, (y, z), arms, legs = sizes(actor)
    bones = {'Hips': (None,(0,hip,0),(0,-.4,0)),
             'Spine': ('Hips',(0,-.4,0),(0,0,0)),
             'Head': ('Spine',(0,y,z),(0,y+.2,z))}
    for side, sign in [('Left',-1),('Right',1)]:
        for part in ('Arm','Leg'):
            arm = part=='Arm'
            x, top, upper, lower = arms if arm else legs
            a = np.array([x*sign,top,0])
            b = a - (0,upper,0)
            c = b - (0,lower,0)
            name = part+side
            bones[name] = ('Spine' if arm else 'Hips',a,b)
            bones[name+'Bend'] = (name,b,c)
            bones[name+'End'] = (name+'Bend',c,c+((0,-.14,0) if arm else (0,-.04,.14)))
            if not arm and not trousers:
                bones[name+'Hem'] = (name,a,b)
    rig = Rig('Skeleton',bones)
    if actor == 'nina':
        nina_wear.wear(rig, ready)
    elif actor in MEN:
        MEN[actor][0].wear(rig, ready)
        man_head.put_on(rig, actor, ready, MAN, MEN[actor][1])
    else:
        torso(rig,actor)
        limbs.limbs(rig, actor)
    if actor not in MEN:
        head(rig,actor)
    textures(actor)
    rig.o.data.display_type = 'STICK'
    rig.o.show_in_front = False
    studio.only(rig.o)
    for area in bpy.context.screen.areas:
        if area.type == 'VIEW_3D':
            space = area.spaces.active
            space.shading.color_type = 'TEXTURE'
            space.shading.show_specular_highlight = False
            space.overlay.show_overlays = False
            space.region_3d.view_distance = 2.85
            space.region_3d.view_location = (0,0,-.62)
            space.region_3d.view_rotation = Quaternion((0,0,1),.3) @ Quaternion((1,0,0),1.48)
            space.region_3d.view_perspective = 'ORTHO'
    save(GAME/'assets'/'crew'/f'{actor}.glb', list(bpy.context.scene.objects))
    preview_walk(rig)
    studio.only(rig.o)
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'models'/f'{actor}.blend'),compress=True)


if __name__ == '__main__':
    if bpy.data.filepath:
        # Temporary session for exporting edits. Never save over the animation.
        actor = Path(bpy.data.filepath).stem
        if actor not in CAST and actor not in MEN:
            raise ValueError("Expected a walking actor")
        rig = next(o for o in bpy.context.scene.objects if o.type == 'ARMATURE')
        rig.animation_data_clear()
        for bone in rig.pose.bones:
            bone.matrix_basis = Matrix.Identity(4)
        bpy.context.view_layer.update()
        save(GAME/'assets'/'crew'/f'{actor}.glb',
             [rig] + [o for o in rig.children if o.type == 'MESH'])
    else:
        # Names after -- build only these actors. Those from READY need the file with the ready bodies.
        args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
        ready = next((a for a in args if a.endswith('.blend')), None)
        everybody = [*CAST, *MEN]
        for actor in [a for a in args if a in everybody] or [a for a in everybody if a not in READY or ready]:
            build(actor, ready)
