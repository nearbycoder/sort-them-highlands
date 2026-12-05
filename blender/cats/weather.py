from wardrobe import *
from catalogue import T
from folklore import onesie, on_hood, HC, HR, star, RAINBOW

CATEGORY = 'Weather'
YEL, ORA = 'f6c83a', 'f2903a'


def cloud(m, centre, color='f8f8f6', size=1.0, tris=700, flat=1.0):
    """A puffy cartoon cloud melted from a handful of balls."""
    c = V(centre)
    k = size
    shapes = [('ball', c + V(0, .018 * k, 0), .052 * k, (1, flat, 1)),
              ('ball', c + V(.055 * k, 0, .006 * k), .040 * k, (1, flat, 1)),
              ('ball', c + V(-.055 * k, .002 * k, 0), .042 * k, (1, flat, 1)),
              ('ball', c + V(.026 * k, .030 * k, -.030 * k), .040 * k, (1, flat, 1)),
              ('ball', c + V(-.030 * k, .024 * k, .030 * k), .038 * k, (1, flat, 1)),
              ('ball', c + V(0, -.010 * k, .040 * k), .036 * k, (1, flat * .8, 1)),
              ('ball', c + V(0, -.010 * k, -.040 * k), .036 * k, (1, flat * .8, 1))]
    m.blend(shapes, color, 'Cloth', voxel=.006 * k, tris=tris)


def drop(m, p, r=.010, color='5ab4ea'):
    m.ball(r, color, 'Plastic', pos=p, scale=(1, 1.1, 1))
    m.cyl(r * .9, r * 1.4, color, 'Plastic', pos=p + V(0, r * 1.05, 0), r2=.0005, seg=12)


def bolt(m, p, size=1.0, color='f6d02a', rot=(0, 0, 0), mat='Plastic'):
    k = size
    out = [(-.008, .060), (.026, .060), (.010, .020), (.028, .020), (-.014, -.060), (-.002, -.004), (-.020, -.004)]
    m.prism([(x * k, y * k) for x, y in out], .010 * k, color, mat, pos=p, rot=rot, bevel=.002)


def boots(m, color, h=.050, bx=1.0, bz=1.0):
    for x in (-1, 1):
        for z in (-1, 1):
            p = V(x * .068 * bx, 0, z * .070 * bz - .012)
            m.cyl(.036, h, color, 'Plastic', pos=p + V(0, h / 2, 0), seg=14, bevel=.004)
            m.cyl(.038, .008, color, 'Plastic', pos=p + V(0, h, 0), seg=14)


def snowflake(m, p, r, color='e8f6ff', rot=(0, 0, 0), mat='Plastic', simple=False):
    from mathutils import Euler
    if simple:
        m.prism(star_outline(r, 6, .35), r * .25, color, mat, pos=p, rot=rot, bevel=.001)
        return
    R = Euler([math.radians(a) for a in rot], 'YXZ').to_matrix()
    q = V(p)
    for i in range(6):
        a = i / 6 * math.tau
        d = V(math.sin(a), math.cos(a), 0)
        tip = q + R @ (d * r)
        m.beam(q, tip, r * .10, color, mat, seg=6)
        for t, L in ((.6, .36),):
            b = q + R @ (d * r * t)
            for s in (-1, 1):
                e = V(math.sin(a + s * .8), math.cos(a + s * .8), 0)
                m.beam(b, b + R @ (e * r * L), r * .08, color, mat, seg=6)
    m.ball(r * .14, color, mat, pos=q)


# ---- types --------------------------------------------------------------------------------------------
def sunny(m):
    onesie(m, YEL, ORA)
    a = math.radians(46)
    d = V(0, math.cos(math.radians(84)), math.sin(math.radians(84)))
    c = HC + d * HR * math.cos(a) + V(0, 0, -.012)
    n = 14
    for i in range(n):
        ang = i / n * 360
        L = .050 if i % 2 == 0 else .034
        r0 = .112
        m.prism([(-.020, r0), (.020, r0), (0, r0 + L)], .012, ORA if i % 2 == 0 else 'f8dc5a', 'Cloth', pos=c, rot=(-6, 0, ang), bevel=.002)
    sunglasses(m, '24201e', '2a2430')
    blush(m, 'f28a6a')
    # a wee ice cream for the heat
    p = held(1, .07, .02)
    m.cyl(.018, .050, 'e0b070', 'Paint', pos=p + V(0, -.020, 0), r2=.003, seg=12, rot=(180, 0, 0))
    m.ball(.022, 'f8c8d8', 'Plastic', pos=p + V(0, .012, 0))


