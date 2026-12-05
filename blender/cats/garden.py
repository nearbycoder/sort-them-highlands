from wardrobe import *
from catalogue import T
from folklore import onesie, on_hood, HC, HR
from fruits import blade, leaf, LEAF, LEAF2

CATEGORY = 'Garden'
HAT = CROWN + V(0, -.008, -.006)
FACE = V(0, .232, .172)   # centre of the face ring, for flowers worn round the face


def antennae(m, color='24201e', tip='24201e', h=.080, spread=.040, r=.004, knob=.012):
    for s in (-1, 1):
        a = HAT + V(s * .022, .010, .010)
        b = a + V(s * spread, h, .020)
        m.tube([a, a + V(s * spread * .3, h * .6, .004), b], r, color, 'Plastic', seg=6, curve=3)
        m.ball(knob, tip, 'Plastic', pos=b)


def spot_on(m, centre, radii, d, r, color='1e1a18'):
    """A flat round spot sitting on an ellipsoid (centre, radii) in direction d."""
    d = V(d).normalized()
    q = V(centre) + V(d.x * radii[0], d.y * radii[1], d.z * radii[2])
    n = V(d.x / radii[0], d.y / radii[1], d.z / radii[2]).normalized()
    m.beam(q - n * .004, q + n * .002, r, color, 'Plastic', seg=12, r2=r * .9)


# ---- types --------------------------------------------------------------------------------------------
def gardener(m):
    wide_hat(m, 'e8c77a', '4f8a3a', brim=.125, h=.050, curl=.012)
    for i, c in enumerate(('f48ab8', 'f6d24a')):
        m.ball(.014, c, 'Cloth', pos=CROWN + V(.050 + i * .014, .012, .030 - i * .022))
    front_wrap(m, '4a6aa0', .045, .165, arc=120)
    for s in (-1, 1):
        m.tube([V(s * .045, .165, .150), V(s * .070, .200, .100), V(s * .080, .210, .020)], .007, '4a6aa0', 'Cloth', seg=6, curve=3, flat=.5)
        m.ball(.008, GOLD, 'Metal', pos=V(s * .042, .160, .158), scale=(1, 1, .5))
    m.box((.050, .030, .006), '3a5a90', 'Cloth', pos=V(0, .105, .176), bevel=.002)
    # green watering can
    c = V(.140, .085, .110)
    G = '3f8a5a'
    m.cyl(.040, .070, G, 'Metal', pos=c, seg=16, bevel=.004)
    m.torus(.022, .006, G, 'Metal', pos=c + V(0, .050, -.004), rot=(90, 90, 0), arc=.5, rs=6, seg=10)
    sp = [c + V(0, -.010, .030), c + V(0, .030, .080), c + V(0, .060, .110)]
    m.tube(sp, [.009, .007, .006], G, 'Metal', seg=8, curve=2)
    m.cyl(.006, .020, G, 'Metal', pos=sp[-1] + V(0, .006, .010), r2=.016, rot=(50, 0, 0), seg=12)
    for i in range(4):
        drop = sp[-1] + V(-.004 + .006 * i, -.020 - .016 * i, .026 + .004 * i)
        m.ball(.005, '6ab8e0', 'Plastic', pos=drop, scale=(1, 1.4, 1))


def gnome(m):
    cone_hat(m, 'd8302a', h=.200, r=.074, bend=.25, pos=CROWN + V(0, -.012, -.010))
    m.ball(.056, 'fbfbf8', 'Fur', pos=V(0, .100, .186), scale=(1.15, 1.3, .55))
    m.cyl(.040, .056, 'fbfbf8', 'Fur', pos=V(0, .060, .196), r2=.004, rot=(-12, 0, 0), seg=12)
    front_wrap(m, '3a6ab8', .050, .150, arc=150)
    belt(m, '3a2a22', GOLD, y=.075)
    # tiny garden spade
    h = held(1, .07)
    stick(m, h + V(0, -.050, .010), h + V(0, .090, .010), .005)
    m.cyl(.010, .006, '6a4426', 'Wood', pos=h + V(0, .095, .010), rot=(0, 0, 90), seg=8)
    m.box((.034, .046, .006), 'a8acb4', 'Metal', pos=h + V(0, -.068, .010), taper=(1.0, 1.0), bevel=.003)


