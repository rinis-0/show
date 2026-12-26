"""The face, the hair and the glasses of the tape editor: about forty, calm, a little tired, not shaved since yesterday."""
import numpy as np

from man_head import along, bell, eyes, lips, round_head, spot, wrinkles
from paint import clouds, color, line, mix, noise
from ready_body import fade, ramp


def shape(head, q):
    """Changes the ready head into this person."""
    q = q.copy()
    side = np.where(q[:, 0] < 0, -1., 1.)
    x, y, z = np.abs(q[:, 0]), q[:, 1], q[:, 2]
    a = np.stack([x, y, z], 1)
    d = np.zeros_like(a)
    face = ramp(z, -.05, -.015)
    # A longer face with a softer jaw.
    d[:, 1] -= .006 * ramp(-y, .050, .115) * face
    d[:, 0] -= .05 * x * ramp(-y, .035, .10) * ramp(z, -.085, -.04) * (y > -.14)
    d += .0040 * spot(a, (.044, -.060, -.020), (.020, .024, .026))[:, None] * np.array([.8, -.3, .6])
    d += .0030 * spot(a, (0, -.123, -.022), (.030, .014, .024))[:, None] * np.array([0, -1, .2])
    # The nose: narrow wings, a long back with a small hump.
    wings = spot(a, (.012, -.038, .012), (.017, .017, .020))
    d[:, 0] -= .30 * x * wings
    d += .0032 * spot(a, (0, -.012, .012), (.009, .013, .02))[:, None] * np.array([0, 0, 1.])
    d += .0030 * spot(a, (0, -.034, .034), (.010, .012, .014))[:, None] * np.array([0, -.8, .6])
    d[:, 0] -= .20 * x * spot(a, (.0, -.006, .008), (.014, .018, .016))
    # Thin lips, a smaller mouth.
    lips = spot(a, (0, -.0735, .008), (.026, .013, .016))
    d[:, 1] -= .34 * (y + .0735) * lips
    d[:, 2] -= .0026 * lips
    d[:, 0] -= .06 * x * lips
    d[:, 1] += .0026 * spot(a, (.0265, -.0735, .0), (.009, .008, .014))
    d[:, 0] += .0008 * spot(a, (.0265, -.0735, .0), (.009, .008, .014))
    # Heavy upper lids, bags and a hollow under them.
    d[:, 1] -= .0014 * spot(a, (.033, .0055, .012), (.013, .0035, .012))
    d[:, 2] += .0014 * spot(a, (.032, -.0125, .008), (.011, .0040, .014))
    d[:, 2] -= .0010 * spot(a, (.030, -.0195, .008), (.012, .0030, .014))
    # The brows hang over the eyes a little, more on the outside.
    d[:, 1] -= .0022 * spot(a, (.040, .016, .010), (.016, .010, .016))
    # From the nose to the corners of the mouth.
    fold, t = along(a[:, :2], [(.0185, -.036), (.0270, -.050), (.0345, -.068)])
    d[:, 2] -= .0014 * bell(fold, .0030) * np.sin(np.pi * np.clip(t * .8 + .15, 0, 1)) * (z > -.02)
    d[:, 2] += .0012 * bell(fold, .010) * (x > .02) * (z > -.02)
    d[:, 0] *= side
    q = q + d
    # Nobody is the same on both sides.
    q[:, 0] += .0012 * ramp(-y, .01, .05) * face
    q[:, 1] += .0010 * q[:, 0] / .05 * face * ramp(np.abs(y), .0, .03)
    return q


SKIN = color(169, 141, 126)
HAIR, GREY = color(60, 48, 41), color(126, 119, 113)
FRAME = color(58, 40, 32)
IRIS = color(88, 92, 74)
# How much of the beard is seen.
BEARD = .56
MOUTH = dict(dark=color(44, 22, 22), teeth=color(178, 164, 146), tongue=color(112, 58, 56))
LIGHT = np.array([-.18, .62, .76])


