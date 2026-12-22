"""Build the people of the cafe from the two reference pictures of the team: Nina and the waitress.
Usage: python people.py nina.png waitress.png ../../game/assets/people

Both pictures are seen from the front, so the picture itself is the texture: every point of the front of a head
lies on its own pixel. Pixels below are pixels of the references (1402 x 1122 and 1159 x 1358).
The mesh is in meters, zero is between the eyes, x to the right of the picture, y up, z towards the camera.
Saves <name>_head.glb, <name>_body.glb, three pictures of the head (as it is, mouth open, wide open) and cloth.
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.append(str(Path(__file__).parent.parent / 'host_head'))
sys.path.append(str(Path(__file__).parent.parent / 'reporter'))
import body
from body import hard, loft, patch
from head import ACROSS, ROWS, SHAPE
from mesh import Mesh, save
from texture import spline

rng = np.random.default_rng(21)

# landmarks: pixel of the picture and its place on the plain face in millimeters, with the depth where the face turns away.
# left, right: the hair from the crown down, the edge of the outline and the edge at the face, then how far forward
# (millimeters) the edge at the face and the outline are.
NINA = dict(
    eyes=(718.5, 410.5), roll=0, meters=.00063, box=(485, 175, 950, 765), light=1.7, deepen=.58, tuck=True, holes=[(485, 590, 552, 705), (888, 480, 950, 705)], plain=((634, 455), (806, 455)), dark=(800, 600), crown=(718, 187), back=.100,
    landmarks={
        (634, 412): (-46, -1), (663, 411): (-31, 0), (692, 416): (-16, -2), (747, 414): (16, -2), (774, 411): (31, 0), (807, 410): (46, 0),
        (625, 392): (-46, 13), (697, 387): (-12, 17), (745, 386): (14, 17), (815, 384): (46, 15),
        (720, 468): (0, -39), (697, 478): (-14, -45), (742, 478): (14, -45), (720, 485): (0, -49),
        (681, 521): (-23, -70), (760, 521): (23, -70), (720, 520): (0, -69), (720, 509): (0, -63), (720, 541): (0, -79),
        (720, 579): (0, -112), (663, 559): (-30, -104, 55), (777, 559): (30, -104, 55), (640, 541): (-42, -93, 40), (799, 541): (42, -93, 40),
        (626, 507): (-54, -72, 30), (812, 507): (54, -72, 30), (611, 425): (-66, -20, 22), (822, 425): (66, -20, 22), (720, 300): (0, 72), (640, 310): (-48, 62), (800, 310): (48, 62)},
    left=[((655, 191), (694, 194), 44, -4), ((626, 220), (664, 225), 66, -4), ((584, 264), (636, 264), 76, -4), ((571, 304), (622, 302), 79, -4), ((559, 349), (614, 345), 78, -4), ((551, 382), (611, 384), 68, -4),
          ((538, 430), (609, 422), 56, -4), ((533, 458), (615, 462), 50, -4), ((538, 499), (626, 507), 50, -2), ((534, 541), (640, 545), 54, 2), ((522, 591), (648, 600), 62, 10), ((509, 632), (653, 641), 70, 22),
          ((500, 674), (659, 687), 79, 26), ((548, 742), (662, 728), 84, 50)],
    right=[((780, 195), (742, 194), 44, -4), ((813, 224), (772, 225), 66, -4), ((847, 260), (799, 264), 76, -4), ((859, 299), (812, 302), 79, -4), ((872, 341), (819, 345), 78, -4), ((880, 382), (822, 384), 68, -4),
           ((889, 428), (823, 430), 56, -4), ((899, 468), (816, 470), 50, -4), ((889, 499), (804, 512), 50, -2), ((898, 545), (782, 546), 54, 2), ((908, 590), (778, 600), 62, 10), ((921, 624), (779, 641), 70, 22),
           ((931, 672), (795, 688), 79, 26), ((846, 746), (794, 742), 84, 50)],
    # the fringe: columns between the two sides, how far forward the middle is, and its lower edge
    fringe=dict(columns=9, middle=(52, 76, 88, 93, 94.5, 91), edge=((636, 390), (660, 381), (682, 384), (703, 372), (717, 392), (742, 387), (762, 380), (782, 377), (804, 380))),
    mouth=dict(line=((681, 521), (700, 520), (720, 521), (740, 520), (760, 521)), chin=574, teeth=12))
WAITRESS = dict(
    eyes=(547.5, 358.5), roll=10.3, meters=.00052, box=(285, 95, 795, 620), light=1.8, deepen=1, tuck=False, holes=[], plain=((446, 425), (672, 420)), dark=(405, 520), crown=(530, 100), back=.112,
    landmarks={
        (445, 380): (-46, -1), (482, 369): (-31, 0), (513, 373): (-16, -2), (586, 357): (16, -2), (613, 348): (31, 0), (649, 342): (46, 0),
        (442, 338): (-46, 14), (505, 330): (-13, 17), (570, 313): (13, 17), (651, 305): (47, 16),
        (557, 432): (0, -39), (532, 448): (-14, -45), (595, 436): (14, -44), (563, 461): (0, -49),
        (511, 485): (-26, -68), (631, 461): (26, -68), (571, 474): (0, -64), (564, 516): (0, -82),
        (572, 570): (0, -112), (490, 536): (-32, -103, 52), (636, 541): (34, -102, 50), (432, 427): (-62, -32, 26), (463, 498): (-50, -82, 34), (683, 407): (64, -28, 27), (680, 490): (54, -75, 33), (657, 519): (45, -91, 40),
        (522, 217): (0, 72), (472, 286): (-33, 42), (651, 261): (58, 40)},
    left=[((463, 105), (588, 106), 46, -14), ((395, 161), (596, 150), 70, -4), ((334, 221), (604, 198), 86, -4), ((317, 273), (540, 226), 93, -4), ((306, 310), (490, 247), 92, -4), ((296, 350), (466, 300), 84, -4),
          ((298, 400), (430, 345), 66, -4), ((306, 457), (392, 398), 58, -4), ((309, 490), (360, 462), 52, 0), ((326, 523), (366, 498), 52, 4), ((351, 571), (390, 533), 56, 8), ((413, 596), (425, 567), 62, 24), ((440, 603), (458, 606), 66, 50)],
    right=[((645, 125), (588, 106), 46, -14), ((680, 161), (596, 150), 70, -4), ((715, 207), (604, 198), 86, -4), ((730, 228), (634, 238), 88, -4), ((740, 273), (656, 270), 78, -4), ((755, 323), (676, 317), 64, -4),
           ((765, 365), (684, 355), 54, -4), ((779, 411), (702, 400), 50, -4), ((780, 455), (706, 450), 48, 0), ((780, 499), (701, 490), 48, 4), ((747, 540), (695, 532), 52, 8), ((722, 557), (684, 560), 58, 24), ((690, 574), (671, 583), 62, 50)],
    fringe=None,
    mouth=dict(line=((511, 485), (532, 492), (563, 501), (590, 493), (609, 483), (631, 461)), chin=563, teeth=0))


def place(who, q):
    """Pixels to meters, the tilt of the head is taken away."""
    q = (np.asarray(q, float) - who['eyes']) * who['meters'] * (1, -1); a = -np.radians(who['roll']); return q @ np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]])


def pixels(who, p):
    a = np.radians(who['roll']); return np.asarray(p)[..., :2] @ np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]]) / who['meters'] * (1, -1) + who['eyes']


def uv(who, q): return (np.asarray(q, float) - who['box'][:2]) / (who['box'][2] - who['box'][0], who['box'][3] - who['box'][1])


def face(who):
    """The plain head, pulled so that its eyes, mouth and chin are where they are in the picture."""
    spots = np.array([(p[0] / 1000, p[1] / 1000) for p in who['landmarks'].values()]); a, b = pixels(who, spots), np.array(list(who['landmarks']), float)
    print('landmarks move by', np.linalg.norm(a - b, axis=1).round().astype(int), 'pixels')
    m = Mesh(); rings = []
    for y, w, front, back in ROWS:
        push = np.array(SHAPE.get(y, np.zeros(9))) / 1000
        half = [(u * w, front * (1 - u ** 2.5) ** (1 / 2.1) + d) for u, d in zip(ACROSS, push)]
        right = half + [(w * np.cos(t), -back * .86 * np.sin(t)) for t in np.radians((22, 45, 68))]
        ring = [(-x, z) for x, z in right[:0:-1]] + right + [(0, -back * .86)]; line = []
        for x, z in ring:
            q = spline(a, b, pixels(who, np.array([(x, y)])))[0]; at = place(who, q)
            line.append(m.add((*at, z), q if z > .012 else who['plain'][int(x > 0)]))
        rings.append(line)
    n = len(rings[0])
    for a, b in zip(rings, rings[1:]):
        for i in range(n): k = (i + 1) % n; m.quad(a[i], a[k], b[k], b[i])
    low = m.add(np.mean([m.v[i] for i in rings[0]], 0), np.mean([m.at[i] for i in rings[0]], 0)); top = m.add(np.mean([m.v[i] for i in rings[-1]], 0) + (0, .006, 0), m.at[rings[-1][n // 2]])
    for i in range(n): k = (i + 1) % n; m.f += [(low, rings[0][k], rings[0][i]), (top, rings[-1][i], rings[-1][k])]
    return m


def hair(who):
    m = Mesh(); fringe = who['fringe']; sides = []
    for rows in (who['left'], who['right']):
        lines = []
        for outer, inner, near, far in rows:
            outer, inner = np.array(outer, float), np.array(inner, float); line = []
            for u in (1, .72, .36, 0):
                q = inner + (outer - inner) * u; z = far + (near - far) * max(0, 1 - u ** 2.3) ** .55 + (rng.normal(0, 2) if 0 < u < 1 else 0)
                line.append(m.add((*place(who, q), z / 1000), q))
            lines.append(line)
        sides.append(lines)
    left, right = sides
    for a, b in zip(left, left[1:]):
        for i in range(3): m.quad(b[i], b[i + 1], a[i + 1], a[i])
    for a, b in zip(right, right[1:]):
        for i in range(3): m.quad(b[i + 1], b[i], a[i], a[i + 1])
    if who['tuck']:                                                # the hair goes in beside the cheeks, there is no gap
        for lines, rows, s in ((left, who['left'], 1), (right, who['right'], -1)):
            deep = []
            for n, line in enumerate(lines):
                q = np.array(rows[n][1], float) + (np.array(rows[n][0], float) - rows[n][1]) * .12; deep.append(m.add((*place(who, q), min(.012, m.v[line[3]][2] - .02) if n < 10 else m.v[line[3]][2] - .03), q))
            for n in range(5, len(lines) - 1): a, b, c, d = lines[n][3], lines[n + 1][3], deep[n + 1], deep[n]; m.quad(*((b, c, d, a) if s > 0 else (c, b, a, d)))
    crown = m.add((*place(who, who['crown']), -.012), np.array(who['crown']) + (0, 9))
    front = [left[0] + right[0][::-1]]
    if fringe:
        rows = []; n = fringe['columns']
        for r, middle in enumerate(fringe['middle']):
            a, b = np.array(who['left'][r][1], float), np.array(who['right'][r][1], float); side = who['left'][r][2]; line = [left[r][3]]
            for i in range(n):
                u = (i + 1) / (n + 1); q = np.array(fringe['edge'][i], float) if r == len(fringe['middle']) - 1 else a + (b - a) * u
                z = side + (middle - side) * (1 - abs(2 * u - 1) ** 2.2) + (rng.normal(0, .8) if r > 0 else 0); line.append(m.add((*place(who, q), z / 1000), q))
            rows.append(line + [right[r][3]])
        for a, b in zip(rows, rows[1:]):
            for i in range(n + 1): m.quad(b[i], b[i + 1], a[i + 1], a[i])
        front = [left[0] + rows[0][1:-1] + right[0][::-1]]
    m.f += [(a, b, crown) for a, b in zip(front[0], front[0][1:]) if np.linalg.norm(m.v[a] - m.v[b]) > 1e-6]
    # around the back of the head, from one edge of the outline to the other
    rows = []; count = len(left)
    for n, (a, b) in enumerate(zip(left, right)):
        A, B = m.v[a[0]], m.v[b[0]]; t = np.clip((n + 1) / 6, 0, 1); deep = who['back'] * np.sqrt(1 - (1 - t) ** 2); line = [a[0]]
        for k, s in enumerate(np.radians((22, 46, 70, 90, 90, 110, 134, 158))):   # the middle twice: the halves have their own locks
            u = .5 - .5 * np.sign(np.cos(s)) * abs(np.cos(s)) ** .8; p = A + (B - A) * u; p[2] = p[2] * (1 - np.sin(s)) - deep * np.sin(s) ** .75
            if s != np.pi / 2: p = p + rng.normal(0, .0025, 3)
            if who['tuck'] and n > 6: p[2] *= 1 - .02 * (n - 6); p[1] += .016 * (k % 2) * (n == count - 1)      # thinner and uneven at the ends
            outer, inner = (who['left'] if k < 4 else who['right'])[max(n, 1)][:2]; line.append(m.add(p, np.array(outer, float) + (np.array(inner, float) - outer) * (.50, .94, .46, .90, .90, .46, .94, .50)[k]))
        rows.append(line + [b[0]])
    for a, b in zip(rows, rows[1:]):
        for i in (0, 1, 2, 3, 5, 6, 7, 8): m.quad(a[i], a[i + 1], b[i + 1], b[i])
    m.f += [(rows[0][i + 1], rows[0][i], crown) for i in (0, 1, 2, 3, 5, 6, 7, 8)]
    return m


def lining(who, shell):
    """The dark inner side of the hair, seen beside the cheeks and behind the neck."""
    m = Mesh(); m.v = [p * (.975, 1, .975) for p in shell.v]; m.at = [np.array(who['dark'], float)] * len(m.v); m.f = [(a, c, b) for a, b, c in shell.f]; return m


def finish(who, m, faceted):
    m.at = [uv(who, q) for q in m.at]
    if faceted: return hard(m)
    v, at, f = np.array(m.v), np.array(m.at), np.array(m.f); n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); normal = np.zeros_like(v)
    for i in range(3): np.add.at(normal, f[:, i], n)
    return v, normal / np.maximum(np.linalg.norm(normal, axis=1), 1e-12)[:, None], at, f


def texture(who, picture):
    """The part of the picture with the head. The hair grows outwards over the background."""
    x, y, right, low = who['box']; a = np.asarray(Image.open(picture).convert('RGB').crop(who['box']), float) * who['light']
    gray = a.mean(2, keepdims=True); a *= who['deepen'] + (1 - who['deepen']) * np.clip((gray - 52) / 36, 0, 1)      # dark hair stays dark in the sun
    outline = [r[0] for r in who['left'][::-1]] + [r[0] for r in who['right']] + [who['right'][-1][1], who['left'][-1][1]]
    c = np.array(outline, float) - (x, y); mid = c.mean(0); c += (mid - c) / np.linalg.norm(mid - c, axis=1)[:, None] * 4
    im = Image.new('L', (right - x, low - y)); ImageDraw.Draw(im).polygon([tuple(p) for p in c], fill=255); known = (np.asarray(im) > 0).astype(float)
    for x1, y1, x2, y2 in who['holes']:                              # the wall behind the thin ends of the hair
        part = np.s_[y1 - y:y2 - y, x1 - x:x2 - x]; wall = Image.fromarray((a[part].mean(2) > 78).astype('uint8') * 255).filter(ImageFilter.MaxFilter(5)); known[part] *= np.asarray(wall) == 0
    a = a * known[..., None]
    while (known == 0).any():
        s = np.zeros_like(a); n = np.zeros_like(known)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)): s += np.roll(a, (dy, dx), (0, 1)); n += np.roll(known, (dy, dx), (0, 1))
        new = (known == 0) & (n > 0); a[new] = s[new] / n[new][:, None]; known[new] = 1
    return a


def talk(who, a, gap):
    """Moves the lower lip and the chin down by gap pixels and shows the dark inside."""
    out = a.copy(); x0, y0 = who['box'][:2]; line = np.array(who['mouth']['line'], float); chin = who['mouth']['chin'] - y0; lo, hi = line[0, 0] + 3, line[-1, 0] - 3; mid, half = (lo + hi) / 2, (hi - lo) / 2
    for px in range(int(lo), int(hi) + 1):
        x = px - x0; top = np.interp(px, *line.T) - y0; d = gap * max(0, 1 - abs((px - mid) / half) ** 2.4) ** .8
        if d < 1: continue
        y = np.arange(int(round(top)), chin); j = np.clip(top + (y - top - d) * (chin - top) / (chin - top - d), top, chin - 1).astype(int); column = a[j, x].copy(); dark = y < top + d
        column[dark] = (48, 20, 22)
        if who['mouth']['teeth'] and gap > 9: column[dark & (y < top + d * .28) & (abs(px - mid) < half * .7)] = (196, 178, 164)
        column[dark & (y > top + d * .66) & (abs(px - mid) < half * .5)] = (128, 58, 58)
        out[y, x] = column
    return out


def store(folder, name, a): Image.fromarray(np.clip(a, 0, 255).astype('uint8')).save(f'{folder}/{name}.png')
def cloth(color, soft, stripes=0.0):
    a = np.ones((32, 32, 3)) * np.array(color, float) + rng.normal(0, soft, (32, 32, 1)); a[:, ::4] *= 1 - stripes; return a


def neck(low):
    m = Mesh(); turns = np.radians(np.arange(0, 360, 36))
    rings = [[m.add((r * np.sin(t), y, r * np.cos(t) * .96 - .004), (t / 2, y * 9)) for t in turns] for y, r in ((.085, .040), (.050, .0405), *low)]
    for a, b in zip(rings, rings[1:]):
        for i in range(10): k = (i + 1) % 10; m.quad(b[i], b[k], a[k], a[i])
    return m


def buttons(places, lift):
    m = Mesh()
    for x, y in places:
        z = body.surface(x, y) + lift; ring = [m.add((x + .0085 * np.cos(t), y + .0085 * np.sin(t), z), (0, 0)) for t in np.linspace(0, 2 * np.pi, 8, False)]; tip = m.add((x, y, z + .003), (.5, .5))
        m.f += [(ring[i], ring[(i + 1) % 8], tip) for i in range(8)]
    return m


def write(folder, name, who, picture, parts, cloths):
    shell = hair(who); inner = lining(who, shell); plain = texture(who, picture)
    save({'face': finish(who, face(who), False), 'hair': finish(who, shell, True), 'lining': finish(who, inner, True)}, f'{folder}/{name}_head.glb', {k: k for k in ('face', 'hair', 'lining')})
    save({k: hard(m) for k, m in parts.items()}, f'{folder}/{name}_body.glb', {k: k for k in parts})
    for tail, gap in (('', 0), ('_open', 7), ('_wide', 13)): store(folder, name + '_face' + tail, talk(who, plain, gap) if gap else plain)
    for k, a in cloths.items(): store(folder, f'{name}_{k}', a)


if __name__ == '__main__':
    nina, waitress, folder = sys.argv[1:4]
    # Nina: an open black cardigan with buttons over a black top with a square neck, a dark skirt.
    body.COAT = np.array([(-.008, .050, .040, .055), (-.022, .100, .062, .076), (-.050, .152, .078, .088), (-.080, .176, .092, .096), (-.120, .174, .112, .100), (-.200, .164, .124, .098), (-.300, .148, .110, .090), (-.400, .150, .108, .092), (-.520, .172, .122, .112), (-.640, .180, .132, .122)])
    knit = loft(); V = [(.010, .040), (-.030, .064), (-.060, .070), (-.100, .068), (-.145, .063), (-.200, .056), (-.260, .049), (-.360, .042), (-.480, .042), (-.630, .050)]
    chest = patch([(y, 0, x) for y, x in V[:5]], .008); top = patch([(y, 0, x) for y, x in V[4:]], .010); edge = patch([(y, x - .002, x + .021) for y, x in V], .014)
    round_ones = buttons([(-.064, -.205), (-.055, -.300), (-.052, -.395)], .016)
    body.COAT = np.array([(-.560, .158, .110, .100), (-.640, .172, .124, .114), (-.780, .186, .140, .126), (-.960, .200, .160, .140)]); skirt = loft()
    write(folder, 'nina', NINA, nina, {'cardigan': knit, 'edge': edge, 'top': top, 'chest': chest, 'buttons': round_ones, 'skirt': skirt, 'neck': neck(((.022, .043), (.002, .056), (-.020, .076)))},
          {'cardigan': cloth((60, 53, 57), 1.6, .07), 'edge': cloth((70, 62, 66), 1.6, .16), 'top': cloth((36, 32, 37), 1.4, .05), 'buttons': cloth((108, 88, 74), 3), 'skirt': cloth((46, 42, 50), 2), 'skin': cloth((180, 146, 130), 1.4)})
    # The waitress: a dark red dress with short sleeves, white collar and cuffs, an apron, a badge.
    body.COAT = np.array([(-.018, .054, .042, .058), (-.026, .108, .070, .082), (-.050, .166, .088, .096), (-.080, .192, .104, .106), (-.120, .190, .134, .112), (-.200, .182, .146, .112), (-.300, .170, .126, .106), (-.400, .172, .126, .110), (-.520, .200, .144, .134), (-.700, .212, .162, .150), (-.930, .220, .176, .164)])
    dress = loft(); apron = patch([(-.300, 0, .150), (-.330, 0, .158), (-.420, 0, .160), (-.560, 0, .168), (-.700, 0, .160), (-.800, 0, .130)], .022)
    chest = patch([(.012, 0, .040), (-.030, 0, .046), (-.070, 0, .030), (-.112, 0, .004)], .007)
    collar = patch([(.014, .047, .062), (-.004, .047, .088), (-.040, .040, .106), (-.076, .028, .096), (-.092, .022, .058)], .013, stand=True); lapel = patch([(-.066, .026, .060), (-.092, .012, .052), (-.128, -.003, .012)], .014)
    badge = patch([(-.122, .070, .118), (-.146, .072, .120)], .013, sides=(1,)); frame = patch([(-.118, .066, .122), (-.150, .068, .124)], .010, sides=(1,))
    write(folder, 'waitress', WAITRESS, waitress, {'dress': dress, 'apron': apron, 'chest': chest, 'lapel': lapel, 'collar': collar, 'frame': frame, 'badge': badge, 'neck': neck(((.020, .043), (-.030, .052)))},
          {'dress': cloth((122, 62, 66), 2), 'white': cloth((206, 186, 172), 2.5), 'badge': cloth((214, 180, 126), 3), 'frame': cloth((92, 66, 52), 2), 'skin': cloth((206, 152, 114), 1.6)})
