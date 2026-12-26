"""Eight men the host meets: the producer, the guest who knows everything, the man of channel 86, the technician of the
cable company, the secretary of the producers, the caretaker of the building, the doctor and the lawyer.

They are cut from the patterns of the tape editor and the old man. Here is only what is different:
the features of the face, the hair, the colors. To change one of them, change the numbers here and build again:
Blender -b --disable-autoexec --python cast.py -- producer path/to/human_base_meshes_bundle.blend
"""
import importlib.util
from pathlib import Path

import numpy as np

from man_head import spot
from paint import color
from ready_body import ramp

HERE = Path(__file__).resolve().parent


def copy_of(file, **changes):
    """A second copy of a module with other values in it."""
    spec = importlib.util.spec_from_file_location(f'{file}_copy', HERE / f'{file}.py')
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    for name, value in changes.items():
        assert hasattr(m, name), name
        setattr(m, name, value)
    return m


def features(m, *changes):
    """Changes the ready face a little more. A change: the place on the right half, its size, where it moves in meters."""
    ready = m.shape

    def shape(head, q):
        q = ready(head, q)
        side = np.where(q[:, 0] < 0, -1., 1.)
        a = np.stack([np.abs(q[:, 0]), q[:, 1], q[:, 2]], 1)
        move = sum(spot(a, at, size)[:, None] * np.array(by) for at, size, by in changes)
        move[:, 0] *= side
        return q + move
    m.shape = shape


def hair_like(m, other, shift=0.0):
    """The haircut of the other one, in the colors of this one. Shift: how much higher it begins over the forehead."""
    for name in ('strands', 'locks', 'volume'):
        setattr(m, name, getattr(other, name))
    line = other.hairline
    m.hairline = lambda q: line(q) - shift * ramp(q[..., 2], -.08, -.02) * ramp(q[..., 1], .02, .05)


def shaved(q):
    return q[..., 0] * 0, q[..., 0] * 0


def plain(s, y):
    return s * 0, s * 0


# The producer: about fifty, well fed, combed back, shaved twice a day.
producer_head = copy_of('tape_editor_head', SKIN=color(176, 142, 126), HAIR=color(46, 40, 38), GREY=color(112, 108, 106), IRIS=color(74, 80, 88), BEARD=.16)
hair_like(producer_head, copy_of('old_man_head'), -.008)
del producer_head.frame
features(producer_head, ((.052, -.070, -.018), (.024, .030, .030), (.0085, -.002, .002)), ((0, -.128, -.030), (.040, .020, .030), (0, -.005, .005)),
         ((.040, -.040, .006), (.020, .018, .022), (.003, 0, .003)), ((0, -.034, .030), (.013, .014, .016), (0, .003, .001)), ((.030, .020, .012), (.024, .007, .016), (0, -.002, .001)))
producer_wear = copy_of('old_man_wear', NAME='producer', BADGE=0.0, SKIN=color(174, 140, 124), SUIT=color(62, 66, 76), STRIPE=color(74, 78, 90), SHIRT=color(184, 184, 184), TIE=color(52, 62, 92), DOT=color(116, 126, 150))

# The guest: a soft round face, thin hair, a brown jacket for all the topics.
sokolov_head = copy_of('old_man_head', SKIN=color(180, 146, 128), HAIR=color(96, 74, 56), WHITE=color(140, 122, 104), IRIS=color(86, 74, 58), moustache=shaved)
features(sokolov_head, ((.056, -.058, -.012), (.026, .030, .032), (.0125, 0, .005)), ((.044, -.100, -.018), (.020, .020, .026), (.0060, .002, .003)), ((0, -.120, -.020), (.034, .020, .028), (0, -.002, .005)),
         ((0, -.036, .034), (.012, .014, .015), (0, .004, -.002)), ((.014, .015, .012), (.012, .009, .014), (0, .002, 0)))
glasses = copy_of('tape_editor_head', FRAME=color(120, 112, 98))
sokolov_head.frame, sokolov_head.paint_frame = glasses.frame, glasses.paint_frame
sokolov_wear = copy_of('old_man_wear', NAME='sokolov', BADGE=0.0, SKIN=color(178, 144, 126), SUIT=color(104, 82, 58), STRIPE=color(124, 100, 72), SHIRT=color(186, 176, 152), TIE=color(104, 96, 48), DOT=color(150, 138, 84))

# The man of channel 86: the youngest one, works alone in the dark.
worker86_head = copy_of('tape_editor_head', SKIN=color(172, 146, 134), HAIR=color(116, 88, 60), GREY=color(128, 102, 76), IRIS=color(88, 104, 112), BEARD=.26)
del worker86_head.frame
features(worker86_head, ((.050, -.075, -.018), (.022, .030, .030), (-.0035, 0, 0)), ((0, -.012, .014), (.010, .015, .02), (0, 0, -.003)), ((0, -.120, -.010), (.018, .014, .02), (0, -.004, .003)))
worker86_wear = copy_of('tape_editor_wear', NAME='worker86', SKIN=color(170, 144, 130), WOOL=color(52, 74, 70), WOOL_EDGE=color(42, 60, 58), CREAM=color(120, 128, 110), RUST=color(52, 74, 70), SHIRT=color(160, 154, 140), STRIPE=color(120, 104, 84), CORD=color(56, 60, 70))

