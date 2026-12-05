"""Environment textures for the shop: lime plaster, wood grain, worn floor tile, yard grass, twill weave, brushed paint.

uv run --with numpy --with pillow --with scipy python blender/env_textures.py [--preview DIR]

Every texture is built from periodic (wrap-around) noise, so it tiles with no seam.
For each one it writes:
  game/Assets/Textures/<Name>.png      greyscale detail map, 0.5 = neutral, for the Highlands/Prop and Floor shaders
                                       (they multiply albedo by lerp(1, 2 * d, amount)).
  art/gen/env/<Name>_N.png             tangent-space normal map (OpenGL / Unity, +Y up), for a future shader that wants it
  art/gen/env/<Name>_R.png             roughness (white = rough)
  art/gen/env/<Name>_H.png             height
This script owns only the files it names below; textures.py (coo fur, particles, the old Stone/Wood/Tile) is separate.
"""
import os, sys, math, random
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter, map_coordinates

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = os.path.join(ROOT, 'game', 'Assets', 'Textures')
E = os.path.join(ROOT, 'art', 'gen', 'env')
os.makedirs(T, exist_ok=True)
os.makedirs(E, exist_ok=True)
PREVIEW = sys.argv[sys.argv.index('--preview') + 1] if '--preview' in sys.argv else None
N = 1024
f32 = np.float32


def G(a, s):
    return gaussian_filter(a, s, mode='wrap')


def norm(a, lo=0., hi=1.):
    a = (a - a.min()) / (a.max() - a.min() + 1e-9)
    return (lo + a * (hi - lo)).astype(f32)


def white(seed, n=N):
    return np.random.default_rng(seed).standard_normal((n, n)).astype(f32)


def fbm(seed, scales, p=.55, n=N):
    o = np.zeros((n, n), f32)
    for i, s in enumerate(scales):
        o += p ** i * norm(G(white(seed + i * 101, n), s), -1, 1)
    return norm(o, -1, 1)


def aniso(seed, long, short, angle, n=N):
    """Streaky noise: a Gaussian blob in frequency space, stretched along `angle` (degrees, 0 = along x). Periodic."""
    F = np.fft.fft2(white(seed, n))
    fy = np.fft.fftfreq(n)[:, None]
    fx = np.fft.fftfreq(n)[None, :]
    a = math.radians(angle)
    along = fx * math.cos(a) + fy * math.sin(a)
    across = -fx * math.sin(a) + fy * math.cos(a)
    H = np.exp(-2 * math.pi ** 2 * ((along * long) ** 2 + (across * short) ** 2))
    return norm(np.real(np.fft.ifft2(F * H)), -1, 1)


def warp(a, dx, dy):
    """Sample a at (x + dx, y + dy), wrapping."""
    n = a.shape[0]
    yy, xx = np.mgrid[0:n, 0:n].astype(f32)
    return map_coordinates(a, [(yy + dy) % n, (xx + dx) % n], order=1, mode='grid-wrap').astype(f32)


def wrapdraw(n, fn, mode='L', bg=0):
    """Draw with PIL onto a 3x3 canvas and fold it back, so strokes that cross an edge wrap round."""
    im = Image.new(mode, (n * 3, n * 3), bg)
    fn(ImageDraw.Draw(im), n)
    a = np.asarray(im, f32) / 255.
    out = np.zeros((n, n), f32)
    for i in range(3):
        for j in range(3):
            out = np.maximum(out, a[i * n:(i + 1) * n, j * n:(j + 1) * n])
    return out


def normal_map(h, strength):
    """h in metres-ish units scaled by strength; central differences with wrap."""
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * .5 * strength
    dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * .5 * strength
    # image rows go down, texture V goes up: flip dy for OpenGL (+Y) normals
    n = np.dstack([-dx, dy, np.ones_like(h)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    return n * .5 + .5


def save_grey(a, path):
    Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8), 'L').save(path)


def save_rgb(a, path):
    Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8), 'RGB').save(path)


def out(name, detail, height, rough, nstrength):
    detail = detail - detail.mean() + .5
    save_grey(detail, os.path.join(T, name + '.png'))
    save_grey(norm(height), os.path.join(E, name + '_H.png'))
    save_grey(rough, os.path.join(E, name + '_R.png'))
    save_rgb(normal_map(height, nstrength), os.path.join(E, name + '_N.png'))
    lo, hi = np.percentile(detail, [1, 99])
    print(f'{name}: detail 1%={lo:.3f} 99%={hi:.3f} mean={detail.mean():.3f}', flush=True)
    if PREVIEW:
        os.makedirs(PREVIEW, exist_ok=True)
        t = np.tile(detail, (2, 2))
        save_grey(t, os.path.join(PREVIEW, name + '_tiled.png'))


