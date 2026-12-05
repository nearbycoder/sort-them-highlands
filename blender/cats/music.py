from wardrobe import *
from catalogue import T

CATEGORY = 'Music'
BRASS, BRASSD, SPRUCE, MAPLE, EBONY = 'e8b33a', 'b8862a', 'd9a05a', 'a8562a', '2b201a'


# ---- instruments -----------------------------------------------------------------------------------
def frame(origin, x, y):
    """A little local frame: returns a function mapping local (a, b, c) to world, with axes x, y and z = x cross y."""
    o, X, Y = V(origin), V(x).normalized(), V(y).normalized()
    Z = X.cross(Y).normalized()
    Y = Z.cross(X).normalized()
    return lambda a, b, c=0.0: o + X * a + Y * b + Z * c


def euler_from(x, y):
    X, Y = V(x).normalized(), V(y).normalized()
    Z = X.cross(Y).normalized()
    Y = Z.cross(X).normalized()
    from mathutils import Matrix
    M = Matrix((X, Y, Z)).transposed()
    e = M.to_euler('YXZ')
    return tuple(math.degrees(a) for a in e)


def fiddle_body(m, f, rot, L=.120, color=MAPLE):
    """Violin-family body lying in the frame's x/y plane, neck along +y."""
    m.ball(.034 * L / .12, color, 'Wood', pos=f(0, -.028 * L / .12), scale=(1.2, 1.0, .32), rot=rot)
    m.ball(.028 * L / .12, color, 'Wood', pos=f(0, .022 * L / .12), scale=(1.15, 1.0, .32), rot=rot)
    m.ball(.020 * L / .12, color, 'Wood', pos=f(0, -.002), scale=(1.0, 1.2, .30), rot=rot)


def guitar_body(m, f, rot, color, k=1.0):
    m.ball(.060 * k, color, 'Plastic', pos=f(0, -.030 * k), scale=(1.1, 1.0, .30), rot=rot)
    m.ball(.046 * k, color, 'Plastic', pos=f(0, .040 * k), scale=(1.05, 1.0, .30), rot=rot)


# ---- types -----------------------------------------------------------------------------------------
def fiddler(m):
    # fiddle tucked under the chin on the left, bow across it
    o = V(-.150, .165, .175)
    xa, ya = V(.15, .30, .9), V(.95, .30, -.1)
    f = frame(o, xa, ya)
    rot = euler_from(xa, ya)
    fiddle_body(m, f, rot, L=.180, color='c8642a')
    m.beam(f(0, .070), f(0, .190), .008, EBONY, 'Wood', seg=6)
    m.ball(.014, 'c8642a', 'Wood', pos=f(0, .198), scale=(1, 1.3, .8), rot=rot)
    m.box((.012, .004, .012), EBONY, 'Wood', pos=f(0, -.012, .012), rot=rot, bevel=.002)
    for s in (-1, 1):
        m.box((.003, .020, .002), EBONY, 'Paint', pos=f(s * .016, -.020, .011), rot=rot, bevel=0)
    a, b = V(.060, .080, .230), V(-.230, .300, .190)
    m.beam(a, b, .004, '6b4a2a', 'Wood', seg=6)
    m.beam(a + V(0, -.008, 0), b + V(0, -.008, 0), .002, 'f4eedc', 'Paint', seg=4)
    m.box((.014, .018, .010), EBONY, 'Wood', pos=a + V(.004, -.010, 0), bevel=.003)
    front_wrap(m, '2f5a3a', .080, .176, arc=160, buttons_=GOLD)
    bowtie(m, 'c23a3a')


def accordion(m):
    c = V(0, .110, .205)
    stripes_ = lambda q, _: col('f6f2ea') if math.sin(q.x * 260) > .2 else col('c23a3a')
    m.box((.110, .110, .060), 'c23a3a', 'Paint', pos=c, bevel=.004, colorfn=stripes_)
    for s in (-1, 1):
        m.box((.050, .124, .074), 'c23a3a', 'Plastic', pos=c + V(s * .078, 0, 0), bevel=.010, seg=2)
        m.box((.044, .118, .006), '2b2b33', 'Plastic', pos=c + V(s * .078, 0, .038), bevel=.002)
    for i in range(6):
        m.box((.034, .014, .006), WHITE, 'Plastic', pos=c + V(.078, -.045 + i * .018, .044), bevel=.002)
    for i in range(3):
        for j in range(3):
            m.cyl(.005, .006, 'f6f2ea', 'Plastic', pos=c + V(-.090 + i * .012, -.020 + j * .020, .044), rot=(90, 0, 0), seg=8)
    m.box((.110, .008, .062), GOLD, 'Metal', pos=c + V(0, .060, 0), bevel=.002)
    for s in (-1, 1):
        m.tube([c + V(s * .078, .060, -.030), V(s * .080, .200, .090), V(s * .070, .220, .020)], .006, '2b201a', 'Cloth', curve=2, seg=6, flat=.5)
    beret(m, '1d2f52')
    scarf(m, 'c23a3a', tail=False, y=.155)


