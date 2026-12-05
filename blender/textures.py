"""Procedural detail textures (0.5 = neutral) and particle sprites.
Run: uv run --with pillow --with numpy --with scipy python blender/textures.py"""
import os, math, random
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = os.path.join(ROOT, 'game/Assets/Textures/')
os.makedirs(T, exist_ok=True)
N = 512
rg = np.random.default_rng(3)
G = lambda a, s: gaussian_filter(a, s, mode='wrap')


def norm(a, lo=0, hi=1):
    a = (a - a.min()) / (a.max() - a.min() + 1e-9)
    return lo + a * (hi - lo)


def fbm(n=N, scales=(64, 32, 16, 8, 4), p=.6, seed=0):
    r = np.random.default_rng(seed)
    o = 0
    for i, s in enumerate(scales):
        o = o + p ** i * norm(G(r.standard_normal((n, n)), s), -1, 1)
    return norm(o)


def save(a, name):
    Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(T + name + '.png')


y, x = np.mgrid[0:N, 0:N]
# wood: grain along U
w = norm(G(rg.standard_normal((N, N)), (5, 90)), -1, 1)
rings = np.sin((y / N * 2 * math.pi * 7) + w * 6)
fib = norm(G(rg.standard_normal((N, N)), (.8, 40)), -1, 1)
save(.5 + .055 * rings + .13 * fib + .05 * w, 'Wood')
save(.5 + .07 * (fbm(seed=12, scales=(30, 12, 5, 2)) - .5) * 2, 'Paint')
save(.5 + .05 * np.sin(x / N * 2 * math.pi * 64) * .7 + .05 * np.sin(y / N * 2 * math.pi * 64) * .7 + .06 * (fbm(seed=13) - .5), 'Cloth')
# fur: long vertical strands with clumps (used triplanar, mostly side-on)
strands = norm(G(rg.standard_normal((N, N)), (40, .9)), -1, 1)
clump = norm(G(rg.standard_normal((N, N)), (22, 6)), -1, 1)
save(.5 + .16 * strands + .10 * clump, 'Fur')

# whitewashed rubble stone: packed stones in rough courses (anisotropic Voronoi), thin sunk mortar, lime wash
M = 1024
r = random.Random(4)
pts = []
rows = 11
for j in range(rows):
    yc = (j + .5) / rows * M
    n = r.randint(6, 8)
    off = r.uniform(0, M / n)
    for i in range(n):
        pts.append((off + i * M / n + r.uniform(-25, 25), yc + r.uniform(-18, 18)))
pts = np.array(pts)
yy2, xx2 = np.mgrid[0:M, 0:M].astype(np.float32)
wx, wy = (fbm(M, seed=61, scales=(40, 20)) - .5) * 40, (fbm(M, seed=62, scales=(40, 20)) - .5) * 40
d1 = np.full((M, M), 1e9, np.float32); d2 = d1.copy(); idx = np.zeros((M, M), np.int32)
for i, (px, py) in enumerate(pts):
    dx = np.abs(xx2 + wx - px); dy = np.abs(yy2 + wy - py)
    dx = np.minimum(dx, M - dx); dy = np.minimum(dy, M - dy)
    dd = np.hypot(dx * .62, dy)
    nn_ = dd < d1
    d2 = np.where(nn_, d1, np.minimum(d2, dd)); idx = np.where(nn_, i, idx); d1 = np.where(nn_, dd, d1)
edge = np.clip((d2 - d1) / 9, 0, 1)
tone = np.array([r.uniform(.55, .80) for _ in pts])[idx]
bump = fbm(M, seed=63, scales=(30, 12, 5))
stone = tone * (.75 + .25 * edge ** .5) + (bump - .5) * .10
mortar = .40 + (bump - .5) * .08
st = np.where(edge > .25, stone, mortar + (stone - mortar) * edge / .25)
lime = fbm(M, seed=60, scales=(120, 60, 20, 6))
save(.18 + st * .62 + (lime - .5) * .10, 'Stone')
save(np.stack([fbm(seed=40), fbm(seed=41, scales=(30, 15, 7, 3)), fbm(seed=42, scales=(16, 8, 4, 2)), fbm(seed=43, scales=(80, 40))], -1), 'Noise')

# floor tile grain: soft mottling with a few scratches
fl = .5 + .06 * (fbm(seed=70, scales=(60, 20, 6)) - .5) * 2
im = Image.fromarray((np.clip(fl, 0, 1) * 255).astype(np.uint8))
d = ImageDraw.Draw(im)
for i in range(60):
    px, py = r.uniform(0, N), r.uniform(0, N)
    a = r.uniform(0, math.pi)
    L = r.uniform(10, 60)
    d.line([(px, py), (px + math.cos(a) * L, py + math.sin(a) * L)], fill=int(255 * .46), width=1)
save(np.asarray(im) / 255., 'Tile')

# particles
yy, xx = np.mgrid[-1:1:128j, -1:1:128j]
rr = np.hypot(xx, yy)


def part(a, n):
    v = (np.clip(a, 0, 1) * 255).astype(np.uint8)
    Image.fromarray(np.dstack([np.full_like(v, 255)] * 3 + [v])).save(T + n + '.png')


part(np.clip(1 - rr, 0, 1) ** 1.6, 'P_Soft')
part((rr < .86) * 1.0, 'P_Disc')
nn = fbm(128, seed=50, scales=(14, 7, 3))
part(np.clip((1 - rr) * 2.4 + (nn - .6) * 1.6, 0, 1) * (rr < 1), 'P_Puff')
part(np.clip(1 - (np.abs(xx) ** .55 + np.abs(yy) ** .55), 0, 1) ** .6, 'P_Star')
# heart
hx, hy = xx * 1.25, -yy * 1.25 + .25
part(((hx ** 2 + hy ** 2 - 1) ** 3 - hx ** 2 * hy ** 3 < 0) * 1.0, 'P_Heart')
# confetti rectangle
part(((np.abs(xx) < .7) & (np.abs(yy) < .35)) * 1.0, 'P_Confetti')
# note (music)
im = Image.new('L', (128, 128), 0)
d = ImageDraw.Draw(im)
d.ellipse((24, 80, 64, 110), fill=255); d.rectangle((56, 20, 64, 95), fill=255); d.polygon([(64, 20), (100, 34), (100, 50), (64, 36)], fill=255)
part(np.asarray(im) / 255., 'P_Note')
# light column for Shelf Sense: soft across, fading towards the top
bx = np.clip(1 - np.abs(xx), 0, 1) ** 1.8
by = np.clip((yy + 1) / 2, 0, 1)
part(bx * (1 - by) ** 1.4 * np.clip(by * 8, 0, 1), 'P_Beam')
print('textures', sorted(os.listdir(T)))
