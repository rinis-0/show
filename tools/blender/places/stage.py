"""The set of the show, baked on its own: the studio, the vision and the dreams put it where they need it.
Usage: Blender -b --factory-startup --python-exit-code 1 --python stage.py -- ../../../game/assets stage.blend
Zero is on the stage, the hall floor is 14 cm lower.
"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
from stage_parts import *

stage()
with k.named('Proxy'): k.box((0, -HIGH - .01, 3), (16, .02, 16), 'grey', 0); k.box((0, 1.5, -2.35), (9, 5, .05), 'dark', 0)      # the floor and the wall of the hall send a little light back
TUBE = (1, .86, .66)
finish({'set': (3.0, stage_lamps()), 'hall': (3.0, [('AREA', (x, 3.7, z), TUBE, 60, .5) for x, z in ((-2.6, 5.2), (1.6, 4.4), (3.6, 1.6))])}, ground=(-.5, .2, .5, 1.2))
