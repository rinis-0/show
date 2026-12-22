"""Saves the pictures with 256 colors, like the other textures of the game. Usage: python shrink.py pictures..."""
import sys
from PIL import Image

for path in sys.argv[1:]:
    im = Image.open(path).convert('RGB'); im.quantize(256, Image.Quantize.MEDIANCUT, dither=Image.Dither.FLOYDSTEINBERG).save(path, optimize=True)
