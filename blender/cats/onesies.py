from wardrobe import *
from catalogue import T
from mathutils import Matrix

CATEGORY = 'Animal Onesies'


# ---- shared low-poly pieces (Halloween, Winter, Sports, Castle & Crown import these too) -------------
def bead(m, r, color, mat='Cloth', pos=(0, 0, 0), scale=(1, 1, 1), rot=(0, 0, 0), seg=10, rings=5, **kw):
    """A cheap lathed sphere: ~80 tris where m.ball() costs 320-1280."""
    prof = [(r * math.sin(math.pi * i / rings), -r * math.cos(math.pi * i / rings)) for i in range(rings + 1)]
    prof[0], prof[-1] = (0, -r), (0, r)
    return m.lathe(prof, color, mat, pos=pos, rot=rot, scale=scale, seg=seg, exact=True, **kw)


def ears2(m, color, inner='f2b8c0', shape='round', pos=None, size=1.0, gap=.060):
    """Like wardrobe.ears, but built from beads to save triangles."""
    base = V(pos) if pos else CROWN + V(0, -.004, -.004)
    for s in (-1, 1):
        p = base + V(s * gap, 0, 0)
        if shape == 'round':
            bead(m, .030 * size, color, 'Cloth', pos=p + V(0, .018, 0), scale=(1, 1, .5))
            bead(m, .018 * size, inner, 'Cloth', pos=p + V(0, .018, .010), scale=(1, 1, .3), seg=10, rings=4)
        elif shape == 'point':
            ears(m, color, inner, 'point', pos=base, size=size, gap=gap)
            return
        elif shape == 'long':
            bead(m, .022 * size, color, 'Cloth', pos=p + V(s * .006, .060 * size, -.008), scale=(1, 3.0, .55), rot=(-8, 0, s * -8), rings=8)
            bead(m, .014 * size, inner, 'Cloth', pos=p + V(s * .006, .060 * size, .002), scale=(1, 3.0, .3), rot=(-8, 0, s * -8), seg=10)


def hold(fwd=0.0, up=0.0, side=1):
    """Where a prop is held so it sits outside a suit, on the side the shop camera sees."""
    return V(side * .165, .125 + up, .125 + fwd)


# ---- shared onesie pieces -----------------------------------------------------------------------------
HOOD_C = V(0, .238, .078)
HOOD_R = .130
HOOD_S = (1.07, 1.0, 1.02)


def _frame(axis):
    f = V(axis).normalized()
    v = f.cross(V(1, 0, 0)).normalized()
    u = v.cross(f).normalized()
    return f, u, v


def hood_point(az, pol, r=1.0, axis=(0, -.14, 1)):
    """A point on the hood surface: pol is degrees from the face direction, az degrees round it (0 = right, 90 = up)."""
    f, u, v = _frame(axis)
    a, t = math.radians(pol), math.radians(az)
    d = f * math.cos(a) + (u * math.cos(t) + v * math.sin(t)) * math.sin(a)
    q = d * HOOD_R * r
    return HOOD_C + V(q.x * HOOD_S[0], q.y * HOOD_S[1], q.z * HOOD_S[2])


