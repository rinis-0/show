"""The face and the hair of the old man: over seventy, shaved, with a trimmed moustache and white hair combed back."""
import numpy as np

from man_head import along, bell, eyes, in_ear, lips, round_head, spot, wrinkles
from paint import clouds, color, mix, noise
from ready_body import ramp


def shape(head, q):
    """Changes the ready head into this person."""
    q = q.copy()
    side = np.where(q[:, 0] < 0, -1., 1.)
    x, y, z = np.abs(q[:, 0]), q[:, 1], q[:, 2]
    a = np.stack([x, y, z], 1)
    d = np.zeros_like(a)
    face = ramp(z, -.05, -.015)
    # A long narrow face.
    d[:, 1] -= .007 * ramp(-y, .050, .115) * face
    d[:, 0] -= .07 * x * ramp(z, -.10, -.04) * ramp(y, -.14, -.10)
    # Less flesh: hollow temples and cheeks, the bones over them come out.
    d[:, 0] -= .0045 * spot(a, (.066, .018, -.018), (.022, .022, .026))
    d += .0052 * spot(a, (.054, -.060, -.012), (.018, .020, .024))[:, None] * np.array([-.9, 0, -.45])
    d += .0030 * spot(a, (.052, -.028, -.002), (.016, .010, .018))[:, None] * np.array([.7, .1, .6])
    # The skin hangs at the jaw and under the chin.
    d += .0050 * spot(a, (.044, -.104, -.018), (.014, .015, .022))[:, None] * np.array([.55, -.75, .1])
    d += .0060 * spot(a, (0, -.142, -.040), (.014, .024, .024))[:, None] * np.array([0, -.35, .9])
    # A large straight nose with a heavy tip.
    d[:, 0] -= .20 * x * spot(a, (.012, -.038, .012), (.017, .017, .020))
    d += .0046 * spot(a, (0, -.010, .012), (.009, .016, .02))[:, None] * np.array([0, 0, 1.])
    d += .0050 * spot(a, (0, -.036, .034), (.011, .013, .015))[:, None] * np.array([0, -.75, .65])
    d[:, 0] -= .22 * x * spot(a, (.0, -.006, .008), (.014, .018, .016))
    # Thin lips.
    mouth = spot(a, (0, -.0735, .008), (.026, .013, .016))
    d[:, 1] -= .42 * (y + .0735) * mouth
    d[:, 2] -= .0036 * mouth
    d[:, 1] += .0016 * spot(a, (.0265, -.0735, .0), (.009, .008, .014))
    # The moustache.
    d[:, 2] += .0040 * ramp(-y, .049, .056) * ramp(y, -.0725, -.066) * (1 - ramp(x, .020, .034)) * (z > -.01)
    # Heavy lids, bags under the eyes, deep sockets.
    d[:, 1] -= .0026 * spot(a, (.036, .0060, .012), (.013, .0038, .012))
    d[:, 2] += .0020 * spot(a, (.032, -.0135, .008), (.011, .0042, .014))
    d[:, 2] -= .0016 * spot(a, (.030, -.0210, .008), (.013, .0032, .014))
    d[:, 2] -= .0012 * spot(a, (.022, .009, .010), (.010, .006, .014))
    # The brows are a little up in the middle: a lonely man who is glad to be listened to.
    d[:, 1] += .0026 * spot(a, (.014, .015, .012), (.010, .008, .014))
    d[:, 2] += .0022 * spot(a, (.030, .021, .012), (.024, .007, .016))
    d[:, 1] -= .0030 * spot(a, (.042, .016, .010), (.016, .010, .016))
    # From the nose to the corners of the mouth, and from there down.
    fold, t = along(a[:, :2], [(.0185, -.036), (.0275, -.050), (.0350, -.070)])
    d[:, 2] -= .0024 * bell(fold, .0030) * np.sin(np.pi * np.clip(t * .8 + .15, 0, 1)) * (z > -.02)
    d[:, 2] += .0018 * bell(fold, .010) * (x > .02) * (z > -.02)
    # The ears grow for the whole life.
    ear = in_ear(q) * ramp(x, .070, .078)
    d[:, 1] += .16 * (y + .012) * ear
    d[:, 0] += .0030 * ear
    d[:, 0] *= side
    q = q + d
    q[:, 0] -= .0014 * ramp(-y, .01, .05) * face
    q[:, 1] -= .0012 * q[:, 0] / .05 * face * ramp(np.abs(y), .0, .03)
    return q