def rainy(m):
    # sou'wester with a brim that slopes down at the back
    p = CROWN + V(0, -.010, -.006)
    m.lathe([(0, .060), (.040, .058), (.062, .040), (.068, .012), (.070, 0), (0, 0)], YEL, 'Plastic', pos=p, rot=(-8, 0, 0))
    m.lathe([(.060, .006), (.100, -.006), (.118, -.020), (.120, -.026), (.100, -.014), (.060, -.004)], YEL, 'Plastic', pos=p + V(0, 0, -.014),
            rot=(-14, 0, 0), scale=(1, 1, 1.08))
    front_wrap(m, YEL, .050, .175, arc=170)
    for i in range(3):
        m.ball(.009, '2f5e86', 'Plastic', pos=V(0, .070 + i * .035, .172), scale=(1, 1, .5))
    boots(m, 'c8402a')
    # big umbrella over the head
    top = V(.040, .470, .060)
    stick(m, held(1, .06, -.020), top, .005, '2a2a2a', 'Metal')
    h = held(1, .06, -.020)
    m.tube([h, h + V(0, -.020, .002), h + V(-.012, -.032, .004), h + V(-.024, -.022, .004)], .006, '7a4a2a', 'Wood', seg=8, curve=3)
    um = lambda c, b: col('2f6ab0') if math.sin(math.atan2(c.x, c.z) * 4) > 0 else col('f4f0e6')
    m.lathe([(0, .060), (.080, .042), (.150, 0), (.158, -.010), (.150, -.006), (.080, .036), (0, .052)], '2f6ab0', 'Cloth', pos=top + V(0, -.060, 0),
            rot=(-6, 0, -8), seg=24, colorfn=um, smooth=False, exact=True)
    m.ball(.008, '2a2a2a', 'Metal', pos=top + V(0, .004, 0))
    for p_ in (V(-.150, .360, .120), V(.180, .300, -.040), V(-.080, .260, .200), V(.200, .200, .140)):
        drop(m, p_, .009)


def cloudy(m):
    c = CROWN + V(0, .028, -.010)
    cloud(m, c, 'fbfbf8', 1.25, tris=800)
    for sx in (-1, 1):
        m.ball(.008, '17110f', 'Plastic', pos=c + V(sx * .022, .022, .086), scale=(1, 1.2, .6))
        m.ball(.008, 'f6a8b8', 'Skin', pos=c + V(sx * .040, .006, .080), scale=(1.3, .7, .4))
    m.tube([c + V(-.012, .004, .088), c + V(0, -.004, .090), c + V(.012, .004, .088)], .0028, '17110f', 'Plastic', seg=6, curve=3)
    # a cloud scarf round the neck
    for i in range(7):
        a = (i / 6 - .5) * 2.8
        m.ball(.029, 'f4f4f0', 'Cloth', pos=V(math.sin(a) * .118, .160 + .006 * (i % 2), math.cos(a) * .110 + .040))
    blush(m, 'f6a8b8')


def snowy(m):
    # fluffy earmuffs and a giant snowflake on a springy band
    m.torus(.105, .006, 'e8f6ff', 'Plastic', pos=V(0, .292, .080), rot=(0, 0, 90), arc=.5, rs=6, scale=(1, 1, .9))
    for s in (-1, 1):
        m.ball(.036, 'fbfbfb', 'Fur', pos=V(s * .118, .232, .090), scale=(.75, 1, 1))
        m.ball(.020, '7ab8e6', 'Cloth', pos=V(s * .132, .232, .090), scale=(.6, 1, 1))
    m.beam(CROWN + V(0, -.010, -.010), CROWN + V(0, .040, .000), .005, 'e8f6ff', 'Plastic', seg=6)
    snowflake(m, CROWN + V(0, .110, .004), .070, 'cfeaff', rot=(-8, 0, 0))
    # snowflakes drifting down and a snowball to throw
    for p, r, a in ((V(-.150, .330, .120), .022, 20), (V(.170, .240, .150), .018, -15), (V(-.170, .180, -.040), .016, 30)):
        snowflake(m, p, r * 1.2, 'ffffff', rot=(a, 30, 0), simple=True)
    m.ball(.032, 'fbfbfb', 'Plastic', pos=held(1, .07, .010), colorfn=spots('fbfbfb', 'dfe8f0', 80, .35))
    scarf(m, '7ab8e6', 'f4f0e6')


