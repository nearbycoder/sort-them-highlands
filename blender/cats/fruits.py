from wardrobe import *
from catalogue import T
from folklore import onesie, on_hood, HC, HR
from mathutils import Matrix

CATEGORY = 'Fruits & Berries'
HAT = CROWN + V(0, -.008, -.006)
LEAF, LEAF2 = '4f9a3a', '6ab84a'


def leaf(m, base, yaw, tilt, length, width, color=LEAF, thick=.18, mat='Cloth'):
    """A leaf from base pointing out along yaw (degrees round y, 0 = forward) and tilt (degrees down)."""
    R = Matrix.Rotation(math.radians(yaw), 4, 'Y') @ Matrix.Rotation(math.radians(tilt), 4, 'X')
    d = R.to_3x3() @ V(0, 0, 1)
    k = 1 / .02
    M = Matrix.Translation(V(base) + d * length * .5) @ R @ Matrix.Diagonal((width * k, width * thick * k, length * .5 * k, 1))
    m.ball(.02, color, mat, matrix=M, sub=2)


def blade(m, base, d, n, length, width, color=LEAF, thick=.18, mat='Cloth', colorfn=None):
    """A leaf/petal from base along direction d, flat side facing n."""
    d = V(d).normalized()
    x = V(n).cross(d).normalized()
    y = d.cross(x)
    B = Matrix(((x.x, y.x, d.x, 0), (x.y, y.y, d.y, 0), (x.z, y.z, d.z, 0), (0, 0, 0, 1)))
    k = 1 / .02
    M = Matrix.Translation(V(base) + d * length * .5) @ B @ Matrix.Diagonal((width * k, width * thick * k, length * .5 * k, 1))
    m.ball(.02, color, mat, matrix=M, sub=2, colorfn=colorfn)


def calyx(m, top, n=6, length=.045, width=.018, tilt=20, color=LEAF, stem=True):
    for i in range(n):
        leaf(m, top, i * 360 / n + 15, tilt, length, width, color)
    if stem:
        m.beam(top, top + V(.004, .028, -.004), .005, '5a7a2a', 'Wood', seg=6)


def drupes(m, centre, r, color, dark, n=26, size=.30, seed=0, squash=(1, 1, 1), tris=900):
    """A berry melted from little bumps (raspberry, blackberry)."""
    c = V(centre)
    shapes = [('ball', c, r * .92, squash)]
    rng = random.Random(seed)
    for i in range(n):
        z = 1 - 2 * (i + .5) / n
        a = i * 2.39996
        s = math.sqrt(1 - z * z)
        d = V(s * math.cos(a) * squash[0], z * squash[1], s * math.sin(a) * squash[2])
        shapes.append(('ball', c + d * r * .92, r * size * rng.uniform(.9, 1.1)))
    m.blend(shapes, color, 'Plastic', voxel=r * .07, smooth=1, tris=tris, colorfn=spots(color, dark, 1 / (r * .25), .25))


def ribbon(m, pts, width, outer, inner, side=None, mat='Cloth'):
    """A two-coloured strip (banana peel, petals) along pts; side is the sideways direction."""
    pts = [V(p) for p in pts]
    vs = []
    n = len(pts)
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        sd = V(side) if side else t.cross(V(0, 1, 0)).normalized()
        w = width * (math.sin((i + .5) / n * math.pi) ** .5 if i < n - 1 else .25)
        vs += [p - sd * w, p + sd * w]
    fs = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n - 1)]
    m.poly(vs, fs, outer, mat, recalc=False)
    m.poly(vs, [f[::-1] for f in fs], inner, mat, recalc=False)


def shine(m, p, r):
    m.ball(r, 'ffffff', 'Plastic', pos=p, scale=(1, 1.3, .5))


# ---- types --------------------------------------------------------------------------------------------
def strawberry(m):
    R = 'e0303a'
    onesie(m, R, 'f04a52')
    fwd = V(0, math.cos(math.radians(84)), math.sin(math.radians(84)))
    n = 90
    for i in range(n):
        z = 1 - 2 * (i + .5) / n
        a = i * 2.39996
        r = math.sqrt(1 - z * z)
        d = V(r * math.cos(a), z, r * math.sin(a))
        if d.dot(fwd) > .55 or d.y < -.35 or d.y > .93:
            continue
        q = HC + V(d.x * HR * 1.06, d.y * HR, d.z * HR)
        m.beam(q - d * .002, q + d * .003, .0055, 'f6e070', 'Plastic', seg=6)
    top = on_hood(-4) + V(0, .002, 0)
    calyx(m, top, 7, .064, .024, -4)
    blush(m)


