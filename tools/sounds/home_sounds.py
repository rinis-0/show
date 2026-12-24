"""Synthesize the sounds of the flat: the room at night, the fridge, the clock, a tap behind the bathroom door,
the morning yard, and the clicks of a switch and of the TV set.
Needs numpy and soundfile. Usage: python home_sounds.py ../../game/assets/sounds
The loops are rings: what rings past the end goes on at the beginning. Keep loop=true in their import settings."""
import sys
import numpy as np
import soundfile as sf

RATE = 44100
rng = np.random.default_rng(1700)


def band(sound, low, high):
    f = np.fft.rfftfreq(len(sound), 1 / RATE)
    return np.fft.irfft(np.fft.rfft(sound) / np.sqrt(1 + (f / high) ** 4) * (1 - 1 / np.sqrt(1 + (f / low) ** 4)), len(sound))


def noise(seconds, low, high):
    a = band(rng.normal(size=int(seconds * RATE)), low, high)
    return a / a.std()


def ring_add(out, at, sound):
    np.add.at(out, (int(at * RATE) + np.arange(len(sound))) % len(out), sound)


def save(name, sound, loud):
    """Loud is the loudest moment, from 0 to 1."""
    sf.write(f'{sys.argv[1]}/{name}.ogg', sound / np.abs(sound).max() * loud, RATE, format='OGG', subtype='VORBIS')


def swell(seconds, at, width):
    t = np.arange(int(seconds * RATE)) / RATE
    away = (t - at + seconds / 2) % seconds - seconds / 2
    return np.exp(-(away / width) ** 2)


def knock(tone, fade, body=.5):
    """A short dull sound of wood or plastic."""
    t = np.arange(int(.25 * RATE)) / RATE
    hit = band(rng.normal(size=len(t)), tone * .5, tone * 2.2)
    return (hit / np.abs(hit).max() + body * np.sin(2 * np.pi * tone * t)) * np.exp(-t / fade) * np.minimum(1, t / .0006)


# The air of the flat: a warm low breath, wind at the window, two far cars, the radiator ticks, the parquet settles once.
# There is no TV set of the neighbours in it, and that is on purpose.
L = 40
air = noise(L, 50, 260) * .010 + noise(L, 200, 1200) * .0022 * (1 + .5 * np.sin(2 * np.pi * np.arange(L * RATE) / RATE / 20))
for at, size, width in ((9, .020, 2.6), (28.5, .014, 3.4)):
    air += noise(L, 70, 420) * size * swell(L, at, width)
for at in (3.2, 3.9, 14.1, 21.7, 22.2, 22.4, 35.0):
    t = np.arange(int(.3 * RATE)) / RATE
    ring_add(air, at, sum(np.sin(2 * np.pi * f * t) * a for f, a in ((1240, 1), (2010, .5), (3350, .25))) * np.exp(-t / .03) * rng.uniform(.003, .007))
ring_add(air, 17.3, band(knock(150, .05), 60, 500) * .03)
save('home', air, .22)

# The fridge: the motor works in the first part and rests in the second.
L = 48
t = np.arange(L * RATE) / RATE
motor = sum(np.sin(2 * np.pi * f * t + f) * a for f, a in ((50, .5), (100, 1), (150, .22), (200, .4), (300, .16), (400, .07)))
motor = motor * (1 + .05 * np.sin(2 * np.pi * 1.5 * t)) + noise(L, 90, 700) * .28
works = np.clip(t / .5, 0, 1) * np.clip((31 - t) / .35, 0, 1)
fridge = motor * works
for i in range(5):                                             # it shakes when it stops
    ring_add(fridge, 31 + i * .11, band(knock(95, .06), 50, 600) * 1.6 * .62 ** i)
for at in (33.1, 34.4, 36.6):                                  # drops inside
    s = np.arange(int(.12 * RATE)) / RATE
    ring_add(fridge, at, np.sin(2 * np.pi * (520 * s + 900 * s ** 2)) * np.exp(-s / .02) * .16)
