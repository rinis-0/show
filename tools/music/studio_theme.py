"""Compose the background music of the studio: a slow, hopeless loop for a worn out piano,
strings and an empty room. Everything is synthesized, there are no samples.
Needs numpy and soundfile. Usage: python studio_theme.py ../../game/assets/music/studio_theme.ogg

The whole piece is built on a ring: notes, echo and tape wobble that run past the end
continue at the beginning, so the loop has no seam."""
import sys
import numpy as np
import soundfile as sf

RATE = 44100
BAR = 5.0  # seconds, 48 beats per minute
BARS = 32
N = int(RATE * BAR * BARS)
rng = np.random.default_rng(847)

NAMES = {'C': 0, 'C#': 1, 'D': 2, 'Eb': 3, 'E': 4, 'F': 5, 'F#': 6, 'G': 7, 'Ab': 8, 'A': 9, 'Bb': 10, 'B': 11}


def hz(note):
    return 440.0 * 2 ** ((NAMES[note[:-1]] + 12 * int(note[-1]) - 57) / 12)


def add(track, sound, bar, pan=0.0):
    """Put a mono sound on the ring. Pan goes from -1 (left) to 1 (right)."""
    at = (int(bar * BAR * RATE) + np.arange(len(sound))) % N
    for side, gain in enumerate((np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4))):
        np.add.at(track[side], at, sound * gain)


def shape(track, curve):
    """Filter the ring. The curve gets frequencies in Hz and returns gains."""
    f = np.fft.rfftfreq(N, 1 / RATE)
    return np.fft.irfft(np.fft.rfft(track) * curve(f), N)


def low_pass(cut, order=2):
    return lambda f: 1 / np.sqrt(1 + (f / cut) ** (2 * order))


def high_pass(cut, order=2):
    return lambda f: 1 - 1 / np.sqrt(1 + (f / cut) ** (2 * order))


def piano(note, force, length=9.0):
    """An old upright with felt on the hammers: a soft, slightly sour tone."""
    f0 = hz(note)
    t = np.arange(int(length * RATE)) / RATE
    out = np.zeros_like(t)
    for k in range(1, 13):
        f = f0 * k * np.sqrt(1 + 0.0005 * k * k)
        if f > 6000:
            break
        level = np.exp(-(k - 1) * (0.95 - 0.35 * force)) / k ** 0.35
        fall = 0.38 + 0.0011 * f0 + 0.22 * k
        # Two strings that have not been tuned for years.
        for cents in (-3.2, 3.6):
            tone = np.sin(2 * np.pi * f * 2 ** (cents / 1200) * t + rng.uniform(0, 6.28))
            out += level * 0.5 * tone * (0.75 * np.exp(-fall * t) + 0.25 * np.exp(-fall * 0.3 * t))
    # Felt and wood of the hammer.
    thud = np.convolve(rng.normal(size=len(t)), np.ones(90) / 90, 'same') * np.exp(-t * 38)
    out = out + 0.35 * thud
    rise = 1 - np.exp(-t / 0.007)
    tail = np.minimum(1, (length - t) / 0.8)
    return out * rise * tail * force


def strings(note, bars, level):
    """A few tired players: detuned, breathing, never quite together."""
    f0 = hz(note)
    length = bars * BAR + 2.4
    t = np.arange(int(length * RATE)) / RATE
    out = np.zeros((2, len(t)))
    for player in range(5):
        drift = rng.uniform(-9, 9) + 4 * np.sin(2 * np.pi * rng.uniform(0.07, 0.19) * t + rng.uniform(0, 6))
        phase = 2 * np.pi * np.cumsum(f0 * 2 ** (drift / 1200)) / RATE + rng.uniform(0, 6)
        voice = np.zeros_like(t)
        for k in range(1, 15):
            if f0 * k > 3200:
                break
            voice += np.sin(k * phase) / k * np.exp(-f0 * k / 620)
        pan = (player - 2) / 2.6
        breath = 1 + 0.18 * np.sin(2 * np.pi * rng.uniform(0.09, 0.2) * t + rng.uniform(0, 6))
        out[0] += voice * breath * np.cos((pan + 1) * np.pi / 4)
        out[1] += voice * breath * np.sin((pan + 1) * np.pi / 4)
    swell = np.sin(np.minimum(1, t / 2.8) * np.pi / 2) ** 2 * np.sin(np.minimum(1, (length - t) / 2.4) * np.pi / 2) ** 2
    return out * swell * level


