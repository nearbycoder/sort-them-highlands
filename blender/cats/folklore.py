from wardrobe import *
from catalogue import T

CATEGORY = 'Folklore'
RAINBOW = ['e8483a', 'f29a3a', 'f2d23a', '5cbf5a', '4a8ee0', '9a5ad0']


# ---- shared bits for this shelf ----------------------------------------------------------------------
def fin(m, p, h, w, color, tilt=0.0, mat='Cloth', depth=.010):
    """A thin triangular spike standing on p, in the y-z plane; tilt leans it backwards (degrees)."""
    m.prism([(-w / 2, 0), (w / 2, 0), (0, h)], depth, color, mat, pos=p, rot=(-tilt, 90, 0), bevel=.002)


HC, HR = V(0, .228, .080), .142


def onesie(m, color, rim=None, colorfn=None, open_deg=46, rim_r=.017):
    """A roomy costume hood: a shell round the whole head with a real face opening, so the fringe and eyes show."""
    prof = []
    n = 9
    for i in range(n + 1):
        f = math.radians((180 - open_deg) * i / n)
        prof.append((HR * math.sin(f), -HR * math.cos(f)))
    prof[0] = (0, -HR)
    m.lathe(prof, color, 'Cloth', pos=HC, rot=(84, 0, 0), scale=(1.06, 1.0, 1.0), seg=24, colorfn=colorfn, exact=True)
    a = math.radians(open_deg)
    d = V(0, math.cos(math.radians(84)), math.sin(math.radians(84)))
    m.torus(HR * math.sin(a) * 1.02, rim_r, rim or color, 'Cloth', pos=HC + d * HR * math.cos(a), rot=(84, 0, 0), rs=10, scale=(1.06, 1, 1))


def on_hood(a, r=HR, x=0.0):
    """Point on the hood shell, a degrees back from straight up."""
    t = math.radians(a)
    return V(x, HC.y + math.cos(t) * r, HC.z - math.sin(t) * r)


def strand(m, pts, color, r=.012, flat=.4, mat='Cloth'):
    m.tube(pts, [r] + [r * .9] * (len(pts) - 2) + [r * .45], color, mat, seg=8, curve=3, flat=flat, exact=True)


def star(m, p, r, color=GOLD, mat='Metal', rot=(0, 0, 0), depth=.008):
    m.prism(star_outline(r), depth, color, mat, pos=p, rot=rot, bevel=.002)


def tweed(base='8a7350', line='5a4630', hi='b89c6a'):
    b, l, h = col(base), col(line), col(hi)

    def fn(c, _):
        u, v = (c.x + c.z) * 120, c.y * 120
        k = b
        if math.sin(u) > .82 or math.sin(v) > .82: k = l
        if math.sin(u * .5 + 1) > .97 or math.sin(v * .5 + 1) > .97: k = h
        return k
    return fn


# ---- types --------------------------------------------------------------------------------------------
def nessie(m):
    G, B, Y = '3f9a63', 'c6e58a', 'f2c84a'
    onesie(m, G, B)
    # a long neck rising off the hood with a wee serpent head looking forward
    neck = [on_hood(18) + V(0, -.010, 0), V(0, .410, .040), V(0, .448, .080), V(0, .460, .122)]
    m.tube(neck, [.032, .027, .023, .021], G, 'Cloth', seg=12, curve=3)
    h = V(0, .462, .138)
    m.ball(.032, G, 'Cloth', pos=h, scale=(1.0, .82, 1.25))
    m.ball(.020, B, 'Cloth', pos=h + V(0, -.008, .028), scale=(1.2, .7, .8))
    for s in (-1, 1):
        m.ball(.009, 'ffffff', 'Plastic', pos=h + V(s * .019, .014, .012))
        m.ball(.005, BLACK, 'Plastic', pos=h + V(s * .023, .015, .018))
    for i, a in enumerate((0, 26)):
        fin(m, on_hood(a - 30) + V(0, -.006, 0), .028 - i * .004, .034, Y, a - 30)
    for i, a in enumerate((52, 78)):
        fin(m, on_hood(a) + V(0, -.006, 0), .030 - i * .004, .036, Y, a)
    # humps and a tail swimming out behind
    tail = [V(0, .175, -.120), V(0, .235, -.150), V(0, .185, -.195), V(0, .215, -.232), V(0, .160, -.262), V(0, .130, -.290)]
    m.tube(tail, [.034, .030, .026, .022, .016, .006], G, 'Cloth', seg=12, curve=4)
    for p, h_ in ((V(0, .262, -.150), .026), (V(0, .238, -.231), .020)):
        fin(m, p + V(0, -.010, 0), h_, .030, Y, 0)
    # belly panel
    front_wrap(m, B, .070, .150, arc=90, colorfn=stripes(B, 'aed070', 'y', 200))


