"""The set of the show: a round stage with a carpet, the desk, the panels with lamps inside and the red curtain around them.
Zero is on the stage. There are no walls here: stage.py bakes it for the game, studio.py uses the same shapes to throw shadows.
Angles go from the middle of the back to the left, in degrees.
"""
from base import *
from things import *

kit.TILES.update(velvet_red=.9, panel_felt=.8, walnut=1.1, stage_dark=.8, case_black=2.0, jacket=2.0, concrete_floor=.32, wall_plate=.42, honeycomb=1.6)
MID, EDGE, HIGH = .65, 3.0, .14                    # the middle of the round stage along z, its radius and height
ROUND, TOP = 2.5, 3.02                             # the curtain goes around this far from (0, .7) and hangs this high
WARM, AMBER = (1, .66, .36), (1, .50, .20)
GLOWS = (1, 3, 4, 6, 7)                            # panels with a lamp behind them


def on(a, r): a = np.radians(a); return -r * np.sin(a), .7 - r * np.cos(a)


def cloth(a, b, r, high, seed, low=.012):
    """Heavy cloth on a bent rail: deep folds of different width, tight at the top and loose at the floor."""
    q = np.random.default_rng(seed); long = np.radians(b - a) * r; n = int(long / .15); edges = np.concatenate([[0], np.cumsum(q.uniform(.65, 1.4, n))]); edges /= edges[-1]; deep = q.uniform(.6, 1.35, n + 1); lean = q.normal(0, .02, n + 1)
    f = np.linspace(0, n, n * 10 + 1); i = np.minimum(f.astype(int), n - 1); t = edges[i] + (edges[i + 1] - edges[i]) * (f - i); d = deep[i] + (deep[i + 1] - deep[i]) * (f - i); s = lean[i] + (lean[i + 1] - lean[i]) * (f - i); wave = np.cos(f * 2 * np.pi); wave = np.sign(wave) * np.abs(wave) ** .75; rows = []
    for y, g in ((high, .42), (high - .10, .55), (high * .7, .85), (high * .35, 1.0), (.10, 1.12), (low, 1.18)): x, z = on(b - t * (b - a) + np.degrees(s * (1 - y / high) / r), r + wave * d * .055 * g); rows.append(np.stack([x, np.full_like(x, y), z], -1))
    mat, uv = k.spot('velvet_red'); k.grid(mat, rows[::-1], uv(np.stack([np.stack([t * long * 1.5, np.full_like(t, -p[0, 1])], -1) for p in rows[::-1]])), angle=80)
    k.tube([(x, high + .03, z) for x, z in zip(*on(np.linspace(a, b, 14), r))], .018, 'dark+', 8)
    for g in np.arange(a + 5, b, 10): x, z = on(g, r + .05); k.solid((x, 1.4, z), (.46, 2.8, .10), g)


def panels():
    """Nine boards of different height. Lamps stand behind the lower ones and shine up the wall."""
    low, tops, wide = (1.42, .82, 1.9, 1.02, .66, 1.72, 1.24, .96, 1.62), (2.52, 2.78, 2.40, 2.84, 2.62, 2.80, 2.50, 2.72, 2.44), 57 / 9
    for i, (h, top) in enumerate(zip(low, tops)):
        a = 45 - (i + .5) * wide; w = np.radians(wide) * ROUND * .985
        for r, y0, y1, deep in ((ROUND - .05, 0, h, .07), (ROUND + .10, max(h - .3, 0), top, .06)):
            x, z = on(a, r); k.box((x, (y0 + y1) / 2, z), (w, y1 - y0, deep), 'panel_felt', .008, yaw=a)
        if i in GLOWS: x, z = on(a, ROUND + .03); k.box((x, h - .03, z), (w * .8, .03, .03), 'bulb_set', .004, yaw=a)
        x, z = on(a, ROUND + .02); k.solid((x, 1.4, z), (w + .05, 2.8, .24), a)
    k.tube([(x, 2.3, z) for x, z in zip(*on(np.linspace(44, -11, 8), ROUND + .16))], .02, 'dark+', 6)


