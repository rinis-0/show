"""Compose what the radio in the cafe plays: a slow evening tune for a piano, a vibraphone and a clarinet.
Needs numpy and soundfile. Usage: python cafe_radio.py ../../game/assets/music"""
import sys
import numpy as np
import soundfile as sf
from show_music import RATE, Ring, bass, brush, clarinet, piano, shape, vibes

# Every chord is two bars long: the band counts slowly.
CHORDS = ['F', 'Dm', 'Gm', 'C7', 'F', 'Dm', 'Gm', 'C7', 'Bb', 'C7', 'F', 'Dm', 'Gm', 'C7', 'F', 'C7']
VERSE = {
    0: [(0, 69, 1.5), (1.5, 72, .5), (2, 77, 2)],
    1: [(0, 76, 1), (1, 74, .5), (1.5, 72, 2)],
    2: [(0, 70, 1.5), (1.5, 74, .5), (2, 77, 1), (3, 74, 1)],
    3: [(0, 72, 1), (1, 70, .5), (1.5, 67, 2)],
    4: [(0, 69, 1.5), (1.5, 72, .5), (2, 77, 1), (3, 79, 1)],
    5: [(0, 81, 1.5), (1.5, 77, .5), (2, 74, 2)],
    6: [(0, 74, 1), (1, 70, 1), (2, 67, 1), (3, 70, 1)],
    7: [(0, 72, 3)],
}
CHORUS = {
    0: [(0, 74, 1), (1, 77, 1), (2, 81, 1.5), (3.5, 79, .5)],
    1: [(0, 79, 1), (1, 76, 1), (2, 72, 2)],
    2: [(0, 72, 1), (1, 76, 1), (2, 77, 1), (3, 76, 1)],
    3: [(0, 74, 1.5), (1.5, 72, .5), (2, 69, 2)],
    4: [(0, 70, 1), (1, 69, 1), (2, 67, 1), (3, 65, 1)],
    5: [(0, 67, 1.5), (1.5, 70, .5), (2, 76, 1), (3, 74, 1)],
    6: [(0, 72, 3.5)],
}

bars = [name for name in CHORDS for _ in range(2)]
r = Ring(32, 9)
r.walk(bars, 0, .3, True)
r.comp(bars, 0, .07, ((0, 1.6), (2.5, .8)))
for b in range(32):
    r.put(brush(.8, r.rng), b, 0, .35, .2)
    r.put(brush(1, r.rng), b, 2, .35, .2)
r.tune(vibes, VERSE, 0, .17, .2, 0, .35, 2)
r.tune(clarinet, CHORUS, 16, .12, -.1, -12, .35, 2)
mix = r.mix(.1).mean(0)
# A small loudspeaker in a wooden case.
mix = shape(mix, 170, 4200)
mix = np.tanh(mix / np.sqrt(np.mean(mix ** 2)) * .12)
with sf.SoundFile(f'{sys.argv[1]}/cafe_radio.ogg', 'w', RATE, 1, format='OGG', subtype='VORBIS', compression_level=.5) as out:
    for i in range(0, len(mix), 65536):
        out.write(mix[i:i + 65536])
print('%.1f s' % (len(mix) / RATE))
