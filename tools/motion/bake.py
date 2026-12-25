"""Turns the movements of a free library into poses for the people of the game.

    python3 bake.py AnimationLibrary_Godot_Standard.glb ../../game/assets/motion

The game keeps for every moment: where the hips are, how the hips and the chest are turned, where the
wrists and the ankles are, where the elbows and the knees look. The limbs are bent by the game itself,
so a hand can leave the movement at any time and take a cup. Points are in meters, x to the right,
y up, z forward. The arms are counted from the shoulder and turn together with the chest,
the ankles are counted from the floor under the person.
"""
import json
import sys

import numpy as np

from clips import Clips, turn

ANKLE = .08
# Sizes of the skeletons from cast.py. Hands: how far from the shoulder they hang to the side, standing and walking.
# Feet: how far a walking foot is from the middle. Step: how long the steps are, the library strides widely.
# Lift: shorter steps leave the hips higher.
# Sway: how much the hips go to the side, turn and tilt.
BODIES = {
    'women': {'arm': .52, 'leg': .744, 'stance': .085, 'hands': (.05, .055), 'swing': .85, 'feet': .052, 'step': 1, 'lift': 0,
              'toes': 9, 'sway': (.8, 1.3, 1.4), 'desk': False},
    'men': {'arm': .565, 'leg': .84, 'stance': .1, 'hands': (.045, .07), 'swing': .7, 'feet': .062, 'step': .95, 'lift': .008,
            'toes': 11, 'sway': (.6, .9, .6), 'desk': False},
    'host': {'arm': .57, 'leg': .844, 'stance': .115, 'hands': (.05, .085), 'swing': .7, 'feet': .078, 'step': .9, 'lift': .012,
             'toes': 12, 'sway': (.6, .9, .6), 'desk': True},
}
FRAMES = 24
SIDES = ('R', 'L')                                    # left in the picture is the right hand of the person


def bend(v):
    """A rotation vector (axis times angle) as a matrix."""
    a = np.linalg.norm(v)
    if a < 1e-9:
        return np.eye(3)
    return turn(np.array([*(v / a * np.sin(a / 2)), np.cos(a / 2)]))


def vector(m):
    a = np.arccos(np.clip((np.trace(m) - 1) / 2, -1, 1))
    if a < 1e-6:
        return np.zeros(3)
    return np.array([m[2, 1] - m[1, 2], m[0, 2] - m[2, 0], m[1, 0] - m[0, 1]]) / (2 * np.sin(a)) * a


def quaternion(m):
    v = vector(m)
    a = np.linalg.norm(v)
    return [0, 0, 0, 1] if a < 1e-9 else [*(v / a * np.sin(a / 2)), np.cos(a / 2)]


class Pose:
    """One moment of a clip on our body."""
    def __init__(self, clips, name, time, body):
        now, rest = clips.at(name, time), clips.at('A_TPose', 0)
        joint = lambda j: now['DEF-' + j][1]
        turned = lambda j: now['DEF-' + j][0] @ rest['DEF-' + j][0].T
        far = lambda a, b: np.linalg.norm(rest['DEF-' + a][1] - rest['DEF-' + b][1])
        self.size = body['leg'] / (far('thigh.L', 'shin.L') + far('shin.L', 'foot.L'))
        self.hips = (joint('hips') - rest['DEF-hips'][1]) * self.size
        self.hips_turn, self.chest_turn = vector(turned('hips')), vector(turned('spine.003'))
        # Our back is one bone: it leans as the whole back does, from the hips to the neck.
        up, straight = joint('neck') - joint('hips'), rest['DEF-neck'][1] - rest['DEF-hips'][1]
        self.chest_turn[0] = np.arctan2(up[2], up[1]) - np.arctan2(straight[2], straight[1])
        back = bend(self.chest_turn).T
        arm = body['arm'] / (far('upper_arm.L', 'forearm.L') + far('forearm.L', 'hand.L'))
        self.arms, self.legs = [], []
        for side, sign in zip(SIDES, (-1, 1)):
            s, e, w = (joint(j + '.' + side) for j in ('upper_arm', 'forearm', 'hand'))
            # At rest our arms hang down, in the library they are spread.
            hang = bend(np.array([0, 0, sign * np.pi / 2]))
            self.arms.append([back @ (w - s) * arm, back @ self.pole(s, e, w), back @ turned('hand.' + side) @ hang])
            h, k, a = (joint(j + '.' + side) for j in ('thigh', 'shin', 'foot'))
            ankle = a * self.size
            ankle[1] = ANKLE + (a[1] - rest['DEF-foot.L'][1][1]) * self.size
            self.legs.append([ankle, self.pole(h, k, a), turned('foot.' + side)])

    @staticmethod
    def pole(a, b, c):
        way = (c - a) / np.linalg.norm(c - a)
        side = (b - a) - way * ((b - a) @ way)
        return side / max(np.linalg.norm(side), 1e-6)

    def numbers(self):
        out = [*self.hips, *quaternion(bend(self.hips_turn)), *quaternion(bend(self.chest_turn))]
        for place, pole, turned in self.arms + self.legs:
            out += [*place, *pole, *quaternion(turned)]
        return [round(float(x), 4) for x in out]


def clip(clips, name, body, loop=True, frames=FRAMES):
    ends = clips.seconds(name)
    return [Pose(clips, name, ends * i / (frames if loop else frames - 1), body) for i in range(frames)], ends


