"""The sofa, the television camera and the control desk of the studio.
Usage: Blender -b --python furniture.py -- sofa|camera|desk|monitor|chair|shelf|recorders folder_for_the_game folder_with_textures_of_the_game [folder_for_the_blend_file]
Zero is on the floor in the middle of a thing, x right, y up, z to the person who uses it.
"""
import sys; sys.dont_write_bytecode = True
from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
import bpy
import numpy as np
import studio
from clay import Clay, Ball, Bone, Box, Folded, turned, cloud, bell, ramp, mix
from rig import save

rng = np.random.default_rng(5)


def soft_shadow(c, open_, dark=.40): return c * (dark + (1 - dark) * np.clip(open_ * 1.08, 0, 1))[..., None]


def worn(c, p, n, k, metal=(150, 148, 142), much=.55):
    """The paint is rubbed off on the edges, where the surface looks between the axes."""
    edge = ramp(1 - np.abs(n).max(-1), .03, .16) * ramp(cloud(p, .035, 31) + .6 * cloud(p, .006, 32), .05, .75); return mix(c, metal, edge * k * much)


def sofa(pictures):
    """An old sofa: two seats pressed down in the middle, a back, arms, a pillow. 1.7 long, the seat is .42 high."""
    c = Clay(); soft = lambda s, seed, deep=.004: Folded(s, deep, (.13, .09, .11), seed)
    c.add(Box((0, .185, -.02), (.835, .115, .385), .03), .01, 'base')
    for s in (-1, 1): c.add(soft(Box((.352 * s, .345, .055), (.345, .072, .350), .055), 3 + s), .004, 'seat'); c.carve(Ball((.352 * s, .72, .06), (.42, .312, .40)), .05); c.add(soft(Box((.352 * s, .600, -.275), (.345, .205, .105), .075, turned(-9)), 7 + s), .006, 'back')
    c.add(Box((0, .43, -.375), (.835, .36, .048), .035), .01, 'base')
    for s in (-1, 1): c.add(soft(Box((.775 * s, .345, .005), (.075, .235, .405), .055), 11 + s, .003), .008, 'arm'); c.add(Bone((.775 * s, .560, -.36), (.775 * s, .560, .365), .060), .02, 'arm')
    for x in (-.74, .74):
        for z in (-.34, .32): c.add(Bone((x, .0, z), (x, .10, z), .020, .028), .002, 'leg')
    c.add(soft(Ball((.545, .555, -.075), (.215, .195, .085), turned(-28, -14, -8)), 21, .006), .003, 'pillow')
    high = studio.from_clay('sofa_clay', c, .0052); o = studio.light_copy(high, 'Sofa', 2600, halves=False); studio.unwrap(o); at, n, open_, k = studio.survey(o, high, 1024, .022, .30); bpy.data.objects.remove(high)
    names, w = c.nearest(at, 2, .0012); own = {q: w[..., i] for i, q in enumerate(names)}; cloth = studio.Texture(pictures / 'fabric.png').on(at, n, 1.6); wood = studio.Texture(pictures / 'dark_wood.png').on(at, n, 2)
    x, y, z = (at[..., i] for i in range(3)); a = cloth * 1.05; a = mix(a, np.array((150, 104, 84)), ramp(cloud(at, .16, 2), .1, .9) * .25)
    a = mix(a, (168, 124, 100), bell(np.linalg.norm((np.stack([np.abs(x), y, z], -1) - (.352, .41, .12)) / (1.3, .5, 1), axis=-1), .16) * .30 + own['arm'] * bell(y - .62, .03) * ramp(z, .05, .3) * .5)
    seam = np.minimum(np.abs(np.abs(x) - .008) + (z < -.30) * 9 * (y < .3), 1); a = a * (1 - .5 * (own['seat'] + own['back']) * bell(seam, .006))[..., None]; a = a * (1 - .30 * own['seat'] * bell(y - .335, .004) * ramp(z, .30, .38))[..., None]
    stitch = own['seat'] * bell(y - .352, .0022) * ramp(z, .30, .38) * (np.sin(x * 2 * np.pi / .012) > 0); a = mix(a, (190, 150, 122), stitch * .5)
    a = mix(a, (58, 36, 30), own['seat'] * bell(np.linalg.norm((at - (-.18, .42, .24)) / (1, .5, .8), axis=-1), .035) * .30)       # tea was here
    a = mix(a, wood * .8, own['leg']); r = turned(-28, -14, -8); q = (at - np.array((.545, .555, -.075))) @ r; check = np.sin(q[..., 0] * 2 * np.pi / .075) * .5 + np.sin(q[..., 1] * 2 * np.pi / .075) * .5; wool = np.array((186, 160, 112)) * (1 + .10 * np.sin((q[..., 0] + q[..., 1]) * 900) + .06 * cloud(at, .01, 5))[..., None]
    wool = mix(wool, (62, 92, 88), ramp(check, .05, .20)); wool = mix(wool, (140, 58, 42), ramp(check, .62, .75)); a = mix(a, wool, own['pillow'])
    return o, soft_shadow(a, open_) * (1 + .5 * k)[..., None]


