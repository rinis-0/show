# Studio test frame

Early style test for the PS1 and PS2 hybrid look, the game is pure PS2 now. Placeholder host, not a final character.
Needs Python 3.11 with `bpy==4.5.17`, `pillow`, `numpy`, and the FreeSans font (path is in `textures.py`).

```bash
mkdir -p tex out
python textures.py tex
python face.py tex
python scene.py tex out
python post.py out/raw.png out/frame.png
```

`scene.py` also exports `studio_test.glb` (copy it to `game/assets/studio_test/`).
The light, glow and grain in `preview.png` come from Blender and `post.py`, they are not in the GLB.