# --------------------------------------------------------------------------------------------------
def plaster():
    """Lime-washed plaster over rubble: soft trowel waves, a faint ghost of the stone courses under it,
    brushed lime streaks, pores and the odd hairline crack. Tile = 2 m on the walls (uvs .5)."""
    r = random.Random(11)
    yy, xx = np.mgrid[0:N, 0:N].astype(f32)
    # ghost of the coursed rubble behind the plaster (anisotropic Voronoi, wrapped)
    pts = []
    rows = 9
    for j in range(rows):
        yc = (j + .5) / rows * N
        k = r.randint(4, 6)
        off = r.uniform(0, N / k)
        for i in range(k):
            pts.append((off + i * N / k + r.uniform(-40, 40), yc + r.uniform(-20, 20)))
    wx, wy = fbm(61, (60, 25)) * 30, fbm(62, (60, 25)) * 30
    d1 = np.full((N, N), 1e9, f32)
    d2 = d1.copy()
    for px, py in pts:
        dx = np.abs(xx + wx - px); dy = np.abs(yy + wy - py)
        dx = np.minimum(dx, N - dx); dy = np.minimum(dy, N - dy)
        dd = np.hypot(dx * .55, dy)
        d2 = np.where(dd < d1, d1, np.minimum(d2, dd))
        d1 = np.minimum(d1, dd)
    joint = np.exp(-((d2 - d1) / 7.0) ** 2)            # 1 in the joint, 0 on the stone
    stone_bulge = np.clip((d2 - d1) / 60, 0, 1) ** .5   # stones push the plaster out a touch
    ghost = G(stone_bulge - joint * .6, 5)
    # trowel undulation and lime patchiness
    wave = fbm(70, (120, 60, 30))
    patch = fbm(71, (90, 40, 16, 6))
    # brushed lime: strokes in a few directions, chosen per area
    s0, s1, s2 = aniso(72, 70, 2.2, 8), aniso(73, 70, 2.2, -35), aniso(74, 70, 2.2, 62)
    pick = fbm(75, (110, 50))
    w0 = np.clip(1 - np.abs(pick + .35) * 2.2, 0, 1); w1 = np.clip(1 - np.abs(pick - .05) * 2.2, 0, 1); w2 = np.clip(1 - np.abs(pick - .45) * 2.2, 0, 1)
    strokes = (s0 * w0 + s1 * w1 + s2 * w2) / (w0 + w1 + w2 + 1e-3)
    # pores and grit
    g = white(76)
    pores = np.clip(G(g, .9) * 3.2 - 2.6, 0, 1)
    grit = G(white(77), .6)
    # hairline cracks: random walks, wrapped
    def cracks(d, n):
        for _ in range(7):
            x, y = r.uniform(n, 2 * n), r.uniform(n, 2 * n)
            a = r.uniform(0, math.tau)
            pts_ = [(x, y)]
            for _ in range(r.randint(14, 40)):
                a += r.gauss(0, .45)
                x += math.cos(a) * 6; y += math.sin(a) * 6
                pts_.append((x, y))
            d.line(pts_, fill=255, width=1)
            if r.random() < .5:  # a branch
                k = r.randrange(len(pts_))
                bx, by = pts_[k]; ba = a + r.choice((-1, 1)) * 1.1
                br = [(bx, by)]
                for _ in range(r.randint(5, 14)):
                    ba += r.gauss(0, .5); bx += math.cos(ba) * 5; by += math.sin(ba) * 5
                    br.append((bx, by))
                d.line(br, fill=200, width=1)
    crack = G(wrapdraw(N, cracks), .7)
    crack = crack / (crack.max() + 1e-6)
    # albedo: lime is whiter where it is thick (raised), greyer in the hollows and joints
    alb = (.5 + .012 * ghost + .075 * patch + .035 * wave + .04 * strokes + .022 * grit
           - .08 * pores - .07 * crack - .007 * G(joint, 4))
    h = (.55 * wave + .18 * ghost + .10 * strokes + .04 * grit - .25 * pores - .3 * crack)
    rough = np.clip(.78 + .08 * patch - .05 * strokes + .1 * pores, 0, 1)
    out('Plaster', alb, h, rough, 9.0)


