"""Vitya and Palych, the crew of the studio.
Usage: Blender -b --python people.py -- vitya|palych folder_for_the_game [folder_for_the_blend_file]
Zero is on the floor between the feet, x right, y up, z forward. The person looks along z, so L is on +x.
"""
import sys; sys.dont_write_bytecode = True
from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
import bpy
import numpy as np
import heads, studio
from clay import Clay, Ball, Bone, Box, Trunk, Cut, Folded, turned, cloud, bell, ramp, mix
from rig import Rig, nod, spin, save

unit = lambda v: np.array(v, float) / np.linalg.norm(v)


def hand(c, wrist, along, back, side, curl=(20, 30), part='skin', bone='hand'):
    """along: where the fingers go, back: where the back of the hand looks, side: 1 if the thumb is on along x back."""
    a = unit(along); n = np.array(back, float); n = unit(n - a * (n @ a)); x = np.cross(a, n) * side; w = np.array(wrist, float); turn = np.stack([x, a, n], 1)
    c.add(Bone(w - a * .02, w + a * .03, .0265, .029, 1.35, n), .02, part, bone); c.add(Box(w + a * .050, (.0400, .0460, .0140), .0125, turn), .016, part, bone)
    for i, long in enumerate((.072, .080, .074, .058)):
        base = w + a * (.090 - .004 * abs(i - 1.2)) + x * (.0300 - .0200 * i) + n * .002; bend = lambda t: a * np.cos(np.radians(t)) - n * np.sin(np.radians(t)); mid = base + bend(curl[0]) * long * .5; end = mid + bend(curl[0] + curl[1]) * long * .5
        c.add(Bone(base - a * .015, mid, .0094, .0086), .005, part, bone); c.add(Bone(mid, end, .0086, .0072), .002, part, bone)
    base = w + a * .022 + x * .034 - n * .004; mid = base + unit(a * .75 + x * .55 - n * .35) * .040; end = mid + unit(a * .95 + x * .12 - n * .40) * .034
    c.add(Bone(base, mid, .0135, .0108), .012, part, bone); c.add(Bone(mid, end, .0108, .0084), .003, part, bone)


