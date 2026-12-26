# The studio, the office, the newspaper, channel 86, the cable company, the hospital, the lawyer, the study and the dreams

Every place is one script that builds everything: walls, furniture, small things and lamps. There is no model to edit by hand.
Needs Blender 4.5 and the textures from `tools/textures/place_textures.py`.

```bash
blender -b --factory-startup --python-exit-code 1 --python office.py -- ../../../game/assets office.blend
blender -b office.blend --python-exit-code 1 --python ../home/light.py -- ../../../game/assets/office 96
```

The same for `studio.py`, `newspaper.py`, `channel86.py`, `cable.py`, `hospital.py`, `lawyer.py`, `study.py` and `dreams.py`. The light of one place takes about five minutes.
Do not make the textures again while the light is counted: Blender would see a missing picture and paint the walls pink.

- `base.py`: rooms with doors and windows, and the way to Blender. The shapes themselves are in `../home/kit.py`.
- `things.py`: furniture and small things that all places share. Zero is on the floor, the front looks to +z.
- `dreams.py` models almost nothing. It runs the scripts of the flat, the hospital, the office and the control room, takes their shapes, cuts, bends and mirrors them and joins them with doors that can not be there. When one of these places changes, the dreams change with it after the two commands above.
- `colors.json`: plain colors. `prints_<place>.json`: where the pictures are in `prints.png` of the place, written by `place_textures.py`.

The studio is different from the others:

- The cameras, the control desk, the sofa and the curtains are models of the game (`tools/blender/studio`). In `studio.py` they are plain boxes in the part `Proxy`: they throw baked shadows and do not go to the game.
- The hall is 13.5 x 11 m and 4.8 m high. The set of the show (desk, curtain, cameras, `OnAir`) keeps its old place at x 1..6, z -7..-1.6, so all pictures on air stay the same. The rest is around it: the white wall with a lonely chair, the crane, the chairs of the director, the control room of plywood, old scenery behind it.
- `Wear` holds everything that has gone bad with the years: props, the bucket, peeled paint, a fallen mat. The memory of the first year hides it, so it throws no shadows. `Stands` are the lamps of the set, the crane, the microphone and the screens on wheels, the camera on air does not see them.
- The black walls, the boards, the white wall and the ducts are painted by `tools/textures/pavilion_textures.py`.
- People and furniture still get light from the usual lamps of `studio_whitebox.tscn`. On air the baked light is almost off and only the lamps of the set are left, see `scripts/on_air.gd`.

The `.blend` files are temporary, do not commit them.

A place has at most four groups of lamps. They are in `finish()` at the end of its script: the scale of the picture and the lamps.
In the game `scripts/baked_place.gd` adds the pictures of light together. In the scene of the place `groups` says how bright a group is,
`shades` says which materials shine with it, and `lamps` what is on at the beginning.

Import settings: the `.glb` without LODs and with `Force Disable Compression`, `light_*.png` without mipmaps, all other pictures with them.
