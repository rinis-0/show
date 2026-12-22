"""Heads of the crew: the shape in clay and the paint. Zero is between the eyes, x right, y up, z forward, meters."""
import numpy as np
from clay import Clay, Ball, Bone, Cut, turned, cloud, near_line, bell, ramp, mix


class Head:
    """Numbers that make one face different from another. Lengths in meters."""
    eye = (.0315, 0, .0685); eyeball = .0122
    upper_lid, lower_lid = 13, 15        # degrees from the middle of the eye: the height of the opening
    width = 1.0; jaw = .050; chin = -.103; cheeks = .0; nose = 1.0; nose_long = -.043; brow = .0; sag = .0; ears = 1.0
    skin = (196, 148, 120); iris = (92, 74, 50); hair = (62, 46, 34); brows = (58, 42, 32); brow_thick = .0036; stubble = .5; red = .5; age = .0; moustache = False; bald = False
    neck = .050; smile = .0010

    def clay(self):
        c = Clay(); W = self.width; ex, ey, ez = self.eye; r = self.eyeball; e = lambda s: np.array((ex * s, ey, ez)); f = self.cheeks; low = self.chin
        c.add(Ball((0, .038, -.018), (.0790 * W, .084, .096)))
        c.add(Ball((0, .030, .038), (.066 * W, .050, .050)), .03)
        c.add(Ball((0, -.040, .022), (.0585 * W, .072, .060)), .03)
        c.both(lambda s: Bone((self.jaw * 1.06 * W * s, -.050, -.004), (.020 * W * s, low + .010, .062), .017 + f * .3, .0145), .035)
        c.add(Ball((0, low + .008, .074), (.019, .0135, .013)), .020)
        c.both(lambda s: Ball((.044 * W * s, -.026, .050), (.020 + f * .5, .016 + f * .6, .019 + f * .5)), .025)
        if f: c.both(lambda s: Ball((.036 * W * s, -.050, .052), (.022, .024, .020 + f)), .03); c.add(Ball((0, low - .004, .035), (.040, .016 + f, .034)), .03)
        c.both(lambda s: Bone((.010 * s, .0175, .0835), (.043 * W * s, .0195, .066), .0075 + self.brow, .0065), .014)
        c.both(lambda s: Ball(e(s) + (.001 * s, .002, .019), (.0185, .0120, .0125)), .012, carve=True)
        # the nose
        N = self.nose; ny = self.nose_long
        c.add(Bone((0, .008, .0835), (0, ny + .008, .0985 + .004 * N), .0056 * N, .0080 * N), .016)
        c.add(Ball((0, ny, .1020 + .003 * N), (.0118 * N, .0100 * N, .0108 * N)), .010)
        c.both(lambda s: Ball((.0125 * N * s, ny - .002, .0905), (.0078 * N, .0072 * N, .0110 * N)), .006)
        c.both(lambda s: Bone((.0058 * N * s, ny - .0100 * N, .1000), (.0070 * N * s, ny - .004, .0940), .0030 * N, .0022), .0025, carve=True)
        # the mouth: a soft hill, two lips, a line between them
        my = -.0715; mz = .0855
        c.add(Ball((0, my - .001, .066), (.029, .021, .0215)), .022)
        c.both(lambda s: Bone((.0225 * s, my - .0005, mz - .0085), (.0045 * s, my + .0040, mz + .0020), .0026, .0040), .0055)
        c.add(Bone((0, my + .0028, mz + .0015), (0, my + .0030, mz + .0025), .0036), .005)
        c.both(lambda s: Bone((.0205 * s, my - .0030, mz - .0085), (0, my - .0066, mz + .0018), .0028, .0052), .0060)
        c.add(Bone((0, my - .0190, .0800), (0, my - .0195, .0800), .003), .012)
        # folds: from the nose to the mouth, under the eyes, on the forehead
        deep = .0007 + .0011 * self.age
        c.both(lambda s: Bone((.0200 * s, ny + .002, .0880), (.0325 * s, my + .004, .0790), deep), .0045, carve=True)
        if self.sag: c.both(lambda s: Ball(e(s) + (.001 * s, -.0125, .0075), (.0125, .0045, .0060)), .005)
        # the eyes: a ball, an upper and a lower lid
        c.both(lambda s: Ball(e(s), r), .0012, part='eye')
        up, down = np.radians((self.upper_lid, self.lower_lid))
        c.both(lambda s: Cut(Ball(e(s), r + .0019), e(s), (-.10 * s, np.cos(up), -np.sin(up)), .0006), .0016)
        c.both(lambda s: Cut(Ball(e(s), r + .0015), e(s), (0, -np.cos(down), -np.sin(down)), .0006), .0016)
        c.both(lambda s: Bone(e(s) + (-.0145 * s, .0085, .0085), e(s) + (.0165 * s, .0075, .0030), .0033, .0036), .006)
        # the ears
        E = self.ears; at = lambda s: np.array((.0735 * W * s, -.008, -.014)); tilt = lambda s: turned(-10, 16 * s, -9 * s)
        c.both(lambda s: Ball(at(s) + (.0055 * s, 0, 0), (.0062, .0310 * E, .0185 * E), tilt(s)), .006)
        c.both(lambda s: Ball(at(s) + (.0115 * s, .003, .002), (.0052, .0200 * E, .0105 * E), tilt(s)), .003, carve=True)
        c.both(lambda s: Bone(at(s) + (.0055 * s, .006, .004), at(s) + (.0050 * s, -.013, .009), .0028), .005)
        # the neck
        c.add(Bone((0, -.060, -.026), (0, -.190, -.036), self.neck, self.neck * 1.07), .034)
        self.grow_hair(c); return c

    def grow_hair(self, c):
        """The hair is a little thicker than the skin."""

    def paint(self, p, n, open_, mouth='closed', shut=False):
        """Colors from 0 to 255 for places on the head. An open mouth pulls the paint under it down, the bone of the jaw does the rest."""
        drop = {'closed': 0, 'open': .0045, 'wide': .0085}[mouth]; my = -.0727
        if drop:
            d = drop * np.clip(1 - (np.abs(p[..., 0]) / .021) ** 2.4, 0, 1) ** .8 * (p[..., 2] > .055); inside = (p[..., 1] < my) & (p[..., 1] > my - d); under = np.where(p[..., 1] < my, d * np.clip((p[..., 1] - self.chin) / (my - self.chin), 0, 1), 0); p = p + np.stack([0 * d, under, 0 * d], -1)
            c = self.paint(p, n, open_); c = mix(c, (40, 15, 15), inside * 1.0); return mix(c, (186, 172, 150), inside * (p[..., 1] - under > my - .0032) * (np.abs(p[..., 0]) < .015) * (drop > .006))
        x, y, z = p[..., 0], p[..., 1], p[..., 2]; side = np.where(x < 0, -1.0, 1.0); ax = np.abs(x); q = np.stack([ax, y, z], -1); xy = q[..., :2]; ex, ey, ez = self.eye
        my = -.0715; ny = self.nose_long; front = ramp(z, .02, .06)
        c = np.broadcast_to(np.array(self.skin, float), p.shape).copy(); c *= (1 + .035 * cloud(p, .022, 1) + .030 * cloud(p, .007, 2) + .030 * cloud(p, .0022, 3))[..., None]
        blush = bell(np.linalg.norm(q - (.040, -.030, .062), axis=-1), .022) * .8 + bell(np.linalg.norm(q - (0, ny, .104), axis=-1), .015) + bell(np.linalg.norm(q - (.079, -.008, -.014), axis=-1), .026) * .9
        c = mix(c, np.array(self.skin) * (1.02, .84, .80), blush * self.red * .7); c = mix(c, np.array(self.skin) * (1.05, 1.04, 1.0), bell(np.linalg.norm(q - (0, .045, .080), axis=-1), .030) * .5)
        socket = bell(np.linalg.norm((q - (ex, ey + .001, ez + .010)) / (1.35, 1, 1), axis=-1), .0135); c = mix(c, np.array(self.skin) * (.66, .56, .56), socket * (.50 + .25 * self.age))
        c = mix(c, np.array(self.skin) * (.70, .58, .60), bell(np.linalg.norm((q - (ex + .001, -.0125, .078)) / (1.5, .55, 1), axis=-1), .009) * (.25 + .5 * self.age))
        # wrinkles are painted: a dark line and a light one under it
        lines = [([(.0165, ny + .006, .090), (.0255, my + .014, .086), (.0320, my + .001, .079), (.0330, my - .008, .075)], .0016, .30 + .45 * self.age)]
        if self.age > .3: lines += [([(0, .043 + .009 * i, .085), (.020, .0455 + .009 * i, .083), (.040 - .003 * i, .0420 + .009 * i, .070)], .0012, .42 * self.age) for i in range(3)] + [([(ex + .016, .001, .070), (ex + .026, .002 + d, .060)], .0010, .35 * self.age) for d in (.006, -.001, -.008)] + [([(.0045, .012, .088), (.0055, .024, .088)], .0012, .45 * self.age), ([(ex - .013, -.0145, .080), (ex + .004, -.0195, .080), (ex + .015, -.0150, .072)], .0013, .42 * self.age)]
        for line, thin, strong in lines:
            line = np.array(line)[:, :2]; d, t = near_line(xy, line); k = strong * np.sin(np.pi * np.clip(t * .88 + .06, 0, 1)) * (1 + .3 * cloud(p, .006, 12)) * front; up, _ = near_line(xy + (0, thin * 1.9), line); c = mix(c, np.array(self.skin) * (.60, .46, .42), bell(d, thin) * k); c = mix(c, np.array(self.skin) * (1.10, 1.08, 1.05), bell(up, thin * 1.1) * k * .45)
        # stubble
        d, _ = near_line(q, [(.058, -.030, .000), (.050, -.062, .030), (.026, -.085, .066), (0, -.088, .080)]); beard = bell(d, .026) + bell(np.linalg.norm(q - (0, -.060, .088), axis=-1), .014) * .9
        beard *= 1 - bell(np.linalg.norm((q - (0, my, .086)) / (1.7, .7, 1), axis=-1), .011); c = mix(c, np.array(self.hair) * .8 + 30, np.clip(beard, 0, 1) * self.stubble * (.62 + .38 * cloud(p, .0016, 5)))
        # lips
        lip = bell((y - (my - .0005)), .0068) * ramp(.0265 - ax, 0, .009) * ramp(z, .070, .078); lip = np.clip(lip * 1.5 - .35, 0, 1); c = mix(c, np.array(self.skin) * (.84, .58, .56), lip * .85)
        c = mix(c, (74, 34, 30), bell(y - (my - .0012 + self.smile * ramp(ax, .010, .027)), .0012) * ramp(.0275 - ax, 0, .003) * ramp(z, .068, .076))
        # brows: short hairs along a line
        line = [(.0125, .0172 + self.brow), (.022, .0208 + self.brow), (.034, .0222 + self.brow), (.0475, .0168 + self.brow)]; d, t = near_line(xy, line); hairs = cloud(np.stack([ax * .35 + y * .8, y - ax * .5, z], -1), (.0009, .0030, .01), 7)
        c = mix(c, self.brows, ramp(self.brow_thick * (1.15 - .55 * t) * (1 + .35 * hairs) - d, -.0012, .0010) * front * (.86 + .14 * hairs))
        # hair
        c = self.paint_hair(c, p, n)
        # the darkness of the places where no light comes
        c = c * (.50 + .50 * np.clip(open_ * 1.12, 0, 1))[..., None] * (.93 + .07 * n[..., 1:2])
        # eyes: white, iris, pupil, a spark, the line of lashes
        eye = np.stack([ex * side, np.full_like(x, ey), np.full_like(x, ez)], -1); v = p - eye; far = np.linalg.norm(v, axis=-1); ball = (np.abs(far - self.eyeball) < .0008) & (v[..., 2] > .003)
        if not shut:
            a = np.degrees(np.arccos(np.clip((v @ np.array((0, -.02, .9998))) / np.maximum(far, 1e-6), -1, 1)))
            w = np.array((204, 196, 184.)) * (1 - .30 * ramp(np.abs(v[..., 0]), .005, .0105) - .34 * ramp(v[..., 1], .000, .0045))[..., None]; w = mix(w, np.array(self.iris) * (.75 + .45 * ramp(-v[..., 1], -.004, .004))[..., None], ramp(-a, -27, -24)); w = mix(w, np.array(self.iris) * .35, bell(a - 25, 2.6) * .8); w = mix(w, (14, 11, 10), ramp(-a, -12.5, -10.5))
            w = mix(w, (250, 246, 236), bell(np.linalg.norm(v[..., :2] - (.0022, .0024), axis=-1), .0011)); c = np.where(ball[..., None], w, c)
            lash = (far > self.eyeball + .0009) & (far < self.eyeball + .0034) & (v[..., 2] > .004); edge = np.degrees(np.arctan2(v[..., 1], v[..., 2])); c = mix(c, (40, 26, 22), lash * bell(edge - self.upper_lid - 1.0, 6.0) * .95); c = mix(c, np.array(self.skin) * (.62, .45, .43), lash * bell(edge + self.lower_lid + 1, 4.5) * .55)
        else: c = mix(c, (48, 30, 26), bell(np.degrees(np.arctan2(v[..., 1], v[..., 2])) + 11, 4.0) * (far < self.eyeball + .004) * (v[..., 2] > .004) * .9)
        return self.paint_last(c, p, n, open_)

    def paint_hair(self, c, p, n): return c
    def paint_last(self, c, p, n, open_): return c

    def combed(self, p, color, flow=(.0013, .012, .0013)):
        k = cloud(p, flow, 21) * .5 + cloud(p, np.array(flow) * 2.3, 22) * .5; return np.array(color, float) * (1 + .34 * k + .08 * cloud(p, .02, 23))[..., None]


