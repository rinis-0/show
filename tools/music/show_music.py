"""Compose the music of the show: a small TV jazz band in D minor, 140 beats per minute.
Every piece begins with one of the short cues in game/assets/music/broadcast, then the band goes on
in the same key and tempo, so a cue is never followed by silence. Everything is synthesized.
Needs numpy and soundfile. Usage: python show_music.py ../../game/assets/music

A piece is a ring of bars after its cue. The file ends with the first two bars once more, and the loop
starts after them (loop_offset in the .import file, printed here), so the seam cannot be heard."""
import sys
import numpy as np
import soundfile as sf

RATE = 48000
BEAT = 60 / 140
BAR = 4 * BEAT
AGAIN = 2  # bars that are written twice
FOLDER = sys.argv[1]


def hz(midi):
    return 440.0 * 2 ** ((midi - 69) / 12)


def seconds(length):
    return np.arange(int(length * RATE)) / RATE


def shape(sound, low=20.0, high=20000.0, order=2):
    """Keeps what is between the two frequencies."""
    f = np.fft.rfftfreq(sound.shape[-1], 1 / RATE)
    gain = 1 / np.sqrt(1 + (f / high) ** (2 * order))
    gain *= 1 - 1 / np.sqrt(1 + (f / low) ** (2 * order))
    return np.fft.irfft(np.fft.rfft(sound) * gain, sound.shape[-1])


def ends(t, length, attack=0.004, release=0.05):
    return np.minimum(1, t / attack) * np.clip((length - t) / release, 0, 1)


# Instruments: note, length in seconds, force from 0 to 1.

def bass(note, length, force, rng):
    """Plucked double bass."""
    length = min(length + 0.06, 1.6)
    t, f = seconds(length), hz(note)
    phase = 2 * np.pi * np.cumsum(f * (1 + 0.012 * np.exp(-t * 28))) / RATE
    tone = sum(np.sin(k * phase + k) * a * np.exp(-t * d) for k, a, d in
               ((1, 1.0, 1.7), (2, .62, 2.6), (3, .34, 4.5), (4, .16, 7.0), (5, .08, 9.0), (6, .05, 12.0)))
    finger = shape(rng.normal(size=len(t)), 500, 2200) * np.exp(-t * 90) * 0.5
    return (tone + finger) * ends(t, length, 0.006, 0.07) * force


def piano(note, length, force, rng):
    length += 0.25
    t, f = seconds(length), hz(note)
    out = np.zeros_like(t)
    for k in range(1, 12):
        part = f * k * np.sqrt(1 + 0.0004 * k * k)
        if part > 9000:
            break
        level = np.exp(-(k - 1) * (0.85 - 0.45 * force)) / k ** 0.3
        for cents in (-1.2, 1.4):
            out += level * 0.5 * np.sin(2 * np.pi * part * 2 ** (cents / 1200) * t + rng.uniform(0, 6.28)) \
                * np.exp(-t * (0.9 + 0.0016 * f + 0.35 * k))
    knock = shape(rng.normal(size=len(t)), 200, 1800) * np.exp(-t * 70) * 0.25
    return (out + knock) * ends(t, length, 0.003, 0.2) * force


def vibes(note, length, force, rng):
    """Vibraphone with a slow motor."""
    length = max(length, 0.5) + 0.7
    t, f = seconds(length), hz(note)
    tone = np.sin(2 * np.pi * f * t) * np.exp(-t * 1.6) + 0.35 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 6)
    tone += 0.10 * np.sin(2 * np.pi * f * 9.9 * t) * np.exp(-t * 26)
    return tone * (1 + 0.28 * np.sin(2 * np.pi * 5.2 * t)) * ends(t, length, 0.002, 0.4) * force