def stormy(m):
    cloud(m, CROWN + V(0, .026, -.010), '585e6a', 1.2, tris=800)
    for p, s_, r in ((V(.085, .262, .120), 1.3, (0, 30, -12)), (V(-.090, .262, .060), 1.1, (0, -30, 14))):
        bolt(m, p, s_, 'f6d02a', r, 'Emit')
    bolt(m, held(1, .07, .050), 1.8, 'f6d02a', (0, 40, -20), 'Emit')
    for p_ in (V(-.030, .250, .190), V(.030, .232, .195), V(.110, .210, .020), V(-.110, .230, -.020)):
        drop(m, p_, .008, '6ac0f2')
    for p_ in (V(-.150, .300, .100), V(.160, .330, .020), V(-.120, .200, .170)):
        drop(m, p_, .009, '6ac0f2')


def windy(m):
    # scarf streaming out behind in the gale
    R, W = 'c43a3a', 'f4f0e6'
    fn = stripes(R, W, 'z', 70)
    m.torus(.108, .022, R, 'Cloth', pos=V(0, .150, .045), rs=10, scale=(1.10, .8, 1.04), colorfn=stripes(R, W, 'x', 90))
    for k, (dy, dx) in enumerate(((.012, .000), (-.020, .030))):
        pts = [V(.100 + dx * .2, .160 + dy, .040), V(.150 + dx, .175 + dy, -.050), V(.180 + dx, .150 + dy, -.150), V(.215 + dx, .180 + dy, -.240), V(.240 + dx, .160 + dy, -.300)]
        m.tube(pts, [.018, .017, .016, .015, .014], R, 'Cloth', seg=10, curve=3, flat=.3, colorfn=fn)
    # kite flying high on a string
    k = V(-.120, .500, -.140)
    vs = [k + V(0, .075, 0), k + V(.050, .010, .010), k + V(0, -.065, .020), k + V(-.050, .010, .010)]
    for i, c in enumerate(('f2c83a', '3a8ae0', 'f2c83a', '3a8ae0')):
        tri = [k + V(0, 0, .012), vs[i], vs[(i + 1) % 4]]
        m.poly(tri, [(0, 1, 2)], c, 'Cloth', recalc=False, smooth=False)
        m.poly(tri, [(0, 2, 1)], c, 'Cloth', recalc=False, smooth=False)
    m.beam(vs[0], vs[2], .003, '8a5a32', 'Wood', seg=4)
    m.beam(vs[1], vs[3], .003, '8a5a32', 'Wood', seg=4)
    h = held(1, .04)
    m.tube([h, h + V(-.060, .150, -.080), vs[2]], .0015, 'f4f0e6', 'Cloth', seg=4, curve=4)
    m.tube([vs[2], vs[2] + V(.020, -.050, -.010), vs[2] + V(-.010, -.100, -.020), vs[2] + V(.020, -.140, -.030)], .0015, 'f4f0e6', 'Cloth', seg=4, curve=3)
    for i, t in enumerate((.3, .6, .9)):
        q = vs[2] + V(.010 * (1 if i % 2 else -1), -.140 * t, -.030 * t)
        for s in (-1, 1):
            m.prism([(0, 0), (.014 * s, .008), (.014 * s, -.008)], .004, ('e8483a', '5cbf5a', 'f29a3a')[i], 'Cloth', pos=q, rot=(0, 20, 0))
    # leaves whirling past
    for p, c, r in ((V(-.160, .280, .140), 'e8903a', 30), (V(.180, .330, .060), 'c8a03a', -40), (V(-.180, .160, -.060), '9ab83a', 60)):
        m.ball(.016, c, 'Cloth', pos=p, scale=(1.4, .25, .8), rot=(r, r, 20))


def rainbow(m):
    c = V(0, .205, .020)
    for i, colr in enumerate(RAINBOW):
        R = .225 - i * .016
        m.torus(R, .009, colr, 'Plastic', pos=c, rot=(-90, 0, 0), arc=.5, seg=16, rs=6, scale=(1, 1, 1), flat=.7)
    for s in (-1, 1):
        cloud(m, c + V(s * .185, .000, .004), 'fbfbf8', .62, tris=360)
    blush(m)


