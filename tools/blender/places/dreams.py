"""The dreams: places the host knows, taken apart and joined wrong.
Usage: Blender -b --factory-startup --python-exit-code 1 --python dreams.py -- ../../../game/assets dreams.blend
Nothing is modelled twice. The scripts of the flat, the hospital, the office and the control room build their shapes as always,
but instead of going to Blender the shapes come here: they are cut, bent, mirrored and put next to each other.
    the flat, almost right -> the corridor of the hospital, that bends and grows -> the office with another office for a ceiling
    -> the control room, too tall, with the same card on every screen -> the door home
"""
import sys; sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np
HERE = Path(__file__).parent; ARGS = sys.argv[sys.argv.index('--') + 1:]; sys.path[:0] = [str(HERE), str(HERE.parent / 'home')]
FACES, SOLIDS = {'Room': [], 'Glass': []}, []


# ---- Taking places ---------------------------------------------------------------------------------
def remember(name, end, *changes):
    """Runs the script of a place until it wants to go to Blender. Returns everything the script knows."""
    for m in ('base', 'things', 'kit'): sys.modules.pop(m, None)
    file = HERE.parent / 'home/home.py' if name == 'home' else HERE / f'{name}.py'; text = file.read_text(); text = text[:text.index(end)]
    for a, b in changes: assert a in text, a; text = text.replace(a, b)
    old, sys.argv = sys.argv, ['blender', '--python', str(file), '--', *ARGS]; space = {'__file__': str(file), '__name__': name}; exec(compile(text, str(file), 'exec'), space); sys.argv = old
    return space


def cut(a, axis, at, side):
    """What is left of a face on one side of a plane. The rows are corners: place, normal, texture, map of light."""
    d = (a[:, axis] - at) * side
    if (d >= -1e-6).all(): return a
    if (d <= 1e-6).all(): return None
    out = []
    for i in range(len(a)):
        j = (i + 1) % len(a)
        if d[i] >= 0: out.append(a[i])
        if d[i] * d[j] < 0: out.append(a[i] + (a[j] - a[i]) * d[i] / (d[i] - d[j]))
    return np.array(out) if len(out) > 2 else None


def pieces(a, step):
    """A big face can not bend, so it is cut into tiles."""
    todo = [a]
    for axis in range(3):
        done = []
        for q in todo:
            low, high = q[:, axis].min(), q[:, axis].max()
            if high - low <= step: done.append(q); continue
            for at in np.arange(np.floor(low / step) + 1, np.ceil(high / step)) * step:
                part = cut(q, axis, at, -1); q = cut(q, axis, at, 1)
                if part is not None: done.append(part)
                if q is None: break
            if q is not None: done.append(q)
        todo = done
    return todo