def camera(pictures):
    """A studio camera of the eighties on a column with wheels. The lens looks along -z, the operator stands at +z."""
    k = studio.Kit()
    for i in range(3):
        t = np.radians(90 + i * 120); d = np.array((np.cos(t), 0, np.sin(t))); f = turned(0, -np.degrees(t) + 90); k.box('base', d * .165 + (0, .085, 0), (.040, .022, .135), .008, f); k.rod('wheel', d * .275 + f @ (-.018, .040, 0), d * .275 + f @ (.018, .040, 0), .040, None, 14, .006); k.box('base', d * .275 + (0, .084, 0), (.026, .012, .034), .005, f)
    k.rod('base', (0, .06, 0), (0, .20, 0), .070, .058, 16, .008); k.rod('column', (0, .19, 0), (0, .72, 0), .048, None, 16); k.rod('base', (0, .70, 0), (0, .745, 0), .056, None, 16, .006); k.rod('chrome', (0, .74, 0), (0, 1.06, 0), .032, None, 14); k.rod('base', (0, .46, 0), (0, .49, 0), .15, None, 20, .006)
    k.box('base', (0, 1.085, 0), (.058, .030, .070), .008); k.rod('base', (-.075, 1.120, 0), (.075, 1.120, 0), .036, None, 14, .005); k.box('base', (0, 1.156, 0), (.070, .012, .110), .004); k.rod('chrome', (-.092, 1.120, 0), (-.074, 1.120, 0), .020, None, 10, .003)
    k.box('body', (0, 1.300, .015), (.098, .130, .205), .012); k.box('panel', (.099, 1.305, .03), (.005, .085, .130), .003); k.box('panel', (-.099, 1.305, .03), (.005, .085, .130), .003); k.box('body', (0, 1.300, -.196), (.080, .098, .016), .008)
    k.rod('ring', (0, 1.300, -.205), (0, 1.300, -.262), .060, .062, 18, .004); k.rod('ribbed', (0, 1.300, -.255), (0, 1.300, -.300), .066, None, 18, .004); k.rod('ring', (0, 1.300, -.296), (0, 1.300, -.345), .058, .070, 18); k.rod('glass', (0, 1.300, -.340), (0, 1.300, -.347), .060, None, 18)
    k.box('body', (0, 1.440, .100), (.060, .018, .060), .006); k.box('body', (0, 1.492, .130), (.072, .054, .100), .010); k.box('hood', (0, 1.494, .240), (.064, .046, .034), .006); k.box('screen', (0, 1.494, .272), (.050, .034, .004), .001); k.pipe('chrome', [(-.040, 1.430, -.100), (-.040, 1.480, -.085), (.040, 1.480, -.085), (.040, 1.430, -.100)], .008)
    k.box('panel', (0, 1.300, .222), (.076, .096, .006), .003)
    for i in range(4): k.rod('knob', (-.045 + .030 * i, 1.245, .226), (-.045 + .030 * i, 1.245, .240), .0095, .0085, 10, .002)
    for i in range(3): k.box('button', (-.040 + .040 * i, 1.350, .230), (.012, .008, .004), .002)
    k.pipe('chrome', [(.060, 1.118, .040), (.095, 1.110, .110), (.120, 1.095, .200), (.133, 1.078, .275)], .0105, 8); k.rod('grip', (.128, 1.084, .245), (.146, 1.058, .365), .0175, .0165, 10, .004); k.pipe('chrome', [(-.060, 1.118, .040), (-.120, 1.105, .130), (-.150, 1.085, .215)], .0105, 8); k.rod('grip', (-.145, 1.090, .195), (-.172, 1.062, .310), .0175, .0165, 10, .004)
    k.pipe('cable', [(-.050, 1.215, .222), (-.060, 1.130, .275), (-.055, .960, .240), (-.050, .700, .110), (-.056, .500, .120), (-.090, .260, .150), (-.160, .030, .260), (-.260, .012, .420)], .0095, 7)
    o = k.done('Camera'); studio.unwrap(o, .004); at, n, open_, own = studio.survey(o, None, 1024, 0, .16); x, y, z = (at[..., i] for i in range(3)); grain = cloud(at, .003, 3); spots = cloud(at, .05, 4)
    colors = dict(base=(62, 66, 70), wheel=(30, 30, 32), column=(74, 78, 82), chrome=(152, 154, 156), body=(108, 110, 106), panel=(46, 48, 52), ring=(34, 35, 38), ribbed=(28, 28, 30), glass=(22, 30, 44), hood=(26, 26, 28), screen=(70, 96, 92), knob=(24, 24, 26), button=(160, 48, 36), grip=(30, 28, 28), cable=(26, 26, 28))
    a = sum(np.array(colors[q], float) * m[..., None] for q, m in own.items()) * (1 + .045 * grain + .05 * spots)[..., None]; a = worn(a, at, n, own['body'] + own['base'] + own['hood'] * .5 + own['column'], much=.75); long = cloud(at, (.004, .09, .004), 9); a = a * (1 + own['chrome'] * .22 * long)[..., None]
    a = a * (1 - .45 * own['ribbed'] * (np.sin(np.arctan2(y - 1.3, x) * 30) > 0))[..., None]; glare = bell(np.hypot(x + .020, y - 1.322), .014); a = mix(a, (120, 140, 190), own['glass'] * glare * .8); a = mix(a, (70, 52, 110), own['glass'] * bell(np.hypot(x - .015, y - 1.285) - .030, .010) * .5)
    # a plate with the number of the channel, a strip of old tape, letters of a brand nobody remembers
    side = own['body'] * (np.abs(x) > .09); a = mix(a, (178, 60, 38), side * (np.abs(y - 1.412) < .004)); a = mix(a, (196, 186, 150), own['panel'] * (x > .1) * (np.abs(y - 1.345 - .1 * (z - .02)) < .011) * (np.abs(z - .02) < .055) * (.85 + .1 * grain)); a = mix(a, (50, 44, 40), own['panel'] * (x > .1) * (np.abs(y - 1.345 - .1 * (z - .02)) < .0045) * (np.abs(z - .02) < .040) * (np.sin(z * 900) + np.sin(z * 410) > -.3))
    vents = own['panel'] * (np.abs(x) > .1) * (np.abs(y - 1.262) < .026) * (np.sin(y * 2 * np.pi / .0105) > .2) * (np.abs(z - .03) < .10); a = a * (1 - .6 * vents)[..., None]; a = mix(a, (150, 150, 140), own['panel'] * (z > .22) * ((np.abs(y - 1.268) < .0016) | (np.abs(y - 1.368) < .0016)) * (np.abs(x) < .06)); a = mix(a, (120, 112, 98), (own['base'] + own['wheel']) * ramp(-y, -.16, -.02) * ramp(cloud(at, .03, 12), -.4, .6) * .45)
    lines = own['screen'] * (np.sin(y * 2 * np.pi / .004) * .5 + .5); return o, soft_shadow(a, open_, .36) * (1 - own['screen'] * .15 * lines)[..., None]


