"""Compose the tape that stands in the music centre of the host: a slow waltz for a piano, a double bass and vibes.
It is his own evening music, warm and a little lonely, with long gaps. It does not come from the show.
Needs numpy and soundfile. Usage: python home_tape.py ../../game/assets/music"""
import sys
import numpy as np
import soundfile as sf
from show_music import RATE, bass, brush, clarinet, piano, shape, vibes

BEAT = 60 / 76
BAR = 3 * BEAT
BARS = 32
# One chord for a bar: the bass, then the soft hands of the piano.
CHORDS = {
    'Bb': (46, (62, 65, 69)), 'Gm': (43, (58, 62, 65)), 'Eb': (39, (58, 62, 67)), 'F': (41, (57, 63, 67)), 'Dm': (38, (60, 65, 69)), 'Cm': (48, (58, 63, 67)), 'Ebm': (39, (58, 61, 66)), 'D7': (38, (60, 66, 69)),
}
PLAN = 'Bb Gm Eb F Bb Dm Eb F Gm Dm Eb Bb Cm F Bb F Eb Ebm Bb Gm Cm F Dm D7 Gm Gm Eb Ebm Bb F Bb Bb'.split()
# bar: (beat, note, length)
PIANO = {
    0: [(0, 77, 2), (2, 74, 1)], 1: [(0, 70, 3)], 2: [(0, 75, 1), (1, 74, 1), (2, 70, 1)], 3: [(0, 72, 3)], 4: [(0, 77, 2), (2, 79, 1)], 5: [(0, 81, 2), (2, 77, 1)], 6: [(0, 79, 1.5), (1.5, 77, .5), (2, 75, 1)], 7: [(0, 72, 2)],
    8: [(1, 70, 1), (2, 74, 1)], 9: [(0, 77, 2.5)], 10: [(1, 75, 1), (2, 74, 1)], 11: [(0, 70, 3)], 12: [(0, 67, 1), (1, 70, 1), (2, 72, 1)], 13: [(0, 75, 2), (2, 72, 1)], 14: [(0, 70, 3)],
    24: [(0, 74, 2), (2, 72, 1)], 25: [(0, 70, 3)], 26: [(0, 67, 1), (1, 70, 1), (2, 74, 1)], 27: [(0, 73, 2), (2, 70, 1)], 28: [(0, 70, 3)], 29: [(1, 69, 1), (2, 72, 1)], 30: [(0, 70, 3)],
}
VIBES = {
    16: [(0, 79, 1.5), (1.5, 82, 1.5)], 17: [(0, 78, 3)], 18: [(0, 77, 2), (2, 74, 1)], 19: [(0, 70, 2)], 20: [(0, 75, 1), (1, 79, 1), (2, 82, 1)], 21: [(0, 81, 2), (2, 77, 1)], 22: [(0, 77, 3)], 23: [(0, 78, 2)],
}

rng = np.random.default_rng(3)
length = int(BARS * BAR * RATE)
out = np.zeros(length)


def put(sound, bar, beat, level):
    at = int((bar * BAR + (beat + (.02 * rng.normal() if beat else 0)) * BEAT) * RATE)
    np.add.at(out, (at + np.arange(len(sound))) % length, sound * level)


for bar, name in enumerate(PLAN):
    low, hand = CHORDS[name]
    put(bass(low, 1.5, .8, rng), bar, 0, .26)
    for beat in (1, 2):
        for i, note in enumerate(hand):
            put(piano(note, .5 * BEAT, .30, rng), bar, beat + i * .015, .045 if beat == 1 else .036)
    put(brush(.6, rng), bar, 1, .16); put(brush(.5, rng), bar, 2, .13)
for tune, player, level, force in ((PIANO, piano, .15, .5), (VIBES, vibes, .12, .6)):
    for bar, notes in tune.items():
        for beat, note, long in notes:
            put(player(note, long * BEAT, force, rng), bar, beat, level)
for bar, note in ((8, 65), (10, 67), (13, 69), (24, 62), (26, 63)):
    put(clarinet(note, 2.6 * BEAT, .5, rng), bar, 0, .045)
# The room around the piano, then the tape: narrow, soft, it swims a little.
wet = sum(np.roll(out, int(d * RATE)) * g for d, g in ((.031, .30), (.047, .25), (.083, .20), (.127, .14), (.191, .10), (.263, .06)))
mix = out + shape(wet, 200, 3200) * .7
t = np.arange(length) / RATE
turn = length / RATE
swim = .0011 * np.sin(2 * np.pi * t * round(turn * .55) / turn) + .0003 * np.sin(2 * np.pi * t * round(turn * 6.1) / turn)
mix = np.interp((t + swim) % turn, np.append(t, turn), np.append(mix, mix[0]))
hiss = shape(rng.normal(size=length), 2500, 7500)
mix = shape(mix, 70, 6200)
mix = np.tanh(mix / np.sqrt(np.mean(mix ** 2)) * .14) + hiss / hiss.std() * .0016
sf.write(f'{sys.argv[1]}/home_tape.ogg', mix, RATE, format='OGG', subtype='VORBIS')
print('%.1f s, peak %.2f' % (turn, np.abs(mix).max()))