def tornado(m):
    base = CROWN + V(0, -.006, -.004)
    path = [base, base + V(.010, .045, -.004), base + V(-.012, .095, -.010), base + V(.018, .150, -.018), base + V(.005, .200, -.024)]
    rs = [.040, .050, .066, .086, .104]

    def swirl(c, _):
        k = math.sin(math.atan2(c.x, c.z - base.z) * 3 + c.y * 110)
        return mixc(col('b8bcc4'), col('7a808c'), .5 + .5 * k)
    m.tube(path, rs, 'a0a4ac', 'Cloth', seg=16, curve=3, colorfn=swirl)
    m.cyl(.100, .010, '8a909a', 'Cloth', pos=path[-1] + V(0, .004, 0), seg=16)
    # debris caught in the twister
    for i, (a, y) in enumerate(((0.4, .07), (2.3, .13), (4.1, .18), (5.4, .10))):
        p = base + V(math.sin(a) * .13, y, math.cos(a) * .12)
        if i % 2:
            m.box((.032, .008, .012), 'a87148', 'Wood', pos=p, rot=(30 * i, 40 * i, 20), bevel=.002)
        else:
            m.ball(.012, '6aa04a', 'Cloth', pos=p, scale=(1.4, .3, .8), rot=(40, 20 * i, 10))
    m.box((.026, .020, .022), 'e9e1d2', 'Paint', pos=base + V(-.120, .200, .030), rot=(10, 30, -14), bevel=.002)
    m.prism([(-.016, 0), (.016, 0), (0, .014)], .024, 'c8402a', 'Paint', pos=base + V(-.120, .210, .030), rot=(10, 30, -14))


def moonlight(m):
    # starry nightcap flopping over
    N = '2a3a7a'
    cone_hat(m, N, h=.170, r=.070, bend=.75, pos=CROWN + V(0, -.010, -.010))
    m.torus(.068, .012, 'f4f0e6', 'Cloth', pos=CROWN + V(0, -.004, -.010), rs=8)
    m.ball(.022, 'f4f0e6', 'Cloth', pos=CROWN + V(0, .110, -.145))
    for p in (V(-.030, .360, .110), V(.036, .390, .070), V(.000, .430, .010), V(-.040, .420, -.050)):
        star(m, p, .012, 'f6d24a', 'Paint', rot=(-20, 0, 0), depth=.004)
    # hugging a crescent-moon pillow
    pts, rs = [], []
    for i in range(9):
        t = i / 8
        a = math.radians(-120 + 240 * t)
        pts.append(V(.020 + math.cos(a) * .070, .110 + math.sin(a) * .070, .172))
        rs.append(.008 + .030 * math.sin(t * math.pi))
    m.tube(pts, rs, 'f6d86a', 'Cloth', seg=12, curve=2)
    m.ball(.006, '8a6a2a', 'Plastic', pos=V(.090, .132, .200))
    # sleepy closed eyes
    for e in (EYEL, EYER):
        m.tube([e + V(-.013, .004, .012), e + V(0, -.004, .016), e + V(.013, .004, .012)], .0032, '17110f', 'Plastic', seg=6, curve=3)
    m.text('z', .030, 'f4f0e6', pos=V(-.110, .390, .080), rot=(0, 160, 10), depth=.006)
    m.text('z', .022, 'f4f0e6', pos=V(-.140, .440, .060), rot=(0, 160, -10), depth=.005)


def weathervane(m):
    # a weathervane hat: cockerel and arrow over the compass points
    p = CROWN + V(0, -.008, -.006)
    m.cyl(.050, .022, '3a3a3a', 'Metal', pos=p + V(0, .006, 0), r2=.040, seg=16)
    top = p + V(0, .200, 0)
    m.beam(p, top, .005, '3a3a3a', 'Metal', seg=8)
    y = p.y + .060
    for i, L in enumerate('NESW'):
        a = i * math.pi / 2
        d = V(math.sin(a), 0, math.cos(a))
        m.beam(V(p.x, y, p.z), V(p.x, y, p.z) + d * .068, .003, '3a3a3a', 'Metal', seg=6)
        m.text(L, .030, GOLD, pos=V(p.x, y, p.z) + d * .086, rot=(0, math.degrees(a) + 180, 0), depth=.006, mat='Metal')
    m.ball(.010, GOLD, 'Metal', pos=V(p.x, y, p.z))
    # arrow
    ay = top.y - .035
    m.beam(V(-.075, ay, p.z), V(.065, ay, p.z), .004, '3a3a3a', 'Metal', seg=6)
    m.prism([(0, .018), (-.014, -.010), (.014, -.010)], .004, '3a3a3a', 'Metal', pos=V(.080, ay, p.z), rot=(90, 0, -90))
    m.prism([(-.012, .016), (.012, .016), (.012, -.010), (-.012, -.010)], .004, '3a3a3a', 'Metal', pos=V(-.080, ay, p.z), rot=(0, 0, 0))
    # cockerel
    out = [(-.032, 0), (.020, 0), (.028, .012), (.034, .030), (.030, .040), (.038, .046), (.028, .050), (.024, .056), (.014, .044), (.016, .024),
           (-.002, .018), (-.020, .034), (-.026, .056), (-.040, .044), (-.036, .016)]
    m.prism(out, .006, '2a2a2a', 'Metal', pos=V(0, top.y - .022, p.z), rot=(0, 0, 0), bevel=.001)
    m.ball(.008, GOLD, 'Metal', pos=top + V(0, .040, 0))


