"""Build the four walking actors in Blender. Godot drives the bones with moving targets."""
import re
import sys
from pathlib import Path
from math import sin, cos, tau

import bpy
import bmesh
import numpy as np
from mathutils import Matrix, Vector, Quaternion

HERE = Path(__file__).resolve().parent
GAME = HERE.parents[2] / "game"
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
import studio
from rig import Rig, save, nod
from people import hand, Clay

# Original body, face, neck pivot and model scale in the game.
CAST = {
    "host": ("studio_test/studio_test", "host_head/host_head", -.01, -.01, .99),
    "reporter": ("reporter/reporter_body", "reporter/reporter_head", .055, -.004, 1.06),
    "nina": ("people/nina_body", "people/nina_head", .05, -.002, 1.06),
    "waitress": ("people/waitress_body", "people/waitress_head", .056, -.002, 1.06),
}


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


def fit_jacket():
    # The upper rings form the straight shoulder seam from the collar to the sleeve.
    torso = bpy.data.objects['torso'].data
    for vertex in torso.vertices:
        p = vertex.co
        down = -p.z * 1000
        if down > 194:
            continue
        width = np.interp(down, [50,78,108,150,193], [68,125,200,222,217])
        edge = np.interp(abs(p.x)*1000 / width, [.58,.85,.96,1], [0,.48,.96,1])
        target = np.interp(down, [50,78,108,122,136,150,193], [11,38,70,76,82,106,193])
        p.z += edge * (down-target) / 1000
        p.x *= 1 + edge * np.interp(down, [50,78,108,136,150,193], [-.12,0,.03,.068,0,0])

    rings = [97,112,141,185,285,385]
    for side, sign in [('Left', -1), ('Right', 1)]:
        arm = 'Arm' + side
        sleeve = bpy.data.objects[arm + 'Cloth']
        spine = sleeve.vertex_groups.new(name='Spine')
        for vertex in sleeve.data.vertices:
            p = vertex.co
            down = -p.z * 1000
            if 386 < down < 545:
                # Ease the cuffward taper into the elbow folds.
                offset = np.interp(down, [385,407,465,530,545], [7,10,8,2,0])
                p.x -= sign * offset/1000
            if down > 386:
                continue
            center = np.interp(down, rings, [196,187,187,189,189,193])
            radius = np.interp(down, rings, [22,55,75,80,73,64])
            width = np.interp(down, rings, [26,44,55,65,66,61])
            across = (p.x*sign*1000 - 200)/radius
            p.x = sign * (center + across*width)/1000
            p.y *= np.interp(down, rings, [.75,.65,.90,.97,1,1])
            height = np.interp(down, rings, [84,87,126,215,285,385])
            if down < 100:
                height += 9 * min(0, across-.9)
            p.z = -height/1000
            # Hold the seam against the spine while the sleeve follows the arm.
            fixed = np.interp(down, rings, [1,1,.73,.11,0,0])
            spine.add([vertex.index], fixed, 'REPLACE')
            sleeve.vertex_groups[arm].add([vertex.index], 1-fixed, 'REPLACE')


def comb_hair(mesh):
    # Tuck the hidden scalp under the lowered crown, including the back.
    for vertex in bpy.data.objects['face'].data.vertices:
        p = vertex.co
        inset = np.interp(p.z, [.186,.211,.238], [0,.14,.24])
        p.x *= 1-inset
        p.y = -.015 + (p.y+.015)*(1-inset)
        p.z -= max(0, p.z-.186)*.38

    # Keep the roots at the temples. The part is on the right of the portrait.
    for vertex in mesh.vertices:
        p = vertex.co
        x, h = p.x*1000, p.z*1000
        if h < 115:
            continue
        if x < -82:
            x = -82 + (x+82)*.45
        spread = np.interp(h, [115,150,180,210,239,260,265],
                           [3,8,2,-1,-1,0,0] if x < 0 else [0,2,2,0,2,0,0])
        roots = np.interp(abs(x), [61,75], [0,1])
        p.x = (x + roots*(np.sign(x)*spread - np.interp(h,[125,205,265],[0,2,6])))/1000
        if x < -55 and h < 190:
            p.x += .002 * (1-roots)
            p.y -= .003 * (1-roots)
        if x > 45:
            p.x -= .006 * np.interp(h, [205,219,232], [0,1,0])
        p.z = np.interp(h, [115,155,190,228,251,265], [115,155,185,216,235,249])/1000
        if x > 30 and h > 206:
            # Break the slope where the lifted front lock meets the shorter side.
            p.z += .009 * np.interp(x, [30,44,55,64], [0,1,1,0]) * np.interp(h, [206,232,250,265], [0,1,1,0])