def horn(note, length, force, rng, bright=1.0, muted=False):
    """Trumpet or trombone. The sound opens after the attack, like a real one."""
    length = max(length * 0.94, 0.09)
    t, f = seconds(length + 0.06), hz(note)
    vibrato = 1 + 0.0055 * np.sin(2 * np.pi * 5.6 * t) * np.clip((t - 0.22) / 0.25, 0, 1)
    scoop = 1 - 0.022 * np.exp(-t * 34)
    phase = 2 * np.pi * np.cumsum(f * vibrato * scoop) / RATE + rng.uniform(0, 6)
    opened = (1 - np.exp(-t * 38)) * (0.72 + 0.28 * np.exp(-t * 4))
    out = np.zeros_like(t)
    for k in range(1, 20):
        if f * k > 10000:
            break
        out += np.sin(k * phase) / k ** 0.75 * opened ** (1 + 0.16 * k) * np.exp(-f * k / (2300 * bright * (0.75 + force)))
    if muted:
        out = shape(out, 500, 2900) * 1.7 + shape(out, 1100, 2100) * 1.2
    return out * ends(t, length + 0.06, 0.012, 0.06) * force


def mute(note, length, force, rng):
    return horn(note, length, force, rng, 1.2, True)


def clarinet(note, length, force, rng):
    length = max(length * 0.96, 0.1)
    t, f = seconds(length + 0.07), hz(note)
    phase = 2 * np.pi * np.cumsum(f * (1 + 0.004 * np.sin(2 * np.pi * 4.8 * t) * np.clip((t - .3) / .3, 0, 1))
                                  * (1 - 0.03 * np.exp(-t * 22))) / RATE
    tone = sum(np.sin(k * phase) * a for k, a in ((1, 1.0), (2, .05), (3, .42), (4, .05), (5, .2), (7, .1), (9, .04)))
    breath = shape(rng.normal(size=len(t)), 1500, 5000) * 0.03
    return (tone + breath) * ends(t, length + 0.07, 0.03, 0.07) * force


def accordion(note, length, force, rng):
    length = max(length * 0.9, 0.08)
    t, f = seconds(length + 0.05), hz(note)
    out = np.zeros_like(t)
    for cents in (-11, 0, 12):
        phase = 2 * np.pi * f * 2 ** (cents / 1200) * t + rng.uniform(0, 6)
        for k in range(1, 14):
            if f * k > 8000:
                break
            out += np.sin(k * phase) / k ** 0.9 * np.exp(-f * k / 3400) / 3
    return out * ends(t, length + 0.05, 0.02, 0.05) * force


def pizzicato(note, length, force, rng):
    t, f = seconds(0.45), hz(note)
    tone = sum(np.sin(2 * np.pi * f * k * t + k) / k ** 1.1 * np.exp(-t * (7 + 3.5 * k)) for k in range(1, 8))
    pluck = shape(rng.normal(size=len(t)), 700, 3500) * np.exp(-t * 130) * 0.4
    return (tone + pluck) * ends(t, 0.45, 0.002, 0.1) * force


def tuba(note, length, force, rng):
    return horn(note, min(length, 0.5 * BEAT + 0.05), force, rng, 0.25) * 1.4


# Drums: only the force.

def ride(force, rng):
    t = seconds(0.75)
    bell = sum(np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) for f in (3140, 4270, 5330, 6890, 8210)) * 0.05
    wash = shape(rng.normal(size=len(t)), 5200, 13000)
    return (bell * np.exp(-t * 7) + wash * (0.35 * np.exp(-t * 40) + 0.14 * np.exp(-t * 6))) * ends(t, .75, .001, .2) * force


def hat(force, rng):
    t = seconds(0.09)
    return shape(rng.normal(size=len(t)), 6500, 14000) * np.exp(-t * 60) * ends(t, .09, .001, .02) * 0.5 * force


def brush(force, rng):
    t = seconds(0.24)
    sweep = np.sin(np.pi * np.minimum(1, t / 0.24)) ** 1.5
    return shape(rng.normal(size=len(t)), 1800, 9500) * sweep * 0.42 * force


