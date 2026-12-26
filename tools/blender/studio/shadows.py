"""The soft shadows of the corners of the whole studio: how open every place of the air is.
Usage: Blender -b --python shadows.py -- room.bin room_shadows.png [workers]
room.bin comes from collect_room.gd. The picture is a stack of floor plans, one for every 10 cm of the height,
the game puts it together into a volume and darkens the surfaces by it. Bake again after moving furniture.
"""
import subprocess, sys
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

LOW, STEP, COUNT = np.array((-4.7, 0.05, -11.2)), .1, (190, 30, 137)  # the same numbers are in room_shadows.gd
REACH, RAYS, COLUMNS = .75, 96, 6                                  # how far a neighbour still makes a shadow


def part(room, index, workers, out):
    """Every worker takes its own slices along x. Godot winds its triangles the other way round, so they are turned."""
    p = np.fromfile(room, np.float32).reshape(-1, 3, 3)[:, ::-1].reshape(-1, 3); tree = BVHTree.FromPolygons(p.tolist(), np.arange(len(p)).reshape(-1, 3).tolist()); a = (np.arange(RAYS) + .5) / RAYS; turn = np.pi * (1 + 5 ** .5) * np.arange(RAYS); y = 1 - 2 * a; r = np.sqrt(1 - y * y)
    rays = [Vector(v) for v in np.stack([r * np.cos(turn), y, r * np.sin(turn)], 1).tolist()]; nx, ny, nz = COUNT; result = np.full((nx, ny, nz), np.nan, np.float32)
    for i in range(index, nx, workers):
        for j in range(ny):
            for k in range(nz):
                at = Vector((LOW + STEP * np.array((i, j, k))).tolist()); light = 0.0; behind = 0
                for ray in rays:
                    _, normal, _, far = tree.ray_cast(at, ray, REACH)
                    if far is None: light += 1
                    else: light += far / REACH; behind += normal.dot(ray) > 0
                if behind < RAYS * .4: result[i, j, k] = light / RAYS    # otherwise the point is inside of a thing
    np.save(out, result)


if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--') + 1:]
    if args[0] == 'part': part(args[1], int(args[2]), int(args[3]), args[4]); sys.exit()
    room, picture, workers = args[0], args[1], int(args[2]) if len(args) > 2 else 6
    files = [f'{room}.{i}.npy' for i in range(workers)]; jobs = [subprocess.Popen([bpy.app.binary_path, '-b', '--factory-startup', '--threads', '1', '--python-exit-code', '1', '--python', __file__, '--', 'part', room, str(i), str(workers), f], stdout=subprocess.DEVNULL, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)) for i, f in enumerate(files)]
    assert not any(j.wait() for j in jobs); a = np.full(COUNT, np.nan, np.float32)
    for f in files: b = np.load(f); a = np.where(np.isnan(a), b, a); Path(f).unlink()
    print('inside of things:', round(float(np.isnan(a).mean()), 2))
    for _ in range(4):                                             # things take the light of the air around them
        q = np.pad(a, 1, constant_values=np.nan); near = np.stack([np.roll(q, s, i)[1:-1, 1:-1, 1:-1] for i in range(3) for s in (-1, 1)]); known = ~np.isnan(near); mean = np.where(known, near, 0).sum(0) / np.maximum(known.sum(0), 1); a = np.where(np.isnan(a) & known.any(0), mean, a)
    a = np.nan_to_num(a, nan=.3); print('open air', a.max(), 'middle', np.median(a)); nx, ny, nz = COUNT; rows = -(-ny // COLUMNS); sheet = np.zeros((rows * nz, COLUMNS * nx), np.float32)
    for j in range(ny): r, c = divmod(j, COLUMNS); sheet[r * nz:(r + 1) * nz, c * nx:(c + 1) * nx] = a[:, j].T
    im = bpy.data.images.new('shadows', sheet.shape[1], sheet.shape[0], alpha=False); im.colorspace_settings.name = 'Non-Color'; px = np.ones((*sheet.shape, 4), np.float32); px[..., :3] = sheet[::-1, :, None]; im.pixels.foreach_set(px.ravel()); im.filepath_raw = picture; im.file_format = 'PNG'; im.save()
