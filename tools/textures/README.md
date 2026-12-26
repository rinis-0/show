# Textures

All textures of the game are painted by these scripts, no photos are used. Needs Python with `numpy` and `pillow`.

```bash
python room_textures.py ../../game/assets/textures
python cafe_textures.py ../../game/assets/textures
python episode_textures.py ../../game/assets/textures
python interface_textures.py ../../game/assets/ui
python home_textures.py ../../game/assets/home ../blender/home/prints.json
python place_textures.py ../../game/assets ../blender/places
python street_textures.py ../../game/assets/street ../blender/street
python pavilion_textures.py ../../game/assets
python stage_textures.py ../../game/assets
python grime.py
python age.py
```

- `surface.py`: shared brushes: wood, cloth, tiles, leaves, scratches, stains, and a pen for signs. Start here for a new texture.
- `age.py`: dirt, spots, streaks and scratches that lie on every place of the game, `grime.py`: what the stress adds. The shader is `assets/shaders/stress.gdshaderinc`.
- Size: 256 for small things, 512 for floors, walls and wood. One tile repeats without a seam.
- After adding a texture turn on `Mipmaps > Generate` in its import settings, otherwise it shimmers from far away.
