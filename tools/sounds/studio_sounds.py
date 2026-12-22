"""Make the canned sounds of the show (hum, applause and laughter) and the tea that is poured after it.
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



def pour(seconds=2.0):
    """Water into a cup: bubbles, every next one a little higher while the cup fills."""
    n = int(seconds * RATE); t = np.arange(n) / RATE; out = band(rng.normal(0, 1, n), 700, 5200) * .22 * (1 + .3 * np.interp(t, np.linspace(0, seconds, 40), rng.normal(0, 1, 40)))
    at = 0.0
    while at < seconds - .06:
        size = int(rng.uniform(.012, .035) * RATE); b = np.arange(size) / RATE; f = rng.uniform(420, 900) * (1 + .7 * at / seconds)
        i = int(at * RATE); m = min(size, n - i); out[i:i + m] += (np.sin(2 * np.pi * f * b * (1 + b * 6)) * np.exp(-b / .009) * rng.uniform(.2, 1))[:m]; at += rng.exponential(.011)
    return fade(out, .08, .18)


if __name__ == '__main__':
    for name, x, peak in (('hum', hum(), .35), ('applause', applause(), .7), ('laughter', laughter(), .7), ('pour', pour(), .5)):
        x = x / np.abs(x).max() * peak; sf.write(f'{sys.argv[1]}/{name}.ogg', x.astype('float32'), RATE, format='OGG', subtype='VORBIS')
        print(name, round(len(x) / RATE, 1), 's, level', round(20 * np.log10(np.sqrt((x ** 2).mean())), 1), 'dB')