def snare(force, rng):
    t = seconds(0.2)
    rattle = shape(rng.normal(size=len(t)), 1100, 8500) * np.exp(-t * 24) * 0.7
    return (rattle + np.sin(2 * np.pi * 190 * t) * np.exp(-t * 32) * 0.5) * ends(t, .2, .001, .04) * force


def kick(force, rng):
    t = seconds(0.28)
    return np.sin(2 * np.pi * (52 * t + 1.6 * (1 - np.exp(-t * 30)))) * np.exp(-t * 14) * ends(t, .28, .002, .05) * force


def block(force, rng, f=900):
    t = seconds(0.09)
    return (np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 2.6 * t)) * np.exp(-t * 62) * ends(t, .09, .001, .02) * force


def tambourine(force, rng):
    t = seconds(0.16)
    jingle = sum(np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) for f in (6200, 7450, 8900, 10300)) * 0.12
    return (jingle + shape(rng.normal(size=len(t)), 6000, 13000) * .35) * np.exp(-t * 26) * ends(t, .16, .002, .03) * force


# Chords: the root for the bass, the notes the bass may step on, the notes of the piano.
CHORDS = {
    'Dm': (38, (0, 3, 7, 9), (53, 57, 59, 64)),
    'Gm': (43, (0, 3, 7, 10), (53, 57, 58, 62)),
    'C7': (36, (0, 4, 7, 10), (52, 57, 58, 62)),
    'F': (41, (0, 4, 7, 9), (52, 55, 57, 60)),
    'Bb': (34, (0, 4, 7, 9), (50, 53, 57, 60)),
    'Bb7': (34, (0, 4, 7, 10), (50, 56, 60, 65)),
    'E0': (40, (0, 3, 6, 10), (50, 55, 58, 62)),
    'A7': (33, (0, 4, 7, 10), (49, 55, 58, 65)),
    'D7': (38, (0, 4, 7, 10), (54, 57, 60, 64)),
    'G7': (43, (0, 4, 7, 10), (53, 57, 59, 64)),
}

A_CHORDS = ['Dm', 'Dm', 'Gm', 'A7', 'Dm', 'Bb7', 'E0 A7', 'Dm A7']
B_CHORDS = ['Gm', 'C7', 'F', 'Bb', 'E0', 'A7', 'Dm', 'E0 A7']