def raspberry(m):
    p = HAT + V(0, .030, -.004)
    drupes(m, p, .068, 'd83a64', 'a82248', n=34, size=.32, seed=2, squash=(1, 1.05, 1), tris=1000)
    calyx(m, p + V(0, .066, 0), 6, .034, .012, 50)
    # punnet of berries
    h = held(1, .07, -.020)
    m.box((.060, .030, .045), 'f4f0e6', 'Paint', pos=h, bevel=.004, colorfn=stripes('f4f0e6', '4a8ae0', 'x', 200))
    for o in (V(-.016, .020, -.010), V(.016, .020, -.010), V(0, .022, .012), V(-.018, .020, .012), V(.018, .020, .012)):
        m.ball(.013, 'd83a64', 'Plastic', pos=h + o, colorfn=spots('d83a64', 'a82248', 300, .3))


def blueberry(m):
    p = HAT + V(0, .040, -.004)
    bloom = lambda c, b: mixc(col('3a46a0'), col('8a98d8'), max(0, min(1, .5 + 1.4 * noise.noise(V(c.x * 30, c.y * 30, c.z * 30)))) * .6)
    m.ball(.078, '3a46a0', 'Plastic', pos=p, scale=(1.05, .92, 1.05), colorfn=bloom)
    top = p + V(0, .070, 0)
    m.prism(star_outline(.030, 5, .5), .012, '2a2a6a', 'Plastic', pos=top, rot=(90, 0, 0), bevel=.003)
    m.cyl(.012, .010, '1e1e50', 'Plastic', pos=top + V(0, .004, 0), seg=12)
    shine(m, p + V(-.030, .040, .050), .010)
    # handful of wee ones
    h = held(1, .07, -.010)
    m.cyl(.040, .012, '6a9a3a', 'Paint', pos=h + V(0, -.010, 0), r2=.030, seg=14)
    for o in (V(-.014, .008, -.010), V(.014, .008, -.010), V(0, .008, .014), V(0, .022, 0)):
        m.ball(.014, '3a46a0', 'Plastic', pos=h + o, colorfn=bloom)


def bramble(m):
    # thorny bramble stems twisted round the horns, berries dangling
    S = '6a5a2a'
    for s in (-1, 1):
        pts = []
        for i in range(13):
            t = i / 12
            a = t * math.tau * 2.0
            hx = .075 + .110 * t
            hy = .262 + .050 * t * t
            pts.append(V(s * hx, hy + math.sin(a) * .016, .092 + math.cos(a) * .016))
        m.tube(pts, .007, S, 'Wood', seg=6, curve=2)
        for i in range(2, 12, 3):
            q = pts[i]
            m.cyl(.004, .010, 'c8b47a', 'Wood', pos=q + V(0, .006, 0), r2=.0005, seg=6)
        leaf(m, pts[4], s * 60, 10, .050, .024, LEAF2)
        leaf(m, pts[9], s * 120, -10, .046, .022, LEAF2)
        leaf(m, pts[11], s * 30, 20, .040, .020, LEAF)
        drupes(m, pts[6] + V(0, -.030, .012), .021, '2a1a3a', '5a3a6a', n=14, size=.4, seed=3 + s, tris=300)
        m.beam(pts[6], pts[6] + V(0, -.014, .006), .002, '5a7a2a', 'Wood', seg=4)
    # a big brambleberry hugged in front
    h = V(.060, .095, .180)
    drupes(m, h, .044, '2a1a3a', '5a3a6a', n=24, size=.34, seed=5, tris=700)
    calyx(m, h + V(0, .040, -.006), 5, .024, .010, 40, stem=False)
    m.ball(.010, 'b84a8a', 'Skin', pos=MUZZLE + V(.020, -.018, .004), scale=(1.4, .6, .5))


def apple(m):
    G = 'a8d04a'
    p = HAT + V(0, .040, -.004)
    blushfn = lambda c, b: mixc(col(G), col('d8483a'), max(0, min(1, (c.x / .08 - .35) * 1.4)) * .6)
    m.ball(.080, G, 'Plastic', pos=p, scale=(1.05, .88, 1.0), colorfn=blushfn)
    m.ball(.016, '7aa03a', 'Plastic', pos=p + V(0, .066, 0), scale=(1, .4, 1))
    m.beam(p + V(0, .062, 0), p + V(.010, .098, -.004), .005, '6a4426', 'Wood', seg=6)
    leaf(m, p + V(.008, .088, -.002), -60, -20, .050, .020, LEAF)
    shine(m, p + V(-.040, .040, .050), .010)
    # a cheeky worm poking out
    w = p + V(-.050, .030, .055)
    m.tube([w, w + V(-.014, .016, .012), w + V(-.010, .036, .016), w + V(.002, .046, .018)], [.010, .010, .010, .010], 'f4a0a8', 'Plastic', seg=10, curve=3)
    wh = w + V(.004, .052, .020)
    m.ball(.013, 'f4a0a8', 'Plastic', pos=wh)
    for s in (-1, 1):
        m.ball(.004, '17110f', 'Plastic', pos=wh + V(s * .006, .004, .011))
    m.ball(.016, '6a4426', 'Plastic', pos=w + V(.002, -.004, -.002), scale=(1, 1, .5))