def sunflower(m):
    # sunflower petals round the face, seed disc ring, leaves at the neck
    n = V(0, .10, 1).normalized()
    seed = lambda c, b: col('5a3a1a') if noise.noise(V(c.x * 300, c.y * 300, c.z * 300)) > 0 else col('3a2412')
    m.torus(.098, .020, '5a3a1a', 'Cloth', pos=FACE, rot=(84, 0, 0), rs=8, seg=24, colorfn=seed)
    for k, (cnt, L, off, c) in enumerate(((14, .070, 0, 'f6c42a'), (14, .060, math.pi / 14, 'f8d84a'))):
        for i in range(cnt):
            a = i / cnt * math.tau + off
            d = V(math.cos(a), math.sin(a), -.15 - .1 * k)
            base = FACE + V(math.cos(a), math.sin(a), 0) * .105 + V(0, 0, -.006 * k)
            blade(m, base, d, n, L, .024, c, thick=.2)
    for s in (-1, 1):
        blade(m, V(s * .080, .145, .120), V(s, -.3, .5), V(0, 1, .3), .080, .034, LEAF, thick=.15)
    m.ball(.012, 'f6a8b8', 'Skin', pos=V(.060, .190, .182), scale=(1.3, .7, .3))
    m.ball(.012, 'f6a8b8', 'Skin', pos=V(-.060, .190, .182), scale=(1.3, .7, .3))


def thistle(m):
    p = HAT + V(0, .050, -.004)
    G, P = '5a8a4a', '9a4ab8'
    m.ball(.066, G, 'Cloth', pos=p, scale=(1, .9, 1), colorfn=stripes(G, '4a7a3a', 'y', 300))
    rng = random.Random(1)
    for i in range(14):
        z = 1 - 2 * (i + .5) / 14
        if z > .55: continue
        a = i * 2.39996
        r = math.sqrt(1 - z * z)
        d = V(r * math.cos(a), z * .9, r * math.sin(a))
        m.beam(p + d * .058, p + d * .086, .008, 'c8d8a0', 'Cloth', seg=6, r2=.0008)
    # purple tuft
    t = p + V(0, .050, 0)
    m.cyl(.046, .040, P, 'Cloth', pos=t + V(0, .014, 0), r2=.066, seg=16)
    for i in range(24):
        a = i * 2.39996
        rr = .014 + .052 * ((i % 7) / 6)
        d = V(math.cos(a) * rr, .086 - rr * .6, math.sin(a) * rr)
        m.beam(t + V(math.cos(a) * rr * .5, .028, math.sin(a) * rr * .5), t + d + V(0, .014, 0), .008, ('9a4ab8', 'b86ad0', '8a3aa8')[i % 3], 'Cloth', seg=6, r2=.004)
    # prickly leaves
    for i, yaw in enumerate((40, 140, 220, 320)):
        a = math.radians(yaw)
        d = V(math.sin(a), -.25, math.cos(a))
        blade(m, p + V(0, -.050, 0), d, V(0, 1, 0), .095, .030, G, thick=.18)
        for k in (.35, .6, .85):
            q = p + V(0, -.050, 0) + d.normalized() * .095 * k
            sd = d.cross(V(0, 1, 0)).normalized()
            for s in (-1, 1):
                m.beam(q + sd * s * .010, q + sd * s * .022 + V(0, .004, 0), .003, 'c8d8a0', 'Cloth', seg=4, r2=.0005)