def kelpie(m):
    W1, W2, W3 = '2a8a7a', '4fb39a', '1f6a5e'
    ears(m, '2a2422', '4fb39a', 'point', size=1.1, gap=.050)
    # a thick mane of loch weed spilling from the crown down the back of the neck
    for i in range(7):
        x = (i - 3) * .018
        c = (W1, W2, W3)[i % 3]
        z0 = .110 - abs(i - 3) * .006
        strand(m, [V(x, .338, z0), V(x * 1.5, .332, .030), V(x * 2.3, .292, -.040), V(x * 2.7, .232, -.088), V(x * 2.5 + .012 * (i % 2 - .5), .160, -.112)], c, .019, .55)
    # forelock flopping over the fringe
    strand(m, [V(-.004, .342, .110), V(.014, .330, .160), V(.022, .298, .190)], W2, .014)
    strand(m, [V(.004, .342, .105), V(-.016, .326, .152), V(-.026, .300, .178)], W1, .012)
    # weedy tail
    for i, c in enumerate((W1, W2)):
        strand(m, [V(0, .150, -.140), V(.02 - i * .03, .110, -.170), V(.03 - i * .05, .050, -.178)], c, .016)
    # standing in a splash of loch water
    m.lathe([(.120, .004), (.200, .004), (.212, .014), (.196, .020), (.120, .014)], '6ab8e0', 'Plastic', pos=(0, 0, -.010), seg=20, exact=True)
    for i in range(7):
        a = i / 7 * math.tau + .3
        r = .205 + .01 * (i % 2)
        p = V(math.sin(a) * r, .030 + .014 * (i % 3), math.cos(a) * r - .010)
        m.ball(.010 + .003 * (i % 2), '9ad6f2', 'Plastic', pos=p, scale=(1, 1.5, 1))
    m.ball(.018, 'f2d8c8', 'Plastic', pos=V(-.060, .336, .070), scale=(1, .6, 1))


def selkie(m):
    S, D, L = '7d8791', '4b535c', 'c9ced4'
    onesie(m, S, L, colorfn=spots(S, D, 30, .40))
    # the seal's own face on the brow of the hood
    f = on_hood(-14) + V(0, .006, 0)
    for s in (-1, 1):
        m.ball(.015, '17110f', 'Plastic', pos=f + V(s * .034, .004, .004), scale=(1, 1.1, .7))
        m.ball(.004, 'ffffff', 'Plastic', pos=f + V(s * .031, .010, .014))
    m.ball(.022, 'a3abb3', 'Cloth', pos=f + V(0, -.012, .028), scale=(1.4, .8, .9))
    m.ball(.008, '17110f', 'Plastic', pos=f + V(0, -.004, .046), scale=(1.3, .8, .8))
    for s in (-1, 1):
        for k in (-1, 1):
            m.tube([f + V(s * .022, -.014 + k * .004, .040), f + V(s * .062, -.012 + k * .012, .034)], .0018, 'f4f0e6', 'Plastic', seg=6)
    # seal-skin cloak down the back with flippers at the sides
    cape(m, S, L, length=.15)
    for s in (-1, 1):
        m.ball(.036, D, 'Cloth', pos=V(s * .145, .085, .080), scale=(.45, .5, 1.25), rot=(20, 0, s * 25))
    # a wee fish for supper
    p = held(1, .07, .02)
    m.ball(.022, 'e9a23a', 'Plastic', pos=p, scale=(.6, 1, 1.7))
    m.prism([(0, 0), (.020, .016), (.020, -.016)], .006, 'e9a23a', 'Plastic', pos=p + V(0, 0, -.044), rot=(0, 90, 0))