SKIN = color(168, 142, 128)
HAIR, WHITE = color(116, 113, 110), color(172, 169, 164)
IRIS = color(84, 90, 90)
MOUTH = dict(dark=color(42, 22, 22), teeth=color(168, 154, 134), tongue=color(108, 58, 56))
LIGHT = np.array([-.18, .62, .76])


def hairline(q):
    """Above zero the hair grows: far back over the temples, short and clean at the ears and on the neck."""
    turn = np.degrees(round_head(q))
    edge = np.interp(turn, (0, 10, 22, 34, 48, 58, 66, 71, 80, 86, 96, 108, 115, 126, 180), (.081, .081, .085, .092, .084, .056, .020, -.008, -.012, .006, .016, .008, -.024, -.050, -.060))
    return q[..., 1] - edge + .0020 * noise(q, .011, 31)


def strands(q):
    """Coordinates across and along the hair: from the forehead over the crown to the neck."""
    v = q - np.array([0, .005, -.080])
    ahead = np.array([0, .36, .93])
    ahead = ahead / np.linalg.norm(ahead)
    up = np.array([0, ahead[2], -ahead[1]])
    turn = np.arctan2(v[..., 0], v @ up)
    far = np.arccos(np.clip(v @ ahead / np.maximum(np.linalg.norm(v, axis=-1), 1e-6), -1, 1)) * .095
    return turn, far


def locks(q, wide, seed):
    turn, far = strands(q)
    return noise(np.stack([np.cos(turn) / wide, np.sin(turn) / wide, far / .22], -1), 1.0, seed)


def volume(q, grows):
    """How thick the hair is, and where the comb moves it."""
    turn = np.degrees(round_head(q))
    top = ramp(q[:, 1], .05, .10)
    burns = (1 - ramp(np.abs(turn - 75), 5, 14)) * ramp(-q[:, 1], -.03, -.005)
    thick = .0072 + .0030 * top - .0015 * ramp(-q[:, 1], .02, .06) - .0042 * burns
    # Over the ears it stands off a little.
    thick += .0022 * bell(turn - 100, 26) * bell(q[:, 1] - .035, .025)
    lift = thick * ramp(grows, -.001, .020) ** .75
    lift += (.0012 * locks(q, .15, 41) + .0010 * locks(q, .06, 42)) * ramp(grows, .0, .016) * (1 - .8 * burns)
    front = ramp(q[:, 2], -.045, -.005) * ramp(grows, -.002, .006) * (1 - ramp(grows, .018, .04))
    return lift, front[:, None] * np.array([0, .0015, -.004])


def brow(q):
    """Thick grey brows, longer on the outside."""
    x, y = np.abs(q[..., 0]), q[..., 1] + .0010 * (q[..., 0] > 0)
    d, t = along(np.stack([x, y], -1), [(.0135, .0190), (.023, .0212), (.035, .0205), (.047, .0145), (.0550, .0060)])
    hairs = noise(np.stack([x * .6 + y * .8, y - x * .65, q[..., 2] * 0], -1) / (.0012, .0050, 1), 1.0, 7)
    wide = .0050 * (1 - .40 * t) * (.55 + .45 * ramp(t, 0, .12))
    return ramp(wide * (1 + .60 * hairs) - d, -.0012, .0014) * (.72 + .28 * hairs) * ramp(q[..., 2], -.03, -.01)