def tuba(m):
    """Huge brass tuba: bell up over the left shoulder, coils in front."""
    bell = V(-.120, .330, -.010)
    m.lathe([(.020, -.120), (.024, -.060), (.034, -.010), (.052, .030), (.082, .056), (.096, .062), (.090, .064), (.078, .058), (.050, .036), (0, .036)],
            BRASS, 'Metal', pos=bell, rot=(-10, 0, 14), seg=24)
    m.tube([bell + V(.024, -.130, .010), V(-.070, .130, .120), V(.020, .070, .180), V(.090, .100, .160), V(.080, .170, .120), V(-.010, .190, .140)],
           .018, BRASS, 'Metal', curve=4, seg=12)
    m.torus(.050, .014, BRASS, 'Metal', pos=V(.010, .120, .175), rot=(90, 0, 0), seg=20, rs=10)
    for i in range(4):
        m.cyl(.010, .044, BRASSD, 'Metal', pos=V(.042 + i * .018, .175, .175), seg=10)
        m.cyl(.012, .006, 'f4eedc', 'Plastic', pos=V(.042 + i * .018, .200, .175), seg=10)
    m.beam(V(-.020, .190, .140), V(-.030, .200, .200), .006, BRASSD, 'Metal', seg=8)
    m.cyl(.011, .016, SILVER, 'Metal', pos=V(-.030, .202, .208), rot=(90, 0, 0), r2=.006, seg=10)
    # marching-band cap
    m.cyl(.058, .055, '1d2f52', 'Cloth', pos=CROWN + V(0, .020, -.004), rot=(-8, 0, 0), r2=.064, seg=16)
    m.ball(.056, '2b2b33', 'Plastic', pos=CROWN + V(0, -.005, .060), scale=(1.0, .12, .7), rot=(-14, 0, 0))
    m.cyl(.059, .012, GOLD, 'Cloth', pos=CROWN + V(0, .008, -.004), rot=(-8, 0, 0), seg=16)


def drummer(m):
    # big bass drum strapped on the front, sticks raised
    c = V(0, .110, .200)
    m.cyl(.105, .070, 'e8402e', 'Plastic', pos=c, rot=(90, 0, 0), seg=28)
    for z in (-.036, .036):
        m.torus(.106, .009, WHITE, 'Plastic', pos=c + V(0, 0, z), rot=(90, 0, 0), seg=28, rs=6)
    m.cyl(.099, .004, 'f6f2ea', 'Plastic', pos=c + V(0, 0, .036), rot=(90, 0, 0), seg=28)
    m.prism(star_outline(.050), .004, 'f2c22e', 'Plastic', pos=c + V(0, 0, .040))
    for i in range(6):
        a = i / 6 * math.tau
        m.beam(c + V(math.sin(a) * .105, math.cos(a) * .105, -.030), c + V(math.sin(a + .5) * .105, math.cos(a + .5) * .105, .030), .003, SILVER, 'Metal', seg=4)
    for s in (-1, 1):
        a = V(s * .110, .170, .160)
        m.beam(a, a + V(s * .050, .150, .020), .005, 'e8d2a0', 'Wood', seg=6)
        m.ball(.008, 'e8d2a0', 'Wood', pos=a + V(s * .052, .156, .021))
    headband(m, '2fa8c8')


def singer(m):
    # a microphone on a stand and a sparkly sequin jacket
    base = V(-.150, 0, .220)
    m.cyl(.040, .008, '2b2b33', 'Metal', pos=base + V(0, .004, 0), seg=16)
    m.beam(base, base + V(0, .200, 0), .005, SILVER, 'Metal', seg=8)
    m.beam(base + V(0, .200, 0), base + V(.070, .215, -.030), .004, SILVER, 'Metal', seg=8)
    mp = base + V(.072, .218, -.032)
    m.cyl(.012, .040, '2b2b33', 'Plastic', pos=mp + V(-.008, -.006, -.004), rot=(70, 0, -60), seg=10)
    m.ball(.020, 'c9ccd2', 'Metal', pos=mp + V(.010, .008, .002), colorfn=lambda q, _: col('8a8f99') if math.sin(q.x * 600) * math.sin(q.y * 600) > .3 else col('dfe3ea'))
    g1, g2, g3 = col('e8b33a'), col('fbe58a'), col('c88a2a')
    front_wrap(m, 'e8b33a', .062, .178, arc=180, lapels='2b2b33',
               colorfn=lambda q, _: [g1, g2, g3][int((noise.noise(Vector((q.x * 120, q.y * 120, q.z * 120))) + 1) * 4) % 3])
    # a big glam bow
    p = CROWN + V(.040, .010, .020)
    for s in (-1, 1):
        m.ball(.032, 'f07ab0', 'Plastic', pos=p + V(s * .030, 0, 0), scale=(1, .65, .45), rot=(0, 0, s * 20))
    m.ball(.014, 'f07ab0', 'Plastic', pos=p)