save('fridge', fridge, .30)

# The clock on the wall: tick and tock are a little different.
L = 8
clock = np.zeros(L * RATE)
for i in range(L):
    s = np.arange(int(.09 * RATE)) / RATE
    f = 2350 if i % 2 else 2050
    click = (np.sin(2 * np.pi * f * s) * .6 + np.sin(2 * np.pi * f * 1.63 * s) * .3) * np.exp(-s / .0045) + band(rng.normal(size=len(s)), 700, 5200) * np.exp(-s / .0025) * .35 + np.sin(2 * np.pi * 310 * s) * np.exp(-s / .014) * .22
    ring_add(clock, i + .002 * (i % 2), click * rng.uniform(.93, 1))
save('clock', clock, .30)

# The tap in the bathroom, heard through the door.
L = 17
drip = np.zeros(L * RATE)
for at in (.6, 3.4, 6.3, 9.0, 11.9, 14.7):
    s = np.arange(int(.35 * RATE)) / RATE
    f = rng.uniform(720, 860)
    ring_add(drip, at + rng.uniform(-.1, .1), np.sin(2 * np.pi * (f * s + 1300 * s ** 2)) * np.exp(-s / .030) + .25 * np.sin(2 * np.pi * 300 * s) * np.exp(-s / .07))
save('drip', band(drip, 150, 1500), .30)

# The morning yard behind the glass: air, sparrows, a tram far away, somebody sweeps leaves.
L = 32
yard = noise(L, 80, 700) * .010 + noise(L, 90, 340) * .024 * swell(L, 20, 3.2)
for _ in range(34):
    at, near = rng.uniform(0, L), rng.uniform(.2, 1) ** 2
    for k in range(rng.integers(1, 5)):
        s = np.arange(int(rng.uniform(.04, .09) * RATE)) / RATE
        f = rng.uniform(3300, 4700)
        ring_add(yard, at + k * rng.uniform(.10, .17), np.sin(2 * np.pi * (f * s + rng.uniform(-9000, 9000) * s ** 2)) * np.sin(np.pi * s / s[-1]) ** 2 * near * .012)
for at in np.arange(6, 14, .92):
    s = np.arange(int(.5 * RATE)) / RATE
    ring_add(yard, at + rng.uniform(-.05, .05), band(rng.normal(size=len(s)), 1500, 5000) * np.sin(np.pi * s / .5) ** 2 * .008)
save('yard_morning', band(yard, 60, 5200), .20)

# A switch on the wall: two small knocks. The TV set: a button, then the glass crackles.
press = np.concatenate([knock(1150, .006, .3), np.zeros(int(.1 * RATE))])
press[int(.028 * RATE):int(.028 * RATE) + int(.25 * RATE)] += knock(760, .010, .5) * .8
save('switch', press, .45)
t = np.arange(int(.9 * RATE)) / RATE
tv = np.zeros(len(t)); tv[:int(.25 * RATE)] += knock(420, .018, .8)
tv += band(rng.normal(size=len(t)), 1800, 9000) * np.exp(-np.abs(t - .10) / .10) * .16 * (t > .03)
tv += np.sin(2 * np.pi * 61 * t) * np.exp(-t / .16) * .5 * (t > .02)
save('tv_button', tv * np.clip((.9 - t) / .1, 0, 1), .45)
# The bed: springs and a blanket.
t = np.arange(int(1.6 * RATE)) / RATE
bed = band(rng.normal(size=len(t)), 300, 2600) * (np.exp(-((t - .5) / .22) ** 2) + .6 * np.exp(-((t - 1.05) / .16) ** 2)) * .25
for at, f in ((.18, 210), (.27, 260), (.62, 190)):
    i = int(at * RATE); s = t[:len(t) - i]
    bed[i:] += np.sin(2 * np.pi * (f * s - 40 * s ** 2)) * np.exp(-s / .09) * .22
save('bed', bed, .35)
print('done')