def forecaster(m):
    front_wrap(m, '2a3a5a', .070, .182, arc=160, lapels='2a3a5a', buttons_=None)
    collar(m, WHITE)
    tie(m, 'e8483a')
    glasses(m, '3a2a22', None, 'square', r=.020)
    # weather map with a sun and a cloud, and a pointer
    b = V(.150, .135, .130)
    rot = (0, -58, 0)
    m.box((.010, .100, .130), '4aa0e0', 'Plastic', pos=b, rot=rot, bevel=.004)
    from mathutils import Euler
    R = Euler([math.radians(a) for a in rot], 'YXZ').to_matrix()
    m.box((.010, .112, .142), 'f4f0e6', 'Plastic', pos=b - R @ V(.004, 0, 0), rot=rot, bevel=.003)
    sun = b + R @ V(.007, .022, .030)
    m.ball(.017, 'f6c83a', 'Plastic', pos=sun, scale=(.4, 1, 1))
    for i in range(8):
        a = i / 8 * math.tau
        m.ball(.005, 'f2903a', 'Plastic', pos=sun + R @ V(0, math.cos(a) * .026, math.sin(a) * .026), scale=(.5, 1, 1))
    cl = b + R @ V(.008, -.020, -.026)
    for o, r in ((V(0, 0, 0), .016), (V(0, -.004, .016), .012), (V(0, -.004, -.016), .012)):
        m.ball(r, 'ffffff', 'Plastic', pos=cl + R @ o, scale=(.4, 1, 1))
    m.beam(V(.070, .080, .170), b + V(.010, .040, .030), .003, '2a2a2a', 'Metal', seg=6)
    m.ball(.006, 'e8483a', 'Plastic', pos=b + V(.010, .040, .030))


def weather_balloon(m):
    # big white sounding balloon on a long string, with a little instrument box
    b = V(.060, .560, .040)
    m.ball(.075, 'f6f4ee', 'Plastic', pos=b, scale=(1, 1.1, 1))
    m.cyl(.010, .016, 'e0ddd4', 'Plastic', pos=b + V(0, -.084, 0), r2=.004, seg=12)
    h = held(1, .06)
    box = V(.110, .380, .090)
    m.tube([b + V(0, -.090, 0), box + V(0, .022, 0)], .0015, 'd8d2c0', 'Cloth', seg=4)
    m.box((.030, .036, .030), 'f28a2a', 'Plastic', pos=box, bevel=.004)
    m.box((.024, .010, .032), 'f4f0e6', 'Plastic', pos=box + V(0, .004, .001), bevel=.002)
    m.tube([box + V(0, -.018, 0), h + V(0, .040, 0), h], .0015, 'd8d2c0', 'Cloth', seg=4, curve=3)
    # a wee anemometer on the cap
    cap(m, 'f28a2a', 'f28a2a', flat=False, button=False)
    p = CROWN + V(0, .050, -.004)
    m.beam(p, p + V(0, .040, 0), .003, '3a3a3a', 'Metal', seg=6)
    for i in range(3):
        a = i / 3 * math.tau
        d = V(math.sin(a), 0, math.cos(a))
        m.beam(p + V(0, .040, 0), p + V(0, .040, 0) + d * .040, .002, '3a3a3a', 'Metal', seg=4)
        m.ball(.010, 'f4f0e6', 'Plastic', pos=p + V(0, .040, 0) + d * .044, scale=(1, 1, .6))


TYPES = [
    T('Sunny', 'ginger', sunny),
    T('Rainy', 'black', rainy),
    T('Cloudy', 'sky', cloudy),
    T('Snowy', 'loch', snowy),
    T('Stormy', 'dun', stormy),
    T('Windy', 'red', windy),
    T('Rainbow', 'brindle', rainbow, price=2),
    T('Tornado', 'silver', tornado, price=2),
    T('Moonlight', 'white', moonlight),
    T('Weathervane', 'ginger', weathervane),
    T('Forecaster', 'red', forecaster),
    T('Weather Balloon', 'brindle', weather_balloon),
]