def toadstool(m):
    R = 'd8302a'
    p = HAT + V(0, .000, -.004)
    m.lathe([(0, .080), (.050, .074), (.096, .050), (.124, .016), (.128, .004), (.118, -.002), (0, .006)], R, 'Plastic', pos=p, rot=(-8, 0, 0), seg=24)
    m.lathe([(.118, -.002), (.060, -.010), (0, -.012)], 'f4e6c8', 'Cloth', pos=p + V(0, .002, 0), rot=(-8, 0, 0), seg=24,
            colorfn=lambda c, b: col('e8d4ac') if math.sin(math.atan2(c.x, c.z) * 30) > 0 else col('f4e6c8'))
    from mathutils import Euler
    Rm = Euler((math.radians(-8), 0, 0), 'YXZ').to_matrix()
    for i, (a, e, r) in enumerate(((0, 70, .020), (1.2, 40, .016), (2.4, 50, .018), (3.6, 35, .015), (4.8, 55, .017), (5.6, 25, .013), (.6, 20, .012), (3.0, 18, .013), (2.0, 80, .012))):
        el = math.radians(e)
        d = V(math.sin(a) * math.cos(el), math.sin(el), math.cos(a) * math.cos(el))
        q = V(d.x * .124, .004 + d.y * .076, d.z * .124)
        nn = V(d.x / .124, d.y / .076, d.z / .124).normalized()
        m.beam(p + Rm @ (q - nn * .003), p + Rm @ (q + nn * .003), r, 'fbfbf8', 'Plastic', seg=12)
    # a wee toadstool friend
    h = held(1, .07, -.040)
    m.cyl(.010, .040, 'f4e6c8', 'Cloth', pos=h, r2=.008, seg=10)
    m.ball(.028, R, 'Plastic', pos=h + V(0, .024, 0), scale=(1, .6, 1))
    for o in (V(-.010, .036, .014), V(.014, .034, .006), V(0, .040, -.010)):
        m.ball(.005, 'fbfbf8', 'Plastic', pos=h + o, scale=(1, .5, 1))


def snail(m):
    # spiral shell carried on the back, eye-stalks on the head
    c = V(0, .300, -.085)
    pts, rs = [], []
    n = 30
    for i in range(n):
        t = i / (n - 1)
        th = t * 3.4 * math.pi
        r = .006 + .092 * t ** 1.3
        pts.append(c + V(.006 * (1 - t), math.sin(th) * r * -1, math.cos(th) * r * -1))
        rs.append(.007 + .056 * t ** 1.2)
    pts = pts[::-1]; rs = rs[::-1]

    def band(q, _):
        k = math.sin((q - c).length * 160)
        return mixc(col('9a5a2a'), col('f2d6a0'), .5 + .5 * k)
    m.tube(pts, rs, 'c88a4a', 'Plastic', seg=14, colorfn=band)
    for s in (-1, 1):
        a = HAT + V(s * .024, .006, .030)
        b = a + V(s * .030, .070, .030)
        m.tube([a, a + V(s * .008, .040, .010), b], [.008, .006, .006], '9a8a6a', 'Skin', seg=8, curve=3)
        m.ball(.014, 'fbfbf8', 'Plastic', pos=b)
        m.ball(.006, '17110f', 'Plastic', pos=b + V(s * .002, .002, .012))


def bumblebee(m):
    Y, K = 'f6c42a', '24201e'
    onesie(m, Y, K, colorfn=stripes(Y, K, 'y', 52, 1.3))
    antennae(m, K, K, h=.070)
    wings(m, 'e8f4ff', 'fairy', size=1.1)
    front_wrap(m, Y, .055, .165, arc=130, colorfn=stripes(Y, K, 'y', 70))
    m.cyl(.010, .028, K, 'Plastic', pos=V(0, .100, -.150), rot=(-100, 0, 0), r2=.001, seg=10)