def torso(rig, actor):
    body, head, y, z, scale = CAST[actor]
    # The old set GLB contains the studio as well as the host.
    keep = {'neck','torso','shirt','tie','knot','lapel','collar','lav_mic'}
    for o in load_parts(body):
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
                if o.name in {'coat', 'torso'} and back < -.06 and h < -.28:
                    # Raised placket, narrow crease beside it, and folds at the waist.
                    placket = .005 * np.exp(-((x+.017)/.009)**2)
                    fold = .003 * sin(45*h + 11*abs(x)) * np.exp(-((h+.44)/.12)**2)
                    v.co.y -= placket + fold
        if actor == 'host' and o.name == 'neck':
            # Extra rings follow the painted shadow just below the jaw.
            for vertex in bm.verts:
                vertex.co.x *= 1.12
                if vertex.co.z > 0:
                    vertex.co.z = .085
            bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=3, use_grid_fill=True)
        bm.to_mesh(o.data)
        bm.free()
        o.data.shade_smooth()
        x, h, depth = studio.points_of(o).T
        chest = fade((h + .56) / .4)
        drape = fade((-h - .48) / .22) if actor != 'host' else np.zeros_like(h)
        # Leave some weight on the hips so the hem hangs over the knees.
        drape *= 1 - .18 * fade((-h - .76) / .16)
        right = .23 + .54 * fade((x + .14) / .28)
        if o.name == 'neck':
            follow = fade((h - y + .045) / .09)
            rig.skin(o, ['Spine','Head'], np.stack([1-follow,follow], 1))
            continue
        rig.skin(o, ['Spine','Hips','LegLeft','LegRight'],
                 np.stack([chest, 1-chest-drape, drape*(1-right), drape*right], 1))
    if actor in ('host', 'reporter'):
        host = actor == 'host'
        for i, h in enumerate((-.465,-.555) if host else (-.304,-.38,-.456,-.532)):
            front = .131 if host else np.interp(-h,(.3,.4,.52,.7),(.116,.112,.126,.158))
            o = tube('Button'+str(i), np.array([.008,h,front]),
                     [(-.007,.009),(.003,.011),(.007,.009)],'lapel' if host else 'seam', True)
            chest = fade((h + .56) / .4)
            rig.skin(o,['Spine','Hips'], np.tile([chest,1-chest],(len(o.data.vertices),1)))
    for o in load_parts(head):
        if actor == 'reporter':
            o.data.materials[0] = material('reporter_head')
        o.scale *= scale
        # Anchor the host at the neck, independent of the coat button depth.
        if actor == 'host':
            o.location += Vector((0, -CAST[actor][3]-.025, y+.131))
        else:
            o.location += Vector((0, -z-.008, y+.103))
        studio.only(o)
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        if actor == 'host' and o.name == 'hair':
            comb_hair(o.data)
        if actor == 'host' and o.name == 'ears':
            for vertex in o.data.vertices:
                vertex.co.x *= .95
                vertex.co.z -= .004
        rig.skin(o, ['Head'], np.ones((len(o.data.vertices), 1)))


