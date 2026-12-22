"""Make the sounds of the buttons: press, release and the soft tick of a slider.
Usage: python interface_sounds.py ../../game/assets/sounds
Needs numpy and soundfile. A press is low and short, like a good switch. A release is lighter and higher.
"""
import sys
import numpy as np
import soundfile as sf

RATE = 44100
rng = np.random.default_rng(12)


def click(tones, contact, seconds=.09):
    """tones: frequency, loudness, seconds until it is gone. contact: the touch itself, loudness and brightness."""
    t = np.arange(int(seconds * RATE)) / RATE
    x = sum(a * np.sin(2 * np.pi * f * t * (1 - .8 * t)) * np.exp(-t / d) for f, a, d in tones)
    noise = np.convolve(rng.normal(0, 1, len(t)), np.hanning(contact[1]) / contact[1] * 2, 'same')
    x += noise * contact[0] * np.exp(-t / .0022)
    return x * np.clip(t / .0008, 0, 1) * np.clip((seconds - t) / .02, 0, 1)


for name, x, peak in (('press', click(((205, 1, .016), (410, .35, .009), (1180, .10, .004)), (.55, 18)), .34),
                      ('release', click(((330, 1, .011), (720, .35, .007), (1900, .08, .003)), (.40, 14)), .17),
                      ('tick', click(((520, 1, .006), (1300, .25, .003)), (.30, 14), .04), .11)):
    sf.write(f'{sys.argv[1]}/ui_{name}.wav', x / np.abs(x).max() * peak, RATE, subtype='PCM_16'); print(name, len(x))
