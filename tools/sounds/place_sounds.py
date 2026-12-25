"""Synthesize the air of the office, the control room, the cable company, the hospital and the dreams.
Every place has one sound of its own: a telephone nobody answers, a tape that runs, fans, a trolley far away.
Needs numpy and soundfile. Usage: python place_sounds.py ../../game/assets/sounds
All of them are rings: what rings past the end goes on at the beginning. Keep loop=true in their import settings."""
import sys
import numpy as np
import soundfile as sf

RATE = 44100
rng = np.random.default_rng(8686)


def band(sound, low, high):
    f = np.fft.rfftfreq(len(sound), 1 / RATE)
    return np.fft.irfft(np.fft.rfft(sound) / np.sqrt(1 + (f / high) ** 4) * (1 - 1 / np.sqrt(1 + (f / low) ** 4)), len(sound))


def noise(seconds, low, high):
    a = band(rng.normal(size=int(seconds * RATE)), low, high)
    return a / a.std()


def ring_add(out, at, sound):
    np.add.at(out, (int(at * RATE) + np.arange(len(sound))) % len(out), sound)


def save(name, sound, loud):
    sf.write(f'{sys.argv[1]}/{name}.ogg', sound / np.abs(sound).max() * loud, RATE, format='OGG', subtype='VORBIS')


def clock(seconds): return np.arange(int(seconds * RATE)) / RATE


def swell(seconds, at, width):
    away = (clock(seconds) - at + seconds / 2) % seconds - seconds / 2
    return np.exp(-(away / width) ** 2)


def hum(seconds, notes, drift=.04):
    """Whole numbers of waves fit into the ring, so it has no seam."""
    t = clock(seconds)
    return sum(np.sin(2 * np.pi * round(f * seconds) / seconds * t + f) * a for f, a in notes) * (1 + drift * np.sin(2 * np.pi * 3 * t / seconds))


def click(tone, fade, loud):
    t = clock(.12)
    return (band(rng.normal(size=len(t)), tone * .5, tone * 2) * .4 + np.sin(2 * np.pi * tone * t)) * np.exp(-t / fade) * loud


# The office: lamps, cars behind the blinds, somebody types two rooms away.
L = 36
air = noise(L, 60, 300) * .010 + hum(L, ((100, .010), (200, .006), (300, .0022))) + noise(L, 70, 420) * .018 * swell(L, 11, 3) + noise(L, 70, 420) * .013 * swell(L, 27, 4)
for start in (4.0, 15.5, 22.0):
    at = start
    for _ in range(rng.integers(9, 20)):
        at += rng.choice((.11, .14, .19, .42), p=(.4, .3, .2, .1)) * rng.uniform(.9, 1.15)
        ring_add(air, at, click(rng.uniform(1300, 1900), .006, rng.uniform(.004, .008)))
save('office', band(air, 50, 3800), .16)

# A telephone behind a closed door. It rings four times and gives up.
L = 31
phone = np.zeros(L * RATE)
for i in range(4):
    t = clock(1.1)
    bell = sum(np.sin(2 * np.pi * f * t) * a for f, a in ((1330, 1), (1710, .8), (2660, .3))) * (.55 + .45 * np.sign(np.sin(2 * np.pi * 22 * t))) * np.clip(t / .01, 0, 1) * np.clip((1.1 - t) / .18, 0, 1)
    ring_add(phone, 3 + i * 3.4, bell)
save('phone_far', band(phone, 200, 1100), .32)

# The control room: cooling, a tape that turns, relays. The picture goes out whatever happens.
L = 30
t = clock(L)
room = noise(L, 90, 900) * .020 + hum(L, ((50, .014), (100, .012), (150, .005), (250, .003))) + noise(L, 1400, 3600) * .0030 * (1 + .6 * np.sin(2 * np.pi * 54 * t / L))
for at in (2.1, 7.4, 7.6, 13.0, 19.2, 19.35, 26.4):
    ring_add(room, at, click(rng.uniform(700, 1200), .010, .035))
save('control_room', band(room, 45, 5200), .20)

# The cable company: many small fans that do not agree with each other.
L = 30
fans = noise(L, 160, 1500) * .030 + noise(L, 60, 240) * .018 + hum(L, ((118, .012), (121, .012), (236, .007), (243, .006), (362, .003)), .10)
for at in np.sort(rng.uniform(0, L, 26)):
    ring_add(fans, at, click(rng.uniform(1700, 2600), .004, rng.uniform(.010, .028)))
save('cable_fans', band(fans, 50, 4200), .22)

# The hospital: a long corridor. A trolley with one bad wheel, a drop, a loudspeaker that says something to somebody.
L = 44
ward = noise(L, 60, 360) * .010 + hum(L, ((100, .007), (200, .004)))
for i in range(15):
    t = clock(.34); f = 880 + 60 * (i % 2)
    ring_add(ward, 8 + i * .62, np.sin(2 * np.pi * (f * t + 130 * t ** 2)) * np.sin(np.pi * t / t[-1]) ** 2 * .010 * np.sin(np.pi * (i + 1) / 16))
    ring_add(ward, 8 + i * .62 + .2, band(rng.normal(size=len(t)), 90, 420) * np.exp(-t / .05) * .030 * np.sin(np.pi * (i + 1) / 16))
for at, tone in ((24.0, 160), (24.24, 190), (24.45, 150), (24.8, 175), (25.0, 165), (25.35, 140), (25.6, 150), (26.1, 130)):
    t = clock(.21); voice = sum(np.sin(2 * np.pi * tone * n * t + n) / n * np.exp(-((tone * n - rng.choice((520, 700, 430))) / 260) ** 2) for n in range(1, 12)); ring_add(ward, at, voice * np.sin(np.pi * t / t[-1]) * .05)
for at in (2.0, 5.5, 33.0, 37.6, 41.1):
    t = clock(.3); ring_add(ward, at, np.sin(2 * np.pi * (900 * t + 1500 * t ** 2)) * np.exp(-t / .03) * .016)
echo = ward.copy()
for delay, loud in ((.09, .5), (.21, .36), (.37, .24), (.58, .15)): echo += np.roll(ward, int(delay * RATE)) * loud
save('hospital', band(echo, 50, 2400), .20)

# The dreams: breath under water, and the first bars of something familiar, very slow.
L = 48
t = clock(L)
dream = noise(L, 40, 190) * .030 * (1 + .7 * np.sin(2 * np.pi * 8 * t / L)) + hum(L, ((55, .020), (82.5, .012), (110.4, .008)), .3)
for i, f in enumerate((220, 262, 330, 294, 262, 220, 196, 220)):
    s = clock(7.0); ring_add(dream, i * 6.0, (np.sin(2 * np.pi * f * s + 1.6 * np.sin(2 * np.pi * .7 * s)) + .3 * np.sin(2 * np.pi * f * 2.005 * s)) * np.sin(np.pi * s / 7) ** 2 * .014)
save('dream', band(dream, 35, 1500), .24)
print('done')
