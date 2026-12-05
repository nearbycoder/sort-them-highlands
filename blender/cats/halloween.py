from wardrobe import *
from catalogue import T
from onesies import bead, open_hood, hood_point, ears2, hold, suit

CATEGORY = 'Halloween'
GLOW = 'ffb22a'


# ---- props -----------------------------------------------------------------------------------------------
def carved_face(m, c, w=1.0, glow=GLOW, depth=.014, tilt=0):
    """Jack-o'-lantern face (two triangle eyes, toothy grin) glowing, facing +z, centred at c."""
    c = V(c)
    for s in (-1, 1):
        m.prism([(-.015 * w, -.010 * w), (.015 * w, -.010 * w), (0, .015 * w)], depth, glow, 'Emit', pos=c + V(s * .028 * w, .020 * w, 0), rot=(tilt, 0, 0))
    grin = [(-.044, .010), (-.026, .002), (-.019, .012), (-.010, .002), (.010, .002), (.019, .012), (.026, .002), (.044, .010),
            (.032, -.012), (0, -.020), (-.032, -.012)]
    m.prism([(x * w, y * w) for x, y in grin[::-1]], depth, glow, 'Emit', pos=c + V(0, -.016 * w, 0), rot=(tilt, 0, 0))


def broom(m, a, b):
    a, b = V(a), V(b)
    d = (a - b).normalized()
    m.beam(b, a + d * .01, .007, '8a5a32', 'Wood', seg=8)
    m.beam(a, a + d * .085, .016, 'd8b25a', 'Cloth', r2=.034, seg=10)
    m.beam(a + d * .004, a + d * .016, .018, 'c23a3a', 'Cloth', seg=10)


def fangs(m, gap=.010):
    for s in (-1, 1):
        m.cyl(.004, .014, 'ffffff', 'Plastic', pos=(s * gap, .136, .226), r2=.0008, rot=(180, 0, 0), seg=6)


def drape(m, color, y0=.012, y1=.215, r0=.178, r1=.118, waves=7, cols=28, rows=5, mat='Cloth'):
    """A sheet hanging off the shoulders to the floor, with a wavy hem."""
    verts, faces = [], []
    for j in range(rows + 1):
        t = j / rows
        y = y0 + (y1 - y0) * t
        r = r0 + (r1 - r0) * t ** .8
        for i in range(cols):
            a = 2 * math.pi * i / cols
            w = (1 - t) ** 3
            rr = r * (1 + .07 * w * math.sin(a * waves))
            yy = y + .016 * w * math.cos(a * waves)
            verts.append((math.sin(a) * rr * 1.04, yy, math.cos(a) * rr * 1.08 - .012))
    for j in range(rows):
        for i in range(cols):
            q, n = j * cols + i, j * cols + (i + 1) % cols
            faces.append((q, n, n + cols, q + cols))
    m.poly(verts, faces, color, mat, recalc=False)
    m.poly([(x * .985, y, z * .985) for x, y, z in verts], [f[::-1] for f in faces], color, mat, recalc=False)


def headband_ears(m, band, ear, inner, size=1.2, gap=.056):
    pts = [V(-.105, .245, .095), V(-.070, .318, .098), V(0, .345, .100), V(.070, .318, .098), V(.105, .245, .095)]
    m.tube(pts, .007, band, 'Plastic', curve=3, seg=6)
    ears2(m, ear, inner, 'point', pos=V(0, .322, .098), size=size, gap=gap)


# ---- types -------------------------------------------------------------------------------------------------
def witch(m):
    hat = '2e2440'
    cone_hat(m, hat, h=.22, r=.072, brim=.130, tilt=-8, bend=.32)
    m.torus(.070, .012, '7a3ac0', 'Cloth', pos=CROWN + V(0, .012, 0), rs=6)
    m.box((.028, .024, .006), GOLD, 'Metal', pos=CROWN + V(0, .014, .078), bevel=.003)
    m.box((.013, .011, .008), hat, 'Cloth', pos=CROWN + V(0, .014, .080), bevel=.002)
    cape(m, '3a2a5a', '7a3ac0', length=.16)
    broom(m, hold(.11, -.105), hold(-.20, .21) + V(.01, 0, 0))


def ghost(m):
    w = 'eef2f6'
    open_hood(m, w, 'e2e8ee', trim_r=.010)
    drape(m, w)
    for s in (-1, 1):
        bead(m, .028, w, 'Cloth', pos=(s * .165, .125, .075), scale=(.55, 1.2, .9), rot=(0, 0, s * -30))
    bead(m, .030, w, 'Cloth', pos=(0, .380, .030), scale=(.8, 1.2, .8), rot=(-35, 0, 0))


