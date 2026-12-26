"""Synthesize what the player does and hears next to him: steps, a door, paper, a stamp, the murmur of a voice,
and the air of the studio with the water that drips into the bucket.
Needs numpy and soundfile. Usage: python touch_sounds.py ../../game/assets/sounds
studio_room, bucket_drip, phone_ring and tv_hiss are rings: keep loop=true in their import settings."""
import sys
import numpy as np
import soundfile as sf

RATE = 44100
rng = np.random.default_rng(847)


def band(sound, low, high):
    f = np.fft.rfftfreq(len(sound), 1 / RATE)
    return np.fft.irfft(np.fft.rfft(sound) / np.sqrt(1 + (f / high) ** 4) * (1 - 1 / np.sqrt(1 + (f / low) ** 4)), len(sound))


def clock(seconds): return np.arange(int(seconds * RATE)) / RATE


def noise(seconds, low, high):
    a = band(rng.normal(size=int(seconds * RATE)), low, high)
    return a / a.std()


def add(out, at, sound):
    """What rings past the end goes on at the beginning."""
    np.add.at(out, (int(at * RATE) + np.arange(len(sound))) % len(out), sound)


def soft_ends(x, start=.002, end=.02):
    t = np.arange(len(x)) / RATE
    return x * np.clip(t / start, 0, 1) * np.clip((len(x) / RATE - t) / end, 0, 1)


def save(name, sound, loud, kind='wav'):
    """Loud is the loudest moment, from 0 to 1."""
    x = sound / np.abs(sound).max() * loud
    if kind == 'ogg':
        sf.write(f'{sys.argv[1]}/{name}.ogg', x, RATE, format='OGG', subtype='VORBIS')
    else:
        sf.write(f'{sys.argv[1]}/{name}.wav', soft_ends(x), RATE, subtype='PCM_16')


def thump(tone, fade, seconds=.3):
    t = clock(seconds)
    return np.sin(2 * np.pi * tone * t * (1 - .6 * t)) * np.exp(-t / fade)


def rub(seconds, low, high, fade):
    return noise(seconds, low, high) * np.exp(-clock(seconds) / fade)


# Steps: the heel, then the rest of the foot. On the tiles there is a little grit, on the carpet only weight.
for i in range(4):
    hard = np.zeros(int(.32 * RATE)); soft = hard.copy()
    toe = rng.uniform(.075, .10)
    add(hard, 0, thump(rng.uniform(88, 108), .030, .2) * .9 + rub(.2, 350, 1500, .009) * .22)
    add(hard, toe, thump(rng.uniform(120, 145), .018, .2) * .35 + rub(.2, 700, 2600, .022) * .07)
    save(f'step_hard_{i + 1}', band(hard, 55, 2600), rng.uniform(.27, .32))
    add(soft, 0, thump(rng.uniform(66, 80), .034, .2) * .9 + rub(.2, 140, 620, .028) * .16)
    add(soft, toe, thump(rng.uniform(80, 95), .024, .2) * .3 + rub(.2, 180, 800, .040) * .08)
    save(f'step_soft_{i + 1}', band(soft, 45, 900), rng.uniform(.24, .28))

# The door opens: the handle goes down, the latch lets go, a hinge that nobody has oiled for a while.
door = np.zeros(int(.75 * RATE))
add(door, .00, rub(.12, 900, 3200, .008) * .10 + thump(310, .012, .12) * .30)
add(door, .09, rub(.12, 700, 2800, .006) * .14 + thump(190, .020, .12) * .55)
t = clock(.46)
pitch = 250 + 70 * np.sin(2 * np.pi * 1.6 * t) + 22 * np.sin(2 * np.pi * 7.3 * t)
hinge = sum(np.sin(n * 2 * np.pi * np.cumsum(pitch) / RATE) / n for n in range(1, 9)) * (.6 + .4 * np.sin(2 * np.pi * 31 * t))
add(door, .20, band(hinge, 350, 1700) * np.sin(np.pi * t / t[-1]) ** 1.5 * .09)
save('door_open', door, .34)

# And closes behind the back: the leaf meets the frame, the latch falls in.
door = np.zeros(int(.7 * RATE))
add(door, .02, thump(84, .060, .4) + rub(.4, 90, 700, .035) * .20)
add(door, .075, rub(.12, 800, 2600, .006) * .10 + thump(240, .014, .12) * .32)
save('door_close', door, .38)