def tube(name, base, profile, cloth, horizontal=False):
    # Continuous rings through the joint. The seam runs down the back.
    n = 14
    vertices, faces, coords = [], [], []
    for i, row in enumerate(profile):
        d, radius, *extra = row
        depth, offset = extra if extra else (radius, 0)
        for j in range(n):
            angle = tau*j/n
            x = radius*sin(angle)
            z = -depth*cos(angle) + offset
            vertices.append(base + ((x, -z, d) if horizontal else (x, -d, z)))
            if i:
                a = (i-1)*n+j
                b = (i-1)*n+(j+1)%n
                faces.append((a,b,b+n,a+n))
                v0, v1 = (profile[i-1][0]-profile[0][0]), d-profile[0][0]
                length = profile[-1][0]-profile[0][0]
                coords.extend([(u,.12+.86*v/length) for u,v in
                               ((j/n,v0),((j+1)/n,v0),((j+1)/n,v1),(j/n,v1))])
    for start, direction, center in ((0,-1,.25),(len(vertices)-n,1,.75)):
        order = list(range(n))[::direction]
        faces.append(tuple(start+j for j in order))
        coords.extend((center+.05*sin(tau*j/n), .06+.05*cos(tau*j/n)) for j in order)
    if horizontal:
        faces = [f[::-1] for f in faces]
        start = 0
        for f in faces:
            coords[start:start+len(f)] = reversed(coords[start:start+len(f)])
            start += len(f)
    o = studio.mesh_object(name, vertices, faces)
    o.data.uv_layers.new().data.foreach_set('uv', np.array(coords, dtype=np.float32).ravel())
    o.data.shade_smooth()
    for f in o.data.polygons[-2:]:
        f.use_smooth = False
    o.data.materials.append(material(cloth))
    return o


def skin_limb(rig, name, profile, cloth, end_cloth=None, boundary=0):
    _, base, joint = rig.bones[name]
    o = tube(name + 'Cloth', base, profile, cloth)
    if end_cloth:
        o.data.materials.append(material(end_cloth))
        for f in o.data.polygons:
            f.material_index = int(base[1]-f.center.z > boundary)
    h = studio.points_of(o)[:,1]
    weight = fade(.5+(joint[1]-h)/(.15 if name.startswith('Leg') else .115))
    rig.skin(o, [name, name+'Bend'], np.stack([1-weight,weight], 1))


def arms(rig, actor, name, sign):
    host = actor == 'host'
    wrist = rig.bones[name+'End'][1]
    skin = 'skin'
    if host:
        rows = [(-.068,.022),(-.053,.055),(-.024,.075),(.02,.08),(.12,.073),
                (.22,.064),(.242,.068),(.26,.061),(.282,.065),(.3,.062),(.327,.064),
                (.343,.059),(.365,.063),(.43,.059),(.534,.047),(.548,.049),(.553,.045),
                (.5535,.036),(.565,.034),(.57,.033)]
        skin_limb(rig,name,rows,'suit','shirt',.553)
    elif actor == 'waitress':
        rows = [(-.043,.022),(-.03,.047),(.005,.061),(.085,.066),(.154,.065),
                (.168,.071),(.206,.073),(.213,.068),(.214,.046),(.241,.042),(.27,.04),
                (.293,.041),(.34,.044),(.385,.04),(.47,.028),(.525,.023)]
        skin_limb(rig,name,rows,'dress',skin,.214)
        o = bpy.data.objects[name+'Cloth']
        o.data.materials.append(material('apron'))
        for f in o.data.polygons:
            if .166 < -.094-f.center.z <= .214:
                f.material_index = 2
    else:
        rows = [(-.044,.02),(-.032,.045),(-.004,.058),(.078,.062),(.17,.057),
                (.2,.061),(.224,.055),(.247,.058),(.27,.055),(.29,.057),(.312,.054),
                (.335,.058),(.398,.054),(.444,.052),(.45,.057),(.49,.056),(.497,.052),
                (.498,.027),(.525,.024)]
        skin_limb(rig,name,rows,'coat' if actor=='reporter' else 'cardigan',skin,.498)
        o = bpy.data.objects[name+'Cloth']
        o.data.materials.append(material('seam' if actor=='reporter' else 'edge'))
        for f in o.data.polygons:
            if .447 < -.094-f.center.z <= .498:
                f.material_index = 2
    c = Clay()
    hand(c, (0,0,0), (0,-1,0), (sign,0,0), sign, (13,24))
    hi = studio.from_clay('Sculpt', c, .0025)
    o = studio.light_copy(hi, name+'Palm', 900, halves=False)
    bpy.data.objects.remove(hi, do_unlink=True)
    studio.unwrap(o)
    o.data.materials.append(material(skin))
    o.location = studio.to_blender(wrist)
    o.scale *= 1 if host else .87
    studio.only(o)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    rig.skin(o, [name+'End'], np.ones((len(o.data.vertices),1)))