class Person:
    """What is the same for everybody. A person gives the clay, the paint, the joints and the movements."""
    voxel, faces = .0040, 5200

    def rig(self):
        j = self.joints; b = {'hips': (None, j['hips'], j['spine']), 'spine': ('hips', j['spine'], j['chest']), 'chest': ('spine', j['chest'], j['neck']), 'neck': ('chest', j['neck'], j['head']), 'head': ('neck', j['head'], j['head'] + np.array((0, .16, 0))), 'jaw': ('head', self.eyes + (0, -.030, -.005), self.eyes + (0, -.095, .070))}
        for s in 'RL':
            sh, el, wr, hd = (j[f'{n}_{s}'] for n in ('shoulder', 'elbow', 'wrist', 'fingers')); hp, kn, an, to = (j[f'{n}_{s}'] for n in ('hip', 'knee', 'ankle', 'toe'))
            b |= {f'upper_arm_{s}': ('chest', sh, el), f'forearm_{s}': (f'upper_arm_{s}', el, wr), f'hand_{s}': (f'forearm_{s}', wr, hd), f'thigh_{s}': ('hips', hp, kn), f'shin_{s}': (f'thigh_{s}', kn, an), f'foot_{s}': (f'shin_{s}', an, to)}
        return Rig('Skeleton', b)

    def weights(self, clay, p):
        """Bones of the clay, the trunk is shared between the hips, the spine and the chest."""
        names, w = clay.nearest(p, 3, .016); y = p[:, 1]; j = self.joints; a, b = j['spine'][1], j['chest'][1]; up = ramp(y, a - .05, a + .07); top = ramp(y, b - .07, b + .07); i = names.index('trunk')
        names2 = [n for n in names if n != 'trunk']; w2 = {n: w[:, names.index(n)] for n in names2}
        for n, k in (('hips', 1 - up), ('spine', up * (1 - top)), ('chest', top)): w2[n] = w2.get(n, 0) + w[:, i] * k
        return list(w2), np.stack(list(w2.values()), 1)

    def build(self, folder, sources):
        name = type(self).__name__.lower(); studio.start(); h = self.head; objects = []; gone = []
        # the head
        high = studio.from_clay('head_clay', h.clay(), .0012); low = studio.light_copy(high, 'Head', 2300); studio.unwrap_head(low); at, n, o, k = studio.survey(low, high, 512, .007, .05); gone.append(high)
        for tag, how in (('', {}), ('_open', dict(mouth='open')), ('_wide', dict(mouth='wide')), ('_blink', dict(shut=True))): im = studio.save_picture(h.paint(at, n, o, **how) * (1 + .32 * k)[..., None], f'{folder}/{name}_face{tag}.png'); studio.wear(low, im, f'{name}_face') if not tag else None
        p = studio.points_of(low); low.data.transform(studio.Matrix.Translation(studio.to_blender(self.eyes).tolist())); neck = ramp(-p[:, 1] - .3 * p[:, 2], .085, .150); jaw = ramp(-.0725 - p[:, 1] + .02 * ramp(-p[:, 2], -.03, .02), -.001, .004) * ramp(p[:, 2], -.005, .035) * ramp(p[:, 1], -.135, -.108) * (1 - neck); objects.append((low, ['neck', 'head', 'jaw'], np.stack([neck, (1 - neck) * (1 - jaw), (1 - neck) * jaw], 1)))
        # the body, and the things on the head
        for tag, clay, voxel, faces, size, reach, shadow in (('body', self.body(), self.voxel, self.faces, 1024, .012, .16), ('gear', self.gear(), .0020, 1100, 512, .008, .05)):
            high = studio.from_clay(tag + '_clay', clay, voxel); low = studio.light_copy(high, tag.capitalize(), faces, halves=False); studio.unwrap(low); at, n, o, k = studio.survey(low, high, size, reach, shadow); gone.append(high); parts, w = clay.nearest(at, 2, .0008)
            c = self.paint(at, n, {q: w[..., i] for i, q in enumerate(parts)}, tag) * (.42 + .58 * np.clip(o * 1.1, 0, 1))[..., None] * (1 + .55 * k)[..., None]; studio.wear(low, studio.save_picture(c, f'{folder}/{name}_{tag}.png'), f'{name}_{tag}'); p = studio.points_of(low)
            if tag == 'gear': low.data.transform(studio.Matrix.Translation(studio.to_blender(self.eyes).tolist())); objects.append((low, ['head'], np.ones((len(p), 1))))
            else: objects.append((low, *self.weights(clay, p)))
        extra = self.extra(folder)
        if extra: extra.data.transform(studio.Matrix.Translation(studio.to_blender(self.eyes).tolist())); objects.append((extra, ['head'], np.ones((len(extra.data.vertices), 1))))
        for o in gone: bpy.data.objects.remove(o)
        r = self.rig()
        for o, names, w in objects: r.skin(o, names, w)
        self.move(r); save(f'{folder}/{name}.glb', [r.o] + [o for o, _, _ in objects])
        if sources: bpy.ops.file.pack_all(); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=f'{sources}/{name}.blend', compress=True)

    def extra(self, folder): return None


def sway(t, turns=1, late=0.0): return np.sin(2 * np.pi * (t * turns + late))
def bump(t, a, b, soft=.06): return ramp(t, a - soft, a + soft) * (1 - ramp(t, b - soft, b + soft))