def ladybird(m):
    R, K = 'd8302a', '1e1a18'
    c, rad = V(0, .222, -.050), (.152, .100, .160)
    m.ball(1.0, R, 'Plastic', pos=c, scale=rad, sub=3)
    m.beam(c + V(0, rad[1] - .004, .110), c + V(0, rad[1] - .010, -.120), .006, K, 'Plastic', seg=6)
    m.ball(.060, K, 'Plastic', pos=c + V(0, .050, .128), scale=(1.5, .7, .5))
    for d, r in ((V(.5, .7, .2), .024), (V(-.5, .7, .2), .024), (V(.7, .45, -.45), .022), (V(-.7, .45, -.45), .022), (V(.35, .75, -.55), .020),
                 (V(-.35, .75, -.55), .020), (V(.95, .15, .1), .018), (V(-.95, .15, .1), .018)):
        spot_on(m, c, rad, d, r, K)
    antennae(m, K, K, h=.070)
    m.torus(.088, .008, K, 'Plastic', pos=V(0, .292, .092), rot=(0, 0, 90), arc=.5, rs=6, scale=(1, 1, .9))


def daffodil(m):
    p = HAT + V(0, .020, .006)
    n = V(0, .9, .44).normalized()
    for i in range(6):
        a = i / 6 * math.tau
        u = V(math.cos(a), 0, math.sin(a))
        d = (u - n * u.dot(n)).normalized()
        blade(m, p + d * .014, d - n * .15, n, .100, .046, 'fbf0a0', thick=.16)
    from mathutils import Matrix
    m.lathe([(.022, 0), (.028, .042), (.038, .072), (.054, .084), (.050, .090), (.034, .078), (.020, .048), (.014, .006)], 'f6a82a', 'Plastic',
            matrix=Matrix.Translation(p) @ n.to_track_quat('Y', 'Z').to_matrix().to_4x4(), seg=16,
            colorfn=lambda c, b: col('f28a1a') if c.y > .070 else col('f6b83a'))
    for s in (-1, 1):
        blade(m, HAT + V(s * .040, -.010, -.040), V(s * .3, 1, -.6), V(s, 0, 0), .110, .016, LEAF2, thick=.2)
    blush(m)


def bluebell(m):
    st = [HAT + V(0, .000, -.040), HAT + V(0, .110, -.010), HAT + V(0, .150, .060), HAT + V(0, .130, .140), HAT + V(0, .090, .180)]
    m.tube(st, [.007, .006, .005, .004, .003], '4f8a3a', 'Wood', seg=8, curve=4)
    from mathutils import Matrix
    for i, (t, s) in enumerate(((.20, -1), (.38, 1), (.55, -1), (.72, 1), (.92, -1))):
        k = t * (len(st) - 1)
        j = min(int(k), len(st) - 2)
        q = st[j].lerp(st[j + 1], k - j)
        b = q + V(s * .022, -.018, 0)
        m.beam(q, b, .0025, '4f8a3a', 'Wood', seg=4)
        M = Matrix.Translation(b + V(0, -.002, 0)) @ Matrix.Rotation(math.radians(180 + s * 18), 4, 'Z')
        m.lathe([(0, 0), (.010, .002), (.016, .016), (.019, .032), (.026, .040), (.023, .042), (.014, .034), (0, .030)], '5a62d8', 'Cloth',
                matrix=M, seg=12, colorfn=lambda c, b_: col('7a80e8') if c.y > .036 else col('5a62d8'))
    for s in (-1, 1):
        blade(m, HAT + V(s * .020, -.010, -.050), V(s * .25, 1, -.4), V(s, 0, 0), .100, .014, LEAF, thick=.2)