# A sheet is taken: the paper bends a few times, every bend is a small crackle.
sheet = np.zeros(int(.42 * RATE))
for at, size in ((.00, .7), (.05, 1), (.13, .6), (.21, .35)):
    add(sheet, at, noise(.16, 1300, 5200) * np.sin(np.pi * clock(.16) / .16) ** 2 * size * .16)
for at in rng.uniform(0, .30, 46):
    add(sheet, at, rub(.012, 1800, 6500, .0016) * rng.uniform(.05, .5) * np.exp(-at / .18))
save('paper', band(sheet, 500, 6000), .22)

# The stamp: wood on paper on wood.
save('stamp', thump(112, .035, .3) + thump(230, .016, .3) * .5 + rub(.3, 300, 1700, .012) * .22, .40)

# One syllable behind a wall: a voice without words. The game changes its height for every person.
t = clock(.13)
tone = 118 * (1.04 - .5 * t)
phase = 2 * np.pi * np.cumsum(tone) / RATE
voice = sum(np.sin(n * phase) * (np.exp(-((118 * n - 430) / 190) ** 2) + .35 * np.exp(-((118 * n - 900) / 240) ** 2) + .25 / n) for n in range(1, 12))
save('voice', band(voice, 90, 900) * np.sin(np.pi * np.clip(t / .13, 0, 1)) ** 1.3, .22)

# The air of the studio after the show: ventilation, a transformer, a pipe that cools down,
# somebody moves a chair upstairs, two people talk behind two walls.
L = 46
t = clock(L)
air = noise(L, 70, 420) * .013 * (1 + .18 * np.sin(2 * np.pi * 3 * t / L)) + noise(L, 500, 1700) * .0016
for f, a in ((50, .004), (100, .006), (200, .002)):
    air += np.sin(2 * np.pi * f * t) * a
for at in (5.2, 5.9, 21.3, 33.8, 34.2, 34.9):
    s = clock(.5)
    add(air, at, sum(np.sin(2 * np.pi * f * s) * a for f, a in ((410, 1), (655, .6), (1130, .25))) * np.exp(-s / .06) * rng.uniform(.006, .013))
s = clock(.9)
add(air, 27.0, band(rng.normal(size=len(s)), 90, 380) * (.5 + .5 * np.sin(2 * np.pi * 17 * s)) * np.sin(np.pi * s / .9) * .10)
for start, height, many in ((10.5, 112, 13), (13.4, 190, 9), (15.6, 112, 7), (39.0, 190, 11), (41.4, 112, 8)):
    at = start
    for _ in range(many):
        s = clock(rng.uniform(.10, .17)); f = height * rng.uniform(.88, 1.12)
        word = sum(np.sin(2 * np.pi * f * n * s) / n * np.exp(-((f * n - 420) / 260) ** 2) for n in range(1, 8))
        add(air, at, word * np.sin(np.pi * s / s[-1]) * .016)
        at += rng.uniform(.13, .24)
save('studio_room', band(air, 45, 2200), .20, 'ogg')

# Water from the ceiling falls into the bucket. Now and then two drops at once.
L = 19
drops = np.zeros(L * RATE)
for at in (1.0, 3.9, 6.7, 9.8, 10.05, 13.0, 16.1):
    s = clock(.32); f = rng.uniform(520, 760)
    drop = np.sin(2 * np.pi * (f * s + 900 * s ** 2)) * np.exp(-s / .035) + .4 * np.sin(2 * np.pi * f * 1.9 * s) * np.exp(-s / .018)
    add(drops, at, drop * rng.uniform(.6, 1))
    add(drops, at + .07, drop * .16)
save('bucket_drip', band(drops, 200, 3200), .30, 'ogg')
# A telephone with a dial: three numbers, then the line waits. The receiver goes back with a click.
dial = np.zeros(int(3.9 * RATE))
at = .15
for number in (4, 8, 3):
    add(dial, at, rub(.05 * number, 500, 1900, 1.0)[:int(.05 * number * RATE)] * .05)
    at += .05 * number + .05
    for _ in range(number):
        add(dial, at, rub(.05, 900, 2600, .004) * .16 + thump(420, .006, .05) * .22)
        at += .062
    at += .16