class Vitya(Person):
    """The operator: a sweater, a vest with pockets, jeans, a cap and headphones. The left hand is on the handle of the camera."""
    head = heads.Vitya(); eyes = np.array((0, 1.662, .026))
    joints = {k: np.array(v, float) for k, v in dict(hips=(0, .94, 0), spine=(0, 1.06, .005), chest=(0, 1.24, 0), neck=(0, 1.485, -.020), head=(0, 1.580, -.004), shoulder_L=(.182, 1.405, -.005), elbow_L=(.305, 1.170, -.035), wrist_L=(.275, 1.095, .185), fingers_L=(.25, 1.08, .27),
        shoulder_R=(-.182, 1.405, -.005), elbow_R=(-.292, 1.150, -.045), wrist_R=(-.302, .910, .035), fingers_R=(-.300, .82, .05), hip_L=(.092, .90, 0), knee_L=(.108, .50, .012), ankle_L=(.118, .095, -.018), toe_L=(.128, .03, .13), hip_R=(-.092, .90, 0), knee_R=(-.108, .50, .012), ankle_R=(-.118, .095, -.018), toe_R=(-.128, .03, .13)).items()}

    def body(self):
        c = Clay(); j = self.joints
        for s, k in ((-1, 'R'), (1, 'L')):
            c.add(Folded(Bone(j['hip_' + k] + (0, .02, 0), j['knee_' + k], .092, .064), .004, (.10, .035, .10), 3), .03, 'jeans', 'thigh_' + k); c.add(Folded(Bone(j['knee_' + k], j['ankle_' + k] + (0, .01, 0), .064, .054), .006, (.09, .026, .09), 4), .02, 'jeans', 'shin_' + k)
            f = turned(0, 9 * s); a = j['ankle_' + k]; c.add(Box(a + f @ (0, -.055, .055), (.046, .040, .130), .024, f), .004, 'shoe', 'foot_' + k); c.add(Bone(a + (0, -.045, 0), a + (0, .01, 0), .047, .050), .02, 'shoe', 'foot_' + k)
        c.add(Folded(Trunk([(.875, 0, .002, .196, .140), (.96, 0, .006, .192, .140), (1.06, 0, .014, .176, .140), (1.17, 0, .013, .176, .138), (1.29, 0, .006, .184, .130), (1.39, 0, -.002, .176, .110), (1.455, 0, -.012, .110, .080), (1.51, 0, -.020, .070, .062)]), .003, (.12, .03, .12), 5), .004, 'sweater', 'trunk')
        for s in (-1, 1): c.add(Bone((.045 * s, 1.477, -0.018), (.165 * s, 1.402, -0.006), .040, .050), .05, 'sweater', 'chest')
        c.add(Bone((0, 1.500, -.020), (0, 1.552, -.010), .066, .0600), .012, 'collar', 'neck')
        vest = Trunk([(.985, 0, .010, .189, .150), (1.06, 0, .014, .190, .154), (1.17, 0, .013, .190, .152), (1.29, 0, .006, .196, .144), (1.39, 0, -.002, .180, .124), (1.455, 0, -.010, .122, .094), (1.485, 0, -.014, .092, .078)]); open_ = Clay().add(Folded(vest, .003, (.10, .05, .10), 6)); open_.carve(Box((0, 1.21, .20), (.036, .30, .16), .01), .008); open_.carve(Bone((0, 1.30, .20), (0, 1.56, .10), .03, .085), .01)
        for step in open_.steps: c.steps.append((step[0], .0015, 'vest', 'trunk', False)) if not step[4] else None
        self.gap = open_
        for s, k in ((-1, 'R'), (1, 'L')):
            sh, el, wr = (j[f'{n}_{k}'] for n in ('shoulder', 'elbow', 'wrist')); c.add(Folded(Bone(sh, el, .057, .050), .005, (.07, .026, .07), 7 + s), .040, 'sweater', 'upper_arm_' + k); c.add(Folded(Bone(el, wr, .052, .038), .005, (.06, .022, .06), 9 + s), .014, 'sweater', 'forearm_' + k); w = unit(wr - el); c.add(Bone(wr - w * .034, wr - w * .008, .040, .039), .004, 'cuff', 'forearm_' + k)
        for s in (-1, 1): c.add(Box((.108 * s, 1.300, .126), (.044, .046, .016), .009, turned(-6, 14 * s)), .003, 'pocket', 'trunk'); c.add(Box((.108 * s, 1.338, .131), (.047, .015, .015), .006, turned(-6, 14 * s)), .001, 'flap', 'trunk'); c.add(Box((.110 * s, 1.090, .142), (.052, .060, .018), .010, turned(2, 16 * s)), .003, 'pocket', 'trunk'); c.add(Box((.110 * s, 1.143, .146), (.055, .016, .017), .006, turned(2, 16 * s)), .001, 'flap', 'trunk')
        hand(c, j['wrist_L'], (-.18, -.10, 1), (-.10, 1, .15), 1, (38, 62), bone='hand_L'); hand(c, j['wrist_R'], (.06, -1, .22), (-1, 0, .10), 1, (14, 22), bone='hand_R'); return c

    def gear(self):
        c = Clay(); brim = .92
        c.add(Cut(Ball((0, .040, -.013), (.0905, .0950, .1110)), (0, .034, .080), (0, .977, -.215), .003), .001, 'cap'); c.add(Bone((-.002, .1345, -.013), (.002, .1345, -.013), .0065), .002, 'button'); c.add(Cut(Cut(Ball((0, .003, .072), (.0800, .047, .092), turned(8)), (0, .0285, .072), (0, 1, .10), .001), (0, .030, .072), (0, 0, 1), .002), .003, 'visor')
        c.carve(Ball((0, -.001, .070), (.0770, .0445, .090), turned(8)), .001)
        arc = [(.0945 * np.cos(t), .012 + .1290 * np.sin(t), -.012) for t in np.radians(np.linspace(4, 176, 13))]
        for a, b in zip(arc, arc[1:]): c.add(Bone(a, b, .0080, None, 2.4, (np.array(a) + b) / 2 - (0, .01, -.012)), .001, 'band')
        for s in (-1, 1): c.add(Ball((.0930 * s, -.006, -.013), (.0135, .0390, .0345)), .003, 'cushion'); c.add(Ball((.1060 * s, -.004, -.013), (.0130, .0320, .0290)), .002, 'cup'); c.add(Bone((.112 * s, .004, -.013), (.101 * s, .040, -.012), .0050), .003, 'band')
        return c

    def paint(self, p, n, own, tag):
        x, y, z = p[..., 0], p[..., 1], p[..., 2]; fine = cloud(p, .004, 3); soft = cloud(p, .05, 4); tone = (1 + .05 * soft + .06 * fine)[..., None]; c = 0
        if tag == 'gear': colors = dict(cap=(44, 58, 92), button=(34, 46, 76), visor=(38, 50, 82), band=(38, 38, 42), cushion=(30, 29, 30), cup=(56, 56, 62))
        else: colors = dict(jeans=(66, 82, 112), shoe=(148, 140, 126), sweater=(124, 74, 48), collar=(112, 66, 42), cuff=(112, 66, 42), vest=(108, 104, 76), pocket=(104, 100, 72), flap=(116, 112, 82), skin=heads.Vitya.skin)
        for k, w in own.items(): c = c + np.array(colors[k], float) * w[..., None]
        c = c * tone
        if tag == 'gear':
            a = np.arctan2(x, z + .018); c = c * (1 - .30 * (own['cap'] + own.get('visor', 0) * 0) * bell(np.sin(a * 3), .05) * (y > .05))[..., None]; label = own['cap'] * (np.abs(x) < .017) * (np.abs(y - .072) < .010) * (z > 0); c = mix(c, (206, 198, 180), label); c = mix(c, (160, 52, 40), label * (np.abs(y - .072) < .0035) * (np.abs(x) < .012)); ring = np.hypot(y + .004, z + .013); return mix(c, (120, 120, 126), own['cup'] * bell(ring - .021, .0022) * .8)
        # knitted rows, seams of the jeans, wear on the knees, dirt on the soles
        knit = own['sweater'] + own['collar'] + own['cuff']; a = np.arctan2(x - np.sign(x) * .22 * (np.abs(x) > .20), z); rib = np.maximum(own['collar'] + own['cuff'], own['sweater'] * (y < 1.0)); c = c * (1 + knit * .10 * np.sin(y * 2 * np.pi / .0095) * (1 - rib) + rib * .16 * np.sin(np.where(own['cuff'] > .5, x * 700, a * 46)))[..., None]
        jeans = own['jeans']; c = mix(c, (112, 128, 152), jeans * (.55 * bell(y - .52, .10) * ramp(z, .02, .07) + .25 * bell(y - .78, .12) * ramp(z, .04, .09))); c = c * (1 + jeans * .07 * np.sin((y + x * .6) * 2 * np.pi / .006))[..., None]
        vest = own['vest'] + own['pocket'] + own['flap']; hidden = np.min([-s[0].distance(p) for s in self.gap.steps if s[4]], 0); inside = ramp(-hidden, -.002, .002) * 0
        c = mix(c, np.array(colors['sweater']) * (1 + .10 * np.sin(y * 2 * np.pi / .0095))[..., None] * .86, own['vest'] * self.opening(p)); c = c * (1 - .42 * own['vest'] * bell(self.edge(p), .0035))[..., None]; c = mix(c, (176, 170, 150), vest * bell(self.edge(p) - .008, .0014) * .35)
        for by in (1.338, 1.143): c = mix(c, (60, 56, 44), own['flap'] * bell(np.hypot(np.abs(x) - .110, y - by + .006), .0045))
        c = mix(c, (92, 76, 60), own['shoe'] * ramp(cloud(p, .03, 8), .1, .8) * .4); c = mix(c, (204, 198, 182), own['shoe'] * ramp(-y, -.024, -.021)); c = c * (1 - .4 * own['shoe'] * bell(y - .024, .003))[..., None]; c = mix(c, (238, 232, 218), own['shoe'] * (bell((y * 1000 % 14) - 7, 1.6) * (np.abs(np.abs(x) - .128) < .016) * (n[..., 1] > .5) * (z > .02)))
        return self.nails(c, p, own)

    def edge(self, p):
        """How far a place of the vest is from the edge of its opening. Below zero: in the opening."""
        x, y = np.abs(p[..., 0]), p[..., 1]; return np.where(p[..., 2] > 0, x - np.interp(y, (.98, 1.20, 1.34, 1.47), (.030, .032, .050, .094)), .05)

    def opening(self, p): return ramp(-self.edge(p), -.001, .001)
    def nails(self, c, p, own): return mix(c, np.array(heads.Vitya.skin) * (1.0, .80, .74), own['skin'] * ramp(cloud(p, .012, 6), .1, .7) * .35)

    def move(self, r):
        j = self.joints; still = j['wrist_L']; low = j['wrist_R']
        def stand(t, talk):
            turns = {}; b = sway(t, 2 if not talk else 1); shift = np.array((.006 * sway(t), -.004 + .003 * b, 0)); turns['hips'] = spin((0, 0, 1), .8 * sway(t)); turns['spine'] = spin((1, 0, 0), 1.0 + .8 * b); turns['chest'] = spin((1, 0, 0), .9 * b) @ spin((0, 1, 0), 1.5 * sway(t, 1, .2)); turns['neck'] = nod(1 + .5 * b, 1.0 * sway(t, 1, .1)); turns['head'] = nod(-.8 * b, 0, 1.5 * sway(t, 1, .35))
            for s in 'LR': keep_foot(r, turns, shift, s)
            r.reach(turns, shift, 'L', still + (.004 * sway(t), 0, .006 * sway(t, 1, .3)), (.8, -.6, -.5)); return turns, shift
        def idle(t):
            turns, shift = stand(t, False); up = bump(t, .60, .80, .07); wrist = mix(low + (0, .004 * sway(t, 2), .006 * sway(t)), (-.172, 1.560, .060), up); r.reach(turns, shift, 'R', wrist, mix(np.array((-.6, -.1, -.8)), (-.9, -.6, .1), up), slow_turn(spin((0, 0, 1), -164) @ spin((0, 1, 0), 0), up)); return turns, shift
        def talk(t):
            turns, shift = stand(t, True); w = .5 - .5 * np.cos(2 * np.pi * t); a = bump(t, .16, .84, .12); beat = sway(t, 4); turns['head'] = turns['head'] @ nod(2.5 * beat * a, 3 * sway(t, 2), 3 * sway(t, 1, .1)); wrist = mix(low, np.array((-.235 + .025 * sway(t, 2), 1.135 + .022 * beat, .235 + .02 * sway(t, 3))), a); r.reach(turns, shift, 'R', wrist, (-.7, -.6, -.6), slow_turn(spin((1, 0, 0), -82 + 8 * beat) @ spin((0, 1, 0), 40), a)); return turns, shift
        r.movement('idle', 9, idle); r.movement('talk', 4, talk)