def legs(rig, actor, name):
    host = actor == 'host'
    boot = actor == 'reporter'
    shoe = 'apron' if actor == 'waitress' else 'shoe'
    if host:
        rows = [(-.059,.063),(-.025,.092),(.09,.097),(.26,.083),(.35,.076),(.38,.079),
                (.407,.072),(.422,.074),(.45,.072),(.48,.074),(.54,.069),(.7,.064),
                (.76,.068),(.79,.064),(.81,.071),(.845,.069),(.85,.066)]
        skin_limb(rig,name,rows,'suit')
    else:
        rows = [(-.035,.059),(.03,.078),(.165,.068),(.27,.058),(.34,.051),(.372,.05),
                (.394,.049),(.41,.049)]
        rows += ([(.412,.058),(.426,.059),(.44,.055),(.505,.056),(.62,.045),(.686,.043),
                  (.7,.047),(.71,.043),(.75,.041)] if boot else
                 [(.48,.054),(.54,.05),(.618,.039),(.69,.03),(.752,.029)])
        skin_limb(rig,name,rows, 'skin' if actor=='waitress' else 'tights',
                  shoe if boot else None,.411)
    ankle = rig.bones[name+'End'][1]
    profile = [(-.078,.027,.02,.043),(-.06,.043,.039,.037),(-.02,.049,.051,.023),
               (.035,.05,.05,.026),(.084,.049,.035,.041),(.136,.046,.026,.05),
               (.163,.034,.021,.054),(.175,.018,.012,.056)]
    if not host:
        profile = [(d*.85,w*.83,r,h) for d,w,r,h in profile]
    sole = [(d, w+.002, .008, .071) for d,w,r,h in profile]
    o = tube(name+'Sole',ankle,sole,'shoe',True)
    rig.skin(o,[name+'End'],np.ones((len(o.data.vertices),1)))
    o = tube(name+'Shoe',ankle,profile,shoe,True)
    rig.skin(o,[name+'End'],np.ones((len(o.data.vertices),1)))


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


def build(actor):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    host = actor == 'host'
    hip = -.64 if host else -.6
    y,z = CAST[actor][2:4]
    bones = {'Hips': (None,(0,hip,0),(0,-.4,0)),
             'Spine': ('Hips',(0,-.4,0),(0,0,0)),
             'Head': ('Spine',(0,y,z),(0,y+.2,z))}
    for side, sign in [('Left',-1),('Right',1)]:
        for part in ('Arm','Leg'):
            arm = part=='Arm'
            if arm:
                x, top, upper, lower = (.2,-.165,.3,.27) if host else (.166,-.094,.27,.25)
            else:
                x, top, upper, lower = (.092,hip,.422,.422) if host else (.078,hip,.372,.372)
            a = np.array([x*sign,top,0])
            b = a - (0,upper,0)
            c = b - (0,lower,0)
            name = part+side
            bones[name] = ('Spine' if arm else 'Hips',a,b)
            bones[name+'Bend'] = (name,b,c)
            bones[name+'End'] = (name+'Bend',c,c+((0,-.14,0) if arm else (0,-.04,.14)))
    rig = Rig('Skeleton',bones)
    torso(rig,actor)
    for side, sign in [('Left',-1),('Right',1)]:
        arms(rig,actor,'Arm'+side,sign)
        legs(rig,actor,'Leg'+side)
    if host:
        import host_uv
        host_uv.apply()
        fit_jacket()
    textures(actor)
    rig.o.data.display_type = 'STICK'
    rig.o.show_in_front = False
    studio.only(rig.o)
    for area in bpy.context.screen.areas:
        if area.type == 'VIEW_3D':
            space = area.spaces.active
            space.shading.color_type = 'TEXTURE'
            if host:
                space.shading.light = 'FLAT'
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
        if actor not in CAST:
            raise ValueError("Expected a walking actor")
        rig = next(o for o in bpy.context.scene.objects if o.type == 'ARMATURE')
        rig.animation_data_clear()
        for bone in rig.pose.bones:
            bone.matrix_basis = Matrix.Identity(4)
        bpy.context.view_layer.update()
        save(GAME/'assets'/'crew'/f'{actor}.glb',
             [rig] + [o for o in rig.children if o.type == 'MESH'])
    else:
        for actor in CAST:
            build(actor)
