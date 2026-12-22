"""Compose what the TV set in the cafe plays: a tune under paid notes and a tune about fishing.
Needs numpy and soundfile. Usage: python tv_tunes.py ../../game/assets/music"""
import sys
import numpy as np
import soundfile as sf
from show_music import RATE, Ring, accordion, bass, block, pizzicato, shape, vibes


def write(name, ring):
    mix = shape(ring.mix(.1).mean(0), 260, 3600)                   # the loudspeaker of a TV set
    mix = np.tanh(mix / np.sqrt(np.mean(mix ** 2)) * .12)
    with sf.SoundFile(f'{sys.argv[1]}/{name}.ogg', 'w', RATE, 1, format='OGG', subtype='VORBIS', compression_level=.5) as out:
        for i in range(0, len(mix), 65536):
            out.write(mix[i:i + 65536])
    print(name, '%.1f s' % (len(mix) / RATE))


# Paid notes: the same four bars again and again, a little too cheerful.
chords = ['F', 'Dm', 'Gm', 'C7'] * 2
r = Ring(8, 4)
r.walk(chords, 0, .3)
r.tune(vibes, {0: [(0, 69, .5), (1, 72, .5), (2, 77, 1), (3, 76, .5)], 1: [(0, 74, .5), (1, 77, .5), (2, 74, 1)], 2: [(0, 70, .5), (1, 74, .5), (2, 79, 1), (3, 77, .5)], 3: [(0, 76, .5), (1, 72, .5), (2, 70, 1)],
               4: [(0, 69, .5), (1, 72, .5), (2, 77, 1), (3, 81, .5)], 5: [(0, 79, .5), (1, 77, .5), (2, 74, 1)], 6: [(0, 74, .5), (1, 72, .5), (2, 70, 1), (3, 67, .5)], 7: [(0, 72, 1), (2, 77, 1)]}, 0, .16)
for b in range(8):
    for beat in (1, 3):
        r.put(block(.6, r.rng), b, beat, .16, .3)
write('tv_notes', r)

# Fishing: an accordion that is in no hurry, a plucked string for the float.
r = Ring(16, 8)
line = ['Dm', 'Dm', 'Gm', 'Dm', 'Bb', 'F', 'Gm', 'Dm']
for b, name in enumerate(line):
    r.walk([name], b * 2, .22, True)
r.tune(accordion, {0: [(0, 62, 1.5), (1.5, 65, .5), (2, 69, 2)], 1: [(0, 67, 1), (1, 65, 1), (2, 62, 2)], 2: [(0, 62, 1), (1, 67, 1), (2, 70, 2)], 3: [(0, 69, 3)],
                   4: [(0, 70, 1.5), (1.5, 69, .5), (2, 65, 2)], 5: [(0, 69, 1), (1, 67, 1), (2, 65, 2)], 6: [(0, 67, 1), (1, 65, 1), (2, 64, 1), (3, 65, 1)], 7: [(0, 62, 3)]}, 0, .15, 0, 0, .3, 2)
for b in range(16):
    r.put(pizzicato(74 if b % 4 != 3 else 81, 1, .7, r.rng), b, 2, .2, .3)
write('tv_fishing', r)
