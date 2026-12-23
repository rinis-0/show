"""Reads the skeleton and the movements from a .glb file. Needs only numpy."""
import json
import struct

import numpy as np

KINDS = {'SCALAR': 1, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}


def turn(q):
    """A quaternion (x, y, z, w) as a matrix."""
    x, y, z, w = q / np.linalg.norm(q)
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


class Clips:
    def __init__(self, path):
        data = open(path, 'rb').read()
        size = struct.unpack('<I', data[12:16])[0]
        self.j = json.loads(data[20:20 + size])
        self.bin = data[28 + size:]
        self.nodes = self.j['nodes']
        self.parent = {c: i for i, n in enumerate(self.nodes) for c in n.get('children', [])}
        self.index = {n['name']: i for i, n in enumerate(self.nodes)}
        self.animations = {a['name']: a for a in self.j['animations']}

    def numbers(self, accessor):
        a = self.j['accessors'][accessor]
        view = self.j['bufferViews'][a['bufferView']]
        start = view.get('byteOffset', 0) + a.get('byteOffset', 0)
        wide = KINDS[a['type']]
        return np.frombuffer(self.bin, np.float32, a['count'] * wide, start).reshape(-1, wide).astype(float)

    def seconds(self, name):
        a = self.animations[name]
        return max(self.j['accessors'][s['input']]['max'][0] for s in a['samplers'])

    def at(self, name, time):
        """Where every joint is and how it is turned: name -> (matrix, place)."""
        local = {}
        for i, n in enumerate(self.nodes):
            local[i] = {'translation': np.array(n.get('translation', (0, 0, 0)), float),
                        'rotation': np.array(n.get('rotation', (0, 0, 0, 1)), float)}
        a = self.animations[name]
        for c in a['channels']:
            what = c['target']['path']
            if what == 'scale':
                continue
            s = a['samplers'][c['sampler']]
            times, values = self.numbers(s['input'])[:, 0], self.numbers(s['output'])
            k = int(np.clip(np.searchsorted(times, time) - 1, 0, max(len(times) - 2, 0)))
            n = min(k + 1, len(times) - 1)
            part = np.clip((time - times[k]) / max(times[n] - times[k], 1e-6), 0, 1)
            one, two = values[k], values[n]
            if what == 'rotation' and one @ two < 0:
                two = -two
            local[c['target']['node']][what] = one * (1 - part) + two * part
        done = {}

        def whole(i):
            if i not in done:
                m, p = turn(local[i]['rotation']), local[i]['translation']
                if i in self.parent:
                    pm, pp = whole(self.parent[i])
                    m, p = pm @ m, pm @ p + pp
                done[i] = (m, p)
            return done[i]
        return {n: whole(i) for n, i in self.index.items()}