def hairline(q):
    """Above zero the hair grows. High at the temples, short sideburns, a little long on the neck."""
    turn = np.degrees(round_head(q))
    edge = np.interp(turn, (0, 12, 26, 38, 50, 60, 67, 71, 80, 86, 96, 108, 115, 126, 180), (.064, .065, .078, .083, .066, .040, .010, -.022, -.026, .002, .012, .004, -.034, -.062, -.074))
    return q[..., 1] - edge + .0022 * noise(q, .012, 31)


def strands(q):
    """Coordinates across and along the hair. It grows from a whorl on the crown and is combed to one side."""
    v = q - np.array([.012, .105, -.115])
    axis = np.array([.10, .80, -.59])
    axis = axis / np.linalg.norm(axis)
    right = np.cross(axis, (0, 0, 1.))
    right /= np.linalg.norm(right)
    ahead = np.cross(right, axis)
    a, b, h = v @ right, v @ ahead, v @ axis
    far = np.hypot(a, b) - h * .6
    turn = np.arctan2(a, b) + 4.2 * np.clip(far - .02, 0, .10) * ramp(q[..., 2], -.10, -.01) * ramp(q[..., 1], .035, .085)
    return turn, far


def locks(q, wide, seed):
    turn, far = strands(q)
    u = np.stack([np.cos(turn) / wide, np.sin(turn) / wide, far / .09], -1)
    return noise(u, 1.0, seed)


def volume(q, grows):
    """How thick the hair is, and where the comb moves it."""
    turn = np.degrees(round_head(q))
    top = ramp(q[:, 1], .045, .095)
    burns = (1 - ramp(np.abs(turn - 75), 5, 14)) * ramp(-q[:, 1], -.03, -.005)
    thick = .0065 + .0095 * top - .0015 * ramp(-q[:, 1], .02, .06) - .0040 * burns
    # Combed to one side: higher where the parting is.
    thick += .0035 * top * ramp(q[:, 0], -.05, .03)
    lift = thick * ramp(grows, -.001, .017) ** .7
    lift += (.0026 * locks(q, .17, 41) + .0012 * locks(q, .07, 42)) * ramp(grows, .0, .016) * (1 - .8 * burns)
    front = ramp(q[:, 2], -.035, .0) * ramp(grows, -.002, .006) * (1 - ramp(grows, .018, .04))
    comb = front[:, None] * np.array([-.006, -.006, .003]) * (1 + .7 * locks(q, .12, 43))[:, None]
    return lift, comb


def brow(q):
    """The hairs of the brows: thick inside, thin and lower outside."""
    side = np.where(q[..., 0] < 0, -1., 1.)
    x, y = np.abs(q[..., 0]), q[..., 1] - .0012 * (side > 0)
    d, t = along(np.stack([x, y], -1), [(.0125, .0150), (.022, .0185), (.034, .0200), (.045, .0170), (.0525, .0110)])
    hairs = noise(np.stack([x * .5 + y * .9, y - x * .55, q[..., 2] * 0], -1) / (.0011, .0042, 1), 1.0, 7)
    wide = .0042 * (1 - .55 * t) * (.55 + .45 * ramp(t, 0, .12))
    return ramp(wide * (1 + .45 * hairs) - d, -.0012, .0012) * (.80 + .2 * hairs) * ramp(q[..., 2], -.03, -.01)