def vampire(m):
    k, r = '1c1820', 'b2202e'
    cape(m, k, r, length=.19)
    # tall scalloped collar standing up behind the head: red inside, black outside
    for side, c, off in ((0, r, 0), (1, k, -.005)):
        vs, fs = [], []
        n = 8
        for i in range(n + 1):
            a = math.radians(75 + i * 210 / n)
            vs.append(V(math.sin(a) * .112, .190, math.cos(a) * .100 - .006 + off))
            h = .350 if i % 2 == 0 else .318
            vs.append(V(math.sin(a) * .175, h, math.cos(a) * .150 - .030 + off * 2))
        for i in range(n):
            f = (2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1)
            fs.append(f if side == 0 else f[::-1])
        m.poly(vs, fs, c, 'Cloth', recalc=False)
    collar(m, WHITE, .162)
    bowtie(m, r, .146)
    for s_ in (-1, 1):
        m.cyl(.006, .022, 'ffffff', 'Plastic', pos=(s_ * .011, .130, .232), r2=.001, rot=(172, 0, 0), seg=6)
    m.cyl(.022, .007, GOLD, 'Metal', pos=(0, .100, .168), rot=(80, 0, 0), seg=12, bevel=.002)
    bead(m, .012, 'c2203a', 'Glass', pos=(0, .101, .175), scale=(1, 1, .6))


def pumpkin(m):
    o, P = 'ee7a1c', V(0, .392, .084)
    for i in range(8):
        a = i / 8 * math.tau
        bead(m, .068, o if i % 2 else 'e06a12', 'Plastic', pos=P + V(math.sin(a) * .060, 0, math.cos(a) * .060), scale=(.62, .90, 1), rot=(0, math.degrees(a), 0), seg=12, rings=6)
    bead(m, .070, 'e06a12', 'Plastic', pos=P + V(0, .004, 0), scale=(1, .9, 1))
    m.cyl(.015, .040, '5a6a2a', 'Wood', pos=P + V(0, .074, -.006), r2=.011, rot=(-12, 0, 8), seg=8)
    m.tube([P + V(.004, .080, -.004), P + V(.036, .090, .010), P + V(.042, .074, .034), P + V(.028, .070, .040)], .004, '5aa03a', 'Cloth', curve=3, seg=6)
    bead(m, .022, '4f8a3a', 'Cloth', pos=P + V(-.030, .068, .010), scale=(1.3, .25, 1), rot=(0, 30, -15))
    carved_face(m, P + V(0, -.006, .122), 1.25, tilt=-8)
    m.torus(.112, .016, '3e7a2e', 'Cloth', pos=(0, .168, .045), rs=6, scale=(1.08, 1, 1.04))
    for i in range(7):
        a = math.radians(-75 + i * 25)
        bead(m, .026, '4f8a3a' if i % 2 else '3e7a2e', 'Cloth', pos=(math.sin(a) * .126, .150, math.cos(a) * .124 + .045), scale=(1.0, 1.4, .35), rot=(-25, math.degrees(a), 0))


def mummy(m):
    c1, c2 = 'f2ead6', 'ded0ae'
    for i, (y, tx) in enumerate(((.034, 4), (.060, -6), (.088, 7), (.116, -5), (.144, 6), (.170, -8))):
        r = .160 * math.sqrt(max(.2, 1 - ((y - .110) / .150) ** 2))
        m.torus(r, .0055, c1 if i % 2 else c2, 'Cloth', pos=(0, y, -.006), rot=(tx, 0, (i % 3 - 1) * 4), rs=6, seg=22, flat=4.2, scale=(1.05, 1, 1.12))
    for i, (dy, tx) in enumerate(((.000, -16), (.026, -24))):
        m.torus(.104 - i * .010, .0055, c2 if i else c1, 'Cloth', pos=(0, .283 + dy, .098 - dy), rot=(tx, 0, (i * 2 - 1) * 5), rs=6, seg=20, flat=4.0, scale=(1.08, 1, 1.0))
    m.tube([V(-.096, .262, .080), V(-.060, .252, .160), V(.010, .246, .178)], .0055, c1, 'Cloth', curve=3, flat=4.0, seg=6)
    m.tube([V(.10, .28, .06), V(.130, .23, .075), V(.140, .17, .090), V(.150, .13, .11)], .0055, c2, 'Cloth', curve=3, flat=4.0, seg=6)
    m.tube([V(.12, .10, .12), V(.155, .06, .15), V(.165, .025, .17)], .0055, c1, 'Cloth', curve=3, flat=4.0, seg=6)


