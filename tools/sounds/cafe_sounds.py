"""Synthesize the air of the cafe: a fridge, a kitchen behind the wall and cars behind the window,
and the bell over the door.
Needs numpy and soundfile. Usage: python cafe_sounds.py ../../game/assets/sounds
The loop is a ring: what rings past the end goes on at the beginning."""
import sys
import numpy as np
import soundfile as sf

RATE, SECONDS = 44100, 30
N = RATE * SECONDS
rng = np.random.default_rng(12)
t = np.arange(N) / RATE


def band(sound, low, high):
    f = np.fft.rfftfreq(len(sound), 1 / RATE)
    return np.fft.irfft(np.fft.rfft(sound) / np.sqrt(1 + (f / high) ** 4) * (1 - 1 / np.sqrt(1 + (f / low) ** 4)), len(sound))


def noise(low, high):
    a = band(rng.normal(size=N), low, high)
    return a / a.std()


out = noise(60, 380) * .006 + noise(300, 1800) * .0016
out += sum(np.sin(2 * np.pi * f * t) * a for f, a in ((50, .006), (100, .005), (150, .002), (200, .0015)))
for at, size, width in ((6.5, .03, 1.7), (17.0, .02, 2.2), (25.5, .026, 1.5)):      # cars
    away = (t - at + SECONDS / 2) % SECONDS - SECONDS / 2
    out += noise(90, 700) * size * np.exp(-(away / width) ** 2)
for at in (2.1, 2.35, 9.4, 13.2, 13.5, 13.62, 21.3, 22.9):                          # plates, far away
    n = int(.6 * RATE); s = np.arange(n) / RATE; f = rng.uniform(1900, 3300)
    ring = sum(np.sin(2 * np.pi * f * k * s + k) * a * np.exp(-s * d) for k, a, d in ((1, 1, 13), (1.52, .6, 19), (2.31, .4, 28)))
    np.add.at(out, (int((at + rng.uniform(-.03, .03)) * RATE) + np.arange(n)) % N, ring * rng.uniform(.004, .009))
sf.write(f'{sys.argv[1]}/cafe.ogg', out * 3.2, RATE, format='OGG', subtype='VORBIS')
print('peak %.2f' % np.abs(out * 3.2).max())

# The bell: a small loose one, it swings a few times.
bell = np.zeros(int(2.2 * RATE))
for at, force in ((0, 1), (.13, .55), (.29, .7), (.47, .35), (.70, .22)):
    s = np.arange(len(bell) - int(at * RATE)) / RATE
    bell[int(at * RATE):] += force * sum(a * np.sin(2 * np.pi * f * s) * np.exp(-s * d) for f, a, d in ((2130, 1, 5), (3390, .7, 7), (5270, .5, 11), (6810, .25, 16)))
sf.write(f'{sys.argv[1]}/bell.ogg', bell / np.abs(bell).max() * .3 * np.minimum(1, np.arange(len(bell))[::-1] / 4000), RATE, format='OGG', subtype='VORBIS')