def unicorn(m):
    def twist(c, _):
        return col('f2b52a') if math.sin(c.y * 200 + math.atan2(c.x, c.z) * 2) > 0 else col('fbe08a')
    m.lathe([(.030, 0), (.026, .040), (.018, .085), (.009, .125), (0, .145)], 'f6d36a', 'Plastic', pos=V(0, .318, .150),
            rot=(26, 0, 0), seg=14, colorfn=twist, exact=True)
    m.torus(.030, .006, 'f6b8cf', 'Cloth', pos=V(0, .318, .150), rot=(26, 0, 0), rs=6)
    for i, c in enumerate(RAINBOW):
        x = (i - 2.5) * .018
        strand(m, [V(x * .6, .338, .105), V(x, .340, .040), V(x * 1.3, .300, -.040), V(x * 1.5, .235, -.090), V(x * 1.4, .175, -.115)], c, .014)
    for i, c in enumerate(RAINBOW[:4]):
        x = (i - 1.5) * .016
        strand(m, [V(x, .338, .120), V(x + .02, .320, .165), V(x + .036, .290, .182)], c, .011)
    for i, c in enumerate(RAINBOW[::2]):
        strand(m, [V(0, .150, -.140), V((i - 1) * .02, .120, -.175), V((i - 1) * .035, .070, -.180)], c, .013)
    ears(m, 'fff4ea', 'f6b8cf', 'point', size=.9, gap=.088)
    blush(m)


def fairy(m):
    wings(m, 'f2b6e0', 'fairy', size=1.4)
    # flower circlet
    for i in range(8):
        a = i / 8 * math.tau
        p = CROWN + V(math.sin(a) * .070, -.018 + math.cos(a) * .006, math.cos(a) * .062 - .006)
        m.ball(.015, ('f48ab8', 'ffffff', 'f6d24a', 'b98ae6')[i % 4], 'Cloth', pos=p)
    m.torus(.068, .005, '5aa04a', 'Cloth', pos=CROWN + V(0, -.022, -.006), rs=6, scale=(1, 1, .9))
    # layered tutu
    ruff = lambda c1, c2: (lambda c, b: col(c1) if math.sin(math.atan2(c.x, c.z) * 14) > 0 else col(c2))
    m.lathe([(.140, .118), (.170, .090), (.172, .080), (.140, .100)], 'f8c6dc', 'Cloth', pos=(0, 0, -.012), scale=(1.03, 1, 1.10),
            seg=28, smooth=False, exact=True, colorfn=ruff('fbd6e6', 'f3a8c8'))
    m.lathe([(.145, .098), (.180, .058), (.182, .048), (.145, .078)], 'f8c6dc', 'Cloth', pos=(0, 0, -.012), scale=(1.03, 1, 1.10),
            seg=28, smooth=False, exact=True, colorfn=ruff('f3a8c8', 'e889b4'))
    # wand with a glowing star
    p = held(1, .06)
    stick(m, p + V(0, -.040, .020), p + V(.040, .160, .070), .005, 'f4f0e6', 'Plastic')
    star(m, p + V(.044, .182, .074), .034, 'f6d24a', 'Emit', rot=(0, 30, 0))