def slow_turn(turn, k):
    from mathutils import Matrix, Quaternion
    return np.array(Quaternion().slerp(Matrix(turn).to_quaternion(), float(k)).to_matrix())


def keep_foot(r, turns, shift, s):
    """The legs bend so that the feet stay where they are."""
    hp, kn, an = (r.bones[f'{n}_{s}'][1] for n in ('thigh', 'shin', 'foot')); at = r.joint(f'thigh_{s}', turns, shift); a, b = np.linalg.norm(kn - hp), np.linalg.norm(an - kn)
    def frame(x, pole): x = x / np.linalg.norm(x); y = pole - x * (pole @ x); y = y / np.linalg.norm(y); return np.stack([x, y, np.cross(x, y)], 1)
    v = an - at; far = min(np.linalg.norm(v), (a + b) * .9995); x = v / np.linalg.norm(v); along = (a * a + far * far - b * b) / (2 * far); f = frame(x, np.array((0, 0, 1.))); knee = at + x * along + f[:, 1] * np.sqrt(max(a * a - along * along, 0)); pole = np.array((0, 0, 1.))
    turns[f'thigh_{s}'] = ('world', frame(knee - at, pole) @ frame(kn - hp, pole).T); turns[f'shin_{s}'] = ('world', frame(an - knee, pole) @ frame(an - kn, pole).T); turns[f'foot_{s}'] = ('world', np.eye(3))