def paint_face(head, at, normal, open_, relief):
    q = at - head.zero
    x, y, z = q[..., 0], q[..., 1], q[..., 2]
    ax, side = np.abs(x), np.where(x < 0, -1., 1.)
    a = np.stack([ax, y, z], -1)
    front = ramp(z, -.05, -.02)
    c = SKIN * (1 + .05 * clouds(q, .030, 1) + .035 * noise(q, .009, 2) + .030 * noise(q, .0035, 3) + .02 * noise(q, .0017, 4))[..., None]
    # Red cheeks, nose and ears, a yellow forehead.
    red = .55 * spot(a, (.046, -.036, -.004), (.022, .018, .03)) + .85 * spot(a, (0, -.038, .036), (.016, .014, .02)) + .75 * ramp(ax, .074, .084) * (np.abs(y + .015) < .05)
    c = mix(c, SKIN * (1.02, .80, .76), red * (.75 + .35 * clouds(q, .012, 5)))
    c = mix(c, SKIN * (1.05, 1.04, .98), .6 * spot(a, (0, .045, .0), (.045, .024, .05)))
    # Tired eyes: brown and violet around them.
    socket = np.clip(spot(a, (.030, -.013, .008), (.018, .0095, .02)) * .95 + .75 * spot(a, (.0185, -.002, .008), (.008, .010, .02)) + .45 * spot(a, (.034, .008, .01), (.018, .006, .02)), 0, 1)
    c = mix(c, SKIN * (.70, .58, .60), socket * .72)
    # Lines: from the nose, under the eyes, at the corners of the eyes, on the forehead and between the brows.
    lines = [([(.0185, -.037), (.0262, -.050), (.0335, -.066), (.0345, -.076)], .0017, .50), ([(.0215, -.0125), (.031, -.0175), (.042, -.0145)], .0012, .42), ([(.0175, -.018), (.026, -.026), (.036, -.029)], .0014, .22),
             ([(.0525, -.002), (.0600, -.0075)], .0009, .38), ([(.0530, .002), (.0615, .0010)], .0009, .38), ([(.0520, .0060), (.0600, .0095)], .0009, .28),
             ([(.0045, .009), (.0055, .021)], .0011, .26), ([(0, .0395), (.020, .0425), (.040, .0385)], .0012, .34), ([(0, .0500), (.022, .0535), (.038, .0500)], .0012, .30), ([(.004, .0600), (.022, .0625), (.032, .0600)], .0011, .16)]
    c = wrinkles(c, q, lines, front, SKIN)
    # A mole and a few spots, so the skin is not from a factory.
    for px, py, r, k in ((-.043, -.047, .0011, .6), (.052, .030, .0009, .35), (.025, -.095, .0008, .35), (-.022, .056, .0008, .25)):
        c = mix(c, SKIN * (.45, .34, .30), k * ramp(-np.hypot(x - px, y - py), -r * 1.5, -r * .6) * front)
    # Yesterday's beard: cheeks from the sideburns to the chin, over the lip, down the neck.
    jaw = np.interp(z, (-.070, -.045, -.015, .01), (-.020, -.040, -.060, -.066))
    beard = ramp(jaw - y, -.006, .014) * ramp(z, -.095, -.060) * (1 - ramp(-y, .125, .165))
    lip = ramp(-y, .049, .056) * (1 - ramp(ax, .024, .034)) * ramp(z, -.01, .0) * (y > -.0735)
    beard = np.maximum(beard, lip * .95)
    beard = beard * (1 - .85 * spot(a, (0, -.0735, .01), (.022, .0075, .03))) * (1 - .5 * spot(a, (.013, -.094, .01), (.007, .007, .02)))
    bristle = .62 + .38 * noise(q, .0014, 14) + .22 * noise(q, .0028, 15)
    grey = np.clip(.45 * noise(q, .0012, 16) + .55 * spot(a, (0, -.115, .0), (.022, .016, .03)), 0, 1)
    c = mix(c, mix(color(82, 68, 61), GREY, grey * .6), np.clip(beard * bristle, 0, 1) * BEARD)
    # Lips.
    c, mouth = lips(c, q, line_of_mouth, SKIN)
    # Light and shadow of the skin itself, soft like on an overcast day.
    glow = np.clip(normal @ (LIGHT / np.linalg.norm(LIGHT)), -.4, 1)
    shade = .50 + .30 * np.clip(open_ * 1.1, 0, 1) + .30 * glow + .22 * relief
    c = c * shade[..., None]
    c = mix(c, c * (1.10, .93, .88), .6 * ramp(-shade, -.92, -.62))
    # The nose, the lower lip and the forehead shine a little.
    c = c + 14 * (spot(a, (.0, -.030, .040), (.006, .008, .014)) + .7 * spot(a, (.0, -.083, .014), (.010, .0028, .02)) + .5 * spot(a, (.012, .042, .01), (.020, .012, .03)))[..., None]
    c = mix(c, color(58, 27, 24), bell(y - mouth, .0011) * ramp(.0285 - ax, 0, .0035) * ramp(z, -.006, .0) * .92)
    c = mix(c, HAIR * .72, brow(q) * .88)
    # The first hairs at the edge of the hair, and the scalp under it.
    grows = hairline(q)
    roots = ramp(grows + .010 * locks(q, .018, 51) - .002, -.006, .008) * (1 - 1.0 * (ax > .0745) * (y < .014) * (z < -.055) * (z > -.115))
    c = mix(c, paint_strands(q) * .70, roots * .92)
    return eyes(head, c, q, side, IRIS)