def dj(m):
    # chunky headphones and a turntable deck in front
    m.torus(.100, .010, '2b2b33', 'Plastic', pos=V(0, .240, .085), rot=(-90, 0, 0), arc=.5, rs=6, seg=16, scale=(1.18, 1, 1))
    for s in (-1, 1):
        m.cyl(.040, .030, '2b2b33', 'Plastic', pos=V(s * .118, .226, .090), rot=(0, 0, 90), seg=16, bevel=.006)
        m.cyl(.030, .006, 'f07ab0', 'Emit', pos=V(s * .135, .226, .090), rot=(0, 0, 90), seg=16)
    c = V(0, .055, .230)
    m.box((.230, .050, .110), '2b2b33', 'Plastic', pos=c, bevel=.008)
    for s in (-1, 1):
        q = c + V(s * .058, .028, 0)
        m.cyl(.042, .006, '1c1c22', 'Plastic', pos=q, seg=20)
        m.cyl(.014, .008, 'f07ab0' if s > 0 else '6af2e0', 'Emit', pos=q + V(0, .003, 0), seg=12)
        m.beam(q + V(s * .040, .010, -.040), q + V(s * .010, .010, .010), .003, SILVER, 'Metal', seg=4)
    for i in range(3):
        m.box((.006, .006, .030), '6af2e0', 'Emit', pos=c + V(-.012 + i * .012, .028, .010), bevel=.001)
    cap(m, 'f07ab0', '2b2b33', flat=False)


def harpist(m):
    """Celtic harp at the side: curved neck, front pillar, soundbox and strings."""
    b = V(-.160, .010, .160)
    top = b + V(.000, .340, -.010)
    m.tube([b + V(.000, .000, .000), b + V(-.030, .170, .015), top], [.017, .015, .013], SPRUCE, 'Wood', curve=3, seg=8)
    sb_top = b + V(.060, .300, -.090)
    m.beam(b + V(.020, .010, -.060), sb_top, .034, MAPLE, 'Wood', r2=.016, seg=8, square=True)
    m.tube([top, top + V(.020, .010, -.030), sb_top + V(0, .020, 0), sb_top + V(.004, -.004, 0)], [.016, .019, .016, .015], SPRUCE, 'Wood', curve=3, seg=8)
    m.ball(.014, BRASS, 'Metal', pos=top + V(0, .010, 0))
    for i in range(7):
        t = (i + 1) / 8
        a = b + V(.020, .010, -.060).lerp(sb_top - b, t) * 1.0
        lower = b + V(.020, .010, -.060) + (sb_top - (b + V(.020, .010, -.060))) * t
        upper = top.lerp(sb_top + V(0, .020, 0), t) + V(0, .010 - .010 * t, 0)
        m.beam(lower + V(-.010, 0, .006), upper + V(0, -.012, 0), .0022, 'f4eedc', 'Paint', seg=4)
    tam_free = CROWN
    m.torus(.080, .012, '2f8a5a', 'Cloth', pos=tam_free + V(0, -.020, 0), rot=(-12, 0, 0), rs=8, seg=20)
    for i in range(5):
        a = (i - 2) / 2
        m.ball(.016, 'f6f2ea' if i % 2 else 'f2c22e', 'Cloth', pos=tam_free + V(a * .055, -.010 - abs(a) * .010, .050 - abs(a) * .03))
    front_wrap(m, '2f8a5a', .062, .176, arc=170, colorfn=lambda q, _: col('2f8a5a') if abs(q.x) > .010 else col(GOLD))