class Vitya(Head):
    """The operator: round, kind, unshaven, a cap on short brown hair."""
    cheeks = .006; width = 1.02; jaw = .052; nose = 1.04; nose_long = -.040; smile = .0026; stubble = .42; red = .75; iris = (86, 92, 70); brow_thick = .0040; upper_lid = 17; lower_lid = 14; neck = .052; age = .15; chin = -.101

    def grow_hair(self, c):
        c.both(lambda s: Ball((.066 * self.width * s, .022, -.030), (.0135, .040, .052)), .006); c.add(Ball((0, -.005, -.078), (.056, .055, .036)), .01)

    def paint_hair(self, c, p, n):
        x, y, z = np.abs(p[..., 0]), p[..., 1], p[..., 2]; edge = cloud(p, .004, 9) * .003
        side = ramp(-.004 - z + edge, 0, .003) * ramp(y + .030 + edge, 0, .006) * ramp(x, .045, .050); burns = ramp(.014 - z + edge, 0, .004) * ramp(y + .016 + edge, 0, .006) * ramp(x, .060, .064); back = ramp(-.052 - z + edge, 0, .004) * ramp(y + .062 + edge, 0, .008)
        k = np.maximum(np.maximum(side, burns), back); ear = bell(np.linalg.norm((np.stack([x, y, z], -1) - (.083 * self.width, -.008, -.014)) / (1, 2.0, 1.3), axis=-1), .017) > .30
        return mix(c, self.combed(p, self.hair), np.where(ear, 0, k))