def brownie(m):
    cone_hat(m, '7a5232', h=.160, r=.068, bend=.55, pos=CROWN + V(0, -.012, -.010))
    m.box((.032, .030, .006), 'c9a46a', 'Cloth', pos=CROWN + V(.042, .040, .042), rot=(-20, 30, 10), bevel=.002)
    front_wrap(m, '8a6a42', .060, .175, arc=150, colorfn=spots('8a6a42', '7a5a36', 70, .35))
    for p, c, r in ((V(-.050, .090, .170), 'c9a46a', 8), (V(.055, .140, .160), '6a8a4a', -14)):
        m.box((.034, .030, .006), c, 'Cloth', pos=p, rot=(0, math.degrees(math.atan2(p.x, p.z)), r), bevel=.002)
    m.torus(.150, .006, 'c9a46a', 'Cloth', pos=V(0, .080, -.004), rs=6, scale=(1.04, 1, 1.12))
    # besom broom
    a, b = V(.135, .020, .175), V(.120, .330, .120)
    stick(m, a + V(0, .060, 0), b, .007, '8a5a32')
    m.cyl(.030, .085, 'd8b25a', 'Cloth', pos=a + V(0, .020, 0), r2=.012, seg=12, colorfn=stripes('d8b25a', 'b8923a', 'x', 300))
    m.cyl(.014, .012, 'b23a3a', 'Cloth', pos=a + V(0, .060, 0), seg=12)
    # saucer of cream left out for it
    p = V(-.120, .080, .140)
    m.cyl(.034, .010, 'f4f0e6', 'Plastic', pos=p, r2=.026, seg=16)
    m.cyl(.028, .004, 'fffaf0', 'Plastic', pos=p + V(0, .006, 0), seg=16)


def bat_wing(m, s, color, size=1.0):
    b = V(s * .070, .205, -.100)
    k = size
    tips = [b + V(s * .110 * k, .150 * k, -.060 * k), b + V(s * .165 * k, .080 * k, -.080 * k), b + V(s * .160 * k, -.010 * k, -.070 * k)]
    mids = [b + V(s * .090 * k, .070 * k, -.055 * k), b + V(s * .110 * k, .015 * k, -.060 * k), b + V(s * .060 * k, -.030 * k, -.040 * k)]
    vs = [b, tips[0], mids[0], tips[1], mids[1], tips[2], mids[2]]
    fs = [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 5), (0, 5, 6)]
    m.poly(vs, fs, color, 'Cloth', recalc=False, smooth=False)
    m.poly([v + V(0, 0, .003) for v in vs], [f[::-1] for f in fs], color, 'Cloth', recalc=False, smooth=False)
    for t in tips:
        m.beam(b, t, .005, 'f2c04a', 'Cloth', seg=6)


def dragon(m):
    R, Y = 'c43a2e', 'f2c04a'
    onesie(m, R, Y)
    for i, a in enumerate((-24, 0, 24, 48, 72)):
        fin(m, on_hood(a) + V(0, -.008, 0), .040 - abs(i - 1) * .004, .042, Y, a)
    for i, (y, z) in enumerate(((.205, -.125), (.180, -.150))):
        fin(m, V(0, y, z), .032 - i * .006, .036, Y, 100)
    # wee nostril bumps on the hood brow, and the coo's own horns poke through
    for s in (-1, 1):
        bat_wing(m, s, R, 1.0)
    front_wrap(m, Y, .060, .160, arc=110, colorfn=stripes(Y, 'e0a83a', 'y', 220))
    m.tube([V(0, .130, -.130), V(.03, .080, -.180), V(.07, .050, -.215), V(.12, .060, -.240)], [.026, .020, .014, .008], R, 'Cloth', seg=10, curve=3)
    m.prism([(0, .030), (.022, 0), (0, -.030), (-.010, 0)], .008, Y, 'Cloth', pos=V(.130, .062, -.245), rot=(90, 30, 0), bevel=.002)


def wizard(m):
    cone_hat(m, '4a3a9a', h=.190, r=.070, brim=.120, trim='f2c84a', bend=.35, pos=CROWN + V(0, -.004, -.004))
    for p, r in ((V(-.030, .400, .080), .016), (V(.032, .370, .085), .012), (V(-.004, .450, .040), .011)):
        star(m, p, r, 'f6d24a', 'Paint', rot=(-14, 0, 0), depth=.006)
    beard(m, 'f4f0e6', .07)
    moustache(m, 'f4f0e6', 'curly')
    cape(m, '4a3a9a', 'f2c84a', length=.18)
    a, b = V(.125, .010, .160), V(.135, .340, .130)
    stick(m, a, b, .008, '6a4426')
    m.ball(.022, '7ad8f6', 'Emit', pos=b + V(0, .028, 0), scale=(.8, 1.3, .8))
    m.torus(.014, .004, '6a4426', 'Wood', pos=b + V(0, .008, 0), rs=6)