def dream(kit, name, low, high, way, step=0, holes=(), flip=False, solid=True, skip=(), top=99):
    """Takes the box from low to high out of a place and moves every point with way(points). Flip: way turns left into right.
    Holes: boxes that are cut out. Skip: groups of the kit that stay behind. Top: what hangs higher stays behind too."""
    low, high = np.array(low, float), np.array(high, float)

    def move(p):
        e = 1e-3; q = way(p); j = np.stack([(way(p + np.eye(3)[i] * e) - way(p - np.eye(3)[i] * e)) / (2 * e) for i in range(3)], 2); return q, j
    for group, faces in kit.parts.items():
        if group in skip: continue
        for mat, p, n, q, piece, chart, light in faces:
            if (p.max(0) < low).any() or (p.min(0) > high).any() or p[:, 1].min() > top: continue
            a = np.hstack([p, n, q, light])
            for axis in range(3):
                for at, side in ((low[axis], 1), (high[axis], -1)): a = cut(a, axis, at, side) if a is not None else None
            if a is None: continue
            todo = [a]
            for lo, hi in holes:
                left = []
                for b in todo:
                    if (b[:, :3].max(0) <= np.array(lo) + 1e-6).any() or (b[:, :3].min(0) >= np.array(hi) - 1e-6).any(): left.append(b); continue
                    for axis in range(3):
                        for at, side in ((lo[axis], 1), (hi[axis], -1)):
                            if b is None: continue
                            rest = cut(b, axis, at, -side); b = cut(b, axis, at, side)
                            if rest is not None: left.append(rest)
                todo = left
            for b in (c for a in todo for c in (pieces(a, step) if step else [a])):
                p2, j = move(b[:, :3]); n2 = np.stack([np.linalg.solve(m.T, v) for m, v in zip(j, b[:, 3:6])]); n2 /= np.maximum(np.linalg.norm(n2, axis=1), 1e-9)[:, None]
                own = f'{name}__{mat}' if mat.startswith('prints') or mat in ('matte', 'gloss') else mat; row = (own, p2, n2, b[:, 6:8], (name, flip, piece), (name, chart), b[:, 8:10])
                FACES['Glass' if group == 'Glass' else 'Room'].append((row[0], *(v[::-1] for v in row[1:4]), *row[4:6], row[6][::-1]) if flip else row)
    if not solid: return
    for box in kit.solids:
        parts = [np.array(box, float)]
        for bit in (1, 2, 4):
            done = []
            for b in parts:
                a0, a1 = b[[i for i in range(8) if not i & bit]], b[[i for i in range(8) if i & bit]]; n = max(1, int(np.ceil(np.linalg.norm(a1[0] - a0[0]) / .5)))
                for i in range(n): c = b.copy(); c[[i_ for i_ in range(8) if not i_ & bit]] = a0 + (a1 - a0) * i / n; c[[i_ for i_ in range(8) if i_ & bit]] = a0 + (a1 - a0) * (i + 1) / n; done.append(c)
            parts = done
        inside = [b for b in parts if (b.mean(0) > low).all() and (b.mean(0) < high).all() and not any((b.mean(0) > np.array(lo)).all() and (b.mean(0) < np.array(hi)).all() for lo, hi in holes)]
        if not step and len(inside) == len(parts): inside = [np.array(box, float)]
        SOLIDS.extend(way(b) for b in inside)


# ---- How the places are wrong -----------------------------------------------------------------------
def flat(p):
    """Only a little: the walls lean and the furniture leans with them. The doors stay where they were."""
    x, y, z = p.T; calm = np.clip((5.0 - z) / 1.2, 0, 1) * np.clip((5.5 - x) / .9, 0, 1); return np.stack([x + .085 * y * np.sin(z * .8 + .4) * calm, y * (1 + .10 * np.sin(x * 1.1 + z * .6) * calm), z + .06 * y * np.sin(x * .9) * calm], 1)


START, LONG = 5.14, 13.86
def corridor(p):
    """The further, the narrower and taller. It bends away, so the end is not seen from the beginning."""
    x, y, z = p.T; far = 29.0 - z; t = np.clip((far - START) / LONG, 0, 1); side = (1.25 - x) * (1 - .32 * t * t); return np.stack([2.5 + side + 1.35 * np.sin(np.pi * 2 * t) * np.sin(np.pi * t) ** 2, y * (1 + .73 * t * t), far], 1)


def office(p): x, y, z = p.T; return np.stack([z - 3.75, y, 27.16 - x], 1)
def office_above(p): x, y, z = p.T; return np.stack([z - 3.75, 5.5 - y, 27.16 - x], 1)
def control(p): x, y, z = p.T; return np.stack([9.39 - z, np.where(y < .8, y, .8 + (y - .8) * 1.9), x + 20.01], 1)
def here(p): return p


CARD = "'screen_card'"
home = remember('home', '\n# ---- To Blender'); dream(home['k'], 'home', (-.6, -.1, -3.3), (5.635, 2.6, 5.13), flat, .5, skip=('Tulle',))
q = remember('hospital', '\nfinish('); dream(q['k'], 'hospital', (-.7, -.1, 10.0), (2.645, 3.1, 23.86), corridor, .5)
q = remember('office', '\nfinish('); EXIT = ((1.55, -.1, 7.9), (2.45, 3.0, 8.2)); ABOVE = ((1.55, 2.5, 7.9), (2.45, 3.0, 8.2))      # the door is taller than the room, so it goes into the upper one
dream(q['k'], 'office', (-.3, -.1, -.1), (8.07, 2.76, 8.05), office, holes=[EXIT], top=2.6); dream(q['k'], 'office', (-.3, -.1, -.1), (8.07, 2.76, 8.05), office_above, holes=[ABOVE], flip=True, solid=False, top=2.6)
q = remember('channel86', '\nfinish(', *((f"'screen_{n}'", CARD) for n in ('bars', 'studio', 'weather', 'scope', 'snow')), ("'screen_fish'", CARD), ("'screen_card', None, 'screen_card'", "'screen_card', 'screen_card', 'screen_card'"), ("    with put(W, 1.75, 4.25, -90): pinned('calendar', .42)\n", ''))
import base; from things import *
k, put, door, frame, doorway = base.k, q['put'], q['door'], base.frame, base.doorway
with put(6.4, 0, 4.3, -90): door('door_red', .92)                       # the way out
dream(k, 'channel86', (-.1, -.1, -.1), (6.5, 2.7, 5.07), control)