def trumpeter(m):
    # trumpet up at the mouth, pointing out and up
    mo = V(0, .145, .245)
    d = V(-.25, .45, 1).normalized()
    m.beam(mo, mo + d * .190, .007, BRASS, 'Metal', seg=8)
    m.cyl(.008, .014, SILVER, 'Metal', pos=mo + d * .004, r2=.010, rot=euler_from(V(1, 0, 0).cross(d), d), seg=8)
    bell = mo + d * .190
    m.lathe([(.008, -.030), (.012, -.006), (.024, .014), (.042, .028), (.046, .032), (.040, .032), (.020, .018), (0, .010)],
            BRASS, 'Metal', pos=bell, rot=euler_from(V(1, 0, 0).cross(d) * -1, d), seg=20)
    side = V(.020, -.012, 0)
    m.tube([mo + d * .040 + side, mo + d * .060 + side * 2.2, mo + d * .150 + side * 2.2, mo + d * .165 + side], .007, BRASS, 'Metal', curve=2, seg=8)
    for i in range(3):
        q = mo + d * (.085 + i * .022) + V(.012, .012, 0)
        m.cyl(.007, .030, BRASSD, 'Metal', pos=q, seg=8)
        m.cyl(.009, .004, 'f4eedc', 'Plastic', pos=q + V(0, .017, 0), seg=8)
    # puffed cheeks and a band jacket
    blush(m, 'f39aa6')
    front_wrap(m, 'c23a3a', .062, .176, arc=180, buttons_=GOLD, lapels=GOLD)
    m.torus(.086, .010, GOLD, 'Cloth', pos=V(0, .283, .095), rot=(-16, 0, 0), rs=6, seg=20)


def conductor(m):
    # black tailcoat with tails, white bow tie, baton raised
    front_wrap(m, '1e1c22', .070, .178, arc=200, lapels='3a3a44')
    m.poly([V(-.030, .175, .162), V(.030, .175, .162), V(.020, .090, .175), V(-.020, .090, .175)], [(0, 1, 2, 3)], WHITE, 'Cloth', smooth=False)
    bowtie(m, WHITE, y=.160)
    buttons(m, '1e1c22', 3, 0, .100, .150)
    for s in (-1, 1):
        m.tube([V(s * .060, .150, -.120), V(s * .060, .090, -.160), V(s * .050, .020, -.175)], [.030, .028, .018], '1e1c22', 'Cloth', flat=.25, curve=3, seg=8)
    a = V(-.140, .190, .170)
    m.ball(.014, 'f4eedc', 'Wood', pos=a, scale=(1, 1.4, 1))
    m.beam(a, a + V(-.060, .170, .020), .0045, WHITE, 'Paint', seg=6)
    m.tube([V(-.090, .150, .140), V(-.130, .170, .160), a], .022, '1e1c22', 'Cloth', curve=2, seg=8)
    # a mop of white maestro hair on top
    for i in range(6):
        a_ = i / 6 * math.tau
        m.ball(.040, 'fbfaf6', 'Fur', pos=CROWN + V(math.sin(a_) * .052, .018 + .012 * math.cos(a_ * 2), math.cos(a_) * .046 - .012), scale=(1, .85, 1), sub=2)


def rock_star(m):
    # pink flying-V guitar, star sunglasses, studded leather jacket
    o = V(-.040, .100, .200)
    xa, ya = V(1, .05, .10), V(-.35, 1, .10)
    rot = euler_from(xa, ya)
    f = frame(o, xa, ya)
    m.prism([(0, .040), (-.065, -.090), (-.035, -.100), (0, -.030), (.035, -.100), (.065, -.090)], .018, 'f0408a', 'Plastic', pos=f(0, -.010), rot=rot, bevel=.004)
    m.box((.016, .150, .010), EBONY, 'Wood', pos=f(0, .100, .006), rot=rot, bevel=.002)
    m.prism([(-.012, 0), (.012, 0), (.020, .036), (-.004, .044)], .010, 'f0408a', 'Plastic', pos=f(0, .180, .004), rot=rot, bevel=.002)
    for i in range(2):
        m.box((.040, .008, .006), SILVER, 'Metal', pos=f(0, -.030 + i * .022, .012), rot=rot, bevel=.002)
    m.tube([f(.050, -.060, -.012), V(.110, .200, .080), f(0, .175, -.008)], .005, '2b2b33', 'Cloth', curve=3, seg=6, flat=.4)
    for e in (EYEL, EYER):
        m.prism(star_outline(.026, inner=.5), .006, 'f0408a', 'Plastic', pos=e + V(0, .004, .026), bevel=.002)
        m.prism(star_outline(.019, inner=.5), .004, '2b2b33', 'Glass', pos=e + V(0, .004, .030))
    front_wrap(m, '1e1c22', .062, .176, arc=180, lapels='1e1c22')
    for i in range(5):
        a = math.radians(-55 + i * 27)
        m.cyl(.006, .008, SILVER, 'Metal', pos=V(math.sin(a) * .150, .170, math.cos(a) * .150 + .010), rot=(90 - 10, math.degrees(a), 0), r2=.001, seg=6)
    # spiky crest
    for i in range(4):
        m.cyl(.020, .060, 'f0408a', 'Plastic', pos=CROWN + V(0, .020, .050 - i * .040), rot=(-25 + i * 18, 0, 0), r2=.002, seg=8)


