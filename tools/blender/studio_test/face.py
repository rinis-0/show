"""Paint the host face: a height map gives baked soft shading, details are drawn on top."""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
OUT = sys.argv[1]; rng = np.random.default_rng(11)
S = 1024; MM = 240 / S
zz, xx = np.mgrid[0:S, 0:S].astype(float); xx = (xx + .5) * MM - 120; zz = 240 - (zz + .5) * MM
def blur(a, mm): 
    r = mm / MM; f = np.fft.rfft2(np.pad(a, 128, mode='edge')); n = S + 256
    k = np.exp(-2 * (np.pi * r) ** 2 * (np.fft.fftfreq(n)[:, None] ** 2 + np.fft.rfftfreq(n)[None] ** 2))
    return np.fft.irfft2(f * k, (n, n))[128:-128, 128:-128]
def fbm(mm): a = blur(rng.normal(size=(S, S)), mm); return a / a.std()
def sm(a, b, v): t = np.clip((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
# a little asymmetry so it does not look mirrored
X = xx + .5 * fbm(26); Z = zz + .45 * fbm(26) - .012 * xx
A = np.abs(X)
def g(cx, cz, rx, rz, m=True): return np.exp(-(((A if m else X) - cx) / rx) ** 2 - ((Z - cz) / rz) ** 2)
def seg(p, q, w):
    p, q = np.array(p, float), np.array(q, float); d = q - p
    t = np.clip(((A - p[0]) * d[0] + (Z - p[1]) * d[1]) / (d @ d), 0, 1)
    return np.exp(-((A - p[0] - t * d[0]) ** 2 + (Z - p[1] - t * d[1]) ** 2) / w ** 2) * np.sin(np.pi * np.clip(t * .9 + .05, 0, 1))
H = 26 * np.sqrt(np.clip(1 - (xx / 92) ** 2, .02, 1)) - ((zz - 110) / 55) ** 2 * 2
ridge = np.interp(zz, [70, 77, 82, 100, 124, 134, 146], [0, 5, 14, 11, 6, 4.5, 0]); wid = np.interp(zz, [78, 90, 110, 130, 145], [8.5, 7, 6.2, 6.5, 11])
H += ridge * np.exp(-(A / wid) ** 2.4) + 3 * g(0, 84, 7, 6) + 5 * g(11.5, 81, 4.6, 5) - 1.5 * g(15.5, 85, 2.2, 4)
H += 4 * g(27, 143, 19, 6.5) + 1.5 * g(0, 170, 40, 18) - 7.5 * g(29, 125, 15, 9) - 3 * g(17, 126, 5, 7)
H += 5 * g(31, 120.5, 12, 8) + 5 * g(47, 102, 15, 10) - 4.5 * g(47, 72, 13, 17)
H += 4.5 * g(0, 56, 25, 17) - 1.2 * g(0, 67, 2.4, 6) + .8 * g(5, 67, 2.2, 6)
H += 2.6 * g(0, 56.6, 19, 3) + 3 * g(0, 47.5, 15, 3.6) - 2.6 * np.exp(-((Z - 52.4 + .0035 * A ** 2 * .6) / 1.1) ** 2) * (1 - sm(23, 28, A)) - 1.6 * g(26, 51, 3, 3)
H += -3 * g(0, 40, 12, 3.6) + 5 * g(0, 22, 16, 11) - 1.6 * seg((15, 84), (31, 55), 3) - 1.1 * seg((17, 116), (36, 108), 2.6)
H -= .22 * (g(0, 166, 38, 1.4) + g(0, 176, 32, 1.4)) + .4 * g(4.5, 146, 1.3, 6)
H = blur(H, .7) + .035 * fbm(.5)
gz, gx = np.gradient(H, MM); gz = -gz
n = np.dstack([-gx * .8, -gz * .8, np.ones_like(H)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
L = np.array([-.36, .52, .78]); L /= np.linalg.norm(L)
sh = np.clip(n @ L, 0, 1); ao = sum(np.clip(blur(H, r) - H, 0, 9) / r for r in (3, 6, 12))
light = np.clip(.40 + .72 * sh - .23 * ao, .16, 1.15)
col = np.ones((S, S, 3)) * np.array([206, 158, 130.])
def tint(mask, c, a):
    global col; m = np.clip(mask, 0, 1)[..., None] * a; col = col * (1 - m) + np.array(c, float) * m
tint(g(40, 95, 20, 16) + g(0, 84, 10, 8), (205, 130, 108), .38); tint(g(29, 117, 14, 6), (150, 104, 104), .42)
tint(.5 + .22 * fbm(7), (196, 140, 112), .3)
beard = np.clip(sm(74, 58, Z + .0 * A) * sm(-4, 14, Z) + sm(40, 58, A) * sm(100, 84, Z), 0, 1) * (1 - g(0, 52, 23, 8)) * (1 - .6 * g(0, 40, 6, 4))
beard = np.maximum(beard * (1 - g(38, 82, 18, 14)), .8 * g(0, 68, 18, 5))
tint(beard, (128, 106, 98), .36); tint(beard * blur((fbm(.38) > .9) * 1., .3), (84, 64, 58), .32)
lips = np.clip(g(0, 56, 17, 3.3) ** .5 * 1.5 - .75, 0, 1) + np.clip(g(0, 48, 14, 4) ** .5 * 1.5 - .75, 0, 1)
tint(blur(np.clip(lips, 0, 1), .7), (172, 100, 90), .75)
lt = light[..., None]; img = col * lt ** np.array([.88, 1.10, 1.18])
spec = np.clip(n @ (np.array([-.2, .34, .92]) / 1.0), 0, 1) ** 26 * (1 - .6 * beard); img += spec[..., None] * np.array([26, 23, 21])
im = Image.fromarray(np.clip(img, 0, 255).astype('uint8'))
K = 4; big = im.resize((S * 2, S * 2), Image.BICUBIC); Q = S * 2 / 240
def P(x, z): return ((x + 120) * Q, (240 - z) * Q)
def draw(pts, c, a, b, line=0):
    m = Image.new('L', big.size, 0); d = ImageDraw.Draw(m); pp = [P(*p) for p in pts]
    d.line(pp, fill=int(255 * a), width=max(1, int(line * Q)), joint='curve') if line else d.polygon(pp, fill=int(255 * a))
    big.paste(Image.new('RGB', big.size, c), (0, 0), m.filter(ImageFilter.GaussianBlur(b * Q)))
def disk(x, z, r, rz=None, k=30): return [(x + r * np.cos(t), z + (rz or r) * np.sin(t)) for t in np.linspace(0, 2 * np.pi, k)]
u = np.linspace(0, 1, 24)
for s in (-1, 1):
    dz = .5 if s < 0 else -.2; wd = 0 if s < 0 else -.6    # eyes differ slightly
    X0, X1 = 17, 46.5; ex = X0 + (X1 - X0) * u
    up = 119.6 + dz + (6.9 + wd) * np.sin(np.pi * u ** .86) ** .85 - .8 * u; lo = 119.6 + dz - 3.5 * np.sin(np.pi * u ** 1.15) ** .9 - .8 * u
    E = [(s * a, b) for a, b in zip(ex, up)] + [(s * a, b) for a, b in zip(ex[::-1], lo[::-1])]
    draw(E, (170, 155, 147), 1, .35)
    before = big.copy(); cx, cz = s * 31.4 - .3, 121 + dz
    draw(disk(s * 17.8, 119.8 + dz, 1.8, 1.4), (178, 112, 100), .8, .4)
    draw(disk(cx, cz, 6.1), (46, 34, 28), 1, .35); draw(disk(cx, cz, 5.1), (84, 63, 46), 1, .7)
    draw(disk(cx + .5, cz - 2.4, 3.4, 1.8), (118, 90, 62), .7, .8); draw(disk(cx, cz, 2.5), (12, 9, 9), 1, .3)
    draw([(s * a, b + .8) for a, b in zip(ex, up)] + [(s * a, b - 2.3) for a, b in zip(ex[::-1], up[::-1])], (44, 30, 30), .62, .8)
    draw(disk(cx - 1.9, cz + 2.0, 1.15), (244, 242, 238), 1, .25)
    m = Image.new('L', big.size, 0); ImageDraw.Draw(m).polygon([P(*p) for p in E], fill=255)
    big = Image.composite(big, before, m.filter(ImageFilter.GaussianBlur(.3 * Q)))
    draw([(s * a, b) for a, b in zip(ex, up)] + [(s * 48, 118.4 + dz)], (34, 21, 20), .95, .3, 1.35)
    draw([(s * a, b) for a, b in zip(ex[3:], lo[3:])], (112, 68, 60), .7, .4, .8)
    draw([(s * a, b + 3.4 - .9 * abs(k - .5)) for a, b, k in zip(ex, up, u)], (104, 62, 52), .75, .6, 1.0)
    # brow: many short hairs along an arc, inner end slightly raised
    m = Image.new('L', big.size, 0); d = ImageDraw.Draw(m)
    for _ in range(520):
        k = rng.random(); bx = 12.5 + 40 * k; bz = 141 + 3.2 * np.sin(np.pi * min(k * 1.05 + .1, 1)) - 4.5 * k ** 2 + (.8 if s < 0 else 0)
        th = 3.1 * (1 - k) ** .5 * min(1, k * 7 + .45) + .5; oz = rng.uniform(-th, th); ln = rng.uniform(2.2, 4.6); an = np.interp(k, [0, .3, 1], [1.25, .5, -.35]) + rng.normal(0, .15)
        d.line([P(s * bx, bz + oz), P(s * (bx + ln * np.cos(an)), bz + oz + ln * np.sin(an) * .55)], fill=int(rng.uniform(130, 235)), width=int(.5 * Q))
    big.paste(Image.new('RGB', big.size, (40, 26, 21)), (0, 0), m.filter(ImageFilter.GaussianBlur(.3 * Q)))
    draw(disk(s * 6.6, 76.6, 3.3, 1.5), (44, 22, 20), .92, .6)
mx = np.linspace(-24.5, 24.5, 40)
draw([(x, 52.6 - .0022 * x * x + .7 * np.exp(-(x / 5) ** 2) * -1 + .5 * np.cos(x / 6)) for x in mx], (58, 28, 27), .92, .35, 1.15)
draw(disk(37, 77, .9), (84, 52, 44), .9, .3); draw(disk(-22, 34, .7), (84, 52, 44), .8, .3)
f = big.resize((160, 160), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1, 45, 0))
f = Image.fromarray(np.clip(np.asarray(f, float) + rng.normal(0, 1.6, (160, 160, 1)), 0, 255).astype('uint8'))
f.save(f'{OUT}/face.png')