def desk(pictures):
    """The control desk: a long table with drawers and the sound desk in the middle. 2.1 long, .72 high. The director sits at +z."""
    k = studio.Kit(); k.box('top', (0, .700, 0), (1.05, .020, .325), .005)
    for s in (-1, 1): k.box('wood', (1.018 * s, .340, 0), (.016, .340, .300), .003); k.box('wood', (.520 * s, .340, 0), (.016, .340, .300), .003); k.box('wood', (.769 * s, .050, 0), (.235, .014, .290), .003)
    k.box('wood', (0, .400, -.285), (1.0, .270, .010), .003)
    for i in range(3): k.box('drawer', (.769, .580 - i * .195, .296), (.226, .088, .010), .004); k.box('handle', (.769, .600 - i * .195, .312), (.050, .006, .009), .003)
    k.box('shelf', (-.769, .340, -.02), (.235, .012, .260), .003)
    for i, (w, h) in enumerate(((.026, .125), (.030, .135), (.022, .120), (.034, .130), (.026, .138), (.028, .118))): k.box('folder', (-.960 + .062 * i, .356 + h, -.06), (w, h, .15), .003, turned(0, 0, -7 if i == 5 else 0))
    # the sound desk: a wedge higher at the back, thirteen strips
    tilt = turned(10); m = lambda x, y, z: tilt @ np.array((x, y, z)) + (0, .782, .070); k.box('case', m(0, -.006, 0), (.430, .042, .225), .008, tilt); k.box('plate', m(0, .038, 0), (.412, .003, .208), .002, tilt); k.box('case', (0, .850, -.190), (.430, .062, .050), .010, turned(-14)); k.box('case', (0, .755, -.150), (.42, .035, .08), .004)
    for s in (-1, 1): k.box('cheek', m(.440 * s, 0, 0), (.012, .056, .236), .008, tilt)
    for i in range(13):
        x = -.372 + .062 * i; k.box('slot', m(x, .0412, .105), (.0025, .0008, .062), 0, tilt); z = .105 + rng.uniform(-.045, .045); k.box('fader', m(x, .050, z), (.0095, .009, .014), .003, tilt)
        for j in range(4): k.rod('knob' if j else 'knob_red', m(x, .040, -.165 + .045 * j), m(x, .054, -.165 + .045 * j), .0098, .0082, 8, .002)
        k.box('key' if rng.random() < .7 else 'key_lit', m(x, .045, .022), (.0085, .005, .0065), .002, tilt)
    for s in (-1, 1): k.box('dial', (.120 * s + .0, .858, -.139), (.075, .036, .003), .002, turned(-14))
    k.rod('metal', (.36, .885, -.19), (.36, .905, -.19), .014, None, 10, .002); k.pipe('metal', [(.36, .90, -.19), (.352, 1.02, -.185), (.325, 1.10, -.155), (.285, 1.14, -.105)], .0045, 6); k.rod('knob', (.285, 1.14, -.105), (.250, 1.155, -.062), .013, .015, 10, .003)
    # what lives on the desk: papers, a tea glass, an ashtray with paper clips
    k.box('paper', (.565, .7215, .185), (.105, .0015, .148), 0, turned(0, 12)); k.box('paper', (.572, .7245, .178), (.105, .0015, .148), 0, turned(0, -5)); k.rod('tea', (-.520, .720, .15), (-.520, .800, .15), .030, .034, 14); k.rod('metal', (-.520, .7205, .15), (-.520, .727, .15), .052, .055, 16)
    o = k.done('Desk'); studio.unwrap(o, .003); at, n, open_, own = studio.survey(o, None, 1024, 0, .22); x, y, z = (at[..., i] for i in range(3)); grain = cloud(at, .003, 3); spots = cloud(at, .06, 4); wood = studio.Texture(pictures / 'varnish.png').on(at, n, 1.3, True); ply = studio.Texture(pictures / 'varnish.png').on(at, n, 1.3)
    colors = dict(top=0, wood=0, drawer=0, shelf=0, handle=(150, 140, 118), folder=(120, 90, 60), case=(66, 68, 72), plate=(44, 47, 52), cheek=0, slot=(8, 8, 9), fader=(196, 190, 176), knob=(26, 26, 28), knob_red=(150, 46, 36), key=(120, 116, 104), key_lit=(236, 176, 70), dial=(232, 208, 150), metal=(120, 122, 124), paper=(212, 204, 182), tea=(110, 48, 20))
    a = sum((np.array(colors[q], float) if colors[q] else (wood if q in ('top', 'cheek') else ply) * (1.0 if q != 'drawer' else .92)) * m[..., None] for q, m in own.items()) * (1 + .04 * grain + .04 * spots)[..., None]; a = worn(a, at, n, own['case'] + own['handle'], much=.6); a = worn(a, at, n, own['top'] + own['drawer'] + own['cheek'], (178, 132, 88), .6)
    a = mix(a, np.array((190, 150, 108)), own['top'] * bell(z - .30, .05) * bell(np.abs(x) - .22, .14) * .35)                       # rubbed by the sleeves
    hue = np.floor((x + 1.0) / .062).astype(int); shades = np.array(((128, 50, 44), (54, 84, 78), (156, 122, 66), (62, 70, 104), (120, 86, 62), (92, 98, 74))); a = mix(a, shades[np.clip(hue, 0, 5)] * (1 + .06 * spots)[..., None], own['folder']); a = mix(a, (208, 200, 176), own['folder'] * (np.abs(y - .49) < .022) * (z > .08))
    lx = (x + .403) % .062 - .031; a = mix(a, (150, 150, 144), own['plate'] * bell(np.abs(lx) - .031, .0010) * .8); a = mix(a, (206, 200, 176), own['plate'] * (np.abs(z - .266) < .012) * (.9 + .1 * grain)); a = mix(a, (60, 52, 46), own['plate'] * (np.abs(z - .266) < .004) * (np.sin(x * 800 + np.sin(x * 130) * 4) > .1) * (np.abs(lx) < .018)); tick = own['plate'] * (np.abs(np.abs(lx) - .010) < .0035) * (np.sin(z * 2 * np.pi / .0125) > .7) * (z > .11) * (z < .235); a = mix(a, (170, 168, 158), tick * .8)
    a = mix(a, (40, 40, 40), own['fader'] * bell((z - np.round(z / .001) * .001), 1e-9) * 0); s = np.where(x < 0, -.120, .120); dx, dy = x - s, y - .835; ang = np.arctan2(dx, dy); r = np.hypot(dx, dy); a = mix(a, (60, 40, 30), own['dial'] * bell(r - .046, .0012) * (np.abs(ang) < 1.0)); a = mix(a, (180, 40, 30), own['dial'] * bell(r - .050, .002) * (ang > .45) * (ang < 1.0)); needle = np.abs(dx * np.cos(-.35) + dy * np.sin(-.35) * -1) ; a = mix(a, (30, 24, 20), own['dial'] * (np.abs(np.sin(ang + .35 * np.sign(s)) * r) < .0011) * (r < .044) * (dy > 0))
    lines = own['paper'] * (np.sin(z * 2 * np.pi / .013) > .35) * (np.sin(x * 260 + np.sin(z * 480) * 3) > -.6) * (np.abs(x - .568) < .085); a = mix(a, (90, 86, 80), lines * .6); glow = own['dial'] + own['key_lit']; open_ = np.where(glow > .5, 1, open_); return o, soft_shadow(a, open_, .36)