def banjo(m):
    # banjo with a white drum head, and a straw boater
    o = V(-.020, .100, .200)
    xa, ya = V(1, .2, .1), V(-.6, 1, .05)
    rot = euler_from(xa, ya)
    rd = euler_from(xa, xa.cross(ya))
    f = frame(o, xa, ya)
    m.cyl(.062, .022, 'c9ccd2', 'Metal', pos=f(0, -.020), rot=rd, seg=24)
    m.cyl(.058, .004, 'f8f2e0', 'Plastic', pos=f(0, -.020, .012), rot=rd, seg=24)
    m.cyl(.008, .003, MAPLE, 'Wood', pos=f(0, -.040, .015), rot=rd, seg=8)
    m.box((.016, .200, .010), MAPLE, 'Wood', pos=f(0, .130, .006), rot=rot, bevel=.002)
    m.box((.026, .040, .010), EBONY, 'Wood', pos=f(0, .240, .006), rot=rot, bevel=.003)
    for s in (-1, 1):
        for j in range(2):
            m.cyl(.004, .010, 'f4eedc', 'Plastic', pos=f(s * .016, .230 + j * .016, .006), rot=(rot[0], rot[1], rot[2] + 90), seg=6)
    p = CROWN + V(0, -.004, -.004)
    sc_, sd_ = col('e8cc80'), col('c9a456')
    straw = lambda q, _: sd_ if math.sin(q.y * 500) > .5 else sc_
    m.cyl(.120, .008, 'e8cc80', 'Cloth', pos=p, rot=(-8, 0, 0), seg=24, bevel=.003, colorfn=straw)
    m.cyl(.064, .046, 'e8cc80', 'Cloth', pos=p + V(0, .026, -.004), rot=(-8, 0, 0), seg=20, colorfn=straw)
    m.cyl(.065, .016, 'c23a3a', 'Cloth', pos=p + V(0, .012, -.002), rot=(-8, 0, 0), seg=20)
    front_wrap(m, '4f6fb0', .062, .176, arc=170, colorfn=lambda q, _: col('f6f2ea') if (math.sin(q.x * 160) > .8 or math.sin(q.y * 160) > .8) else col('4f6fb0'))


def ceilidh_caller(m):
    # bodhran frame drum and tipper, tartan waistcoat, flat cap
    o = V(-.135, .150, .160)
    m.cyl(.085, .022, MAPLE, 'Wood', pos=o, rot=(10, 0, 70), seg=24)
    m.cyl(.082, .004, 'f2e2bc', 'Plastic', pos=o + V(-.011, .004, 0), rot=(10, 0, 70), seg=24)
    m.prism(star_outline(.040, n=4, inner=.25), .004, '2f8a5a', 'Plastic', pos=o + V(-.015, .006, 0), rot=(0, -90, -20))
    t = V(.090, .140, .210)
    m.beam(t, t + V(-.060, .080, .010), .006, EBONY, 'Wood', seg=8)
    m.ball(.009, EBONY, 'Wood', pos=t)
    m.ball(.009, EBONY, 'Wood', pos=t + V(-.060, .080, .010))
    cap(m, '6a5a48', check=tartan('6a5a48', '4a3d30', '2f4a2f', 'a8903a', 1.5))
    front_wrap(m, 'ffffff', .070, .176, arc=170, mat=TARTAN_GREEN, buttons_=GOLD)
    bowtie(m, 'c23a3a', y=.162)


TYPES = [
    T('Fiddler', 'ginger', fiddler),
    T('Accordion', 'black', accordion),
    T('Tuba', 'red', tuba),
    T('Drummer', 'silver', drummer),
    T('Singer', 'pink', singer),
    T('DJ', 'brindle', dj),
    T('Harpist', 'white', harpist, price=2),
    T('Trumpeter', 'black', trumpeter),
    T('Conductor', 'brindle', conductor, price=2),
    T('Rock Star', 'red', rock_star),
    T('Banjo', 'dun', banjo),
    T('Ceilidh Caller', 'ginger', ceilidh_caller),
]