def round_desk():
    arc = lambda x, z, n=33: [(x * np.cos(t), 1.10 + z * np.sin(t)) for t in np.linspace(0, np.pi, n)]
    def ring(x, z, y0, y1, material, wall=.045):
        """The front of the desk is a bent board, the back is open for the knees."""
        out, inside = [(x, .99), *arc(x, z), (-x, .99)], [(x - wall, .99), *arc(x - wall, z - wall), (-x + wall, .99)]; k.push((0, (y0 + y1) / 2, 0), out + inside[::-1], y1 - y0, material, (0, 90, 0), 40, y1 < .7)
    ring(1.13, .70, .07, .715, 'walnut'); ring(1.10, .67, 0, .075, 'dark'); ring(1.145, .715, .60, .625, 'brass+'); ring(1.145, .715, .10, .118, 'brass+')
    top = [(1.20, .95), *arc(1.20, .77), (-1.20, .95)]; k.push((0, .7335, 0), top, .037, 'walnut', (0, 90, 0), 40)
    k.box((0, .42, 1.42), (1.9, .56, .02), 'umber', .003, 'x'); k.solid((0, .375, 1.36), (2.0, .75, .80))
    with k.at(1.02, .7525, 1.36):                                           # the lamp with a glass shade
        k.lathe((0, 0, 0), [(0, 0), (.075, 0), (.078, .012), (.040, .024), (.014, .034), (.011, .06), (.018, .075), (.010, .09), (.010, .24), (.016, .25), (.010, .27), (0, .27)], 'brass+', 20)
        k.lathe((0, .205, 0), [(.150, 0), (.153, .012), (.138, .060), (.098, .102), (.045, .125), (0, .130)], 'bulb_desk', 28); k.lathe((0, .335, 0), [(.012, 0), (.008, .014), (0, .02)], 'brass+', 10); k.tube([(.05, .20, .03), (.05, .13, .03)], .0015, 'brass+', 4)


def host_chair():
    with k.at(.04, 0, .50, 8):
        k.cushion((0, .43, .04), (.54, .10, .50), 'leather', .04, .012, .003); k.cushion((0, .80, -.22), (.54, .58, .11), 'leather', .05, .016, .004, turn=(0, -8, 0)); k.tube([(0, .38, 0), (0, .10, 0)], .03, 'dark+', 10)
        for x, z, a in around(5, .26): k.tube([(0, .09, 0), (x, .05, z)], .018, 'dark+', 6); k.lathe((x, 0, z), [(0, 0), (.022, .006), (.022, .036), (0, .042)], 'rubber+', 8)


def stage():
    n = 72; rim = [(EDGE * np.cos(t), MID + EDGE * np.sin(t)) for t in np.linspace(0, 2 * np.pi, n + 1)[:-1]]; mat, uv = k.spot('stage_dark')
    k.mesh(mat, [(x, 0, z) for x, z in rim], [list(range(n))[::-1]], [uv(np.array(rim)[::-1])], 10)
    k.lathe((0, -HIGH, MID), [(EDGE - .02, 0), (EDGE - .02, .028), (EDGE, .03), (EDGE, HIGH - .006), (EDGE - .006, HIGH)], 'stage_dark', n); k.tube([(EDGE * 1.002 * np.cos(t), -.012, MID + EDGE * 1.002 * np.sin(t)) for t in np.linspace(0, 2 * np.pi, n + 1)], .010, 'steel+', 5)
    u = np.linspace(-1, 1, 13); wave = lambda a, c: .007 + .0035 * np.sin(a * 5 + 1) * np.sin(c * 4) ** 2; k.grid('persian', [[(1.95 * a, wave(a, c), 1.60 + 1.22 * c) for a in u] for c in u[::-1]], [[((a + 1) / 2, (c + 1) / 2) for a in u] for c in u[::-1]])
    cloth(58, 118, ROUND, TOP, 3); cloth(38, 72, ROUND + .52, TOP - .02, 5); cloth(-118, -11.5, ROUND + .02, TOP, 8); panels(); round_desk(); host_chair()
    with k.at(-2.02, 0, 1.22): k.box((0, .21, 0), (.44, .42, .44), 'umber+', .008); k.solid((0, .3, 0), (.44, .6, .44))
    with k.at(-2.02, .42, 1.22, 30): tall_plant('ivory+', .95)
    # A cable under tape goes to the microphone.
    k.tube([(-.62, .012, 1.95), (-.9, .013, 2.5), (-1.3, .008, 3.0), (-1.45, .008, 3.22)], .008, 'black', 5, 2)


def stage_lamps(x=0, y=0, z=0):
    """The lamps of the set, the same for the stage and for the hall around it."""
    w = 57 / 9; low = (1.42, .82, 1.9, 1.02, .66, 1.72, 1.24, .96, 1.62); out = [('SPOT', p, WARM, e, .28, aim) for p, e, aim in (((-2.0, 3.0, 4.0), 210, (0, .7, 1.2)), ((2.3, 3.0, 3.7), 190, (.2, .7, 1.1)), ((.1, 3.15, -.5), 90, (0, .4, 1.5)))]
    for i in GLOWS: px, pz = on(45 - (i + .5) * w, ROUND + .02); out.append(('POINT', (px, low[i] + .02, pz), AMBER, 5.5, .03))
    for a in (100, 80, -30, -54, -78, -102): px, pz = on(a, ROUND - .75); qx, qz = on(a, ROUND + .05); out.append(('SPOT', (px, 3.18, pz), (1, .62, .40), 62, .05, (qx, 1.2, qz)))
    out.append(('POINT', (1.02, .98, 1.36), WARM, 5, .04)); move = lambda p: tuple(float(v) for v in np.add(p, (x, y, z)))
    return [(kind, move(p), c, e, s, *[move(a) for a in aim]) for kind, p, c, e, s, *aim in out]