def skeleton(m):
    k, w = '1e1c22', 'f4f0e6'
    open_hood(m, k, w, trim_r=.010)
    suit(m, k, None)
    m.beam((0, .060, .192), (0, .165, .186), .008, w, 'Paint', seg=6)
    for i in range(4):
        y = .150 - i * .026
        L = .075 - i * .006
        for s in (-1, 1):
            m.tube([V(0, y, .192), V(s * L * .55, y + .004, .186), V(s * L, y - .010, .168)], .0075, w, 'Paint', curve=3, seg=6, exact=True)
    m.lathe([(.0, .0), (.030, .0), (.034, .012), (.024, .022), (0, .024)], w, 'Paint', pos=(0, .045, .180), rot=(90, 0, 0), seg=10, exact=True, scale=(1.2, 1, 1))
    p = hold(.04, .0)
    m.beam(p + V(-.02, -.05, 0), p + V(.02, .05, 0), .010, w, 'Paint', seg=8)
    for q in (p + V(-.02, -.05, 0), p + V(.02, .05, 0)):
        for d in (V(.009, -.004, 0), V(-.009, .004, 0)):
            bead(m, .013, w, 'Paint', pos=q + d)


def frankencoo(m):
    m.box((.150, .050, .130), '1e1c1a', 'Cloth', pos=CROWN + V(0, .012, -.012), bevel=.010)
    for i in range(5):
        m.box((.026, .030, .012), '1e1c1a', 'Cloth', pos=CROWN + V(-.052 + i * .026, -.008, .052), rot=(-10, 0, 0), taper=(1.0, 1.0), bevel=.004)
    for s in (-1, 1):
        m.cyl(.011, .050, SILVER, 'Metal', pos=(s * .145, .170, .060), rot=(0, 0, 90), seg=8)
        m.cyl(.020, .014, '8a8e96', 'Metal', pos=(s * .172, .170, .060), rot=(0, 0, 90), seg=6, bevel=.002)
    m.tube([V(-.04, .272, .165), V(0, .278, .172), V(.04, .272, .165)], .002, '24201e', 'Cloth', curve=3, seg=6)
    for i in range(5):
        x = -.032 + i * .016
        m.beam((x, .266, .168), (x + .002, .286, .168), .0018, '24201e', 'Cloth', seg=6)
    front_wrap(m, '3a3448', .070, .175, arc=170, lapels='2a2434', buttons_='8a8e96')


def bat_wings(m, color, bone):
    for s_ in (-1, 1):
        S = V(s_ * .070, .200, -.105)
        T_, F1, F2, F3 = S + V(s_ * .20, .13, -.05), S + V(s_ * .23, .00, -.07), S + V(s_ * .16, -.07, -.07), S + V(s_ * .06, -.08, -.05)
        mid = lambda a, b, k: (a + b) / 2 + (S - (a + b) / 2) * k
        pts = [S, T_, mid(T_, F1, .22), F1, mid(F1, F2, .25), F2, mid(F2, F3, .25), F3]
        tri = [(0, i, i + 1) for i in range(1, len(pts) - 1)]
        m.poly(pts, tri, color, 'Cloth', recalc=False, smooth=False)
        m.poly([p + V(0, 0, -.003) for p in pts], [t[::-1] for t in tri], color, 'Cloth', recalc=False, smooth=False)
        for q in (T_, F1, F2):
            m.beam(S, q, .005, bone, 'Cloth', seg=6)
        m.cyl(.006, .02, bone, 'Plastic', pos=T_ + V(0, .008, 0), r2=.001, seg=6)


def bat(m):
    k = '3a2a4a'
    bat_wings(m, k, '24182e')
    headband_ears(m, '24201e', k, 'c98aa8', size=1.35, gap=.060)
    fangs(m, .008)
    front_wrap(m, k, .070, .170, arc=150)


def guiser(m):
    p, g = '7a3ac0', GOLD
    for s in (-1, 1):
        e = V(s * .037, .218, .200)
        m.torus(.024, .008, p, 'Plastic', pos=e, rot=(90, 0, 0), rs=6, seg=14, scale=(1.2, 1, 1))
        m.poly([e + V(s * .024, .010, -.004), e + V(s * .064, .036, -.022), e + V(s * .040, -.010, -.010)], [(0, 1, 2)], p, 'Plastic')
        m.poly([e + V(s * .024, .010, -.004), e + V(s * .064, .036, -.022), e + V(s * .040, -.010, -.010)], [(0, 2, 1)], p, 'Plastic')
    m.beam((-.012, .222, .202), (.012, .222, .202), .006, p, 'Plastic', seg=6)
    for i in range(3):
        bead(m, .010, ('e8b33a', 'ee7a1c', '5aa03a')[i], 'Cloth', pos=(-.090 - i * .008, .262 + i * .022, .17 - i * .01), scale=(.6, 2.6, .5), rot=(0, 0, 20 + i * 12))
    q = hold(.04, -.03)
    bead(m, .052, 'ee7a1c', 'Cloth', pos=q, scale=(1, 1.05, 1), seg=12, rings=6)
    m.cyl(.026, .022, 'ee7a1c', 'Cloth', pos=q + V(0, .058, 0), r2=.034, seg=10)
    m.torus(.022, .005, '24201e', 'Cloth', pos=q + V(0, .050, 0), rs=6)
    for i, c in enumerate(('e8402a', '3a8ae8', 'f2c23a', 'e85aa8')):
        a = i * 1.7
        bead(m, .013, c, 'Plastic', pos=q + V(math.sin(a) * .015, .075, math.cos(a) * .015), scale=(1.5, 1, 1), rot=(0, i * 40, 0))
    carved_face(m, q + V(0, .0, .050), .6, glow='24201e', depth=.006)


