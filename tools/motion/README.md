# Movements of people

`game/assets/motion/women.json` (Lera, Nina, the waitress), `men.json` (the tape editor, the old man) and `host.json` are made from the Universal Animation Library (Standard) by Quaternius,
license CC0: https://quaternius.com/packs/universalanimationlibrary.html

To make it again, download the library, take `Godot/AnimationLibrary_Godot_Standard.glb` from it and run
in this folder (needs `numpy`):

```bash
python3 bake.py AnimationLibrary_Godot_Standard.glb ../../game/assets/motion
```

- `clips.py` reads the file, `bake.py` fits the movements to our bodies: closer hands, a straight back,
  lower steps, a slow shift of the weight while standing.
- In the game `scripts/motion.gd` gives a moment of a movement and `scripts/person.gd` puts the body into it.
  The file is chosen in the scene of the person, property `movements`.
  A hand that holds a cup or a newspaper leaves the movement and stays exactly at the thing.
- `BODIES` at the top of `bake.py` has the sizes of the skeletons from `tools/blender/studio/cast.py`.
