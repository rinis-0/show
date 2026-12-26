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
~/Downloads/Godot-4.7/Godot.app/Contents/MacOS/Godot --headless --path ../../../game -s "$PWD/collect_room.gd" -- /tmp/room.bin
/Applications/Blender.app/Contents/MacOS/Blender -b --python shadows.py -- /tmp/room.bin ../../../game/assets/studio/room_shadows.png
```

## Walking actors in Blender 5.3

Open `models/host.blend`, `models/reporter.blend`, `models/nina.blend`,
`models/waitress.blend`, `models/tape_editor.blend` or `models/old_man.blend`. Play frames 0 to 29 to preview the walk. Enable
overlays and select Skeleton in Pose Mode to see the bones. The face meshes
are attached to Head. Keep their UVs and the names of the materials when
replacing the portraits. The texture paths for each actor and the separate
mouth poses live in the matching scene in `game/scenes/`.

Run these commands from the repository root with Blender on PATH.

To export a saved edit, pass just that actor's file. This exports geometry
and skin weights to `game/assets/crew/` and leaves the preview in Blender.

```sh
blender -b tools/blender/studio/models/host.blend --python-exit-code 1 --python tools/blender/studio/cast.py
```

To regenerate the host, the reporter and the waitress from the original torso
and head assets, omit the file. This overwrites manual edits to these models.
Nina, the tape editor and the old man need one more file, see below.

```sh
blender -b --factory-startup --python-exit-code 1 --python tools/blender/studio/cast.py
```

`limbs.py` has the sizes of the sleeves, legs, hands and shoes. The movements come from `tools/motion`.

In Godot, Person puts the bones into a movement. Limb solves the two-bone chains
in character space. Left and Right refer to the picture. End nodes remain
available for props. Check the paper at the desk, the microphone during the
report, the newspaper on the sofa and the wave in the cafe after edits.

## Nina: a ready body with our clothes

The body under the clothes of Nina is not made by us. It is "Body Female - Realistic" by Dan Ulrich from the
Human Base Meshes of Blender Studio, version 1.4.1, license CC0 (author and license are written in the file itself):
https://download.blender.org/demo/asset-bundles/human-base-meshes/

- `ready_body.py` puts the body on our skeleton: arms and legs straight down, fingers together.
- `nina_wear.py` cuts the cardigan, the skirt, the stockings and the shoes along this body and paints
  `game/assets/people/nina_wear_*.png`. The head and the hair are the same as before.

To build her again, unpack the bundle and run in this folder:

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b --python cast.py -- nina path/to/human_base_meshes_bundle.blend
```

## The tape editor and the old man: the same way for men

The body under the clothes of both is "Body Male - Realistic" from the same bundle: Dan Ulrich,
Human Base Meshes of Blender Studio, version 1.4.1, license CC0. The bundle itself is not kept in the repository.

- `ready_body.py` has the sizes of both bodies: `WOMAN` for Nina, `MAN` for the men.
- `man_head.py` turns the head of the body into the head of a person: mesh, hair, glasses, the open mouth.
  `tape_editor_head.py` and `old_man_head.py` have only what is their own: the shape of the face, its painting, the haircut.
- `wear.py` and `paint.py` are the common tools for clothes and painting, Nina uses them too.
  `man_wear.py` has what men share: trousers, the collar of a shirt, the weights of the bones.
- `other_men.py` has what is their own of eight more men on the same bodies: the producer, Sokolov (the guest), the man of channel 86,
  the technician of the cable company, the secretary, the caretaker of the building, the doctor and the lawyer. They are stand-ins until somebody models them properly. The names for `cast.py` are
  `producer`, `sokolov`, `worker86`, `technician`, `secretary`, `caretaker`, `doctor` and `lawyer`.
- `tape_editor_wear.py` has the sweater, `old_man_wear.py` has the suit with lapels, the tie and the badge.

To build one of them again, run in this folder with `tape_editor` or `old_man`. For the old man it writes `models/old_man.blend`,
`game/assets/crew/old_man.glb` and the pictures `game/assets/people/old_man_*.png`, and overwrites the changes made by hand:

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b --disable-autoexec --python cast.py -- old_man path/to/human_base_meshes_bundle.blend
```

The scenes are `game/scenes/tape_editor.tscn` and `game/scenes/old_man.tscn`. Set `at_desk` of the tape editor to true when he sits at a desk with his hands on markers:
the palms lie down and he looks at the monitors.