def black_cat(m):
    k = '24201e'
    headband_ears(m, k, k, 'f2a8bc', size=1.3)
    for s in (-1, 1):
        for i in range(3):
            m.beam((s * .045, .165 + i * .010, .225), (s * .115, .158 + i * .022, .205), .0018, k, 'Plastic', seg=6)
    m.torus(.110, .011, 'ee7a1c', 'Cloth', pos=(0, .168, .045), rs=6, scale=(1.08, 1, 1.04))
    bead(m, .015, GOLD, 'Metal', pos=(0, .145, .168))
    m.tube([(0, .14, -.15), (.02, .12, -.20), (.0, .20, -.25), (-.03, .30, -.22), (.0, .34, -.17)], .012, k, 'Cloth', curve=4, seg=8)


def spider(m):
    k, p = '24201e', '7a3ac0'
    fn = lambda c, _: col(p) if math.sin(c.y * 120) > .3 else col(k)
    for s_ in (-1, 1):
        for i, z in enumerate((.075, .025, -.030, -.085)):
            spread = (i - 1.5) * .55
            root = V(s_ * .120, .150, z)
            knee = V(s_ * .225, .235, z + spread * .060)
            foot = V(s_ * .270, .012, z + spread * .135)
            m.tube([root, knee, knee + (foot - knee) * .5 + V(s_ * .012, 0, 0), foot], .010, k, 'Cloth', curve=3, seg=6, exact=True, colorfn=fn)
            bead(m, .012, k, 'Cloth', pos=foot)
    front_wrap(m, k, .060, .175, arc=200)
    m.prism([(0, .03), (.012, .012), (.025, .010), (.010, -.01), (0, -.03), (-.010, -.01), (-.025, .010), (-.012, .012)], .006, 'e8402a', 'Plastic', pos=(0, .11, .190))
    m.tube([V(-.10, .262, .085), V(-.06, .292, .150), V(0, .300, .168), V(.06, .292, .150), V(.10, .262, .085)], .008, k, 'Plastic', curve=3, seg=6)
    for i, (x, y) in enumerate(((-.040, .292), (.040, .292), (-.018, .306), (.018, .306))):
        bead(m, .011 if i < 2 else .008, 'e8202a', 'Glass', pos=(x, y, .166 - abs(x) * .3), scale=(1, 1, .7))


def neep_lantern(m):
    scarf(m, mat=TARTAN_RED)
    q = hold(.06, .015)
    m.beam(q + V(-.035, .135, -.06), q + V(.0, .085, 0), .005, '8a5a32', 'Wood', seg=6)
    m.tube([q + V(-.042, .020, 0), q + V(-.030, .070, 0), q + V(0, .088, 0), q + V(.030, .070, 0), q + V(.042, .020, 0)], .0035, 'c9a46a', 'Cloth', curve=3, seg=6)
    fn = lambda c, _: col('9a4a8a') if c.y > q.y + .018 else col('f0e2bc')
    bead(m, .052, 'f0e2bc', 'Plastic', pos=q, scale=(1, .9, 1), colorfn=fn, seg=14, rings=7)
    m.cyl(.008, .030, 'e6d4a8', 'Plastic', pos=q + V(0, -.058, 0), r2=.001, seg=6)
    for i in range(3):
        bead(m, .009, '5aa03a', 'Cloth', pos=q + V((i - 1) * .010, .056, -.004), scale=(.6, 2.2, .5), rot=(0, 0, (i - 1) * 30))
    carved_face(m, q + V(0, -.004, .046), .72, glow='ff8a1a', tilt=-4)


TYPES = [
    T('Witch', 'red', witch),
    T('Ghost', 'black', ghost),
    T('Vampire', 'white', vampire),
    T('Pumpkin', 'black', pumpkin),
    T('Mummy', 'brindle', mummy),
    T('Skeleton', 'dun', skeleton),
    T('Frankencoo', 'moss', frankencoo),
    T('Bat', 'silver', bat),
    T('Guiser', 'ginger', guiser),
    T('Black Cat', 'white', black_cat),
    T('Spider', 'dun', spider),
    T('Neep Lantern', 'ginger', neep_lantern, price=2),
]