# ---- What was never there --------------------------------------------------------------------------
def scrap(build, way, step=0):
    """New shapes, moved like the place they are in."""
    k.parts, k.solids = {}, []; build(); dream(k, 'channel86', (-99,) * 3, (99,) * 3, way, step)


def screens_of_the_flat():
    with k.at(.72, 0, .74, 50): k.card('screen_card', (-.06, .885, .2015), (.604, .448), material='prints_screen')
    with put(-1.5, 1.75, 3.35, 90): k.card('screen_card', (0, 0, 0), (4.6, 3.4), material='prints_screen')                 # it is in the yard, as big as a house
    with put(2.35, 1.7, -3.9): k.card('screen_card', (0, 0, 0), (3.4, 2.5), material='prints_screen')


def door_in_a_door():
    """The bedroom was here. Now the door has a door, that has a door."""
    size = [(.80, 2.05), (.62, 1.56), (.46, 1.14), (.33, .80), (.22, .52)]
    for i, ((w, h), (w2, h2)) in enumerate(zip(size, size[1:])):
        x = 5.62 + i * .14
        with put(x, 0, 4.4, -90): k.box((-(w + w2) / 4, h / 2, -.01), ((w - w2) / 2, h, .02), 'cabinet', .002); k.box(((w + w2) / 4, h / 2, -.01), ((w - w2) / 2, h, .02), 'cabinet', .002); k.box((0, (h + h2) / 2, -.01), (w2, h - h2, .02), 'cabinet', .002, 'x'); frame(w2, h2, 'cabinet', .012, .035 - i * .005)
        doorway(x, 4.4 - w2 / 2, x + .14, 4.4 + w2 / 2, h2, 'cabinet', 'floor_planks')
    w, h = size[-1]
    with put(x + .14, 0, 4.4, -90): k.box((0, h / 2, 0), (w, h, .02), 'door_red', .003); k.lathe((w * .36, h * .5, .01), [(.004, 0), (.004, .006), (.009, .012), (0, .018)], 'steel+', 10, (0, 90, 0))
    k.solid((5.68, 1, 4.4), (.1, 2, 1.0))


def joints():
    k.wall((1.25, START), (3.75, START), 'mint_wall', 0, 3.0, [(.65, 1.85, 0, 2.15)])
    k.wall((3.35, 19.02), (1.65, 19.02), 'mint_wall', 0, 5.20, [(.35, 1.35, 0, 2.08)]); doorway(2.0, 19.02, 3.0, 19.15, 2.08, 'mint_light', 'hospital_tile')
    k.wall((1.80, 19.15), (3.20, 19.15), 'office_wall', 0, 5.5, [(.20, 1.20, 0, 2.08)])
    with put(2.5, 0, 19.15): frame(1.0, 2.08, 'cabinet')
    doorway(4.25, 24.71, 4.39, 25.61, 3.0, 'cabinet', 'carpet_dark')
    with put(4.25, 0, 25.16, -90): frame(.9, 3.0, 'cabinet')
    for z0, z1 in ((19.1, 24.71), (25.61, 27.3)): k.solid((4.32, 1.5, (z0 + z1) / 2), (.14, 3, z1 - z0))


def ward_door(): 
    with put(2.62, 1.06, 14.8, -90): k.card('screen_card', (0, 0, 0), (1.04, 2.14), material='prints_screen')
    k.solid((2.62, 1, 14.8), (.1, 2.2, 1.1))