def calm_arms(poses, wide, swing=1.0):
    """The library is made for a broad man: brings the hands closer to the body."""
    for i, sign in enumerate((-1, 1)):
        middle = np.mean([p.arms[i][0] for p in poses], 0)
        for p in poses:
            p.arms[i][0][0] = sign * wide + (p.arms[i][0][0] - middle[0]) * .5
            p.arms[i][0][2] = middle[2] * .5 + (p.arms[i][0][2] - middle[2]) * swing


def straighten(poses, lean, yaw=True):
    """Keeps the life of the back and takes away the fighting stance. Lean is in degrees."""
    for part in ('hips_turn', 'chest_turn'):
        middle = np.mean([getattr(p, part) for p in poses], 0)
        wanted = np.array([np.radians(lean if part == 'chest_turn' else lean * .3), 0 if yaw else middle[1], 0])
        for p in poses:
            setattr(p, part, getattr(p, part) - middle + wanted)


def feet_together(poses, body):
    for p in poses:
        for i, sign in enumerate((-1, 1)):
            out = np.radians(body['toes']) * sign
            p.legs[i] = [np.array([body['stance'] * sign, ANKLE, .02]), np.array([np.sin(out), 0, np.cos(out)]),
                         bend(np.array([0, out, 0]))]


def standing(clips, name, body, lean, wide=None):
    """Three breaths long: the weight goes slowly from one leg to the other."""
    poses, seconds = [], 0
    for _ in range(3):
        part, long = clip(clips, name, body)
        poses += part
        seconds += long
    level = np.mean([p.hips for p in poses], 0)
    straighten(poses, lean)
    if wide:
        calm_arms(poses, wide)
    feet_together(poses, body)
    for i, p in enumerate(poses):
        side = np.sin(np.pi * 2 * i / len(poses))
        p.hips = (p.hips - level) * .5 + np.array([.014 * side, -.004 - .003 * abs(side), 0])
        p.hips_turn = p.hips_turn + np.radians([0, 2.0 * side, -1.6 * side])
        p.chest_turn = p.chest_turn + np.radians([0, -1.0 * side, 1.3 * side])
    return poses, seconds


def walking(clips, body):
    poses, seconds = clip(clips, 'Walk_Loop', body)
    straighten(poses, 2.5)
    calm_arms(poses, body['hands'][1], body['swing'])
    middle = np.mean([p.hips for p in poses], 0)
    for p in poses:
        p.hips[2] -= middle[2]
        p.hips[0] *= body['sway'][0]
        p.hips[1] += body['lift']
        p.hips_turn *= (1, *body['sway'][1:])
        for leg, sign in zip(p.legs, (-1, 1)):
            leg[0][0] = sign * body['feet'] + (leg[0][0] - sign * .085) * .3
            leg[0][2] *= body['step']
            leg[0][1] = ANKLE + (leg[0][1] - ANKLE) * .62
    # A foot on the floor goes back exactly as fast as the body goes forward.
    foot = np.array([p.legs[1][0][2] for p in poses])
    stands = foot[2:FRAMES // 2 - 3]
    return poses, seconds, float(-np.polyfit(np.arange(len(stands)), stands, 1)[0] * FRAMES)


def sitting(clips, name, body):
    poses, seconds = clip(clips, name, body)
    if body['desk']:
        # Straight behind the desk, with small turns.
        straighten(poses, 1.0, False)
    calm_arms(poses, .0) if name == 'Sitting_Idle_Loop' else None
    for p in poses:
        p.hips *= 0
    return poses, seconds


def moving(clips, name, body):
    """Down to a chair or up from it. The first numbers say how much of the way back and down is done."""
    poses, seconds = clip(clips, name, body, loop=False)
    stands, sits = (poses[0], poses[-1]) if name == 'Sitting_Enter' else (poses[-1], poses[0])
    way = sits.hips - stands.hips
    first = stands.hips.copy()
    for p in poses:
        p.hips = np.array([0, (p.hips[1] - first[1]) / way[1], (p.hips[2] - first[2]) / way[2]])
        p.hips_turn = p.hips_turn * (1, 0, 0)
        p.chest_turn = p.chest_turn * (1, .3, .3)
    return poses, seconds


def main(source, folder):
    clips = Clips(source)
    for who, body in BODIES.items():
        out = {}
        walk, seconds, stride = walking(clips, body)
        out['walk'] = {'seconds': seconds, 'ends': False, 'stride': round(stride, 3), 'poses': walk}
        clips_of = {'stand': standing(clips, 'Idle_Loop', body, 1.0, body['hands'][0]),
                    'talk': standing(clips, 'Idle_Talking_Loop', body, 2.0),
                    'sit': sitting(clips, 'Sitting_Idle_Loop', body),
                    'sit_talk': sitting(clips, 'Sitting_Talking_Loop', body)}
        if not body['desk']:
            clips_of['sit_down'] = moving(clips, 'Sitting_Enter', body)
            clips_of['stand_up'] = moving(clips, 'Sitting_Exit', body)
        for key, (poses, seconds) in clips_of.items():
            out[key] = {'seconds': seconds, 'ends': key in ('sit_down', 'stand_up'), 'poses': poses}
        lines = []
        for key, c in out.items():
            head = {k: v if k == 'ends' else round(v, 3) for k, v in c.items() if k != 'poses'}
            rows = ',\n'.join(json.dumps(p.numbers(), separators=(',', ':')) for p in c['poses'])
            lines.append(f'"{key}": {json.dumps(head)[:-1]}, "poses": [\n{rows}]}}')
        with open(f'{folder}/{who}.json', 'w') as f:
            f.write('{\n' + ',\n'.join(lines) + '\n}\n')
        print(who, {k: (len(c['poses']), c.get('stride')) for k, c in out.items()})


main(*sys.argv[1:])
