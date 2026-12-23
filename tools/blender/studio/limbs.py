"""Arms, legs, hands and shoes of the people who walk: slim tubes with visible fingers.
Sleeves and stockings are whole, so they bend with the skeleton and never break apart.

Sizes are in meters. A profile is a list of (distance down from the shoulder or the hip, radius).
"""
from math import sin, cos, tau

import bmesh
import bpy
import numpy as np

import studio

SLEEVE = [(-.03, .03), (.005, .054), (.09, .061), (.2, .058), (.235, .056), (.27, .055), (.305, .054),
          (.39, .054), (.502, .051)]
STOCKING = [(-.03, .075), (.15, .068), (.3, .057), (.335, .054), (.372, .052), (.41, .05), (.502, .054),
            (.642, .04), (.742, .03)]
WRIST = [(.485, .028), (.532, .024)]
# Material, profile, sides.
ARMS = {
    'host': [('suit', [(-.055, .05), (-.02, .077), (.1, .073), (.22, .064), (.3, .061), (.32, .061), (.43, .057),
                       (.545, .049)], 7), ('cuff', [(.535, .041), (.568, .038)], 7)],
    'reporter': [('coat', SLEEVE, 7), ('skin', WRIST, 6)],
    'nina': [('cardigan', SLEEVE, 7), ('edge', [(.465, .056), (.51, .058)], 7), ('skin', WRIST, 6)],
    'waitress': [('dress', [(-.03, .03), (.005, .058), (.09, .066), (.19, .066)], 7),
                 ('apron', [(.165, .071), (.215, .073)], 7),
                 ('skin', [(.17, .046), (.235, .044), (.27, .042), (.305, .042), (.36, .043), (.502, .028)], 7),
                 ('skin', WRIST, 6)],
}
LEGS = {
    'host': [('suit', [(-.03, .092), (.1, .094), (.3, .08), (.39, .073), (.452, .07), (.672, .067), (.847, .066)], 7)],
    'reporter': [('tights', STOCKING[:6], 7),
                 ('shoe', [(.342, .046), (.372, .05), (.402, .052), (.502, .054), (.642, .044), (.742, .042)], 7)],
    'nina': [('tights', STOCKING, 7)],
    'waitress': [('skin', STOCKING, 7)],
}
# Points and radii from the wrist. The palm looks along +X, the thumb is on the side of -Z.
PALM = ([(0, .02, 0), (0, -.013, 0), (0, -.052, 0), (0, -.082, 0)], [.022, .029, .036, .032])
FINGERS = [
    ([(0, -.073, -.0255), (.004, -.1099, -.0286), (.013, -.136, -.0293)], [.0095, .0087, .0055]),
    ([(0, -.073, -.0085), (.004, -.1149, -.0095), (.013, -.145, -.0098)], [.0095, .0087, .0055]),
    ([(0, -.073, .0085), (.004, -.1121, .0095), (.013, -.14, .0098)], [.0095, .0087, .0055]),
    ([(0, -.073, .0255), (.004, -.1044, .0286), (.013, -.126, .0293)], [.0095, .0087, .0055]),
    ([(.004, -.021, -.025), (.013, -.052, -.048), (.018, -.08, -.053)], [.0118, .0105, .0065]),
]
HOST_PALM = ([(0, .02, 0), (0, -.015, 0), (0, -.06, 0), (0, -.095, 0)], [.026, .034, .043, .038])
HOST_FINGERS = [
    ([(0, -.085, -.03), (.004, -.1263, -.0336), (.013, -.156, -.0345)], [.0115, .0105, .007]),
    ([(0, -.085, -.01), (.004, -.1318, -.0112), (.013, -.166, -.0115)], [.0115, .0105, .007]),
    ([(0, -.085, .01), (.004, -.1285, .0112), (.013, -.16, .0115)], [.0115, .0105, .007]),
    ([(0, -.085, .03), (.004, -.1197, .0336), (.013, -.144, .0345)], [.0115, .0105, .007]),
    ([(.004, -.025, -.03), (.014, -.06, -.058), (.02, -.092, -.064)], [.014, .0125, .008]),
]
# The right hand on the script, as it lies on the desk. The game puts it back exactly there (host.gd).
DESK_WRIST, DESK_FINGERS = np.array([.188, -.362, .53]), np.array([-.06, .017, .125])
DESK_PALM = ([(.188, -.362, .53), (.158, -.355, .575), (.138, -.345, .63), (.128, -.345, .655)], [.027, .038, .042, .034])
DESK_THUMB = ([(.163, -.33, .59), (.138, -.31, .63), (.113, -.3, .65)], [.014, .013, .009])
# From the ankle.
SHOE = ([(0, -.02, -.065), (0, -.03, -.045), (0, -.035, .04), (0, -.05, .115), (0, -.056, .15)],
        [.026, .036, .039, .033, .017])
HOST_SHOE = ([(0, -.03, -.085), (0, -.035, -.06), (0, -.035, .04), (0, -.048, .13), (0, -.055, .175)],
             [.03, .045, .05, .043, .022])
HEEL = ([(0, -.045, -.045), (0, -.079, -.045)], [.023, .018])