def bass(note, bars, level):
    f0 = hz(note)
    length = bars * BAR + 2.0
    t = np.arange(int(length * RATE)) / RATE
    tone = np.sin(2 * np.pi * f0 * t) + 0.35 * np.sin(4 * np.pi * f0 * t) + 0.12 * np.sin(6 * np.pi * f0 * t)
    swell = np.minimum(1, t / 1.6) * np.minimum(1, (length - t) / 2.0)
    return tone * swell * level


def room(track, seconds, dark):
    """The echo of a large empty room, laid over the ring."""
    n = int(seconds * 1.6 * RATE)
    t = np.arange(n) / RATE
    out = np.zeros_like(track)
    for side in range(2):
        tail = np.zeros(N)
        tail[:n] = rng.normal(size=n) * 10 ** (-3 * t / seconds) * np.minimum(1, t / 0.03)
        tail = shape(tail, lambda f: low_pass(dark, 1)(f) * high_pass(130)(f))
        tail /= np.sqrt(np.sum(tail ** 2))
        out[side] = np.fft.irfft(np.fft.rfft(track[side]) * np.fft.rfft(tail), N)
    return out


def worn_tape(track):
    """Slow wobble of the pitch. Whole numbers of waves, so it also closes on the ring."""
    t = np.arange(N) / N
    shift = np.zeros(N)
    for waves, depth in ((23, 42.0), (61, 14.0), (len_waves(0.9), 5.0), (len_waves(6.1), 0.5)):
        shift += depth * np.sin(2 * np.pi * waves * t + rng.uniform(0, 6))
    at = np.arange(N) + shift
    i = np.floor(at).astype(int)
    f = at - i
    return np.stack([side[i % N] * (1 - f) + side[(i + 1) % N] * f for side in track])


def len_waves(per_second):
    return int(round(per_second * N / RATE))


# The bass goes down step by step and never comes home: the last chord only asks again.
#        bass   strings
CHORDS = [
    ('D2', ('A3', 'D4', 'F4')),
    ('C2', ('A3', 'C4', 'F4')),
    ('B1', ('G3', 'D4', 'F4')),
    ('Bb1', ('F3', 'D4', 'A4')),
    ('G1', ('G3', 'Bb3', 'D4')),
    ('Bb1', ('G3', 'Bb3', 'E4')),
    ('A1', ('A3', 'D4', 'E4')),
    ('A1', ('G3', 'C#4', 'E4')),
]

