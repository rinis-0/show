# Studio models from Blender

Vitya, Palych and the furniture of the studio. Made in Blender 4.5 LTS (blender.org, free).

## Change a model by hand
1. Open a file from `models/` in Blender, for example `models/sofa.blend`. The texture is inside, switch the view to Material Preview (key Z).
2. Change the shape or paint the texture, save the file. Keep the names of objects, materials, bones and animations.
   After painting also save the picture in the Image Editor (Image, Save), otherwise it is lost.
3. Put it back into the game from this folder (people live in `game/assets/crew`, things in `game/assets/studio`):

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b models/sofa.blend --python to_game.py -- ../../../game/assets/studio
```

4. Open the project in Godot, it imports the model by itself.

The open mouth and the closed eyes are separate pictures: `game/assets/crew/*_face_open.png`, `_face_wide.png`, `_face_blink.png`.
Paint them too if the face changes.

## Build from the scripts
The scripts make everything from zero and overwrite the changes made by hand. Use one way or the other for a model.

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b --python people.py -- vitya ../../../game/assets/crew models
/Applications/Blender.app/Contents/MacOS/Blender -b --python furniture.py -- sofa ../../../game/assets/studio ../../../game/assets/textures models
python3 shrink.py ../../../game/assets/crew/vitya*.png
```

- `clay.py` shapes, `studio.py` mesh, texture map and baking, `heads.py` faces, `rig.py` skeleton and movements.
- `shrink.py` needs `pillow`: it saves pictures with 256 colors, like the other textures of the game.

## Shadows in the corners
The soft shadows of the whole studio are baked into `game/assets/studio/room_shadows.png`.
Bake them again after moving furniture or walls. Import messages about `room_open` in headless mode are harmless.

```bash
~/Downloads/Godot-4.3/Godot.app/Contents/MacOS/Godot --headless --path ../../../game -s "$PWD/collect_room.gd" -- /tmp/room.bin
/Applications/Blender.app/Contents/MacOS/Blender -b --python shadows.py -- /tmp/room.bin ../../../game/assets/studio/room_shadows.png
```