class Palych(Person):
    """The director: a cardigan over a shirt and a tie, house slippers. Sits with his hands on the faders."""
    head = heads.Palych(); eyes = np.array((0, 1.272, .056))
    joints = {k: np.array(v, float) for k, v in dict(hips=(0, .56, -.050), spine=(0, .68, -.035), chest=(0, .86, -.012), neck=(0, 1.095, .005), head=(0, 1.190, .026), shoulder_L=(.182, 1.012, .000), elbow_L=(.262, .815, .125), wrist_L=(.165, .880, .355), fingers_L=(.14, .87, .44), shoulder_R=(-.182, 1.012, .000), elbow_R=(-.262, .815, .125), wrist_R=(-.165, .880, .355), fingers_R=(-.14, .87, .44),
        hip_L=(.092, .555, -.030), knee_L=(.112, .550, .385), ankle_L=(.118, .110, .350), toe_L=(.125, .03, .48), hip_R=(-.092, .555, -.030), knee_R=(-.112, .550, .385), ankle_R=(-.118, .110, .350), toe_R=(-.125, .03, .48)).items()}
    lenses = dict(eyes=(.0325, -.002), r=.0245, bridge_z=.0955, ear=(.080, .008, -.020))

    def body(self):
        c = Clay(); j = self.joints
        for s, k in ((-1, 'R'), (1, 'L')):
            c.add(Folded(Bone(j['hip_' + k], j['knee_' + k], .084, .064), .005, (.05, .06, .035), 3), .03, 'trousers', 'thigh_' + k); c.add(Folded(Bone(j['knee_' + k], j['ankle_' + k] + (0, .02, 0), .064, .052), .006, (.08, .030, .08), 4), .025, 'trousers', 'shin_' + k)
            a = j['ankle_' + k]; f = turned(0, 7 * s); c.add(Bone(a + (0, -.045, 0), a + (0, .03, 0), .036, .038), .01, 'sock', 'foot_' + k); c.add(Box(a + f @ (0, -.073, .062), (.048, .037, .128), .028, f), .004, 'slipper', 'foot_' + k)
        shape = lambda g: Trunk([(.450, 0, -.060, .180 + g, .128 + g), (.560, 0, -.045, .186 + g, .148 + g), (.680, 0, -.026, .184 + g, .160 + g), (.800, 0, -.012, .180 + g, .152 + g), (.920, 0, -.002, .184 + g, .132 + g), (1.005, 0, .002, .174 + g, .112 + g), (1.070, 0, .004, .108 + g, .082 + g), (1.120, 0, .006, .070 + g, .062 + g)][: 8 if g == 0 else 7])
        c.add(shape(0), .02, 'shirt', 'trunk'); c.add(Bone((0, 1.090, .004), (0, 1.128, .012), .0655, .0610), .006, 'neckband', 'neck'); c.add(Folded(shape(.012), .0045, (.12, .034, .12), 6), .002, 'cardigan', 'trunk')
        for s in (-1, 1): c.add(Bone((.045 * s, 1.083, -0.012), (.165 * s, 1.008, 0.000), .040, .050), .05, 'cardigan', 'chest')
        for s in (-1, 1): c.add(Bone((.018 * s, 1.108, .074), (.060 * s, 1.078, .078), .011, .016, 2.2, (0, .3, 1)), .003, 'neckband', 'neck'); c.add(Bone((.010 * s, .620, .158), (.012 * s, .900, .152), .0125, None, 1.6, (0, 0, 1)), .004, 'edge', 'trunk'); c.add(Bone((.012 * s, .900, .152), (.074 * s, 1.070, .080), .0115, .0060, 1.5, (0, .4, 1)), .006, 'edge', 'trunk'); c.add(Box((.110 * s, .680, .132), (.052, .055, .012), .008, turned(-4, 22 * s)), .003, 'pocket', 'trunk')
        c.add(Bone((0, 1.090, .080), (0, 1.066, .092), .0135, .0110), .003, 'tie', 'trunk'); c.add(Bone((0, 1.070, .094), (0, .900, .154), .012, .018, 2.0, (0, .2, 1)), .002, 'tie', 'trunk')
        for s, k in ((-1, 'R'), (1, 'L')):
            sh, el, wr = (j[f'{n}_{k}'] for n in ('shoulder', 'elbow', 'wrist')); c.add(Folded(Bone(sh, el, .057, .051), .006, (.07, .026, .07), 7 + s), .040, 'cardigan', 'upper_arm_' + k); c.add(Folded(Bone(el, wr, .053, .040), .006, (.03, .06, .024), 9 + s), .014, 'cardigan', 'forearm_' + k); w = unit(wr - el); c.add(Bone(wr - w * .040, wr - w * .012, .0425, .0415), .004, 'cuff', 'forearm_' + k); c.add(Bone(wr - w * .016, wr - w * .002, .036), .002, 'shirt', 'forearm_' + k)
            hand(c, wr, (-.22 * s, -.22, 1), (-.10 * s, 1, .20), s, (30, 34), bone='hand_' + k)
        return c

    def gear(self):
        c = Clay(); arc = [(.0935 * np.cos(t), .012 + .1240 * np.sin(t), -.016) for t in np.radians(np.linspace(4, 176, 13))]
        for a, b in zip(arc, arc[1:]): c.add(Bone(a, b, .0085, None, 2.2, (np.array(a) + b) / 2 - (0, .01, -.016)), .001, 'band')
        for s in (-1, 1): c.add(Ball((.0920 * s, -.006, -.015), (.0140, .0400, .0360)), .003, 'cushion'); c.add(Ball((.1055 * s, -.004, -.015), (.0135, .0330, .0300)), .002, 'cup'); c.add(Bone((.112 * s, .004, -.015), (.100 * s, .042, -.016), .0050), .003, 'band')
        return c

    def extra(self, folder):
        g = studio.glasses('Glasses', **self.lenses); a = np.zeros((8, 8, 3)) + (62, 44, 32); studio.wear(g, studio.save_picture(a, f'{folder}/palych_frame.png'), 'palych_frame'); studio.unwrap(g); return g

    def paint(self, p, n, own, tag):
        x, y, z = p[..., 0], p[..., 1], p[..., 2]; fine = cloud(p, .004, 3); soft = cloud(p, .05, 4); c = 0
        colors = dict(band=(40, 38, 38), cushion=(34, 31, 30), cup=(86, 82, 74)) if tag == 'gear' else dict(trousers=(82, 72, 62), sock=(96, 98, 104), slipper=(116, 44, 40), shirt=(186, 190, 192), neckband=(196, 199, 200), cardigan=(148, 116, 66), edge=(128, 98, 54), pocket=(140, 108, 60), cuff=(128, 98, 54), tie=(92, 38, 40), skin=heads.Palych.skin)
        for k, w in own.items(): c = c + np.array(colors[k], float) * w[..., None]
        c = c * (1 + .05 * soft + .06 * fine)[..., None]
        if tag == 'gear': return mix(c, (52, 50, 48), own['cup'] * bell(np.hypot(y + .004, z + .015) - .020, .0025))
        neckline = own['cardigan'] * (z > 0) * ramp(np.interp(y, (.90, 1.085), (.006, .072)) - np.abs(x), -.001, .001) * ramp(y, .895, .905); own = own | {'cardigan': own['cardigan'] - neckline, 'shirt': own['shirt'] + neckline}; c = mix(c, np.array(colors['shirt']) * (1 + .05 * soft)[..., None], neckline)
        knit = own['cardigan'] + own['pocket']; rib = own['edge'] + own['cuff']; c = c * (1 + knit * .13 * np.sin(np.where(np.abs(x) > .2, z + y, x) * 2 * np.pi / .0115) * (.7 + .3 * np.sin(y * 2 * np.pi / .010)) + rib * .16 * np.sin((y + z * .6) * 2 * np.pi / .0085))[..., None]
        c = c * (1 - .36 * own['pocket'] * bell(y - .722, .0030))[..., None]; c = c * (1 + own['shirt'] * .07 * np.sign(np.sin(x * 2 * np.pi / .016)))[..., None]
        for by in (.66, .73, .80, .87): c = mix(c, (74, 50, 30), own['edge'] * bell(np.maximum(np.hypot(x - .018, y - by) - .0055, 0), .0018))
        tie = np.maximum(own['tie'], neckline * ramp(np.interp(y, (.90, 1.06), (.023, .011)) - np.abs(x), -.0008, .0008) * ramp(-y, -1.074, -1.070)); c = mix(c, np.array(colors['tie']) * (1 + .05 * soft)[..., None], tie); stripe = np.sin((y + x * 1.2) * 2 * np.pi / .034); c = mix(c, (176, 148, 92), tie * ramp(stripe, .72, .88)); check = np.maximum(ramp(np.sin(x * 2 * np.pi / .030), .80, .92), ramp(np.sin((z + y) * 2 * np.pi / .030), .80, .92)); c = mix(c, (188, 160, 116), own['slipper'] * check * .7); c = mix(c, (58, 48, 42), own['slipper'] * ramp(-y, -.014, -.012))
        c = c * (1 + own['trousers'] * .05 * np.sin(x * 2 * np.pi / .009))[..., None]; return mix(c, np.array(heads.Palych.skin) * (.88, .72, .68), own['skin'] * ramp(cloud(p, .010, 6), .1, .7) * .5)

    def move(self, r):
        j = self.joints; L, R = j['wrist_L'], j['wrist_R']
        def sit(t, lean=0.0):
            b = sway(t, 2); turns = {'hips': spin((1, 0, 0), lean * .3), 'spine': spin((1, 0, 0), 1 + .8 * b + lean * .4), 'chest': spin((1, 0, 0), .9 * b + lean * .4) @ spin((0, 1, 0), 1.2 * sway(t, 1, .2)), 'neck': nod(1 - .6 * b, 1.2 * sway(t, 1, .4)), 'head': nod(-lean * .8, 0, 1.4 * sway(t, 1, .1))}
            for s in 'LR': keep_foot(r, turns, np.zeros(3), s)
            return turns, np.zeros(3)
        def idle(t):
            turns, shift = sit(t, 2 * sway(t, 1, .7)); push = ramp(t, .10, .22) - ramp(t, .34, .46) + .6 * (ramp(t, .62, .70) - ramp(t, .86, .97)); lift = bump(t, .50, .60, .03)
            r.reach(turns, shift, 'R', R + (.05 * (ramp(t, .48, .58) - ramp(t, .90, .99)), .025 * lift, .040 * push), (-.8, -.6, -.2)); r.reach(turns, shift, 'L', L + (0, .010 * np.maximum(sway(t, 6), 0) * bump(t, .25, .45, .03), .030 * bump(t, .55, .80, .08)), (.8, -.6, -.2)); return turns, shift
        def talk(t):
            turns, shift = sit(t, -4 * bump(t, .1, .9, .1)); a = bump(t, .16, .84, .12); beat = sway(t, 4); turns['head'] = turns['head'] @ nod(2.5 * beat * a, 3 * sway(t, 2), 2.5 * sway(t, 1, .1)); wrist = mix(R, np.array((-.225 + .02 * sway(t, 2), .985 + .022 * beat, .270)), a)
            r.reach(turns, shift, 'R', wrist, (-.8, -.6, -.2), slow_turn(spin((0, 0, 1), -48) @ spin((1, 0, 0), -34 + 8 * beat), a)); r.reach(turns, shift, 'L', L, (.8, -.6, -.2)); return turns, shift
        r.movement('idle', 10, idle); r.movement('talk', 4, talk)


if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--') + 1:]; person = {'vitya': Vitya, 'palych': Palych}[args[0]](); person.build(args[1], args[2] if len(args) > 2 else None)
    if len(args) > 3:                                              # pictures for a check
        o = bpy.data.objects['Skeleton']
        for t in o.animation_data.nla_tracks: t.mute = True
        h = person.eyes[1]
        for name, frame in (('idle', 6), ('talk', 54)):
            if frame: next(t for t in o.animation_data.nla_tracks if t.name == name).mute = False; bpy.context.scene.frame_set(frame)
            studio.preview(f'{args[3]}_{name}', [((0, h * .72, 3.0), (0, h * .52, .1), 52), ((2.0, h, 2.0), (0, h * .52, .1), 52)] + ([((.12, h, 1.0), (0, h - .06, 0), 62)]), (500, 700))
