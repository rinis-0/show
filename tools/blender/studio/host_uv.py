"""UV layout for the host's 512 px wardrobe atlas. Coordinates use the portrait pixel grid."""
import bpy
import numpy as np


def garment(name, x, down, depth, back, cuff):
    right = 'Right' in name
    side = 1 if right else -1
    if name == 'neck':
        return 441 + .78*x, np.interp(down, [-85,-22,9,40,120], [290,291,299,324,327]) - .21*abs(x)
    if name.endswith('Palm'):
        u = 234 + .29*depth + .28*(x*side-200)
        return (878-u if right else u), np.interp(down, [730,810,902], [924,971,1006])
    if name.startswith('Arm'):
        if cuff:
            u = 233 - .55*(x*side-200)
            v = np.interp(down, [718,735], [905,913])
        else:
            v = np.interp(down, [97,465,718], [379,670,895])
            outer = np.interp(v, [379,650,895], [232,188,192])
            inner = np.interp(v, [379,650,895], [255,274,264])
            radius = np.interp(down, [97,112,141,185,385,465,595,718], [22,55,75,80,64,62,59,45])
            u = np.interp(x*side-200, [-radius,radius], [inner,outer])
        return (876-u if right else u), v
    if name.startswith('Leg'):
        if name.endswith('Cloth'):
            v = np.interp(down, [581,730,1062,1490], [980,1010,1270,1610])
            center = np.interp(v, [980,1270,1610], [353,343,319])
            u = center - .70*(x*side-92)
        else:
            u = 300 - .72*(x*side-92) - .105*depth
            v = np.interp(down, [1456,1530,1563], [1638,1678,1702])
        return (864-u if right else u), v
    if name == 'torso' and back:
        # Uninterrupted fabric across the back, away from pockets and lapels.
        return 571 + .065*x, np.interp(down, [50,720], [440,730])
    if name.startswith('Button'):
        return (457 if name == 'Button0' else 462) + .75*(x-8), 760 + .87*(down-465)
    if name == 'knot':
        return 442 + .54*x, np.interp(down, [52,92], [351,377])
    if name.startswith('collar'):
        return 442 + .7*x, np.interp(down, [12,18,52,98], [308,315,346,390])
    v = np.interp(down, [50,92,440,465,555,720], [344,381,733,760,839,956])
    center = np.interp(down, [50,440,555,720], [442,447,451,447])
    # Project all the overlapping front layers in the same space.
    extent = np.interp(down, [50,108,193,393,465,720], [66,182,162,140,151,154])
    radius = np.interp(down, [50,108,150,280,450,720], [68,200,222,208,188,182])
    u = np.interp(x, [-radius,-110,110,radius], [-extent,-95,95,extent]) if radius>110 else .86*x
    return center+u, v


def shoulder(x, down):
    # Isolate the lit ridge from the adjoining shirt and lapel in the atlas.
    width = np.interp(down, [50,78,108,150], [68,125,200,222])
    edge = abs(x) / width
    u = np.interp(down, [50,78,108,136,150], [356,321,282,267,267])
    v = 369 - (u-233)*.397 + np.interp(edge, [.75,.89,.953,.98,1], [53,17,2,1,1])
    return u, v + max(0, down-136) * 1.8


def portrait(mesh, uv):
    # The original front UVs collapse the jaw to a line in profile.
    # Wrap the cheek around to the ear, keeping the eyes on the front.
    for loop in mesh.loops:
        p = mesh.vertices[loop.vertex_index].co
        depth = -p.y - .015
        if depth >= .045:
            continue
        coord = uv[loop.index].uv
        weight = np.interp(depth, [-.045, .045], [1, 0])
        cheek = .5 + np.sign(p.x) * (.145 - .025 * weight)
        coord.x += weight * (cheek - coord.x)
        coord.y += weight * (.39 - coord.y) * .68


def apply():
    for obj in bpy.context.scene.objects:
        if obj.type != 'MESH' or obj.name in {'hair', 'ears'}:
            continue
        mesh = obj.data
        uv = (mesh.uv_layers.active or mesh.uv_layers.new()).data
        if obj.name == 'face':
            portrait(mesh, uv)
            continue
        for poly in mesh.polygons:
            x, _, h = poly.center * 1000
            ridge = obj.name == 'torso' and h > -149 and abs(x) > .82*np.interp(-h, [50,78,108,150], [68,125,200,222])
            for index in poly.loop_indices:
                p = mesh.vertices[mesh.loops[index].vertex_index].co * 1000
                if ridge:
                    u,v = shoulder(p.x, -p.z)
                else:
                    u,v = garment(obj.name, p.x, -p.z, -p.y, poly.center.y > 0, poly.material_index)
                uv[index].uv = ((u-182)/512, np.interp(v, [275,960,1715], [1,168/512,0]))