def tube(name, cloth, points, radii, sides, up=(0, 0, 1), thickness=1.0):
    """The same tube as low_poly_tube.gd draws. The texture goes along it in meters."""
    points, up, count = np.array(points, float), np.array(up, float), sides * 2
    corners, uvs, faces, length = [], [], [], 0.0
    for i, (p, r) in enumerate(zip(points, radii)):
        along = points[min(i + 1, len(points) - 1)] - points[max(i - 1, 0)]
        along /= np.linalg.norm(along)
        across = np.cross(up, along)
        across /= np.linalg.norm(across)
        over = np.cross(along, across)
        length += np.linalg.norm(p - points[i - 1]) if i else 0
        for k in range(count):
            a = tau * (k + .5) / count
            corners.append(p + (across * cos(a) + over * sin(a) * thickness) * r)
        if not i:
            continue
        low = length - np.linalg.norm(p - points[i - 1])
        for k in range(count):
            n = (k + 1) % count
            a, b = (i - 1) * count, i * count
            faces.append((a + k, a + n, b + n, b + k))
            left, right = k / count, (k + 1) / count
            uvs += [(left, low), (right, low), (right, length), (left, length)]
    for start in (0, len(corners) - count):
        faces.append(tuple(range(start, start + count)))
        uvs += [(.5 + .3 * cos(tau * k / count), .5 + .3 * sin(tau * k / count)) for k in range(count)]
    o = studio.mesh_object(name, np.array(corners), faces)
    # Blender turns the picture over when it saves the model for the game.
    o.data.uv_layers.new().data.foreach_set('uv', np.array([(u, 1 - v) for u, v in uvs], np.float32).ravel())
    o.data.shade_smooth()
    for f in o.data.polygons[-2:]:
        f.use_smooth = False
    o.data.materials.append(bpy.data.materials.get(cloth) or bpy.data.materials.new(cloth))
    return o


def finish(parts, name, turn, at):
    """Joins the parts, puts them to their joint and turns all the faces outside."""
    studio.only(*parts)
    if len(parts) > 1:
        bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    o.name = name
    moved = studio.to_blender(studio.points_of(o) * turn + at)
    o.data.vertices.foreach_set('co', moved.astype(np.float32).ravel())
    b = bmesh.new()
    b.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(b, faces=b.faces[:])
    b.to_mesh(o.data)
    b.free()
    return o


def limb(rig, name, parts, softness):
    _, base, joint = rig.bones[name]
    made = [tube(name, cloth, [(0, -d, 0) for d, _ in rows], [r for _, r in rows], sides)
            for cloth, rows, sides in parts]
    o = finish(made, name + 'Cloth', (1, 1, 1), base)
    low = np.clip(.5 + (joint[1] - studio.points_of(o)[:, 1]) / softness, 0, 1)
    low = low * low * (3 - 2 * low)
    rig.skin(o, [name, name + 'Bend'], np.stack([1 - low, low], 1))


def stiff(rig, o, bone):
    rig.skin(o, [bone], np.ones((len(o.data.vertices), 1)))


def desk_hand(name, sign):
    """The curled fingers hold the sheet. Returns the parts turned back to a hand that hangs down."""
    parts = [tube(name, 'skin', *DESK_PALM, 6, (1, 0, .6), .55), tube(name, 'skin', *DESK_THUMB, 5, (0, 1, 0))]
    for i in range(4):
        y, far = -.019 * i, .004 * i
        points = [(.143 - .002 * i, -.317 + y, .638), (.131, -.321 + y, .682), (.103, -.327 + y, .694),
                  (.083 + far, -.331 + y, .688)]
        parts.append(tube(name, 'skin', points, [.0125, .0125, .011, .008], 5, (0, 1, 0)))
    up = -DESK_FINGERS / np.linalg.norm(DESK_FINGERS)
    out = np.array([1, 0, 0]) - up * up[0]
    out /= np.linalg.norm(out)
    back = np.stack([out, up, np.cross(out, up)], 1)
    for o in parts:
        moved = studio.to_blender((studio.points_of(o) - DESK_WRIST) @ back * (sign, 1, 1))
        o.data.vertices.foreach_set('co', moved.astype(np.float32).ravel())
    return parts


def limbs(rig, actor):
    host = actor == 'host'
    palm, fingers = (HOST_PALM, HOST_FINGERS) if host else (PALM, FINGERS)
    for side, sign in (('Left', -1), ('Right', 1)):
        arm, leg = 'Arm' + side, 'Leg' + side
        limb(rig, arm, ARMS[actor], .1)
        hand = [tube(arm, 'skin', *palm, 6, (1, 0, 0), .42)] + [tube(arm, 'skin', *f, 5) for f in fingers]
        stiff(rig, finish(hand, arm + 'Palm', (-sign, 1, -1), rig.bones[arm + 'End'][1]), arm + 'End')
        if host:
            stiff(rig, finish(desk_hand(arm, sign), arm + 'Desk', (1, 1, 1), rig.bones[arm + 'End'][1]), arm + 'End')
        limb(rig, leg, LEGS[actor], .15)
        shoe, heel = ('apron', 'apron') if actor == 'waitress' else ('shoe', 'tights')
        foot = [tube(leg, shoe, *(HOST_SHOE if host else SHOE), 7, (0, 1, 0), .72)]
        if not host:
            foot.append(tube(leg, heel, *HEEL, 5))
        stiff(rig, finish(foot, leg + 'Shoe', (1, 1, 1), rig.bones[leg + 'End'][1]), leg + 'End')
