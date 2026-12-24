# The flat of the host

The whole flat (living room, kitchen, hall, bedroom) is built and lit by scripts, there is no model to edit by hand.
Needs Blender 4.5 and the textures from `tools/textures/home_textures.py`.

```bash
blender -b --factory-startup --python-exit-code 1 --python home.py -- ../../../game/assets home.blend
blender -b home.blend --python-exit-code 1 --python light.py -- ../../../game/assets/home 128
```

- `kit.py`: shapes for any room: soft boxes, cushions, turned things, tubes, cloth, walls with holes, and the map of light.
- `home.py`: where everything is. One function for every thing, in meters, x right, y up, z to the viewer.
- `light.py`: counts the light of every group of lamps in its own picture and writes `home.glb` and `light_*.png`. The number is the quality: 40 for a look, 128 for the game, about ten minutes. Names of groups after it (`lamp,hall`) bake only them.
- `colors.json`: plain colors. `prints.json`: where the pictures are in `prints.png`, written by `home_textures.py`.

`home.blend` is a temporary file, do not commit it.

In the game `scripts/baked_room.gd` adds the pictures of light together, so every lamp can be switched and still gives soft light.
A new group of lamps needs a line in `GROUPS` here, and in `FULL`, `PICTURES` and the shader `baked_room.gdshaderinc`.
Moving furniture means both commands again: the shadows are in the pictures.

Import settings: `home.glb` without LODs and with `Force Disable Compression`, `light_*.png` without mipmaps, all other pictures with them.