def line_of_mouth(x):
    """The corners go up a little, one of them more: he is a friendly man."""
    return -.0738 + .0014 * (np.abs(x) / .025) ** 2 + .0010 * ramp(x, .012, .028)


def paint_strands(q):
    fine = .60 * locks(q, .009, 21) + .45 * locks(q, .022, 22) + .30 * locks(q, .06, 23) + .22 * locks(q, .16, 26)
    c = HAIR * (1 + .50 * fine)[..., None]
    turn = np.degrees(round_head(q))
    grey = .62 * ramp(turn, 48, 66) * (1 - ramp(turn, 100, 135)) * (1 - ramp(q[..., 1], .02, .075)) + .12
    return mix(c, GREY * (1 + .25 * fine)[..., None], np.clip(grey * (.60 + .8 * locks(q, .008, 24)), 0, 1))


def paint_hair(head, at, normal, open_, relief):
    q = at - head.zero
    c = paint_strands(q)
    glow = np.clip(normal @ (LIGHT / np.linalg.norm(LIGHT)), -.3, 1)
    c = c * (.42 + .34 * np.clip(open_ * 1.1, 0, 1) + .34 * glow + .40 * relief)[..., None]
    # A soft shine across the top.
    shine = np.exp(-((normal[..., 1] - .72) / .16) ** 2) * ramp(normal[..., 2], -.3, .4) * (.5 + .7 * locks(q, .03, 25))
    c = c + 16 * np.clip(shine, 0, 1.2)[..., None] * np.array([1, .9, .78])
    # Thin and dark at the edge.
    return c * (.78 + .22 * ramp(hairline(q), .0, .018))[..., None]


def frame():
    """Large glasses of ten years ago. The lines for rods in man_head.py, from the middle between the eyes."""
    turn = np.linspace(0, 2 * np.pi, 25)[:-1]
    lines = []
    for s in (-1, 1):
        c, h = np.cos(turn), np.sin(turn)
        x = .0265 * np.sign(c) * np.abs(c) ** .72
        y = .0215 * np.sign(h) * np.abs(h) ** .78
        x = x * (1 - .10 * ramp(-y, .0, .02))                     # narrower below
        lines.append((np.stack([s * (.0345 + x), y - .0055, .0265 - .16 * x], 1), .0014, .0015, True))
        lines.append(([(s * .0600, .0065, .0218), (s * .0715, .0060, .012), (s * .0785, .0045, -.040), (s * .0800, .0050, -.078), (s * .0790, -.0090, -.098)], .0011, .0021, False))
    lines.append(([(-.0095, .0045, .0310), (-.004, .0070, .0335), (.004, .0070, .0335), (.0095, .0045, .0310)], .0013, .0015, False))
    return lines


def paint_frame(at):
    """Brown plastic, like a dark honey."""
    c = FRAME * (1 + .30 * clouds(at, .012, 61))[..., None]
    return mix(c, color(104, 68, 44), ramp(noise(at, .007, 62), .15, .8) * .5)
