# The studio, the office, the newspaper, channel 86, the cable company, the hospital, the lawyer, the study and the dreams

Every place is one script that builds everything: walls, furniture, small things and lamps. There is no model to edit by hand.
Needs Blender 4.5 and the textures from `tools/textures/place_textures.py`.

```bash
blender -b --factory-startup --python-exit-code 1 --python office.py -- ../../../game/assets office.blend
blender -b office.blend --python-exit-code 1 --python ../home/light.py -- ../../../game/assets/office 96
```

The same for `studio.py`, `stage.py`, `newspaper.py`, `channel86.py`, `cable.py`, `hospital.py`, `lawyer.py`, `study.py` and `dreams.py`. The light of one place takes about five minutes.
Do not make the textures again while the light is counted: Blender would see a missing picture and paint the walls pink.

- `base.py`: rooms with doors and windows, and the way to Blender. The shapes themselves are in `../home/kit.py`.
- `things.py`: furniture and small things that all places share. Zero is on the floor, the front looks to +z.
- `dreams.py` models almost nothing. It runs the scripts of the flat, the hospital, the office and the control room, takes their shapes, cuts, bends and mirrors them and joins them with doors that can not be there. When one of these places changes, the dreams change with it after the two commands above.
- `colors.json`: plain colors. `prints_<place>.json`: where the pictures are in `prints.png` of the place, written by `place_textures.py`.

The studio is different from the others:

- The round stage (carpet, desk, armchair, panels with lamps, red curtain) is a place of its own: `stage.py` bakes it to `assets/stage`, and `scenes/curtain_set.tscn` puts it into the studio, the vision and the last dream. Its shapes are in `stage_parts.py`, `studio.py` uses them again to throw shadows. After a change bake both.
- The camera on a tripod, the control desk and the sofa are models of the game (`tools/blender/studio`). In `studio.py` they are plain boxes in the part `Proxy`, together with the stage: they throw baked shadows and do not go to the game.
- The hall is 13.5 x 11 m and 4.8 m high. The stage stands at (3.3, 0.14, -9). Everything of the show is measured from it: `OnAir` and `Intro` in `act1_studio_air.tscn` are moved as whole nodes, the numbers in `on_air.gd` stay the same.
- The hall is old, but somebody looks after it: even painted walls, a clean floor, few pipes and cables. The only water is over the bucket. The game draws it (`scripts/leak.gd`, `assets/shaders/leak.gdshader`), because it grows with the days of the story. Do not add other stains, or this one stops meaning anything.
- `Wear` holds what has gone bad with the years: the bucket, a prop in the corridor, fallen ceiling tiles. The memory of the first year hides it, so it throws no shadows, and the leak hides with it. `Ruin` is the paint that has come off, only the dream about the old studio shows it (`is_ruined` in `dream_studio.gd`). `Stands` are the big camera and the two folding chairs, the camera on air does not see them.
- The textures are painted by `tools/textures/stage_textures.py` and `pavilion_textures.py`.
- People and furniture still get light from the usual lamps of `studio_whitebox.tscn`. On air the baked light of the hall is almost off and only the lamps of the stage are left, see `scripts/on_air.gd`.

The `.blend` files are temporary, do not commit them.

A place has at most four groups of lamps. They are in `finish()` at the end of its script: the scale of the picture and the lamps.
In the game `scripts/baked_place.gd` adds the pictures of light together. In the scene of the place `groups` says how bright a group is,
`shades` says which materials shine with it, and `lamps` what is on at the beginning.

Import settings: the `.glb` without LODs and with `Force Disable Compression`, `light_*.png` without mipmaps, all other pictures with them.

## How old a place looks

Every place is dirty, faded and dark in the corners before any stress. The shader adds it, so the textures themselves stay clean:
`assets/shaders/stress.gdshaderinc` puts dirt on the walls and floors, `assets/shaders/retro_screen.gdshader` takes the colors away.
The node `Gloom` says how much of it a place gets, from 0 to 1: `mood` takes the colors and the light, `dirt` puts clouds, spots and streaks on the walls and the floor.
The studio has `mood` 0.5, because its red and its lamps have to stay warm, a warm `cast` in its screen material, and `dirt` 0.2: it is cleaned. Its `story_damage` is 0: the story takes light and colors there, but the only water it brings is the leak.