def giant(m):
    for x in (-1, 1):
        for z in (-1, 1):
            p = V(x * .068 * 1.12, 0, z * .070 * 1.12 - .012)
            m.cyl(.042, .056, '5a3a26', 'Cloth', pos=p + V(0, .030, 0), seg=14, bevel=.006)
            m.ball(.036, '5a3a26', 'Cloth', pos=p + V(0, .016, .030), scale=(1, .5, 1.2))
            m.cyl(.045, .010, '8a6a4a', 'Cloth', pos=p + V(0, .058, 0), seg=14)
    front_wrap(m, '6a8a4a', .080, .190, arc=160, r=.168, colorfn=spots('6a8a4a', '5a7a3a', 60, .3))
    m.cyl(.150, .018, '4a3022', 'Cloth', pos=V(0, .092, -.004), scale=(1.08, 1, 1.12), caps=False)
    m.box((.034, .028, .008), SILVER, 'Metal', pos=V(0, .092, .172), bevel=.003)
    a, b = V(.110, .080, .170), V(.150, .330, -.020)
    m.beam(a, b, .016, '9a6a3a', 'Wood', r2=.040, seg=12)
    for o in (V(.02, .0, .01), V(-.02, .02, -.01), V(.0, -.02, .02)):
        m.ball(.012, '8a5a2a', 'Wood', pos=b + (a - b) * .25 + o * 1.6)
    m.ball(.042, '9a6a3a', 'Wood', pos=b, scale=(1, 1.1, 1))


def wisp(m):
    cape(m, '2a3a4a', '4a6a7a', length=.18, collar_up=True)
    a, b = V(.120, .020, .150), V(.140, .370, .150)
    stick(m, a, b, .006, '4a3a2a')
    m.tube([b, b + V(.012, .030, 0), b + V(.045, .036, 0), b + V(.060, .015, 0)], .006, '4a3a2a', 'Wood', seg=8, curve=3)
    L = b + V(.060, -.052, 0)
    m.tube([b + V(.060, .015, 0), L + V(0, .040, 0)], .002, '2a2a2a', 'Metal', seg=6)
    m.cyl(.024, .008, '2a2a2a', 'Metal', pos=L + V(0, -.032, 0), seg=12)
    m.cyl(.026, .020, '2a2a2a', 'Metal', pos=L + V(0, .035, 0), r2=.006, seg=12)
    for k in range(4):
        q = math.pi / 4 + k * math.pi / 2
        m.beam(L + V(math.sin(q) * .021, -.030, math.cos(q) * .021), L + V(math.sin(q) * .021, .026, math.cos(q) * .021), .0025, '2a2a2a', 'Metal', seg=6)
    m.ball(.022, '8af0d6', 'Emit', pos=L, scale=(1, 1.3, 1))
    for p, r in ((V(-.160, .300, .120), .022), (V(-.120, .400, .000), .018), (V(.030, .440, -.050), .015), (V(-.190, .190, -.020), .015), (V(.000, .420, .180), .013)):
        m.ball(r, '9af6e0', 'Emit', pos=p, scale=(1, 1.25, 1))
        m.tube([p + V(0, -r * .8, 0), p + V(.006, -r * 2.0, -.004), p + V(-.004, -r * 3.0, -.006)], [r * .55, r * .35, r * .1], '9af6e0', 'Emit', seg=8, curve=2)