class Palych(Head):
    """The director: sixty, bald with grey sides, a thick mustache, tired eyes."""
    cheeks = .004; width = 1.0; jaw = .051; nose = 1.14; nose_long = -.044; sag = .5; ears = 1.14; stubble = .22; red = .8; age = 1.0; upper_lid = 10; lower_lid = 13; iris = (96, 112, 120); skin = (200, 154, 128); hair = (150, 146, 140); brows = (132, 126, 118); brow_thick = .0050; bald = True; moustache = True; brow = .001

    def grow_hair(self, c):
        c.both(lambda s: Ball((.0665 * s, .008, -.040), (.0140, .034, .046)), .005); c.add(Ball((0, -.004, -.082), (.060, .040, .034)), .008)
        c.both(lambda s: Bone((.004 * s, -.0585, .0950), (.0265 * s, -.0700, .0815), .0072, .0052), .003); c.both(lambda s: Bone((.0265 * s, -.0700, .0815), (.0330 * s, -.0800, .0740), .0052, .0030), .003)

    def paint_hair(self, c, p, n):
        x, y, z = np.abs(p[..., 0]), p[..., 1], p[..., 2]; q = np.stack([x, y, z], -1); edge = cloud(p, .004, 9) * .003
        k = np.maximum(ramp(.004 - z + edge, 0, .005) * ramp(y + .024 + edge, 0, .006) * ramp(.040 - y + edge, 0, .010) * ramp(x, .050, .056), ramp(-.050 - z + edge, 0, .005) * ramp(y + .046 + edge, 0, .008) * ramp(.032 - y + edge, 0, .012))
        ear = bell(np.linalg.norm((q - (.082, -.008, -.014)) / (1, 2.2, 1.4), axis=-1), .018) > .30; c = mix(c, self.combed(p, self.hair), np.where(ear, 0, k) * .95)
        d, _ = near_line(q, [(0, -.0590, .0970), (.0265, -.0705, .0830), (.0335, -.0810, .0750)]); return mix(c, self.combed(p, (158, 152, 142), (.0014, .009, .003)), ramp(.0088 - d + edge * .4, 0, .0018))