def lemon(m):
    Y = 'f6d83a'
    p = HAT + V(0, .036, -.004)
    m.ball(.066, Y, 'Plastic', pos=p + V(0, .006, 0), scale=(1.55, .92, .95), rot=(0, 0, 8), colorfn=spots(Y, 'e8c42a', 120, .4))
    for s in (-1, 1):
        m.ball(.015, Y, 'Plastic', pos=p + V(s * .102, s * .014 + .006, 0), scale=(1.3, .8, .8), rot=(0, 0, 8))
    leaf(m, p + V(-.010, .050, 0), -120, -10, .048, .020, LEAF)
    shine(m, p + V(-.030, .030, .048), .009)
    # glass of lemonade with a slice and a stripy straw
    h = held(1, .07, -.010)
    m.cyl(.026, .070, 'f8f0b0', 'Glass', pos=h, seg=14)
    m.cyl(.024, .004, 'fffbe0', 'Plastic', pos=h + V(0, .030, 0), seg=14)
    m.beam(h + V(-.008, .020, 0), h + V(-.018, .080, -.008), .0035, 'ffffff', 'Plastic', seg=6, colorfn=stripes('ffffff', 'e8483a', 'y', 400))
    seg = lambda c, b: col('fff6b0') if (math.sin(math.atan2(c.x, c.z) * 4) > -.2 and (c.x * c.x + c.z * c.z) < .016 ** 2) else col(Y)
    m.cyl(.020, .006, Y, 'Plastic', pos=h + V(.024, .036, .004), rot=(80, 0, 20), seg=14, colorfn=seg)


def orange(m):
    O = 'f2902a'
    onesie(m, O, 'f8a848', colorfn=spots(O, 'e07a1a', 90, .45))
    top = on_hood(0) + V(0, -.004, 0)
    m.cyl(.012, .010, '5a7a2a', 'Wood', pos=top + V(0, .002, 0), seg=10)
    leaf(m, top, 60, -10, .060, .024, LEAF)
    leaf(m, top, 140, 0, .050, .020, LEAF2)
    # half an orange held up, showing its segments
    h = held(1, .07, .010)
    segs = lambda c, b: col('fbbf5a') if math.sin(math.atan2(c.x, c.y) * 5) > -.6 and (c.x * c.x + c.y * c.y) < .026 ** 2 else col('fff0c8') if (c.x * c.x + c.y * c.y) < .031 ** 2 else col(O)
    m.cyl(.034, .016, O, 'Plastic', pos=h, rot=(90, 40, 0), seg=16, colorfn=lambda c, b: segs(V(c.x, c.z, 0), b) if c.y > .007 else col(O))


def watermelon(m):
    # a big watermelon slice stood up like a crest
    p = HAT + V(0, -.004, -.004)
    R0, R1, R2 = .100, .112, .124
    arc = lambda r, rev=False: [(math.cos(a) * r, math.sin(a) * r) for a in [math.pi * i / 16 for i in (range(16, -1, -1) if rev else range(17))]]
    m.prism(arc(R0), .032, 'e8485a', 'Plastic', pos=p, bevel=.003)
    m.prism(arc(R1) + arc(R0 - .002, True), .030, 'eef4d8', 'Plastic', pos=p)
    m.prism(arc(R2) + arc(R1 - .002, True), .034, '3a8a3a', 'Plastic', pos=p, colorfn=stripes('3a8a3a', '2a6a2a', 'x', 160))
    rng = random.Random(4)
    for i in range(9):
        a = math.pi * (.12 + .76 * i / 8)
        r = R0 * (.45 + .3 * (i % 2))
        for z in (.017, -.017):
            m.ball(.006, '1e1a18', 'Plastic', pos=p + V(math.cos(a) * r, math.sin(a) * r, z), scale=(.7, 1.2, .35), rot=(0, 0, math.degrees(a) - 90))