def moustache(q):
    """How much of the moustache is in a place. It is trimmed over the lip."""
    x, y = np.abs(q[..., 0]), q[..., 1]
    hairs = noise(np.stack([x * .8 + y * .5, y * .9 - x * .4, q[..., 2] * 0], -1) / (.0010, .0060, 1), 1.0, 8)
    upper = np.interp(x, (0, .004, .012, .024, .034), (-.0545, -.0525, -.0515, -.0580, -.0700))
    lower = np.interp(x, (0, .012, .024, .034), (-.0690, -.0692, -.0715, -.0745))
    k = np.minimum(ramp(upper - y + .0009 * hairs, -.0012, .0016), ramp(y - lower + .0013 * hairs, -.0010, .0012))
    return k * (1 - ramp(x, .030, .035)) * (q[..., 2] > -.012), hairs


def line_of_mouth(x):
    """A polite half of a smile, one corner is higher."""
    return -.0738 + .0012 * (np.abs(x) / .025) ** 2 + .0008 * ramp(-x, .012, .028)


def paint_face(head, at, normal, open_, relief):
    q = at - head.zero
    x, y, z = q[..., 0], q[..., 1], q[..., 2]
    ax, side = np.abs(x), np.where(x < 0, -1., 1.)
    a = np.stack([ax, y, z], -1)
    front = ramp(z, -.05, -.02)
    c = SKIN * (1 + .06 * clouds(q, .030, 1) + .040 * noise(q, .009, 2) + .030 * noise(q, .0035, 3) + .02 * noise(q, .0017, 4))[..., None]
    # Thin skin: red on the cheeks, the nose and the ears, pale on the forehead.
    veins = 1 + .5 * noise(q, .0045, 6)
    red = (.42 * spot(a, (.048, -.032, -.002), (.018, .014, .03)) + .70 * spot(a, (0, -.040, .036), (.015, .013, .02))) * veins + .65 * ramp(ax, .074, .084) * (np.abs(y + .015) < .055)
    c = mix(c, SKIN * (1.00, .77, .74), red * (.75 + .35 * clouds(q, .012, 5)))
    c = mix(c, SKIN * (1.07, 1.07, 1.03), .6 * spot(a, (0, .055, .0), (.045, .030, .05)))
    # The sockets are deep.
    socket = np.clip(spot(a, (.030, -.014, .008), (.018, .0100, .02)) * .85 + .55 * spot(a, (.0185, .001, .008), (.009, .011, .02)) + .45 * spot(a, (.034, .009, .01), (.018, .006, .02)), 0, 1)
    c = mix(c, SKIN * (.70, .58, .59), socket * .66)
    # Hollow cheeks and temples.
    c = mix(c, SKIN * (.80, .72, .70), .50 * spot(a, (.056, -.062, -.012), (.014, .022, .03)) + .35 * spot(a, (.068, .020, -.02), (.014, .020, .03)))
    lines = [([(.0185, -.037), (.0270, -.050), (.0345, -.067), (.0365, -.080)], .0019, .66), ([(.0355, -.082), (.0385, -.094), (.0375, -.106)], .0016, .42),
             ([(.0215, -.0130), (.031, -.0185), (.043, -.0150)], .0012, .50), ([(.0175, -.018), (.026, -.027), (.038, -.030)], .0013, .34), ([(.034, -.0245), (.045, -.0265), (.054, -.020)], .0010, .22),
             ([(.0525, -.002), (.0640, -.0105)], .0010, .48), ([(.0530, .0015), (.0660, -.0010)], .0010, .50), ([(.0520, .0055), (.0650, .0090)], .0010, .42), ([(.0520, -.0060), (.0600, -.0170)], .0009, .32),
             ([(.0050, .012), (.0058, .024)], .0011, .20), ([(0, .0375), (.020, .0415), (.044, .0365)], .0013, .46), ([(0, .0475), (.022, .0520), (.046, .0470)], .0013, .44), ([(0, .0580), (.022, .0620), (.042, .0575)], .0013, .36), ([(.004, .0680), (.020, .0710), (.032, .0685)], .0011, .22),
             ([(.050, -.050), (.0545, -.070), (.052, -.088)], .0013, .24), ([(.061, -.045), (.064, -.066), (.060, -.086)], .0012, .18), ([(.004, -.120), (.012, -.142), (.018, -.170)], .0022, .30), ([(0, -.1010), (.010, -.0990), (.017, -.1035)], .0012, .22)]
    c = wrinkles(c, q, lines, front, SKIN)
    # Spots of age: on the forehead, the temples and the bald corners.
    old = ramp(noise(q, .0085, 21), .50, .74) * ramp(noise(q, .030, 22), -.25, .35) * np.clip(ramp(y, .02, .05) + ramp(ax, .050, .066), 0, 1)
    c = mix(c, SKIN * (.70, .57, .48), old * .42)
    # Shaved this morning: only a cold tone is left.
    jaw = np.interp(z, (-.070, -.045, -.015, .01), (-.020, -.040, -.060, -.066))
    c = mix(c, SKIN * (.88, .90, .93), ramp(jaw - y, -.006, .014) * ramp(z, -.095, -.060) * (1 - ramp(-y, .125, .165)) * .42)
    c, mouth = lips(c, q, line_of_mouth, SKIN)
    glow = np.clip(normal @ (LIGHT / np.linalg.norm(LIGHT)), -.4, 1)
    shade = .50 + .30 * np.clip(open_ * 1.1, 0, 1) + .30 * glow + .22 * relief
    c = c * shade[..., None]
    c = mix(c, c * (1.10, .93, .88), .6 * ramp(-shade, -.92, -.62))
    c = c + 13 * (spot(a, (.0, -.031, .042), (.006, .009, .014)) + .6 * spot(a, (.0, -.083, .014), (.010, .0028, .02)) + .9 * spot(a, (.014, .060, .0), (.022, .014, .03)))[..., None]
    c = mix(c, color(58, 28, 25), bell(y - mouth, .0011) * ramp(.0285 - ax, 0, .0035) * ramp(z, -.006, .0) * .90)
    hair, hairs = moustache(q)
    c = mix(c, mix(HAIR, WHITE, .45 + .40 * hairs) * (.62 + .30 * np.clip(open_, 0, 1) + .25 * relief + .10 * hairs)[..., None], hair * .94)
    c = mix(c, mix(HAIR, WHITE, .30) * .86, brow(q) * .86)
    grows = hairline(q)
    roots = ramp(grows + .009 * locks(q, .018, 51) - .003, -.006, .010) * (1 - 1.0 * (ax > .0745) * (y < .018) * (z < -.055) * (z > -.115))
    c = mix(c, paint_strands(q) * .74, roots * .88)
    return eyes(head, c, q, side, IRIS)


def paint_strands(q):
    fine = .60 * locks(q, .009, 21) + .45 * locks(q, .022, 22) + .30 * locks(q, .06, 23) + .22 * locks(q, .16, 26)
    # Darker behind, white in front and at the temples.
    turn = np.degrees(round_head(q))
    white = .80 - .38 * ramp(turn, 95, 150) + .30 * locks(q, .012, 24)
    return mix(HAIR * (1 + .34 * fine)[..., None], WHITE * (1 + .20 * fine)[..., None], np.clip(white, 0, 1))


def paint_hair(head, at, normal, open_, relief):
    q = at - head.zero
    c = paint_strands(q)
    glow = np.clip(normal @ (LIGHT / np.linalg.norm(LIGHT)), -.3, 1)
    c = c * (.42 + .32 * np.clip(open_ * 1.1, 0, 1) + .30 * glow + .42 * relief)[..., None]
    # On the top the skin is seen between the strands.
    thin = ramp(q[..., 1], .075, .11) * ramp(locks(q, .035, 27), .10, .60) * ramp(q[..., 2], -.15, -.06)
    c = mix(c, SKIN * .86, thin * .34)
    return c * (.80 + .20 * ramp(hairline(q), .0, .018))[..., None]
