"""Shared brushes for the texture scripts: tiling noise, wood, cloth, stone, and a pen that draws in small units.
The look is PS2: painted surfaces of 256 or 512 pixels with soft light and wear, 256 colors each.
"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONTS = '/System/Library/Fonts/Supplemental'


class Brush:
    def __init__(self, seed, folder):
        self.rng = np.random.default_rng(seed); self.folder = folder

    def noise(self, h, w, high, wide=None):
        """Tiling soft noise around zero with spots of about high x wide pixels, deviation 1."""
        wide = high if wide is None else wide
        f = np.exp(-2 * np.pi ** 2 * ((np.fft.fftfreq(h)[:, None] * high / 2.6) ** 2 + (np.fft.rfftfreq(w)[None] * wide / 2.6) ** 2)); f[0, 0] = 0
        a = np.fft.irfft2(np.fft.rfft2(self.rng.normal(size=(h, w))) * f, (h, w)); return a / a.std()

    def paint(self, color, wide, fine, h=256, w=256):
        """Plain paint: large spots, small spots and grain. The numbers are in steps of color."""
        n = self.noise(h, w, h / 4) * wide * .55 + self.noise(h, w, h / 11) * wide * .4 + self.noise(h, w, 5) * fine * .45 + self.noise(h, w, 1.5) * fine * .4
        return np.array(color, float) + n[..., None]

    def relief(self, height, strength):
        """Light from above on a bumpy surface."""
        return 1 + np.clip((np.roll(height, 1, 0) - np.roll(height, -1, 0)) * strength, -.6, .6)[..., None]

    def scratches(self, h, w, count, long, lean=.35):
        im = Image.new('L', (w * 3, h * 3)); d = ImageDraw.Draw(im); r = self.rng
        for _ in range(count):
            x, y, a, n, c = r.uniform(w, 2 * w), r.uniform(h, 2 * h), r.normal(0, lean) + np.pi * r.integers(2), r.uniform(long * .2, long), int(r.uniform(50, 255))
            for sx in (-w, 0, w):
                for sy in (-h, 0, h): d.line((x + sx, y + sy, x + sx + n * np.cos(a), y + sy + n * np.sin(a)), c, 1)
        return np.asarray(im.crop((w, h, 2 * w, 2 * h)), float) / 255

    def cracks(self, h, w, cell, thin):
        """Thin lines where soft noise crosses zero, only here and there."""
        return np.exp(-(self.noise(h, w, cell) / thin) ** 2) * np.clip(self.noise(h, w, cell * 1.5) - .6, 0, 1)

    def wood(self, color, boards=0, h=512, w=512, rings=5.0, strength=1.0, knots=.6, gloss=0.0):
        """Upright grain. Boards is their number in one tile, 0 is one piece."""
        r = self.rng; out = np.zeros((h, w, 3)); n = max(boards, 1); y, x = np.mgrid[0:h, 0:w].astype(float)
        bend, fiber, pore, spot = self.noise(h, w, h / 2.2, w / (3 * n)), self.noise(h, w, 90, 1.6), self.noise(h, w, 46, 1.2), self.noise(h, w, h / 3, w / (2 * n))
        for b in range(n):
            x0, x1 = round(b * w / n), round((b + 1) * w / n); s = slice(x0, x1); move = int(r.integers(h)); wide = x1 - x0
            roll = lambda a: np.roll(a, move, 0)[:, s]
            t = (x[:, s] - x0) / wide + roll(bend) * .13 + (0 if boards else 0); dark = np.zeros((h, wide))
            if r.random() < knots:
                ky, kx, size = r.uniform(0, h), r.uniform(.25, .75) * wide, r.uniform(.05, .09) * min(wide * 1.6, 130)
                dy = (y[:, s] - ky + h / 2) % h - h / 2; dx = x[:, s] - x0 - kx; d = np.hypot(dx, dy / 2.4) / size
                t += np.sign(dx) * -.10 * np.exp(-(d / 3.2) ** 2); dark = np.exp(-(d / .8) ** 2) * .55 + np.exp(-((d - 1.15) / .22) ** 2) * .22
            turns = rings if boards else round(rings) ; ring = np.sin(2 * np.pi * (t * turns + (r.random() if boards else 0)))
            v = (np.sign(ring) * np.abs(ring) ** .7 * .055 + roll(fiber) * .040 + roll(spot) * .035) * strength
            v -= np.clip(roll(pore) - 1.2, 0, 2) * .13 * strength + dark
            tone = np.array(color, float) * (1 + (r.uniform(-.09, .09) if boards else 0)) * np.array((1, 1 + r.normal(0, .012), 1 + r.normal(0, .03)))
            c = tone * (1 + v)[..., None]
            if boards:
                edge = (x[:, s] - x0); gap = max(2.0, wide * .022); c *= (1 - .72 * np.exp(-(edge / gap) ** 2) + .16 * np.exp(-((edge - gap * 2.6) / gap) ** 2) - .22 * np.exp(-((wide - 1 - edge) / (gap * 1.3)) ** 2))[..., None]
            out[:, s] = c
        if gloss: out += (np.clip(self.noise(h, w, h / 3, w / 5), 0, 2) * gloss)[..., None]
        return out

    def weave(self, color, soft, threads=64, h=256, w=256, depth=.16, ribs=False):
        """Cloth: threads over and under each other, or vertical ribs like in a knitted jacket."""
        y, x = np.mgrid[0:h, 0:w]; a = np.sin(2 * np.pi * x / w * threads); b = np.sin(2 * np.pi * y / h * threads)
        n = np.abs(np.sin(np.pi * x / w * threads)) ** .6 * (1 + .25 * np.sin(2 * np.pi * (y / h * threads + np.abs(((x / w * threads) % 1) - .5) * 2))) - .8 if ribs else np.where((np.floor(x / w * threads) + np.floor(y / h * threads)) % 2, a, b) * .5
        v = n * depth + (self.noise(h, w, 2, 9) + self.noise(h, w, 9, 2)) * .018 + self.noise(h, w, h / 5) * soft / 100
        return np.array(color, float) * (1 + v)[..., None]

    def stains(self, a, color, amount, high, wide=None):
        h, w = a.shape[:2]; k = np.clip(self.noise(h, w, high, wide) * .5 + self.noise(h, w, 14) * .16 - .35, 0, 1)[..., None] * amount
        return a * (1 - k) + np.array(color, float) * k

    def tiles(self, painted, n, seam=3.0, dark=.5):
        """Seams between n x n tiles with a worn edge on every one."""
        h, w = painted.shape[:2]; y, x = np.mgrid[0:h, 0:w]; out = painted
        for at, size in ((y % (h / n), h / n), (x % (w / n), w / n)):
            d = np.minimum(at, size - at); out = out * (1 - (1 - dark) * np.exp(-(d / seam) ** 2) - .07 * np.exp(-((d - seam * 3) / (seam * 2)) ** 2))[..., None] + (9 * np.exp(-((at - seam * 2.2) / seam) ** 2))[..., None]
        return out

    def leaves(self, color, h=512, count=2600, size=17, spread=.24):
        """Many painted leaves, the lower ones dark."""
        pen = Pen(h, h, tuple(c * .42 for c in color), 1)
        for n in range(count):
            k = .5 + .62 * n / count + self.rng.normal(0, .07); t = np.array(color) * k * (1 + self.rng.normal(0, spread * .35, 3)); cx, cy, a, l = self.rng.uniform(0, h), self.rng.uniform(0, h), self.rng.uniform(0, 7), size * self.rng.uniform(.6, 1.2)
            ux, uy = np.cos(a), np.sin(a); shape = [(l * u, l * .36 * v) for u, v in ((-1, 0), (-.4, .9), (.35, .8), (1, 0), (.35, -.8), (-.4, -.9))]
            for sx in (-h, 0, h):
                for sy in (-h, 0, h):
                    if -30 < cx + sx < h + 30 and -30 < cy + sy < h + 30:
                        pen.poly([(cx + sx + px * ux - py * uy, cy + sy + px * uy + py * ux) for px, py in shape], np.clip(t, 0, 255)); pen.line(((cx + sx - l * ux * .8, cy + sy - l * uy * .8), (cx + sx + l * ux * .8, cy + sy + l * uy * .8)), np.clip(t * .82, 0, 255), .8)
        return pen.done()

    def save(self, name, a):
        im = Image.fromarray(np.clip(a, 0, 255).astype('uint8'), 'RGB')
        im.quantize(256, Image.MEDIANCUT, dither=Image.FLOYDSTEINBERG).save(f'{self.folder}/{name}.png', optimize=True)


class Pen:
    """Draws in small units. The picture is `k` times larger, with smooth edges."""
    def __init__(self, w, h, color, k=4):
        self.k = k; self.size = (w * k, h * k); self.s = k * 2; self.im = Image.new('RGB', (w * self.s, h * self.s), self._c(color)); self.d = ImageDraw.Draw(self.im)

    def _p(self, p): return [tuple(c * self.s for c in q) for q in p] if hasattr(p[0], '__len__') else [c * self.s for c in p]
    def _c(self, c): return None if c is None else tuple(int(v) for v in c)
    def box(self, p, fill=None, outline=None, width=1, r=0): self.d.rounded_rectangle(self._p(p), r * self.s, self._c(fill), self._c(outline), round(width * self.s))
    def ellipse(self, p, fill=None, outline=None, width=1): self.d.ellipse(self._p(p), self._c(fill), self._c(outline), round(width * self.s))
    def poly(self, p, fill): self.d.polygon(self._p(p), self._c(fill))
    def pie(self, p, a, b, fill): self.d.pieslice(self._p(p), a, b, self._c(fill))
    def line(self, p, fill, width=1): self.d.line(self._p(p), self._c(fill), max(1, round(width * self.s)), joint='curve')
    def font(self, name, size): return ImageFont.truetype(f'{FONTS}/{name}.ttf', size * self.s)
    def length(self, text, f): return self.d.textlength(text, f) / self.s
    def text(self, x, y, text, f, color): self.d.text((x * self.s, y * self.s), text, self._c(color), f)
    def center(self, x, y, text, f, color): self.text(x - self.length(text, f) / 2, y, text, f, color)
    def done(self, blur=0):
        im = self.im.resize(self.size, Image.LANCZOS); return np.asarray(im.filter(ImageFilter.GaussianBlur(blur)) if blur else im, float)