s = clock(.75)
add(dial, 2.95, np.sin(2 * np.pi * 425 * s) * np.clip(s / .02, 0, 1) * np.clip((.75 - s) / .03, 0, 1) * .12)
save('phone_dial', dial, .22)
save('phone_put', thump(260, .014, .2) * .5 + rub(.2, 700, 2600, .006) * .16 + np.roll(thump(190, .018, .2) * .6, int(.05 * RATE)), .30)

# The telephone at home rings: a bell under a plastic cover.
ring = np.zeros(4 * RATE)
s = clock(1.25)
beat = .55 + .45 * np.sign(np.sin(2 * np.pi * 21 * s))
bell = sum(np.sin(2 * np.pi * f * s) * a for f, a in ((1180, 1), (1490, .8), (2360, .25), (3130, .12))) * beat
add(ring, .1, bell * np.clip(s / .008, 0, 1) * np.clip((1.25 - s) / .22, 0, 1))
save('phone_ring', band(ring, 300, 3000), .30, 'ogg')

# A cassette goes into a machine: it slides, the lid gives way, the motor takes it. And it comes out again.
go_in = np.zeros(int(1.1 * RATE))
add(go_in, .0, rub(.22, 500, 2200, .2) * .05 + thump(210, .012, .22) * .2)
add(go_in, .22, rub(.12, 700, 2600, .010) * .16 + thump(150, .026, .12) * .7)
s = clock(.55)
add(go_in, .36, band(rng.normal(size=len(s)), 140, 700) * np.sin(np.pi * s / .55) * .16 + np.sin(2 * np.pi * (64 + 30 * s) * s) * np.sin(np.pi * s / .55) * .14)
add(go_in, .90, thump(120, .030, .2) * .6 + rub(.2, 500, 1800, .012) * .12)
save('tape_in', go_in, .30)
come_out = np.zeros(int(.7 * RATE))
add(come_out, .0, thump(130, .026, .2) * .5 + rub(.2, 500, 1900, .012) * .12)
s = clock(.3)
add(come_out, .10, band(rng.normal(size=len(s)), 140, 700) * np.sin(np.pi * s / .3) * .14)
add(come_out, .42, rub(.2, 600, 2400, .02) * .12 + thump(180, .020, .2) * .5)
save('tape_out', come_out, .28)
# It falls to the bottom of a metal box. By the sound the box is empty.
drop = np.zeros(int(.9 * RATE))
add(drop, .0, rub(.14, 800, 2800, .05) * .07)
s = clock(.6)
add(drop, .16, sum(np.sin(2 * np.pi * f * s) * a * np.exp(-s / d) for f, a, d in ((143, 1, .10), (262, .5, .13), (417, .28, .09), (690, .12, .05))) + np.pad(rub(.1, 500, 2400, .008) * .3, (0, len(s) - int(.1 * RATE))))
add(drop, .29, thump(170, .03, .3) * .3)
save('tape_drop', drop, .34)

# A pencil crosses out a line. A pen signs: three strokes and a dot.
s = clock(.36)
save('pencil', band(rng.normal(size=len(s)), 1500, 5200) * np.sin(np.pi * s / .36) ** .6 * (.75 + .25 * np.sin(2 * np.pi * 47 * s)), .10)
sign = np.zeros(int(1.0 * RATE))
for at, long in ((.0, .26), (.30, .18), (.52, .34)):
    s = clock(long); add(sign, at, band(rng.normal(size=len(s)), 1100, 4200) * np.sin(np.pi * s / long) ** .8)
add(sign, .93, rub(.05, 900, 3000, .008) * 1.4)
save('pen', sign, .09)

# The knob of a machine, and the noise of a TV set without a signal: soft, so that it can be heard for a minute.
save('knob', rub(.05, 900, 3000, .005) * .2 + thump(330, .007, .05) * .3, .14)
hiss = band(rng.normal(size=6 * RATE), 260, 3400)
over = int(.5 * RATE); fade = np.linspace(0, 1, over)
hiss[:over] = hiss[:over] * np.sqrt(fade) + hiss[-over:] * np.sqrt(1 - fade)
save('tv_hiss', hiss[:-over], .20, 'ogg')
print('done')
