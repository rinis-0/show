"""Make the canned sounds of the show: hum, applause, laughter and the news sting.
Usage: python studio_sounds.py ../../game/assets/sounds
Needs numpy and soundfile. Everything is synthesized, no samples are used.
"""
import sys
import numpy as np
import soundfile as sf

RATE = 32000
rng = np.random.default_rng(86)


def band(x, low, high, soft=.3):
    """Keep the frequencies between low and high. The result can be looped."""
    f = np.fft.rfftfreq(len(x), 1 / RATE); w = 1 / (1 + np.exp(-np.log2(np.maximum(f, 1) / low) / soft * 3)) / (1 + np.exp(np.log2(np.maximum(f, 1) / high) / soft * 3))
    return np.fft.irfft(np.fft.rfft(x) * w, len(x))


def tape(x):
    """An old tape: narrow band, soft clipping, a little hiss."""
    x = band(x, 180, 4800); x = np.tanh(x / np.abs(x).max() * 1.7)
    return x + band(rng.normal(0, 1, len(x)), 2000, 6000) * .004


def fade(x, start, end):
    n = len(x); t = np.arange(n) / RATE
    return x * np.clip(t / start, 0, 1) ** 1.5 * np.clip((n / RATE - t) / end, 0, 1) ** 1.5


def hum(seconds=8):
    t = np.arange(seconds * RATE) / RATE
    x = sum(a * np.sin(2 * np.pi * f * t + p) for f, a, p in ((50, .5, 0), (100, 1, 1), (150, .3, 2), (200, .35, .5), (300, .16, 1), (400, .07, 3)))
    x *= 1 + .06 * np.sin(2 * np.pi * t / 4)
    return x * .1 + band(rng.normal(0, 1, len(t)), 120, 900) * .25


def applause(seconds=9, people=55):
    n = int(seconds * RATE); out = np.zeros(n)
    for _ in range(people):
        tone = rng.uniform(900, 2300); size = int(.045 * RATE); near = rng.uniform(.25, 1) ** 2
        clap = band(rng.normal(0, 1, size * 4), tone * .6, tone * 1.7)[:size] * np.exp(-np.arange(size) / RATE / rng.uniform(.004, .010))
        pace = 1 / rng.uniform(3.4, 5.4); at = rng.uniform(0, .5)
        while at < seconds - .1:
            i = int(at * RATE); m = min(size, n - i); out[i:i + m] += clap[:m] * near * rng.uniform(.6, 1); at += pace * rng.uniform(.88, 1.12)
    room = np.exp(-np.arange(int(.35 * RATE)) / RATE / .09) * rng.normal(0, 1, int(.35 * RATE)); room[0] = 9
    size = len(out) + len(room); wet = np.fft.irfft(np.fft.rfft(out, size) * np.fft.rfft(room, size), size)[:n]
    return fade(tape(wet), .5, 2.5)


def laughter(seconds=5.5, people=26):
    n = int(seconds * RATE); out = np.zeros(n)
    for _ in range(people):
        woman = rng.random() < .5; pitch = rng.uniform(230, 340) if woman else rng.uniform(115, 190); k = 1.15 if woman else 1.0
        near = rng.uniform(.2, 1) ** 1.5; at = rng.uniform(0, 1.1); pace = rng.uniform(.15, .22); stop = rng.uniform(2.2, seconds - .5); first = at
        vowel = [(f * k * rng.uniform(.93, 1.07), w, a) for f, w, a in ((760, 110, 1), (1250, 130, .6), (2650, 200, .25), (3500, 260, .1))]
        while at < stop:
            tired = (at - first) / stop; size = int(pace * .72 * RATE); t = np.arange(size) / RATE
            tone = pitch * (1.12 - .3 * tired) * (1.05 - .22 * t / t[-1]) * (1 + rng.normal(0, .02))
            phase = np.cumsum(tone) / RATE; sound = np.zeros(size)
            for h in range(1, 24):   # a voice: harmonics shaped by the mouth
                f = h * tone.mean()
                if f > 5000: break
                sound += np.sin(2 * np.pi * h * phase) * sum(a / (1 + ((f - c) / w) ** 2) for c, w, a in vowel) / h ** .35
            breath = band(rng.normal(0, 1, size), 900, 3500) * .5
            shape = np.clip(t / .018, 0, 1) * np.exp(-t / (pace * .33))
            i = int(at * RATE); m = min(size, n - i); out[i:i + m] += ((sound + breath * np.exp(-t / .03)) * shape * near * (1 - .65 * tired) * rng.uniform(.75, 1))[:m]
            at += pace * rng.uniform(.92, 1.1) * (1 + .3 * tired)
            if rng.random() < .07: at += rng.uniform(.2, .45)   # out of breath
    room = np.exp(-np.arange(int(.3 * RATE)) / RATE / .07) * rng.normal(0, 1, int(.3 * RATE)); room[0] = 11
    size = n + len(room); wet = np.fft.irfft(np.fft.rfft(out, size) * np.fft.rfft(room, size), size)[:n]
    return fade(tape(wet), .12, 1.4)


def sting(seconds=4.2):
    """A cheap news sting: a galloping synth, brass chords and a drum."""
    n = int(seconds * RATE); out = np.zeros(n); note = lambda m: 440 * 2 ** ((m - 69) / 12)
    def play(m, at, long, level, bright):
        size = int((long + .25) * RATE); t = np.arange(size) / RATE; x = np.zeros(size)
        for detune in (-.004, .003):
            for h in range(1, 14):
                f = note(m) * h * (1 + detune)
                if f < 7000: x += np.sin(2 * np.pi * f * t + h) / h * np.exp(-h / bright * (1 + t * 2))
        x *= np.clip(t / .012, 0, 1) * np.where(t < long, 1, np.exp(-(t - long) / .06)); i = int(at * RATE); m2 = min(size, n - i); out[i:i + m2] += x[:m2] * level
    beat = .13
    for i in range(12): play((62, 62, 62, 65, 62, 62, 62, 67, 62, 62, 69, 70)[i], i * beat, .08, .22, 5)
    for at, chord in ((0, (50, 57, 62)), (4 * beat, (48, 55, 64)), (8 * beat, (46, 53, 62)), (12 * beat, (50, 57, 62, 66, 74))):
        for m in chord: play(m, at, .4 if at < 1.5 else 1.5, .3, 7)
        size = int(.5 * RATE); t = np.arange(size) / RATE; i = int(at * RATE); m2 = min(size, n - i)
        out[i:i + m2] += (np.sin(2 * np.pi * (62 * t + 14 * (1 - np.exp(-t / .05)) * .3)) * np.exp(-t / .16) * 1.6)[:m2]
    x = band(out, 60, 5200); return fade(np.tanh(x / np.abs(x).max() * 1.5), .004, 1.2)


if __name__ == '__main__':
    for name, x, peak in (('hum', hum(), .35), ('applause', applause(), .7), ('laughter', laughter(), .7), ('news_sting', sting(), .7)):
        x = x / np.abs(x).max() * peak; sf.write(f'{sys.argv[1]}/{name}.ogg', x.astype('float32'), RATE, format='OGG', subtype='VORBIS')
        print(name, round(len(x) / RATE, 1), 's, level', round(20 * np.log10(np.sqrt((x ** 2).mean())), 1), 'dB')
