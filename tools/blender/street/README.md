# The street behind the windows of the cafe

The houses, trees, small things and cars are built by one script, there is no model to edit by hand.
Needs Blender 4.5 and the textures from `tools/textures/street_textures.py`. It takes about ten seconds.

```bash
blender -b --factory-startup --python-exit-code 1 --python street.py -- ../../../game/assets/street
```

Add `cars` or `street` at the end to build only them.

- `street.py`: the cars, the trees, the houses and where everything stands. Space is like in `cafe.tscn`, in meters. The shapes are in `../home/kit.py`.
- `cars.json`: the sizes of the four cars. The textures are painted from the same numbers, so after a change run both scripts.
- `colors.json`: plain colors. `prints.json`: where the pictures are in `prints.png`, written by `street_textures.py`.

The sun of the cafe moves, so nothing is baked here except the soft shadow of the corners. It lies in the colors of the mesh.
`night.glb` is everything that is lit after dark, `scripts/evening.gd` shows it.

In the game `scripts/street_model.gd` gives the materials by their names. A new car is one more copy of a car in `cafe.tscn`
with another `paint`. The cars have no brands, keep it so.

The street is on the render layer 10. The lamps of the cafe leave this layer out: a mesh takes no more than eight lamps, and the street needs its own.

Import settings: the `.glb` without LODs and with `Force Disable Compression`, all pictures with mipmaps.