# (bar, note, force). Long gaps are a part of the melody.
OPENING = [
    (0.00, 'D3', .55), (0.25, 'A3', .40), (0.50, 'F4', .62), (0.88, 'E4', .45),
    (1.50, 'A4', .50), (2.00, 'F3', .45), (2.50, 'F4', .55), (2.75, 'D4', .42),
    (3.50, 'A4', .55), (3.88, 'G4', .36), (4.00, 'G3', .45), (4.25, 'F4', .52),
    (4.75, 'D4', .42), (5.50, 'E4', .50), (6.00, 'A3', .50), (6.25, 'D4', .40),
    (6.50, 'E4', .46), (7.25, 'C#4', .44),
]
ANSWER = [
    (8.00, 'D3', .58), (8.25, 'A3', .42), (8.50, 'D5', .60), (8.88, 'C5', .44),
    (9.25, 'A4', .52), (9.75, 'F4', .36), (10.00, 'G3', .48), (10.25, 'D4', .38),
    (10.50, 'B4', .56), (10.88, 'A4', .42), (11.25, 'F4', .48), (12.00, 'G3', .52),
    (12.25, 'Bb3', .38), (12.50, 'Bb4', .58), (12.75, 'A4', .46), (13.00, 'G4', .44),
    (13.50, 'E4', .48), (14.00, 'A3', .52), (14.50, 'F4', .48), (14.75, 'E4', .40),
    (15.50, 'E4', .30),
]
# Bars 16 to 23 are almost empty: single low notes, as if the player forgot the rest.
EMPTY = [
    (16.00, 'D3', .50), (17.50, 'A2', .42), (18.50, 'F4', .34), (20.00, 'G2', .48),
    (21.50, 'E4', .36), (21.88, 'D4', .28), (22.50, 'A2', .44),
]
# The opening comes back with holes in it.
RETURN = [
    (24.00, 'D3', .52), (24.50, 'F4', .58), (24.88, 'E4', .40), (25.50, 'A4', .44),
    (26.50, 'F4', .48), (27.50, 'A4', .46), (27.88, 'G4', .30), (28.25, 'F4', .42),
    (28.75, 'D4', .34), (29.50, 'E4', .38), (30.25, 'D4', .32), (31.00, 'C#4', .28),
]

keys, bow, low = np.zeros((3, 2, N))
for bar, note, force in OPENING + ANSWER + EMPTY + RETURN:
    late = rng.uniform(-0.006, 0.010)  # nobody plays this by the clock
    add(keys, piano(note, force), bar + late, (hz(note) - 260) / 900)

for bar in range(BARS):
    root, chord = CHORDS[bar % 8]
    part = bar // 8
    add(low, bass(root, 1, (0.28, 0.32, 0.30, 0.24)[part]), bar)
    for voice, note in enumerate(chord):
        # The strings come in one by one and are left alone in the empty part.
        level = (0.09, 0.14, 0.10, 0.09)[part] * (1.0, 0.9, 0.7)[voice]
        if part == 0 and bar < 4 and voice > 0:
            level *= 0.4
        sound = strings(note, 1, level)
        at = (int(bar * BAR * RATE) + np.arange(sound.shape[1])) % N
        for side in range(2):
            np.add.at(bow[side], at, sound[side])

keys = np.stack([shape(side, lambda f: low_pass(2800, 1)(f) * high_pass(70)(f)) for side in keys])
bow = np.stack([shape(side, lambda f: low_pass(1100, 1)(f) * high_pass(120)(f)) for side in bow])
mix = keys * 0.95 + bow * 0.34 + low * 0.34
mix = mix + room(keys, 5.5, 1900) * 0.40 + room(bow, 5.5, 900) * 0.22
mix = worn_tape(mix)

# The studio itself: air in the pipes and a very quiet mains hum.
air = np.stack([shape(rng.normal(size=N), lambda f: low_pass(420, 1)(f) * high_pass(60)(f)) for _ in range(2)])
slow = 1 + 0.45 * np.sin(2 * np.pi * 7 * np.arange(N) / N)
mix += air / np.std(air) * 0.0045 * slow
hum = sum(np.sin(2 * np.pi * len_waves(f) * np.arange(N) / N) * a for f, a in ((50, 1.0), (100, .6), (150, .25)))
mix += hum * 0.0022

mix = np.stack([shape(side, high_pass(28)) for side in mix])
mix = np.tanh(mix / np.max(np.abs(mix)) * 1.35)
mix *= 0.7 / np.max(np.abs(mix))
with sf.SoundFile(sys.argv[1], 'w', RATE, 2, format='OGG', subtype='VORBIS', compression_level=0.55) as out:
    # libsndfile breaks on one huge Vorbis write, so go block by block.
    for i in range(0, N, 65536):
        out.write(mix.T[i:i + 65536])