# The technician: a large grey moustache, a plain blue sweater, tea at half past three in the night.
technician_head = copy_of('old_man_head', SKIN=color(170, 138, 118), HAIR=color(82, 74, 68), WHITE=color(132, 126, 120), IRIS=color(78, 84, 72))
hair_like(technician_head, copy_of('tape_editor_head'), .006)
features(technician_head, ((.054, -.055, -.012), (.022, .024, .028), (.0050, 0, .003)), ((.046, -.095, -.018), (.020, .020, .026), (.0045, 0, .002)), ((0, -.036, .034), (.016, .014, .015), (.002, .002, .002)))
technician_wear = copy_of('tape_editor_wear', NAME='technician', SKIN=color(168, 136, 116), WOOL=color(58, 70, 98), WOOL_EDGE=color(46, 56, 80), SHIRT=color(140, 144, 150), STRIPE=color(84, 92, 116), CORD=color(66, 66, 68), SHOE=color(40, 38, 38), pattern=plain)

# The secretary: young, neat, only passes things on.
secretary_head = copy_of('tape_editor_head', SKIN=color(180, 150, 134), HAIR=color(60, 44, 34), GREY=color(66, 50, 40), IRIS=color(96, 84, 60), BEARD=.05)
hair_like(secretary_head, copy_of('old_man_head'), -.016)
del secretary_head.frame
features(secretary_head, ((.050, -.072, -.016), (.022, .030, .030), (-.0050, .002, 0)), ((0, -.124, -.014), (.020, .016, .022), (0, .003, -.003)), ((0, -.030, .030), (.011, .016, .016), (0, .002, .004)),
         ((.032, .012, .010), (.020, .012, .016), (0, .003, 0)))
secretary_wear = copy_of('old_man_wear', NAME='secretary', BADGE=0.0, SKIN=color(178, 148, 132), SUIT=color(104, 98, 84), STRIPE=color(114, 108, 94), SHIRT=color(190, 184, 170), TIE=color(96, 44, 42), DOT=color(120, 66, 60))

# The caretaker: broad, unshaved, a brown sweater with a hole for a pencil. The only one who wrote about the ceiling.
caretaker_head = copy_of('tape_editor_head', SKIN=color(166, 128, 108), HAIR=color(92, 86, 80), GREY=color(134, 128, 122), IRIS=color(70, 82, 92), BEARD=.95)
del caretaker_head.frame
features(caretaker_head, ((.056, -.064, -.014), (.026, .030, .032), (.0100, 0, .003)), ((.046, -.100, -.018), (.022, .022, .028), (.0070, 0, .002)), ((0, -.036, .034), (.016, .015, .016), (.002, -.002, .005)),
         ((0, -.122, -.012), (.030, .018, .024), (.002, -.004, .002)), ((.030, .022, .012), (.024, .008, .016), (0, -.003, .003)))
caretaker_wear = copy_of('tape_editor_wear', NAME='caretaker', SKIN=color(162, 124, 104), WOOL=color(92, 72, 50), WOOL_EDGE=color(74, 58, 42), SHIRT=color(120, 126, 112), STRIPE=color(84, 92, 80), CORD=color(58, 62, 58), SHOE=color(34, 32, 30), pattern=plain)

# The doctor: thin and tired, a white coat instead of the jacket.
doctor_head = copy_of('old_man_head', SKIN=color(172, 146, 134), HAIR=color(108, 104, 102), WHITE=color(150, 146, 142), IRIS=color(82, 92, 94), moustache=shaved)
doctor_head.frame, doctor_head.paint_frame = glasses.frame, glasses.paint_frame
features(doctor_head, ((.052, -.072, -.014), (.022, .032, .030), (-.0060, 0, -.002)), ((0, -.034, .032), (.011, .018, .016), (0, .001, .004)), ((0, -.124, -.012), (.022, .016, .022), (0, -.004, .001)))
doctor_wear = copy_of('old_man_wear', NAME='doctor', BADGE=1.0, SKIN=color(170, 144, 132), SUIT=color(196, 198, 194), STRIPE=color(190, 193, 190), SHIRT=color(140, 164, 158), TIE=color(66, 84, 88), DOT=color(72, 90, 94))

# The lawyer: about sixty, a long face, a green-grey suit that has seen many cases and promised nothing.
lawyer_head = copy_of('old_man_head', SKIN=color(170, 140, 120), HAIR=color(84, 78, 74), WHITE=color(128, 122, 116), IRIS=color(88, 80, 62), moustache=shaved)
hair_like(lawyer_head, copy_of('tape_editor_head'), .010)
features(lawyer_head, ((0, -.126, -.016), (.034, .022, .028), (0, -.008, .003)), ((.044, -.090, -.018), (.020, .024, .026), (.0040, -.004, 0)), ((0, -.034, .034), (.013, .020, .016), (.001, -.003, .004)),
         ((.030, .020, .012), (.024, .008, .016), (0, .002, .002)))
lawyer_wear = copy_of('old_man_wear', NAME='lawyer', BADGE=0.0, SKIN=color(168, 138, 118), SUIT=color(74, 78, 68), STRIPE=color(88, 92, 80), SHIRT=color(178, 172, 156), TIE=color(84, 72, 48), DOT=color(108, 94, 62))

MEN = {'producer': (producer_wear, producer_head), 'sokolov': (sokolov_wear, sokolov_head), 'worker86': (worker86_wear, worker86_head), 'technician': (technician_wear, technician_head),
       'secretary': (secretary_wear, secretary_head), 'caretaker': (caretaker_wear, caretaker_head), 'doctor': (doctor_wear, doctor_head), 'lawyer': (lawyer_wear, lawyer_head)}