def open_hood(m, color, trim=None, open_deg=58, axis=(0, -.14, 1), colorfn=None, seg=20, rings=8, trim_r=.014, mat='Cloth'):
    """A hood that leaves the whole face (eyes, fringe, muzzle) showing through a round opening, with a soft trim."""
    f, u, v = _frame(axis)
    a0 = math.radians(open_deg)
    verts, faces = [], []

    def shell(rad):
        base = len(verts)
        for j in range(rings):
            a = a0 + (math.pi - a0) * j / rings
            for k in range(seg):
                t = 2 * math.pi * k / seg
                d = f * math.cos(a) + (u * math.cos(t) + v * math.sin(t)) * math.sin(a)
                q = d * rad
                verts.append(HOOD_C + V(q.x * HOOD_S[0], q.y * HOOD_S[1], q.z * HOOD_S[2]))
        q = -f * rad
        verts.append(HOOD_C + V(q.x * HOOD_S[0], q.y * HOOD_S[1], q.z * HOOD_S[2]))
        return base

    o = shell(HOOD_R)
    i_ = shell(HOOD_R * .92)
    pole_o, pole_i = o + rings * seg, i_ + rings * seg
    for base, pole, rev in ((o, pole_o, False), (i_, pole_i, True)):
        for j in range(rings - 1):
            for k in range(seg):
                a, b = base + j * seg + k, base + j * seg + (k + 1) % seg
                fc = (a, b, b + seg, a + seg)
                faces.append(fc[::-1] if rev else fc)
        for k in range(seg):
            a, b = base + (rings - 1) * seg + k, base + (rings - 1) * seg + (k + 1) % seg
            fc = (a, b, pole)
            faces.append(fc[::-1] if rev else fc)
    for k in range(seg):
        a, b = o + k, o + (k + 1) % seg
        faces.append((a, i_ + k, i_ + (k + 1) % seg, b))
    m.poly(verts, faces, color, mat, recalc=True, colorfn=colorfn, uvs=12)
    if trim:
        ring = [hood_point(az, open_deg, 1.0, axis) for az in range(0, 360, 360 // seg)]
        m.tube(ring, trim_r, trim, 'Cloth', closed=True, seg=6, exact=True)


def hood_ears(m, color, inner, shape, size=1.0, gap=.072, up=0.0, back=0.0):
    ears2(m, color, inner, shape, pos=V(0, .348 + up, .060 - back), size=size, gap=gap)


def suit(m, color, belly=None, arc=210, colorfn=None, y0=.030, y1=.172):
    """Onesie body: a wide front panel plus a lighter tummy patch."""
    front_wrap(m, color, y0, y1, arc=arc, colorfn=colorfn, r=.152)
    if belly:
        bead(m, .060, belly, 'Cloth', pos=V(0, .095, .168), scale=(1.0, 1.15, .32))


def paws(m, color, pad=None):
    """Onesie feet: soft cuffs over the hooves."""
    for x in (-1, 1):
        for z in (-1, 1):
            p = V(x * .068, .030, z * .070 - .012)
            m.cyl(.037, .030, color, 'Cloth', pos=p, r2=.035, seg=8)
            if pad and z > 0:
                bead(m, .012, pad, 'Cloth', pos=p + V(0, -.004, .034), scale=(1.2, .9, .4))


def bushy_tail(m, pts, rs, color, tip=None, tipfrac=.75):
    fn = None
    if tip:
        y0, y1 = pts[0][1], max(p[1] for p in pts)
        c1, c2 = col(color), col(tip)
        P = [V(p) for p in pts]
        end = P[-1]
        L = (end - P[0]).length

        def fn(c, _):
            return c2 if (V(c) - end).length < L * (1 - tipfrac) else c1
    m.tube(pts, rs, color, 'Cloth', curve=4, seg=12, colorfn=fn)
    bead(m, rs[-1], tip or color, 'Cloth', pos=pts[-1])


def feather_wings(m, color, size=1.0):
    for s in (-1, 1):
        base = V(s * .060, .190, -.110)
        for i in range(4):
            a = i * 14 - 10
            L = (.11 - i * .016) * size
            bead(m, .030 * size, color, 'Cloth', pos=base + V(s * (.030 + L * .45), .030 - i * .022, -.020), scale=(L / .030 * .55, .45, .25), rot=(0, s * 25, s * a))


# ---- held props ---------------------------------------------------------------------------------------
def carrot(m, p, ang=(0, 0, -30), L=.10):
    m.cyl(.020, L, 'f08a2a', 'Paint', pos=p, r2=.004, rot=ang, seg=10)
    q = V(p) + (Matrix.Rotation(math.radians(ang[2]), 3, 'Z') @ V(0, L / 2 + .012, 0))
    for i in range(3):
        bead(m, .010, '5aa03a', 'Cloth', pos=q + V((i - 1) * .008, .006, 0), scale=(.5, 1.8, .5), rot=(0, 0, (i - 1) * 25 + ang[2]))


# ---- types ---------------------------------------------------------------------------------------------
def fox(m):
    o, w = 'e2762a', 'f6eee2'
    open_hood(m, o, w)
    hood_ears(m, o, '3a2a22', 'point', size=1.25)
    suit(m, o, w)
    paws(m, '3a2a22')
    bushy_tail(m, [(0, .10, -.15), (.03, .14, -.23), (.06, .22, -.25), (.07, .27, -.20)], [.030, .045, .042, .028], o, w, .7)


def bunny(m):
    w, p = 'f4efe9', 'f2a8bc'
    open_hood(m, w, p)
    hood_ears(m, w, p, 'long', size=1.35, gap=.050)
    suit(m, w, 'fffdfa')
    paws(m, w, p)
    bead(m, .036, 'ffffff', 'Cloth', pos=(0, .13, -.165))
    carrot(m, hold(.06, .02), (20, 0, -25))


def bear(m):
    b, t = '8a5634', 'd9b07a'
    open_hood(m, b, t)
    hood_ears(m, b, t, 'round', size=1.2, gap=.078)
    suit(m, b, t)
    paws(m, b, t)
    p = hold(.07, -.01)
    m.lathe([(0, 0), (.036, 0), (.044, .030), (.040, .058), (.030, .066), (.034, .074), (0, .074)], 'e0a23a', 'Plastic', pos=p + V(0, -.04, 0), seg=16)
    m.cyl(.036, .016, 'f4e2b8', 'Cloth', pos=p + V(0, .034, 0), bevel=.004, seg=16)
    bead(m, .010, 'f0b232', 'Plastic', pos=p + V(.012, .022, .030), scale=(1, 1.8, 1))


def frog(m):
    g, y = '5aa83a', 'd8ec8a'
    open_hood(m, g, y)
    for s in (-1, 1):
        e = V(s * .052, .360, .110)
        bead(m, .032, g, 'Cloth', pos=e)
        bead(m, .024, 'ffffff', 'Plastic', pos=e + V(0, .004, .016), scale=(1, 1, .7))
        bead(m, .013, '17110f', 'Plastic', pos=e + V(0, .004, .032), scale=(1, 1, .5))
    suit(m, g, y)
    paws(m, g, y)
    bead(m, .026, g, 'Cloth', pos=(.13, .08, .10), scale=(1, .4, 1.4))


def panda(m):
    w, k = 'f4f1ea', '24201e'
    open_hood(m, w, 'e2ded6')
    hood_ears(m, k, '3a3330', 'round', size=1.25, gap=.080)
    for s in (-1, 1):
        bead(m, .028, k, 'Cloth', pos=hood_point(90 + s * -42, 70, 1.0), scale=(1.0, 1.4, .5), rot=(0, 0, s * -35))
    suit(m, w, None, colorfn=lambda c, _: col(k) if c.y > .135 else col(w))
    paws(m, k)
    p = hold(.04, .0)
    for i in range(3):
        a, b = p + V(i * .010, -.08 + i * .03, .02), p + V(.03 + i * .012, .16, .04)
        m.beam(a, b, .008, '7ab84a', 'Paint', seg=8)
        bead(m, .010, '5a9a3a', 'Cloth', pos=b, scale=(.5, 1.8, .4), rot=(0, 0, -30))


def lion(m):
    g, mane = 'e8b043', 'b8642a'
    open_hood(m, g, mane, trim_r=.018)
    for i in range(14):
        az = i / 14 * 360
        bead(m, .028, mane if i % 2 else 'a8541e', 'Fur', pos=hood_point(az, 66, 1.05), scale=(1, 1, .7))
    hood_ears(m, g, 'f6e2b0', 'round', size=1.0, gap=.068, up=.004)
    suit(m, g, 'f6e2b0')
    paws(m, g)
    m.tube([(0, .12, -.15), (.03, .10, -.21), (.06, .14, -.25), (.07, .19, -.25)], .009, g, 'Cloth', curve=4)
    bead(m, .026, mane, 'Fur', pos=(.07, .20, -.25), scale=(1, 1.3, 1))


def _tiger_fn(base, dark):
    a, b = col(base), col(dark)

    def fn(c, _):
        t = math.sin(c.x * 80 + math.sin(c.y * 45 + c.z * 20) * 1.6)
        return b if t > .62 else a
    return fn


def tiger(m):
    o, k, w = 'ec8a2a', '24201e', 'f6eee2'
    open_hood(m, o, w, colorfn=_tiger_fn(o, k))
    hood_ears(m, o, w, 'round', size=1.0, gap=.076)
    suit(m, o, w, colorfn=_tiger_fn(o, k))
    paws(m, o)
    m.tube([(0, .12, -.15), (.02, .13, -.22), (.0, .20, -.26), (-.04, .26, -.24)], .013, o, 'Cloth', curve=4,
           colorfn=stripes(o, k, 'y', 90))


def owl(m):
    b, c_ = '8a6a4a', 'f0dcb8'
    open_hood(m, b, c_, colorfn=spots(b, '6e5236', 70, .25))
    hood_ears(m, b, c_, 'point', size=.9, gap=.060, up=.004)
    for s in (-1, 1):
        e = hood_point(90 + s * -32, 50, 1.0)
        m.cyl(.030, .010, 'f2c23a', 'Cloth', pos=e + V(0, .010, .002), rot=(70, 0, 0), seg=16)
        m.cyl(.018, .012, '24201e', 'Plastic', pos=e + V(0, .012, .006), rot=(70, 0, 0), seg=12)
        bead(m, .005, 'ffffff', 'Plastic', pos=e + V(.006, .022, .010))
    m.cyl(.014, .030, 'e8902a', 'Paint', pos=hood_point(90, 44, 1.04) + V(0, -.004, .006), r2=.002, rot=(160, 0, 0), seg=8)
    suit(m, c_, None, colorfn=spots(c_, 'c8a880', 90, .35))
    feather_wings(m, b, .9)
    paws(m, 'e8902a')


def sheep(m):
    w, k = 'f6f0e2', '2a2422'
    open_hood(m, w, w, trim_r=.020)
    for i in range(16):
        az = i / 16 * 360
        bead(m, .030, w, 'Fur', pos=hood_point(az, 82 + (i % 3) * 14, 1.0))
    for i in range(6):
        bead(m, .034, w, 'Fur', pos=hood_point(i * 60 + 30, 135, 1.0))
    for s in (-1, 1):
        bead(m, .028, k, 'Cloth', pos=V(s * .136, .262, .072), scale=(.6, 1.7, .9), rot=(0, 0, s * 35))
    for i in range(9):
        a = math.radians((i - 4) * 22)
        bead(m, .036, w, 'Fur', pos=(math.sin(a) * .150, .08 + (i % 2) * .05, math.cos(a) * .155 + .004))
    paws(m, k)


def puppy(m):
    w, b = 'f2e4cc', '8a5a34'
    open_hood(m, w, b, colorfn=spots(w, b, 26, .32))
    for s in (-1, 1):
        bead(m, .034, b, 'Cloth', pos=V(s * .150, .270, .060), scale=(.45, 1.7, .95), rot=(0, 0, s * 12))
    suit(m, w, None, colorfn=spots(w, b, 30, .38))
    m.torus(.112, .010, 'c23a3a', 'Cloth', pos=(0, .172, .048), rs=8, scale=(1.08, 1, 1.04))
    m.cyl(.014, .004, GOLD, 'Metal', pos=(0, .150, .172), rot=(80, 0, 0), seg=12)
    paws(m, w, b)
    p = hold(.07, .0)
    m.beam(p + V(-.03, -.02, 0), p + V(.03, .03, 0), .010, WHITE, 'Paint', seg=8)
    for q in (p + V(-.03, -.02, 0), p + V(.03, .03, 0)):
        for d in (V(.008, -.008, 0), V(-.008, .008, 0)):
            bead(m, .012, WHITE, 'Paint', pos=q + d)
    m.tube([(0, .13, -.15), (0, .17, -.18), (.01, .21, -.17)], [.012, .010, .008], w, 'Cloth', curve=3)


def red_squirrel(m):
    r, c_ = 'b8502a', 'f2dcc0'
    open_hood(m, r, c_)
    hood_ears(m, r, c_, 'point', size=1.15, gap=.064)
    for s in (-1, 1):
        bead(m, .010, 'd4703a', 'Fur', pos=V(s * .066, .418, .056), scale=(.6, 2.0, .6), rot=(0, 0, s * -15))
    suit(m, r, c_)
    paws(m, r)
    bushy_tail(m, [(0, .09, -.15), (0, .12, -.24), (0, .22, -.28), (0, .32, -.24), (0, .36, -.16)], [.032, .052, .062, .055, .036], r)
    p = hold(.07, .0)
    bead(m, .032, 'b8843a', 'Wood', pos=p, scale=(1, 1.15, 1))
    bead(m, .035, '6a4426', 'Wood', pos=p + V(0, .026, 0), scale=(1, .55, 1))
    m.cyl(.004, .018, '4a2e1a', 'Wood', pos=p + V(0, .048, 0), seg=6)


def hedgehog(m):
    b, c_ = '7a5638', 'f0dcb8'
    open_hood(m, b, c_, trim_r=.018)
    hood_ears(m, c_, 'e0b898', 'round', size=.7, gap=.090, up=-.012, back=-.020)
    rng = random.Random(3)
    for j, pol in enumerate((78, 98, 118, 140, 162)):
        n = 11 - j
        for i in range(n):
            az = 30 + (i + (j % 2) * .5) / n * 300 - 150 + 90
            if pol < 100 and -60 < ((az - 270 + 180) % 360) - 180 < 60: continue
            p = hood_point(az, pol, 1.0)
            d = (p - HOOD_C).normalized()
            m.beam(p - d * .01, p + d * .05 + V(0, 0, -.012), .016, '5a3e28', 'Cloth', r2=.002, seg=6)
    for i in range(16):
        a = math.radians(70 + i * 220 / 16 + 70)
        y = .08 + (i % 3) * .035
        p = V(math.sin(a) * .155, y, math.cos(a) * .160 - .02)
        d = V(math.sin(a), .2, math.cos(a)).normalized()
        m.beam(p, p + d * .045, .016, '5a3e28', 'Cloth', r2=.002, seg=6)
    suit(m, c_, None, arc=140)
    paws(m, b)
    p = hold(.07, .0)
    bead(m, .040, 'd8402a', 'Plastic', pos=p, scale=(1, .92, 1), seg=12, rings=6)
    m.cyl(.004, .020, '4a2e1a', 'Wood', pos=p + V(0, .042, 0), seg=6)
    bead(m, .014, '5aa03a', 'Cloth', pos=p + V(.014, .044, 0), scale=(1.4, .4, .8))


TYPES = [
    T('Fox', 'dun', fox),
    T('Bunny', 'brindle', bunny),
    T('Bear', 'white', bear),
    T('Frog', 'ginger', frog),
    T('Panda', 'black', panda, price=2),
    T('Lion', 'red', lion),
    T('Tiger', 'white', tiger),
    T('Owl', 'silver', owl),
    T('Sheep', 'black', sheep),
    T('Puppy', 'red', puppy),
    T('Red Squirrel', 'dun', red_squirrel, price=2),
    T('Hedgehog', 'ginger', hedgehog),
]