def woodgrain():
    """Flat-sawn oak along U: cathedral arches, latewood bands, ray fleck and pores. Tile = 1 m (UV in metres)."""
    yy, xx = np.mgrid[0:N, 0:N].astype(f32)
    u, v = xx / N, yy / N
    # ring index: integer rings per tile keeps V periodic; arches come from a slow, mostly-U noise
    K = 22
    arch = aniso(80, 9, 220, 90) * 2.4 + aniso(81, 30, 90, 90) * .6     # varies slowly along U
    wob = aniso(82, 300, 6, 0) * .25                                     # long streaks along U
    rr = v * K + arch + wob
    t = rr - np.floor(rr)
    late = np.clip((t - .55) / .3, 0, 1) ** 1.5 * np.clip((1 - t) / .08, 0, 1)
    late *= .6 + .4 * norm(aniso(88, 200, 30, 0))   # latewood: dark band, sharp on one side
    late = G(late, 1.2)
    fibre = aniso(83, 260, .7, 0)                                         # fine fibres along U
    pores = np.clip(aniso(84, 40, .6, 0) * 2.2 - 1.3, 0, 1)               # open pores, little dark dashes
    rays = np.clip(aniso(85, 14, 1.2, 90) * 2.4 - 1.6, 0, 1)               # medullary ray fleck, short and across
    tone = aniso(86, 400, 40, 0) * .5 + fbm(87, (160, 70)) * .5
    alb = .5 - .075 * late + .040 * fibre - .05 * pores * (1 - late * .5) + .035 * rays + .045 * tone
    h = -.6 * late + .25 * fibre - .45 * pores + .1 * tone
    rough = np.clip(.62 + .12 * late + .15 * pores - .05 * tone, 0, 1)
    out('WoodGrain', alb, h, rough, 5.0)


def floortile():
    """Worn glazed tile / old linoleum: cloudy mottle, terrazzo flecks, polish swirls, heel scuffs and scratches.
    The Floor shader samples it in world XZ at 0.35, so one tile covers 2.86 m (not aligned to the 0.6 m checker)."""
    r = random.Random(21)
    cloud = fbm(90, (140, 70, 30, 12))
    fleck = G(white(91), .8)
    flk_d = np.clip(fleck * 3.0 - 2.4, 0, 1)
    flk_l = np.clip(-fleck * 3.0 - 2.5, 0, 1)
    grime = np.clip(fbm(92, (200, 90)) * 1.6 - .2, 0, 1)
    def swirls(d, n):
        for _ in range(140):
            cx, cy = r.uniform(n, 2 * n), r.uniform(n, 2 * n)
            rad = r.uniform(25, 110)
            a0 = r.uniform(0, 360)
            d.arc((cx - rad, cy - rad, cx + rad, cy + rad), a0, a0 + r.uniform(30, 160), fill=r.randint(60, 140), width=1)
    sw = G(wrapdraw(N, swirls), .8)
    def scratches(d, n):
        for _ in range(90):
            x, y = r.uniform(n, 2 * n), r.uniform(n, 2 * n)
            a = r.uniform(0, math.pi)
            L = r.uniform(15, 120)
            d.line([(x, y), (x + math.cos(a) * L, y + math.sin(a) * L)], fill=r.randint(120, 255), width=1)
    sc = G(wrapdraw(N, scratches), .5)
    def scuffs(d, n):
        for _ in range(26):
            x, y = r.uniform(n, 2 * n), r.uniform(n, 2 * n)
            a = r.uniform(0, math.tau)
            pts_ = []
            for k in range(6):
                pts_.append((x + math.cos(a) * k * 4 + r.gauss(0, 1.2), y + math.sin(a) * k * 4 + r.gauss(0, 1.2)))
            d.line(pts_, fill=r.randint(150, 255), width=r.randint(2, 4))
    scf = G(wrapdraw(N, scuffs), 1.5)
    wear = np.clip(fbm(93, (80, 30, 10)) * 1.4 - .3, 0, 1)   # dull, slightly paler where feet go
    alb = (.5 + .045 * cloud + .05 * flk_l - .06 * flk_d - .07 * grime + .03 * sw - .04 * sc
           - .14 * scf + .03 * wear)
    h = .3 * cloud - .5 * sc - .2 * flk_d + .05 * sw
    rough = np.clip(.32 + .28 * wear + .25 * grime + .3 * sc + .2 * scf - .1 * sw, 0, 1)
    out('FloorTile', alb, h, rough, 3.0)