def monitor(pictures):
    """A control monitor, a cube of .4. The picture is a separate thing: here is only dark glass. Zero is in the middle of the cube, the screen looks along z."""
    k = studio.Kit(); k.box('case', (0, 0, .06), (.200, .200, .138), .010); k.box('case', (0, -.01, -.13), (.150, .150, .068), .020); k.box('frame', (0, .015, .196), (.182, .142, .003), .002); k.box('glass', (0, .015, .1985), (.166, .126, .002), .001); k.box('frame', (0, -.163, .197), (.182, .022, .003), .002)
    for i in range(4): k.rod('knob', (-.150 + .036 * i, -.163, .198), (-.150 + .036 * i, -.163, .2035), .0100, .0085, 10, .0015)
    k.box('lamp', (.150, -.163, .200), (.008, .005, .003), .001)
    for s in (-1, 1): k.box('frame', (.13 * s, -.196, .04), (.03, .005, .10), .002)
    o = k.done('Monitor'); studio.unwrap(o, .006); at, n, open_, own = studio.survey(o, None, 512, 0, .12); x, y, z = (at[..., i] for i in range(3)); grain = cloud(at, .003, 3); spots = cloud(at, .06, 4)
    colors = dict(case=(116, 112, 100), frame=(48, 48, 50), glass=(26, 34, 36), knob=(24, 24, 26), lamp=(90, 220, 130)); a = sum(np.array(colors[q], float) * m[..., None] for q, m in own.items()) * (1 + .05 * grain + .05 * spots)[..., None]; a = worn(a, at, n, own['case'], (166, 160, 144), .7)
    vents = own['case'] * (np.abs(np.abs(x) - .2) < .004) * (np.abs(z - .02) < .055) * (np.sin(y * 2 * np.pi / .017) > .25) * (y > -.05); a = a * (1 - .65 * vents)[..., None]; a = mix(a, (70, 88, 92), own['glass'] * ramp(x * .6 + y, .02, .14) * .5); a = mix(a, (150, 128, 84), own['case'] * ramp(y, .10, .2) * ramp(cloud(at, .09, 8), 0, .8) * .25); return o, soft_shadow(a, np.where(own['lamp'] > .5, 1, open_), .38)