def bard(m):
    G, L = '2f6a3a', 'e8b33a'
    # feathered cap
    beret(m, G, tilt=-6, roll=-12)
    m.ball(.014, 'f4f0e6', 'Cloth', pos=CROWN + V(-.060, .060, -.010), scale=(.45, 3.6, .45), rot=(-25, 0, 30))
    m.cyl(.010, .006, L, 'Metal', pos=CROWN + V(-.050, .030, .020), rot=(90, 0, 0))
    cape(m, G, L, length=.17)
    m.cyl(.016, .006, L, 'Metal', pos=V(-.070, .178, .118), rot=(70, 0, 0), bevel=.002)
    # a wee Celtic harp tucked under one arm
    P = V(.150, .045, .110)
    B, T, F = P, P + V(0, .170, -.070), P + V(0, .190, .085)
    m.beam(B, T, .014, 'b8823a', 'Wood', r2=.010, seg=10)
    m.tube([T, T + V(0, .040, .040), F + V(0, .010, -.040), F], [.010, .011, .010, .009], 'b8823a', 'Wood', seg=8, curve=3)
    m.tube([F, P + V(0, .100, .080), B + V(0, .010, .014)], [.008, .007, .008], 'b8823a', 'Wood', seg=8, curve=3)
    m.ball(.012, L, 'Metal', pos=F + V(0, .008, .006))
    for i in range(6):
        t = .15 + i * .14
        a_ = B.lerp(T, t)
        b_ = (T + V(0, .040, .040)).lerp(F, t * .9 + .05) + V(0, -.006, 0)
        m.beam(a_, b_, .0016, 'f4e9c0', 'Metal', seg=4)


def haggis_hunter(m):
    T1, T2 = 'a08a5e', '6a5638'
    fn = tweed(T1, T2, 'c9b07a')
    p = CROWN + V(0, -.016, -.006)
    m.ball(.074, T1, 'Cloth', pos=p, scale=(1.05, .78, 1.10), rot=(-10, 0, 0), colorfn=fn)
    for s, L in ((1, 1.0), (-1, .8)):
        m.ball(.056 * L, T1, 'Cloth', pos=p + V(0, -.014 + (.006 if s < 0 else 0), s * .078), scale=(1.15, .12, .80), rot=(-10 + s * 14, 0, 0), colorfn=fn)
    m.torus(.060, .007, T2, 'Cloth', pos=p + V(0, -.008, 0), rot=(-10, 0, 0), rs=6, scale=(1.08, 1, 1.12))
    for s in (-1, 1):
        m.ball(.012, T2, 'Cloth', pos=p + V(s * .010, .058, 0), scale=(1.4, .6, .8), rot=(0, 0, s * 25))
    # net on a pole with a wee wild haggis caught in it
    a, b = V(.120, .040, .170), V(.160, .300, .140)
    stick(m, a, b, .006)
    n = b + V(.016, .046, .012)
    m.torus(.050, .004, '6a4426', 'Wood', pos=n, rot=(60, 35, 0), rs=6)
    m.lathe([(.050, 0), (.044, -.030), (.024, -.058), (0, -.066)], 'e9dfc6', 'Cloth', pos=n, rot=(60, 35, 0), seg=12,
            colorfn=lambda c, b_: col('e9dfc6') if (math.sin(c.x * 260) > .6 or math.sin(c.z * 260) > .6) else col('b5a888'))
    hg = n + V(.010, -.004, .016)
    m.ball(.040, '7a4a2a', 'Fur', pos=hg, scale=(1.2, .9, 1.0))
    m.torus(.032, .006, 'b23a3a', 'Cloth', pos=hg + V(0, .010, 0), rs=6, scale=(1.2, 1, 1))
    for s in (-1, 1):
        m.ball(.009, 'ffffff', 'Plastic', pos=hg + V(s * .016, .016, .034))
        m.ball(.005, '17110f', 'Plastic', pos=hg + V(s * .017, .016, .041))
    m.tube([hg + V(-.012, -.010, .036), hg + V(0, -.014, .040), hg + V(.012, -.010, .036)], .002, '3a2a22', 'Plastic', curve=3)


TYPES = [
    T('Nessie', 'ginger', nessie, price=2),
    T('Kelpie', 'black', kelpie),
    T('Selkie', 'white', selkie),
    T('Unicorn', 'white', unicorn, horns='calf', price=2),
    T('Fairy', 'dun', fairy),
    T('Brownie', 'silver', brownie),
    T('Dragon', 'brindle', dragon),
    T('Wizard', 'silver', wizard),
    T('Giant', 'red', giant, body_scale=(1.12, 1.08, 1.12), head_scale=1.04),
    T('Will-o\'-the-Wisp', 'black', wisp),
    T('Bard', 'brindle', bard),
    T('Haggis Hunter', 'ginger', haggis_hunter),
]