# Tunes: a bar, then (beat, note, length in beats).
A_TUNE = {
    0: [(.5, 69, .5), (1, 74, .5), (1.5, 77, 1), (2.5, 76, .5), (3, 74, .5), (3.5, 71, .5)],
    1: [(0, 69, 1.5), (2.5, 69, .5), (3, 72, .5), (3.5, 74, .5)],
    2: [(0, 74, 1), (1.5, 77, 1), (2.5, 74, .5), (3, 70, 1)],
    3: [(0, 73, 1), (1, 76, .5), (1.5, 79, 1), (2.5, 76, .5), (3, 73, 1)],
    4: [(.5, 69, .5), (1, 74, .5), (1.5, 77, 1), (2.5, 76, .5), (3, 74, .5), (3.5, 71, .5)],
    5: [(0, 68, 1.5), (2.5, 70, .5), (3, 74, .5), (3.5, 77, .5)],
    6: [(0, 76, 1), (1.5, 74, .5), (2, 73, .5), (2.5, 70, .5), (3, 67, 1)],
    7: [(0, 74, .5), (1.5, 69, .5), (2, 74, 1.2)],
}
B_TUNE = {
    0: [(0, 70, .5), (.5, 74, .5), (1, 77, 1.5), (3, 74, 1)],
    1: [(0, 76, .5), (.5, 74, .5), (1, 72, 1.5), (3, 70, 1)],
    2: [(0, 69, .5), (.5, 72, .5), (1, 76, 1.5), (3, 72, 1)],
    3: [(0, 74, 2), (3, 69, 1)],
    4: [(0, 67, .5), (.5, 70, .5), (1, 74, 1.5), (3, 70, 1)],
    5: [(0, 73, .5), (.5, 76, .5), (1, 79, 1), (2.5, 77, .5), (3, 76, .5), (3.5, 73, .5)],
    6: [(0, 74, 1.5), (2, 69, .5), (2.5, 71, .5), (3, 74, 1)],
    7: [(1, 69, .5), (1.5, 73, .5), (2, 76, 1.2)],
}
# Sneaks around on tiptoe.
QUIZ_TUNE = {
    0: [(0, 62, .4), (1, 65, .4), (2, 68, .4), (2.5, 69, .4)],
    1: [(1, 68, .4), (1.5, 69, .4), (3, 65, .4)],
    2: [(0, 62, .4), (1, 65, .4), (2, 68, .4), (2.5, 69, .4)],
    3: [(0, 72, .4), (.5, 71, .4), (1, 70, .4), (1.5, 69, .4), (3, 57, .4)],
    4: [(0, 67, .4), (1, 70, .4), (2, 73, .4), (2.5, 74, .4)],
    5: [(1, 73, .4), (1.5, 74, .4), (3, 70, .4)],
    6: [(0, 69, .4), (.5, 68, .4), (1, 67, .4), (2, 64, .4), (3, 61, .4)],
    7: [(0, 62, .4), (2, 57, .4), (2.5, 61, .4), (3, 62, .4)],
}
QUIZ_CHORDS = ['Dm', 'Dm', 'Dm', 'Bb7', 'Gm', 'Gm', 'E0 A7', 'Dm A7']
# A village dance.
FAIR_TUNE = {
    0: [(0, 72, .5), (.5, 74, .5), (1, 72, .5), (1.5, 69, .5), (2, 77, 1), (3, 76, .5), (3.5, 74, .5)],
    1: [(0, 72, 1), (1, 69, 1), (2, 72, 1.6)],
    2: [(0, 70, .5), (.5, 72, .5), (1, 70, .5), (1.5, 67, .5), (2, 76, 1), (3, 74, .5), (3.5, 72, .5)],
    3: [(0, 70, 1), (1, 67, 1), (2, 70, 1.6)],
    4: [(0, 74, .5), (.5, 77, .5), (1, 74, .5), (1.5, 70, .5), (2, 74, 1), (3, 77, 1)],
    5: [(0, 72, .5), (.5, 77, .5), (1, 72, .5), (1.5, 69, .5), (2, 72, 1.6)],
    6: [(0, 76, .5), (.5, 74, .5), (1, 72, .5), (1.5, 70, .5), (2, 67, .5), (2.5, 70, .5), (3, 72, .5), (3.5, 76, .5)],
    7: [(0, 77, 1), (1, 72, 1), (2, 65, 1.5)],
}
FAIR_CHORDS = ['F', 'F', 'C7', 'C7', 'Bb', 'F', 'C7', 'F']
# Two bars of the band are one bar of this tune: it is too lazy to walk faster.
PIGEON_TUNE = {
    0: [(0, 62, 1.5), (2, 65, 1), (3, 64, 1)],
    1: [(0, 62, 1), (1.5, 57, 2)],
    2: [(0, 62, 1.5), (2, 67, 1), (3, 65, 1)],
    3: [(0, 64, 1), (1, 61, 2.5)],
    4: [(1, 65, .5), (1.5, 67, .5), (2, 68, 1.5), (3.5, 67, .5)],
    5: [(0, 65, 1), (1, 62, 2.4)],
    6: [(0, 64, 1), (1, 62, 1), (2, 61, 1), (3, 58, 1)],
    7: [(0, 57, 1), (1, 62, 2.4)],
}


def swing(beat):
    """The second half of every beat comes late."""
    whole = np.floor(beat)
    part = beat - whole
    return whole + (part / 0.5 * 0.64 if part <= 0.5 else 0.64 + (part - 0.5) / 0.5 * 0.36)