def chair(pictures):
    """An office chair with a column and five wheels. The seat is .48 high."""
    k = studio.Kit(); k.box('seat', (0, .440, .0), (.225, .040, .215), .030, None, 3); k.box('shell', (0, .394, 0), (.190, .010, .180), .006); k.box('seat', (0, .800, -.232), (.200, .155, .030), .026, turned(-8), 3); k.box('shell', (0, .800, -.262), (.170, .125, .008), .006, turned(-8)); k.pipe('metal', [(0, .385, -.08), (0, .385, -.235), (0, .470, -.285), (0, .760, -.275)], .014, 8)
    k.rod('metal', (0, .10, 0), (0, .385, 0), .022, None, 12); k.rod('shell', (0, .10, 0), (0, .24, 0), .032, None, 12); k.pipe('metal', [(.06, .380, .05), (.21, .370, .08)], .006, 6); k.rod('shell', (.205, .370, .08), (.235, .369, .085), .010, None, 8)
    for i in range(5):
        t = np.radians(18 + 72 * i); d = np.array((np.cos(t), 0, np.sin(t))); f = turned(0, 90 - np.degrees(t)); k.box('shell', d * .135 + (0, .098, 0), (.020, .014, .130), .006, f @ turned(4)); k.rod('wheel', d * .255 + f @ (-.018, .034, 0), d * .255 + f @ (.018, .034, 0), .034, None, 12, .005)
    o = k.done('Chair'); studio.unwrap(o, .006); at, n, open_, own = studio.survey(o, None, 512, 0, .18); x, y, z = (at[..., i] for i in range(3)); grain = cloud(at, .003, 3); spots = cloud(at, .05, 4); cloth = studio.Texture(pictures / 'fabric.png').on(at, n, 2)
    colors = dict(shell=(40, 40, 42), metal=(128, 128, 130), wheel=(28, 28, 30)); a = sum((np.array(colors[q], float) if q in colors else mix(cloth, np.array((70, 88, 84)) * (cloth.mean(-1) / 92)[..., None], np.ones(x.shape) * .85)) * m[..., None] for q, m in own.items()) * (1 + .04 * grain + .05 * spots)[..., None]
    a = mix(a, (126, 138, 128), own['seat'] * bell(np.linalg.norm(at - (0, .48, .06), axis=-1), .14) * .3); a = mix(a, (196, 172, 110), own['seat'] * (np.abs(x - .13) < .022) * (np.abs(y - .86) < .012) * (z > -.25) * 0); return o, soft_shadow(worn(a, at, n, own['shell'], much=.4), open_, .38)