def grass():
    """Cropped meadow seen from above: blade clumps, darker tufts, clover, a few bare patches. Tile ~4 m."""
    r = random.Random(31)
    def blades(d, n):
        for _ in range(26000):
            x, y = r.uniform(n, 2 * n), r.uniform(n, 2 * n)
            a = r.uniform(0, math.tau)
            L = r.uniform(4, 14)
            d.line([(x, y), (x + math.cos(a) * L, y + math.sin(a) * L)], fill=r.randint(70, 255), width=1)
    b = wrapdraw(N, blades)
    clump = fbm(100, (24, 10, 4))
    tuft = fbm(101, (70, 30))
    def clover(d, n):
        for _ in range(500):
            x, y = r.uniform(n, 2 * n), r.uniform(n, 2 * n)
            s = r.uniform(2, 4)
            for k in range(3):
                a = k * math.tau / 3 + r.uniform(0, 1)
                cx, cy = x + math.cos(a) * s, y + math.sin(a) * s
                d.ellipse((cx - s, cy - s, cx + s, cy + s), fill=255)
    cl = G(wrapdraw(N, clover), .6) * np.clip(fbm(102, (50, 20)) * 2.5 - .6, 0, 1)
    bare = np.clip(fbm(103, (90, 40, 12)) * 2.2 - 1.45, 0, 1)
    alb = .5 + .11 * (G(b, .5) - .35) + .06 * clump + .05 * tuft + .04 * cl + .10 * bare
    h = .5 * b + .4 * clump - .5 * bare
    rough = np.clip(.85 + .1 * bare, 0, 1)
    out('Grass', alb, h, rough, 4.0)


def twill():
    """2/2 twill weave for tartan cloth (64 threads per tile, a 4-thread repeat, so it tiles)."""
    n_t = 64
    p = N // n_t
    yy, xx = np.mgrid[0:N, 0:N].astype(f32)
    tx, ty = xx / p, yy / p
    ix, iy = np.floor(tx).astype(int), np.floor(ty).astype(int)
    fx, fy = tx - ix, ty - iy
    warp_up = ((ix + iy) % 4) < 2                       # warp thread on top here
    # each float is a rounded bump along its thread
    bump_w = np.sin(np.clip(fx, 0, 1) * math.pi) ** .6       # warp (vertical) thread: round across x
    bump_f = np.sin(np.clip(fy, 0, 1) * math.pi) ** .6       # weft (horizontal) thread: round across y
    # along the float, dip at the ends where it goes under
    seg_w = np.sin(np.clip(((iy % 2) + fy) / 2, 0, 1) * math.pi) ** .35
    seg_f = np.sin(np.clip(((ix % 2) + fx) / 2, 0, 1) * math.pi) ** .35
    hgt = np.where(warp_up, bump_w * seg_w, bump_f * seg_f)
    # yarn twist and slubs
    twist = np.where(warp_up, np.sin((fy * 3 + fx) * math.pi * 2), np.sin((fx * 3 + fy) * math.pi * 2)) * .5 + .5
    slub = np.where(warp_up, aniso(110, 1, 60, 90), aniso(111, 60, 1, 90))
    fuzz = G(white(112), .7)
    alb = .5 + .07 * (hgt - .55) + .018 * twist + .03 * slub + .02 * fuzz
    h = hgt + .15 * twist + .2 * slub
    rough = np.clip(.9 - .1 * hgt, 0, 1)
    out('Twill', alb, h, rough, 2.0)


def paintbrush():
    """Hand-brushed paint on joinery: soft strokes along U (the long way of every part), orange peel, faint wear.
    Tile = 1 m. Also fine on brass (brushed) and, at low amount, plastic."""
    strokes = aniso(120, 160, 1.6, 0) * .7 + aniso(121, 60, 3.5, 0) * .3
    peel = G(white(122), 1.6)
    peel = peel / (np.abs(peel).max() + 1e-6)
    mott = fbm(123, (90, 40, 14))
    alb = .5 + .035 * strokes + .03 * mott + .012 * peel
    h = .6 * strokes + .25 * peel + .3 * mott
    rough = np.clip(.55 + .1 * mott - .08 * strokes, 0, 1)
    out('PaintBrush', alb, h, rough, 2.5)


if __name__ == '__main__':
    plaster(); woodgrain(); floortile(); grass(); twill(); paintbrush()