def cherry(m):
    top = HAT + V(0, .040, .000)
    leaf(m, top, -50, -20, .056, .022, LEAF)
    leaf(m, top, 40, -30, .046, .018, LEAF2)
    for s in (-1, 1):
        c = V(s * .128, .250, .150)
        m.tube([top, top + V(s * .050, .020, .020), c + V(-s * .010, .060, -.006), c + V(0, .030, 0)], .0045, '5a7a2a', 'Wood', seg=6, curve=4)
        m.ball(.036, 'b8102a', 'Plastic', pos=c, scale=(1.05, .95, 1.0))
        m.ball(.006, '8a0a1e', 'Plastic', pos=c + V(0, .028, 0), scale=(1, .5, 1))
        shine(m, c + V(-s * .012, .014, .026), .007)
    scarf(m, 'f6f2ea', tail=True, colorfn=spots('f6f2ea', 'c8183a', 70, .45))


def banana(m):
    Y, C = 'f6d43a', 'fbf2c8'
    top = HC + V(0, HR + .010, -.012)
    m.ball(.074, Y, 'Cloth', pos=top + V(0, -.040, 0), scale=(1.15, .75, 1.15))
    m.cyl(.012, .030, '7a5a2a', 'Wood', pos=top + V(0, .040, 0), r2=.009, seg=8, bevel=.002)
    m.cyl(.016, .012, '5a4020', 'Wood', pos=top + V(0, .020, 0), seg=10)
    for i, yaw in enumerate((50, 140, 220, 310)):
        a = math.radians(yaw)
        d = V(math.sin(a), 0, math.cos(a))
        sd = V(math.cos(a), 0, -math.sin(a))
        pts = [top + V(0, .014, 0), top + d * .070 + V(0, .010, 0), top + d * .112 + V(0, -.040, 0), top + d * .126 + V(0, -.100, 0), top + d * .120 + V(0, -.140, 0)]
        ribbon(m, pts, .050, C, Y, side=sd)
        m.ball(.008, '5a4020', 'Wood', pos=pts[-1] + V(0, .004, 0), scale=(1, .6, 1))


def grapes(m):
    # vine-leaf wreath with bunches of grapes hanging at the sides
    for i in range(7):
        a = math.radians(-120 + i * 40)
        p = V(math.sin(a) * .100, .318 + .010 * math.cos(a), .085 + math.cos(a) * .082)
        leaf(m, p, math.degrees(a) + 90 * (1 if i % 2 else -1), -30, .050, .028, LEAF if i % 2 else LEAF2, thick=.14)
    m.torus(.098, .004, '6a5a2a', 'Wood', pos=V(0, .316, .085), rs=4, seg=20, scale=(1, 1, .86))
    for s in (-1, 1):
        b = V(s * .118, .260, .110)
        rows = ((0, 0, 0), (-1, 0, 1), (-1.5, -.5, .5, 1.5), (-1, 0, 1), (-.5, .5), (0,))
        rng = random.Random(s)
        for j, row in enumerate(rows):
            for i in row:
                q = b + V(s * .004 * j, -j * .022, 0) + V(i * .021 * .7, 0, i * .021 * .7 * s) + V(0, 0, rng.uniform(-.006, .006))
                m.ball(.014, '7a3a9a', 'Plastic', pos=q, colorfn=lambda c, k: mixc(col('7a3a9a'), col('a87ac8'), max(0, c.y + c.x * .4) * 40))
        m.beam(b + V(0, .030, 0), b + V(0, .010, 0), .003, '6a5a2a', 'Wood', seg=4)


def pineapple(m):
    G, L = 'e8b03a', '9a6a1a'

    def diamond(c, _):
        a = math.atan2(c.x, c.z) * 7
        u, v = math.sin(a + c.y * 110), math.sin(a - c.y * 110)
        if u > .82 or v > .82: return col(L)
        if u < -.85 and v < -.85: return col('c88a2a')
        return col(G)
    onesie(m, G, 'd89a2a', colorfn=diamond)
    top = on_hood(0) + V(0, -.010, 0)
    for k, (n, L_, tilt, w) in enumerate(((7, .070, -35, .016), (6, .090, -55, .015), (5, .100, -72, .013), (3, .080, -84, .012))):
        for i in range(n):
            leaf(m, top + V(0, .006 * k, 0), i * 360 / n + k * 25, tilt, L_, w, ('3a8a3a', '4f9a3a', '5aaa4a', '6ab84a')[k], thick=.22)


TYPES = [
    T('Strawberry', 'white', strawberry),
    T('Raspberry', 'dun', raspberry),
    T('Blueberry', 'ginger', blueberry),
    T('Bramble', 'silver', bramble),
    T('Apple', 'red', apple),
    T('Lemon', 'black', lemon),
    T('Orange', 'brindle', orange),
    T('Watermelon', 'dun', watermelon, price=2),
    T('Cherry', 'white', cherry),
    T('Banana', 'brindle', banana),
    T('Grapes', 'ginger', grapes),
    T('Pineapple', 'black', pineapple, price=2),
]