def shelf(pictures):
    """The archive: a shelf with video tapes, 1.6 wide and 1.9 high. Every show there ever was, and room for more."""
    k = studio.Kit(); levels = (.06, .42, .78, 1.14, 1.50)
    for s in (-1, 1): k.box('wood', (.785 * s, .95, 0), (.015, .95, .175), .003)
    k.box('wood', (0, .95, -.165), (.775, .94, .006), 0); k.box('wood', (0, 1.885, 0), (.775, .015, .172), .003)
    for y in levels: k.box('wood', (0, y - .012, 0), (.772, .012, .170), .002)
    for row, y in enumerate(levels):
        x = -.765
        while x < .74:
            pick = rng.random(); wide = .0165
            if pick < (.05, .05, .08, .10, .30)[row]: x += rng.uniform(.03, .16); continue
            if pick > .97 and x < .52: n = int(rng.integers(3, 6)); [k.box('tape', (x + .10, y + .014 + .0275 * i, .02 + rng.uniform(-.01, .01)), (.094, .0132, .055), .002) for i in range(n)]; x += .205; continue
            lean = -9 if pick < .12 else 0; k.box('tape', (x + wide + (.012 if lean else 0), y + .0975, .045 + rng.uniform(-.012, .012)), (.0132, .0965, .058), .002, turned(0, 0, lean)); x += .029 if not lean else .050
    k.box('carton', (.50, 1.50 + .10, .01), (.17, .10, .13), .004, turned(0, 6)); k.box('carton', (.50, 1.50 + .212, .012), (.178, .014, .138), .004, turned(0, 5))
    o = k.done('Shelf'); studio.unwrap(o, .002); at, n, open_, own = studio.survey(o, None, 1024, 0, .20); x, y, z = (at[..., i] for i in range(3)); grain = cloud(at, .003, 3); spots = cloud(at, .06, 4); ply = studio.Texture(pictures / 'plywood.png').on(at, n, 1.2); card = studio.Texture(pictures / 'cardboard.png').on(at, n, 2)
    slot = np.floor(x / .029).astype(int) + 97 * np.floor(y / .36).astype(int); r = lambda s: np.sin(slot * 12.9898 + s * 78.233) * 43758.5453 % 1; shades = np.array(((38, 37, 40), (46, 42, 40), (30, 32, 38), (92, 44, 38), (48, 62, 78), (112, 96, 66))); c = shades[np.minimum((r(1) * 9).astype(int), 5)] * (1 + .05 * grain)[..., None]
    row = (y - .06) % .36; label = (n[..., 2] > .8) * (row > .035) * (row < .165) * (r(2) > .08) * (np.abs(x / .029 % 1 - .5) < .30); c = mix(c, np.array((206, 198, 174)) * (.86 + .14 * r(3))[..., None], label); c = mix(c, (44, 46, 86), label * (np.sin(row * 2 * np.pi / .0075 + r(4) * 6) > .1) * (np.abs(x / .029 % 1 - .5) < .17) * (row > .055) * (row < .055 + .09 * r(5)) * .85); c = mix(c, (170, 48, 38), label * (np.abs(row - .152) < .006))
    a = ply * .92 * own['wood'][..., None] + c * own['tape'][..., None] + card * own['carton'][..., None]; a = mix(a, (54, 44, 36), own['carton'] * (z > .12) * (np.abs(y - 1.60) < .030) * (np.abs(x - .50) < .10) * (np.sin(x * 330 + np.sin(y * 260) * 2) > .25) * .8); a = mix(a, (176, 166, 148), ramp(n[..., 1], .8, .95) * ramp(y, 1.2, 1.9) * .35 * (1 + .4 * spots)); return o, soft_shadow(a, open_, .30)