def windows_of_the_corridor():
    """It snows outside, the way it snows on a channel that is over."""
    for z in (12.4, 16.0, 19.6):
        with put(-.60, 1.8, z, 90): k.card('screen_snow', (0, 0, 0), (2.2, 2.4), material='prints_screen')


TUBES = [(-1.7, 21.6), (-1.7, 24.8), (1.9, 21.6), (1.9, 24.8)]
def tubes_in_the_air():
    """They hang from nothing, between the two floors."""
    for x, z in TUBES: k.lathe((x, 2.75, z - .6), [(0, 0), (.022, .004), (.022, 1.196), (0, 1.2)], 'tube', 12, (0, 90, 0)); [k.box((x, 2.75, z + s * .62), (.05, .05, .05), 'enamel', .006) for s in (-1, 1)]


scrap(screens_of_the_flat, flat); scrap(door_in_a_door, here); scrap(joints, here); scrap(ward_door, corridor, .5); scrap(windows_of_the_corridor, corridor, .5); scrap(tubes_in_the_air, here)


# ---- To Blender --------------------------------------------------------------------------------------
import bpy


def material(name):
    """home__prints is the picture of the flat, office__prints is the one of the office."""
    if name in bpy.data.materials: return bpy.data.materials[name]
    place, _, own = name.rpartition('__'); m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; s = t.nodes['Principled BSDF']; s.inputs['Roughness'].default_value = .9; s.inputs['Specular IOR Level'].default_value = .1
    own = 'prints' if own.startswith('prints') else 'colors' if own in ('matte', 'gloss') else 'lampshade' if own.startswith('shade_') else own
    for folder in ('home' if place == 'home' else f'{place}' if own == 'prints' else 'places', 'places', 'home', 'textures'):
        file = base.GAME / folder / f'{own}.png'
        if not file.exists(): continue
        i = t.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(str(file), check_existing=True); uv = t.nodes.new('ShaderNodeUVMap'); uv.uv_map = 'UVMap'; t.links.new(uv.outputs[0], i.inputs[0]); t.links.new(i.outputs[0], s.inputs['Base Color']); return m
    if not own.startswith(('glass', 'bulb_', 'tube')): raise SystemExit('no picture for ' + name)
    return m


base.material, base.NAME = material, 'dreams'; k.parts, k.solids = FACES, SOLIDS
at = lambda way, x, y, z: way(np.array([[x, y, z]], float))[0].tolist()
WARM, BLUE, PALE = (1, .62, .32), (.36, .48, 1), (.86, 1, .94)
base.finish({'flat': (3.0, [('POINT', at(flat, 3.30, .985, .28), WARM, 30, .035), ('SPOT', (-1.2, 2.0, 3.35), BLUE, 420, .4, (3.0, .6, 3.3)), ('SPOT', (2.35, 1.9, -3.7), BLUE, 260, .3, (2.0, .6, 0)), ('POINT', at(flat, 1.05, .95, 1.02), BLUE, 5, .12)]),
             'corridor': (3.0, [('AREA', at(corridor, 1.25, 2.97, z), PALE, 22 + 5 * i, .5) for i, z in enumerate((21.9, 18.9, 15.9, 12.9))] + [('POINT', at(corridor, 2.40, 1.2, 14.8), BLUE, 9, .2)] + [('POINT', at(corridor, -.26, 1.9, z), (.80, .88, 1), 10, .12) for z in (12.4, 16.0, 19.6)]),
             'office': (3.0, [('POINT', (x, 2.75, z + s * .35), (.92, .96, 1), 21, .04) for x, z in TUBES for s in (-1, 1)]),
             'screens': (3.0, [('POINT', at(control, x, y, .66 + .28), BLUE, p, .10) for x, y, p in ((.84, .36, 6), (.84, .87, 7), (.84, 1.39, 8), (.84, 1.9, 9), (1.47, 1.72, 4), (2.04, 1.80, 5), (2.04, 1.02, 4), (2.6, 1.85, 5), (2.6, 1.4, 4), (3.16, 1.78, 5))] + [('POINT', at(control, 5.55, 1.2, 3.35), BLUE, 3, .08), ('POINT', at(control, 3.46, 1.10, 1.03), WARM, 14, .03)])},
            thin={'shade_lamp': (.42, .31, .19)}, ground=(-4.3, -3.4, 9.8, 27.6))