def scarecrow(m):
    wide_hat(m, 'a07a4a', '6a4a2a', brim=.130, h=.060, curl=.004, tilt=-12)
    m.box((.030, .024, .006), 'c8a05a', 'Cloth', pos=CROWN + V(.030, .030, .050), rot=(-20, 20, 10), bevel=.002)
    check = lambda c, b: mixc(col('c84a3a'), col('6a2a2a'), .55 if (math.sin(c.x * 110) > .5) or (math.sin(c.y * 110) > .5) else 0)
    front_wrap(m, 'c84a3a', .050, .180, arc=165, colorfn=check)
    m.box((.034, .030, .006), '4a6aa0', 'Cloth', pos=V(.050, .090, .170), rot=(0, 18, 10), bevel=.002)
    # straw poking out everywhere
    rng = random.Random(5)
    for base, dirc, n in ((V(0, .175, .130), V(0, .2, 1), 9), (CROWN + V(0, -.020, .100), V(0, -.3, 1), 7), (V(.140, .080, .080), V(1, -.4, .3), 5),
                          (V(-.140, .080, .080), V(-1, -.4, .3), 5)):
        for i in range(n):
            o = V(rng.uniform(-.04, .04), rng.uniform(-.01, .01), rng.uniform(-.01, .01))
            d = (dirc + V(rng.uniform(-.5, .5), rng.uniform(-.4, .4), rng.uniform(-.3, .3))).normalized()
            m.beam(base + o, base + o + d * rng.uniform(.025, .045), .0035, ('e8c86a', 'd8b050')[i % 2], 'Cloth', seg=4)
    m.tube([V(-.040, .152, .156), V(0, .145, .165), V(.040, .152, .156)], .004, 'c8a05a', 'Cloth', seg=6, curve=3)
    # a crow perched on the hat brim
    cb = CROWN + V(-.090, .010, .010)
    m.ball(.024, '24201e', 'Plastic', pos=cb, scale=(.9, .9, 1.4), rot=(-10, 30, 0))
    m.ball(.016, '24201e', 'Plastic', pos=cb + V(.010, .022, .018))
    m.cyl(.006, .018, 'f2c83a', 'Plastic', pos=cb + V(.014, .022, .036), rot=(80, 30, 0), r2=.001, seg=8)
    m.ball(.004, 'ffffff', 'Plastic', pos=cb + V(.020, .028, .024))
    m.prism([(-.012, 0), (.012, 0), (0, -.030)], .006, '24201e', 'Plastic', pos=cb + V(-.008, .004, -.030), rot=(-60, 30, 0))


def butterfly(m):
    O, K, B = 'f28a2a', '24201e', '3ab8e0'
    for s in (-1, 1):
        base = V(s * .040, .200, -.110)
        up = V(s * .85, .95, -.25)
        lo = V(s * .95, -.20, -.35)
        blade(m, base, up, V(-.35, 0, -1) if s > 0 else V(.35, 0, -1), .210, .086, K, thick=.10)
        blade(m, base + V(0, 0, .003), up, V(-.35, 0, -1) if s > 0 else V(.35, 0, -1), .192, .074, O, thick=.13)
        blade(m, base, lo, V(-.35, 0, -1) if s > 0 else V(.35, 0, -1), .140, .064, K, thick=.10)
        blade(m, base + V(0, 0, .003), lo, V(-.35, 0, -1) if s > 0 else V(.35, 0, -1), .126, .054, B, thick=.13)
        for t, r in ((.75, .017), (.5, .012)):
            q = base + up.normalized() * .210 * t + V(0, 0, .012)
            m.ball(r, 'fbfbf8', 'Plastic', pos=q, scale=(1, 1, .4))
    antennae(m, K, O, h=.080, spread=.050)


TYPES = [
    T('Gardener', 'ginger', gardener),
    T('Gnome', 'brindle', gnome),
    T('Sunflower', 'black', sunflower, price=2),
    T('Thistle', 'red', thistle, price=2),
    T('Toadstool', 'silver', toadstool),
    T('Snail', 'dun', snail),
    T('Bumblebee', 'white', bumblebee),
    T('Ladybird', 'dun', ladybird),
    T('Daffodil', 'brindle', daffodil),
    T('Bluebell', 'ginger', bluebell),
    T('Scarecrow', 'silver', scarecrow),
    T('Butterfly', 'black', butterfly),
]