def recorders(pictures):
    """Three video recorders on a stand with wheels, .5 wide and .7 high."""
    k = studio.Kit()
    for s in (-1, 1): k.box('stand', (.235 * s, .33, 0), (.012, .29, .20), .003)
    for y in (.075, .50): k.box('stand', (0, y, 0), (.232, .010, .20), .002)
    for sx in (-1, 1):
        for sz in (-1, 1): k.rod('wheel', (.215 * sx - .01, .024, .16 * sz), (.215 * sx + .01, .024, .16 * sz), .024, None, 10, .003)
    for i, (y, h) in enumerate(((.085, .075), (.245, .075), (.512, .080))):
        k.box('case', (0, y + h + .004, 0), (.205, h, .185), .006); k.box('front', (0, y + h + .004, .187), (.200, h - .006, .004), .002); k.box('mouth', (-.055, y + h + .034, .191), (.105, .016, .002), .001); k.box('window', (.125, y + h + .034, .191), (.042, .014, .002), .001)
        for j in range(6): k.box('key', (-.150 + .036 * j, y + h - .030, .194), (.013, .010, .005), .002)
        k.rod('dial', (.140, y + h - .030, .190), (.140, y + h - .030, .204), .021, .019, 14, .003)
    k.pipe('cable', [(.10, .60, -.18), (.12, .52, -.235), (.09, .30, -.240), (.12, .06, -.225), (.22, .012, -.235)], .007, 6)
    o = k.done('Recorders'); studio.unwrap(o, .004); at, n, open_, own = studio.survey(o, None, 512, 0, .14); x, y, z = (at[..., i] for i in range(3)); grain = cloud(at, .003, 3); spots = cloud(at, .05, 4)
    colors = dict(stand=(70, 72, 76), wheel=(28, 28, 30), case=(92, 90, 86), front=(56, 56, 58), mouth=(12, 12, 14), window=(20, 34, 30), key=(176, 170, 156), dial=(120, 120, 118), cable=(26, 26, 28)); a = sum(np.array(colors[q], float) * m[..., None] for q, m in own.items()) * (1 + .05 * grain + .05 * spots)[..., None]; a = worn(a, at, n, own['case'] + own['stand'], much=.7)
    lit = own['window'] * (np.abs(y - .626) < .014) * (np.sin(x * 2 * np.pi / .0135) > -.2) * (np.abs(np.abs(y - .626) - .004) < .0035); a = mix(a, (110, 235, 170), lit); a = mix(a, (180, 50, 40), own['key'] * (x > .02) * (x < .045)); return o, soft_shadow(a, np.where(lit > .5, 1, open_), .34)


if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--') + 1:]; name, folder, pictures = args[0], args[1], Path(args[2]); studio.start(); o, picture = {'sofa': sofa, 'camera': camera, 'desk': desk, 'monitor': monitor, 'chair': chair, 'shelf': shelf, 'recorders': recorders}[name](pictures)
    studio.wear(o, studio.save_picture(picture, f'{folder}/{name}.png'), name); save(f'{folder}/{name}.glb', [o])
    if len(args) > 3: bpy.ops.file.pack_all(); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=f'{args[3]}/{name}.blend', compress=True)
    if len(args) > 4:                                              # pictures for a check
        size = max(o.dimensions); mid = np.array((0, o.dimensions[2] / 2 if name != 'monitor' else 0, 0)); studio.preview(f'{args[4]}', [(mid + np.array(v) * size, mid, 50) for v in ((.9, .75, 1.5), (-1.3, .45, -1.1), (0, 1.15, 1.0))], (560, 480))
