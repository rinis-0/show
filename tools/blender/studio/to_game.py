"""Puts a model that was changed by hand in Blender back into the game.
Usage: Blender -b models/sofa.blend --python to_game.py -- ../../../game/assets/studio
Writes sofa.glb and the pictures of its materials. The names of objects, materials and animations must stay the same.
"""
import sys; sys.dont_write_bytecode = True
from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
import bpy
from rig import save

folder = Path(sys.argv[sys.argv.index('--') + 1]).resolve(); name = Path(bpy.data.filepath).stem
objects = [o for o in bpy.context.scene.objects if o.type in ('MESH', 'ARMATURE')]
save(folder / f'{name}.glb', objects)
for o in objects:
    for m in o.data.materials if o.type == 'MESH' else ():
        for node in m.node_tree.nodes:
            if node.type == 'TEX_IMAGE' and node.image: node.image.filepath_raw = str(folder / f'{m.name}.png'); node.image.file_format = 'PNG'; node.image.save()
print('saved', name, 'to', folder)