class Ring:
    """Bars in a circle: what rings past the end goes on at the beginning."""

    def __init__(self, bars, seed, swings=True):
        self.bars, self.swings = bars, swings
        self.size = int(round(bars * BAR * RATE))
        self.dry = np.zeros((2, self.size))
        self.wet = np.zeros((2, self.size))
        self.rng = np.random.default_rng(seed)

    def put(self, sound, bar, beat, level, pan=0.0, room=0.2, late=0.006):
        beat = swing(beat) if self.swings else beat
        start = (bar * 4 + beat) * BEAT + self.rng.uniform(0, late)
        at = (int(start * RATE) + np.arange(len(sound))) % self.size
        for side, gain in enumerate((np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4))):
            np.add.at(self.dry[side], at, sound * gain * level)
            np.add.at(self.wet[side], at, sound * gain * level * room)

    def tune(self, player, tune, bar, level, pan=0.0, up=0, room=0.3, stretch=1):
        for b, notes in tune.items():
            for beat, note, length in notes:
                whole = beat * stretch
                sound = player(note + up, length * stretch * BEAT, self.rng.uniform(.72, .95), self.rng)
                self.put(sound, bar + b * stretch + int(whole // 4), whole % 4, level, pan, room)

    def walk(self, chords, bar, level, half=False):
        """Bass: the root, two steps inside the chord, then a slide to the next root."""
        plan = [c.split() for c in chords]
        roots = [CHORDS[c][0] for line in plan for c in line]
        n = 0
        for b, line in enumerate(plan):
            beats = 4 // len(line)
            for c, name in enumerate(line):
                root, steps, _ = CHORDS[name]
                n += 1
                goal = roots[n % len(roots)]
                notes = [root] + [root + int(self.rng.choice(steps[1:])) for _ in range(beats - 2)] + [goal + int(self.rng.choice((-1, 1)))]
                for i, note in enumerate(notes):
                    if half and (c * beats + i) % 2:
                        continue
                    note = note + 12 if note < 33 else note
                    length = BEAT * (1.7 if half else 0.95)
                    self.put(bass(note, length, .85 + .15 * (i == 0), self.rng), b + bar, c * beats + i, level, -.08, .08)

    def comp(self, chords, bar, level, rhythm=((1.5, .5), (3, .4)), player=piano, pan=-.35):
        """Short chords between the beats."""
        for b, line in enumerate(chords):
            names = line.split()
            for beat, length in rhythm:
                if self.rng.random() < .14:
                    continue
                for note in CHORDS[names[int(beat * len(names) // 4)]][2]:
                    self.put(player(note, length * BEAT, .55, self.rng), bar + b, beat, level, pan, .25, .012)

    def swing_drums(self, bar, bars, level, brushes=True):
        for b in range(bar, bar + bars):
            for beat in range(4):
                if brushes:
                    self.put(brush(.6 + .4 * (beat % 2), self.rng), b, beat, level, .2, .15)
                else:
                    self.put(ride(.9, self.rng), b, beat, level, .3, .15)
                if beat % 2:
                    self.put(hat(.8, self.rng), b, beat, level, .1, .1)
                    self.put((brush if brushes else ride)(.5, self.rng), b, beat + .5, level, .3, .15)
            if not brushes:
                self.put(kick(.5, self.rng), b, 0, level)
                if b % 4 == 3:
                    for beat in (2.5, 3, 3.5):
                        self.put(snare(.4 + .1 * beat, self.rng), b, beat, level, .05)

    def brass(self, tune, bar, level):
        """A small section in close harmony."""
        for up, pan, gain in ((0, .25, 1), (-5, -.1, .6), (-9, -.4, .5)):
            self.tune(horn, tune, bar, level * gain, pan, up, .35)

    def mix(self, loud):
        n = int(1.5 * RATE)
        out = self.dry.copy()
        for side in range(2):
            tail = np.zeros(self.size)
            t = np.arange(n) / RATE
            tail[:n] = self.rng.normal(size=n) * 10 ** (-3 * t / 1.1) * np.minimum(1, t / .012)
            tail = shape(tail, 220, 4200, 1)
            tail /= np.sqrt(np.sum(tail ** 2))
            out[side] += np.fft.irfft(np.fft.rfft(self.wet[side]) * np.fft.rfft(tail), self.size)
        out = np.stack([shape(side, 38, 11000, 1) for side in out])
        out *= loud / np.sqrt(np.mean(out ** 2))
        return np.tanh(out * 1.1) / 1.1


def cue(name):
    """A short cue from the broadcast folder."""
    sound, rate = sf.read(f'{FOLDER}/broadcast/{name}.wav')
    assert rate == RATE
    return sound.T


def write(name, track, loop_offset=None):
    with sf.SoundFile(f'{FOLDER}/show/{name}.ogg', 'w', RATE, 2, format='OGG', subtype='VORBIS', compression_level=.55) as out:
        # libsndfile breaks on one huge Vorbis write, so go block by block.
        for i in range(0, track.shape[1], 65536):
            out.write(track.T[i:i + 65536])
    print(name, '%.2f s' % (track.shape[1] / RATE), 'peak %.2f' % np.abs(track).max(),
          'no loop' if loop_offset is None else 'loop_offset=%.6f' % loop_offset)


def after_cues(name, cues, bars, ring):
    """The cues, then the ring from the next bar. Cues are (name, beat)."""
    head = int(round(bars * BAR * RATE))
    again = int(round(AGAIN * BAR * RATE))
    track = np.concatenate([np.zeros((2, head)), ring, ring[:, :again]], 1)
    fade = int(.02 * RATE)
    track[:, head:head + fade] *= np.linspace(0, 1, fade)
    for cue_name, beat in cues:
        sound, at = cue(cue_name), int(round(beat * BEAT * RATE))
        track[:, at:at + sound.shape[1]] += sound
    write(name, np.clip(track, -.98, .98), (head + again) / RATE)


def opening():
    """After the theme the band steps back: the host tells his first jokes."""
    r = Ring(16, 1)
    r.walk(A_CHORDS * 2, 0, .3)
    r.swing_drums(0, 16, .5)
    r.comp(A_CHORDS * 2, 0, .045)
    r.tune(mute, {b: A_TUNE[b] for b in range(4)}, 0, .11, .25)
    r.tune(vibes, {b: A_TUNE[b] for b in range(4, 8)}, 8, .13, .3)
    return r.mix(.062)


def host():
    """The name of the show: the whole band."""
    r = Ring(8, 2)
    r.walk(A_CHORDS, 0, .3)
    r.swing_drums(0, 8, .55, False)
    r.comp(A_CHORDS, 0, .06)
    r.brass(A_TUNE, 0, .15)
    return r.mix(.1)


def news():
    """City news: the tune goes round the band."""
    chords = A_CHORDS * 2 + B_CHORDS + A_CHORDS
    r = Ring(32, 3)
    r.walk(chords, 0, .3)
    r.swing_drums(0, 16, .45)
    r.swing_drums(16, 16, .32, False)
    r.comp(chords, 0, .05)
    r.tune(vibes, A_TUNE, 0, .16, .3)
    r.tune(mute, A_TUNE, 8, .1, .2)
    r.tune(piano, B_TUNE, 16, .13, -.2)
    r.tune(piano, B_TUNE, 16, .08, -.2, 12)
    r.tune(vibes, A_TUNE, 24, .13, .3)
    r.tune(mute, A_TUNE, 24, .06, -.3, -9)
    return r.mix(.066)


def quiz():
    """Two truths and a lie: tiptoes and a clock."""
    r = Ring(16, 4)
    r.walk(QUIZ_CHORDS * 2, 0, .26, True)
    for b in range(16):
        for beat in range(4):
            r.put(block(.8, r.rng, 760 if beat % 2 else 980), b, beat, .1, .4 if beat % 2 else -.4, .3)
        r.put(hat(.8, r.rng), b, 1, .4)
        r.put(hat(.8, r.rng), b, 3, .4)
    r.tune(pizzicato, QUIZ_TUNE, 0, .26, -.2)
    r.tune(pizzicato, QUIZ_TUNE, 8, .24, -.2)
    r.tune(clarinet, QUIZ_TUNE, 8, .1, .3, 12)
    r.comp(QUIZ_CHORDS * 2, 0, .06, ((3.5, .3),), vibes, .35)
    return r.mix(.066)


def fair():
    """The autumn fair: an accordion, a tuba and a tambourine."""
    r = Ring(16, 5, False)
    chords = FAIR_CHORDS * 2
    for b, name in enumerate(chords):
        root, steps, notes = CHORDS[name]
        root = root + 12 if root < 36 else root
        for beat in range(4):
            if beat % 2 == 0:
                r.put(tuba(root if beat == 0 else root - 5, BEAT, .8, r.rng), b, beat, .3, 0, .15)
                r.put(kick(.7, r.rng), b, beat, .3)
            for note in notes:
                r.put(accordion(note, .3 * BEAT, .6, r.rng), b, beat + .5, .07, -.3, .15)
            r.put(tambourine(.5 + .4 * (beat % 2), r.rng), b, beat + .5 * (beat % 2 == 0), .3, .4, .15)
    r.tune(accordion, FAIR_TUNE, 0, .15, .1)
    r.tune(accordion, FAIR_TUNE, 8, .13, .1)
    r.tune(clarinet, FAIR_TUNE, 8, .1, .35, -3 + 12)
    return r.mix(.075)


def pigeons():
    """The sore subject: a slow walk of birds who could fly."""
    slow = ['Dm', 'Dm', 'Gm', 'A7', 'Bb7', 'Dm', 'E0 A7', 'Dm']
    chords = []
    for line in slow:
        names = line.split()
        chords += [names[0], names[-1]]
    r = Ring(16, 6)
    r.walk(chords, 0, .3, True)
    for b in range(16):
        r.put(brush(.7, r.rng), b, 0, .5, .2)
        r.put(brush(1, r.rng), b, 2, .5, .2)
        r.put(hat(.7, r.rng), b, 2, .4)
        r.put(brush(.4, r.rng), b, 3.5, .5, .2)
    r.tune(clarinet, PIGEON_TUNE, 0, .15, .15, 0, .35, 2)
    r.comp(chords, 0, .055, ((2, 1.2),))
    r.comp(chords, 0, .035, ((3.5, .5),), vibes, .4)
    return r.mix(.066)


def finale():
    """Two bars of the theme, then the last cue with its long chord. It does not repeat."""
    r = Ring(8, 7)
    r.walk(A_CHORDS, 0, .3)
    r.swing_drums(0, 8, .55, False)
    r.comp(A_CHORDS, 0, .06)
    r.brass(A_TUNE, 0, .15)
    band, last = r.mix(.1), cue('12_finale')
    head, tail = int(round(2 * BAR * RATE)), int(.4 * RATE)
    track = np.zeros((2, head + last.shape[1]))
    track[:, :head + tail] = band[:, :head + tail]
    track[:, head:head + tail] *= np.linspace(1, 0, tail) ** 2
    track[:, head:] += last
    write('finale', np.clip(track, -.98, .98))


if __name__ == '__main__':
    after_cues('opening', [('01_on_air', 0)], 4, opening())
    after_cues('host', [('02_host', 0)], 2, host())
    after_cues('news', [('03_desk', 0), ('04_news', 2)], 1, news())
    after_cues('quiz', [('07_segment', 0)], 1, quiz())
    after_cues('fair', [('09_interview', 0)], 2, fair())
    after_cues('pigeons', [('11_return', 0)], 1, pigeons())
    finale()
