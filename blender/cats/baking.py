from wardrobe import *
from catalogue import T
from folklore import onesie, HC, HR

CATEGORY = 'Baking & Tea'
BISCUIT, BAKED, CREAMC, JAM = 'eec98a', 'c98a3a', 'fff4dc', 'c8283a'
HAT = CROWN + V(0, -.008, -.006)


def crumbs(base, dark, freq=90, size=.3):
    return spots(base, dark, freq, size)


def dollop(m, p, r, color=CREAMC):
    m.ball(r, color, 'Plastic', pos=p, scale=(1, .6, 1))
    m.ball(r * .55, color, 'Plastic', pos=p + V(0, r * .5, 0), scale=(1, .9, 1))
    m.cyl(r * .3, r * .5, color, 'Plastic', pos=p + V(0, r * .95, 0), r2=.001, seg=10)


def strawberry(m, p, r=.016):
    m.ball(r, 'e0303a', 'Plastic', pos=p + V(0, r * .9, 0), scale=(1, 1.15, 1), colorfn=spots('e0303a', 'f6d870', 140, .55))
    m.ball(r * .7, '4f9a3a', 'Cloth', pos=p + V(0, r * 2.0, 0), scale=(1.3, .3, 1.3))


def neckerchief(m, color='c8283a'):
    m.torus(.104, .010, color, 'Cloth', pos=V(0, .158, .045), rs=6, scale=(1.10, .8, 1.04))
    m.poly([V(-.040, .160, .150), V(.040, .160, .150), V(0, .110, .170)], [(0, 1, 2)], color, 'Cloth', smooth=False)
    m.poly([V(-.040, .160, .147), V(.040, .160, .147), V(0, .110, .167)], [(0, 2, 1)], color, 'Cloth', smooth=False)
    m.ball(.012, color, 'Cloth', pos=V(0, .156, .156))


# ---- types --------------------------------------------------------------------------------------------
def baker(m):
    chef_hat(m, WHITE, h=.11)
    apron(m, WHITE, pocket='e8e2d6', y0=.035, y1=.165)
    neckerchief(m, 'c8283a')
    m.ball(.014, 'fbfbf8', 'Cloth', pos=MUZZLE + V(.022, .022, -.006), scale=(1.4, .6, .5))
    # rolling pin across the chest
    a, b = V(-.110, .110, .182), V(.130, .125, .160)
    m.beam(a, b, .020, 'd8aa6a', 'Wood', seg=14)
    for p, q in ((a, a + (a - b).normalized() * .050), (b, b + (b - a).normalized() * .050)):
        m.beam(p, q, .009, '9a6a3a', 'Wood', seg=10)
        m.ball(.011, '9a6a3a', 'Wood', pos=q)


def shortbread(m):
    # a thick round of petticoat-tail shortbread worn tipped forward, sugar on top
    p = HAT + V(0, .022, .004)
    rot = (16, 0, 0)
    from mathutils import Euler
    R = Euler([math.radians(x) for x in rot], 'YXZ').to_matrix()
    m.cyl(.080, .024, BISCUIT, 'Paint', pos=p, rot=rot, seg=24, bevel=.006, colorfn=crumbs(BISCUIT, 'f8e2b0', 120, .45))
    for i in range(18):
        a = i / 18 * math.tau
        m.ball(.009, 'e8bf7a', 'Paint', pos=p + R @ V(math.sin(a) * .080, .000, math.cos(a) * .080), scale=(1, 1.2, 1))
    for i in range(4):
        a = i / 8 * math.tau
        d = V(math.sin(a), 0, math.cos(a))
        m.beam(p + R @ (V(0, .0125, 0) - d * .072), p + R @ (V(0, .0125, 0) + d * .072), .0022, 'c99a5a', 'Paint', seg=4)
    for i in range(8):
        a = i / 8 * math.tau + .39
        m.ball(.0045, 'c99a5a', 'Paint', pos=p + R @ V(math.sin(a) * .048, .012, math.cos(a) * .048))
    m.cyl(.014, .004, 'c99a5a', 'Paint', pos=p + R @ V(0, .012, 0), rot=rot, seg=12)
    # tartan shortbread tin with fingers sticking out
    t = V(.140, .110, .120)
    m.cyl(.058, .080, 'ffffff', TARTAN_RED, pos=t, seg=20, uvs=12)
    m.torus(.059, .005, GOLD, 'Metal', pos=t + V(0, .038, 0), rs=4, seg=20)
    m.torus(.059, .005, GOLD, 'Metal', pos=t + V(0, -.038, 0), rs=4, seg=20)
    for k, (dx, dz, r) in enumerate(((-.020, .012, 6), (.000, -.014, -4), (.020, .012, 10), (.002, .022, -10))):
        m.box((.019, .072, .032), BISCUIT, 'Paint', pos=t + V(dx, .062, dz), rot=(0, 20 * k, r), bevel=.004)


def scone(m):
    p = HAT
    m.cyl(.076, .044, 'd9a04a', 'Paint', pos=p + V(0, .016, 0), r2=.070, rot=(-8, 0, 0), seg=24, bevel=.012, colorfn=crumbs('d9a04a', 'b8823a', 90, .35))
    m.cyl(.074, .012, JAM, 'Plastic', pos=p + V(0, .042, -.002), rot=(-8, 0, 0), seg=24, bevel=.005)
    for i in range(6):
        a = i / 6 * math.tau
        m.ball(.013, JAM, 'Plastic', pos=p + V(math.sin(a) * .070, .032, math.cos(a) * .068 - .002), scale=(1, 1.5, 1))
    dollop(m, p + V(0, .052, -.004), .056)
    strawberry(m, p + V(.006, .088, .004), .020)
    m.ball(.008, 'fbfbf8', 'Cloth', pos=MUZZLE + V(-.020, .020, -.004), scale=(1.4, .6, .5))


def porridge(m):
    p = HAT + V(0, -.004, 0)

    def bowl(c, _):
        return col('2f6ab0') if c.y < .045 else col('f4f0e6') if c.y < .056 else col('2f6ab0')
    m.lathe([(0, 0), (.040, 0), (.044, .004), (.078, .036), (.090, .066), (.084, .070), (.074, .042), (.040, .016), (0, .016)], '2f6ab0', 'Plastic',
            pos=p, rot=(-8, 0, 0), seg=24, colorfn=bowl, exact=True)
    m.cyl(.080, .006, 'efe2c4', 'Paint', pos=p + V(0, .056, -.008), rot=(-8, 0, 0), seg=24, colorfn=crumbs('efe2c4', 'd8c49a', 140, .4))
    m.tube([p + V(math.sin(a) * r, .062, math.cos(a) * r - .008) for a, r in ((0, .0), (1.5, .015), (3, .025), (4.5, .030), (6, .034), (7.5, .030))],
           .004, 'e0a02a', 'Plastic', seg=6, curve=3)
    # spurtle stuck in the porridge
    m.beam(p + V(.010, .050, -.010), p + V(.050, .190, -.030), .007, 'b8823a', 'Wood', seg=10)
    m.ball(.012, 'b8823a', 'Wood', pos=p + V(.052, .196, -.031), scale=(1, 1.4, 1))
    m.torus(.008, .003, '8a5a2a', 'Wood', pos=p + V(.046, .170, -.028), rs=4)
    # bib
    m.poly([V(-.055, .155, .150), V(.055, .155, .150), V(.050, .080, .178), V(-.050, .080, .178)], [(0, 1, 2, 3)], WHITE, 'Cloth', smooth=False,
           colorfn=lambda c, b: col('f4f0e6') if (math.sin(c.x * 140) > 0) == (math.sin(c.y * 140) > 0) else col('7ab0e0'))
    m.poly([V(-.055, .155, .147), V(.055, .155, .147), V(.050, .080, .175), V(-.050, .080, .175)], [(0, 3, 2, 1)], WHITE, 'Cloth', smooth=False)


def tablet(m):
    # a wee tower of tablet squares on the head and a paper poke of more
    p = HAT + V(0, .014, -.004)
    s = .042
    rows = ((-1, 0, 1), (-.5, .5), (0,))
    for j, row in enumerate(rows):
        for k, i in enumerate(row):
            c = 'f2d49a' if (j + k) % 2 else 'e8c07a'
            m.box((s, s * .8, s), c, 'Paint', pos=p + V(i * s * 1.02, j * s * .82, (k % 2) * .004 - .002), rot=(0, (j * 13 + k * 7) % 15 - 7, 0), bevel=.005,
                  colorfn=crumbs(c, 'd8a85a', 160, .45))
    h = V(.130, .110, .120)
    m.lathe([(0, 0), (.040, .070), (.038, .074), (0, .070)], 'f4f0e6', 'Cloth', pos=h + V(0, -.040, 0), rot=(0, 0, -10), seg=12)
    for o in (V(-.010, .035, .006), V(.012, .036, -.006), V(.000, .046, .000)):
        m.box((.020, .016, .020), 'f2d49a', 'Paint', pos=h + o, rot=(10, 30, 0), bevel=.003)


def teapot(m):
    # a glossy brown teapot hat, spout and all, still steaming
    B = '6a3a22'
    p = HAT + V(0, -.004, 0)
    m.lathe([(0, 0), (.052, 0), (.074, .022), (.080, .046), (.068, .074), (.044, .086), (0, .086)], B, 'Plastic', pos=p, rot=(-8, 0, 0), seg=24)
    m.cyl(.040, .010, B, 'Plastic', pos=p + V(0, .088, -.012), rot=(-8, 0, 0), seg=20, bevel=.003)
    m.ball(.012, B, 'Plastic', pos=p + V(0, .102, -.014))
    m.torus(.070, .004, 'e8b33a', 'Metal', pos=p + V(0, .048, -.006), rot=(-8, 0, 0), rs=4, seg=20, scale=(1.13, 1, 1.13))
    sp = [p + V(-.064, .030, .030), p + V(-.098, .044, .052), p + V(-.118, .076, .066), p + V(-.124, .096, .070)]
    m.tube(sp, [.020, .014, .010, .009], B, 'Plastic', seg=12, curve=3)
    m.torus(.032, .008, B, 'Plastic', pos=p + V(.086, .046, -.008), rot=(90, 0, 90), arc=.62, rs=8, seg=14)
    for i, o in enumerate((V(0, .020, 0), V(.010, .045, -.006), V(-.004, .070, -.010))):
        m.ball(.010 + i * .002, 'ffffff', 'Cloth', pos=sp[-1] + o)
    # teacup and saucer
    c = held(1, .07, .010)
    m.cyl(.036, .006, 'f6f2ea', 'Plastic', pos=c + V(0, -.020, 0), r2=.030, seg=16)
    m.lathe([(0, 0), (.016, 0), (.026, .010), (.030, .034), (.027, .034), (.023, .012), (0, .010)], 'f6f2ea', 'Plastic', pos=c + V(0, -.016, 0), seg=16,
            colorfn=lambda q, b: col('3a7ab8') if .022 < q.y < .028 else col('f6f2ea'))
    m.cyl(.025, .004, '9a5a2a', 'Plastic', pos=c + V(0, .012, 0), seg=16)
    m.torus(.010, .003, 'f6f2ea', 'Plastic', pos=c + V(.030, .004, 0), rot=(90, 0, 0), rs=4, seg=10)


def tea_cosy(m):
    # a knitted tea cosy pulled down over the head, spout and handle poking out
    bands = ['e85a8a', '4ab0a8', 'f2c83a', '8a5ac8', 'e85a8a']

    def knit(c, _):
        return col(bands[int(max(0, c.y) * 55) % len(bands)])
    p = HAT + V(0, -.032, -.006)
    m.lathe([(.100, 0), (.104, .030), (.098, .066), (.078, .098), (.046, .118), (0, .124), (0, 0)], 'ffffff', KNIT, pos=p, rot=(-8, 0, 0),
            scale=(1.06, 1, 1.04), seg=24, colorfn=knit, uvs=14)
    m.torus(.100, .012, 'ffffff', KNIT, pos=p, rot=(-8, 0, 0), rs=8, seg=24, scale=(1.06, 1, 1.04), colorfn=lambda c, b: col('e85a8a'), uvs=14)
    for i in range(5):
        a = i / 5 * math.tau
        m.ball(.020, 'ffffff', KNIT, pos=p + V(math.sin(a) * .014, .138 + .004 * (i % 2), math.cos(a) * .014 - .016), colorfn=lambda c, b: col('f2c83a'), uvs=14)
    m.ball(.026, 'ffffff', KNIT, pos=p + V(0, .148, -.016), colorfn=lambda c, b: col('e85a8a'), uvs=14)
    # spout and handle of the teapot "underneath"
    m.tube([p + V(-.100, .040, .030), p + V(-.128, .052, .046), p + V(-.146, .078, .056)], [.016, .011, .009], 'f6f2ea', 'Plastic', seg=12, curve=3)
    m.torus(.026, .008, 'f6f2ea', 'Plastic', pos=p + V(.104, .048, -.012), rot=(90, 0, 90), arc=.6, rs=8, seg=12)


def jam_jar(m):
    p = HAT + V(0, -.004, 0)
    m.cyl(.056, .084, JAM, 'Plastic', pos=p + V(0, .042, 0), seg=20, bevel=.008,
          colorfn=lambda c, b: col('e8505a') if abs(math.atan2(c.x, c.z) - .5) < .18 else col(JAM))
    m.cyl(.050, .010, 'e8f2f4', 'Glass', pos=p + V(0, .086, 0), seg=20)
    # gingham lid cloth and string
    ging = lambda c, b: col('c8283a') if (math.sin(c.x * 160) > 0) != (math.sin(c.z * 160) > 0) else col('f6f2ea')
    m.lathe([(0, .012), (.050, .010), (.070, -.004), (.074, -.016), (.068, -.018), (.064, -.004), (.050, .004), (0, .006)], 'f6f2ea', 'Cloth', pos=p + V(0, .088, 0),
            seg=20, smooth=False, exact=True, colorfn=ging)
    m.torus(.056, .003, 'c9a46a', 'Cloth', pos=p + V(0, .080, 0), rs=4)
    m.ball(.008, 'c9a46a', 'Cloth', pos=p + V(.046, .080, .030))
    # label
    m.box((.072, .040, .006), 'f6f2ea', 'Paint', pos=p + V(0, .040, .056), bevel=.002)
    m.text('JAM', .024, JAM, pos=p + V(0, .040, .060), rot=(0, 180, 0), depth=.003)
    # spoon for a sneaky taste
    h = held(1, .07)
    m.beam(h + V(0, -.040, 0), h + V(.006, .050, .012), .004, 'c9ccd2', 'Metal', seg=6)
    m.ball(.016, 'c9ccd2', 'Metal', pos=h + V(.007, .062, .015), scale=(1, 1.3, .4))
    m.ball(.010, JAM, 'Plastic', pos=h + V(.007, .062, .020), scale=(1, 1.2, .5))


def pancake_stack(m):
    p = HAT + V(0, -.004, 0)
    for i in range(5):
        a = i * 1.7
        m.cyl(.070 - (i % 2) * .004, .015, 'e0a850', 'Paint', pos=p + V(math.sin(a) * .006, .006 + i * .016, math.cos(a) * .006),
              rot=(-6 + (i % 3) * 3, i * 17, (i % 2) * 4 - 2), seg=24, bevel=.006, colorfn=crumbs('e0a850', 'c88a38', 70, .4))
    top = p + V(0, .088, 0)
    m.cyl(.058, .006, 'b8681a', 'Plastic', pos=top, seg=20, bevel=.002)
    for a in (.3, 1.9, 3.4, 4.6, 5.6):
        L = .030 + .02 * math.sin(a * 3) ** 2
        q = p + V(math.sin(a) * .064, .086, math.cos(a) * .064)
        m.tube([q, q + V(math.sin(a) * .010, -L * .5, math.cos(a) * .010), q + V(math.sin(a) * .010, -L, math.cos(a) * .010)], [.007, .006, .007], 'b8681a', 'Plastic', seg=8, curve=2)
    m.box((.030, .016, .026), 'f8e070', 'Plastic', pos=top + V(0, .012, 0), rot=(0, 20, 0), bevel=.005)
    # fork
    h = held(1, .07)
    m.beam(h + V(0, -.040, 0), h + V(0, .040, .012), .004, 'c9ccd2', 'Metal', seg=6)
    for k in (-1, 0, 1):
        m.beam(h + V(k * .006, .040, .012), h + V(k * .006, .072, .020), .0022, 'c9ccd2', 'Metal', seg=4)


def cupcake(m):
    p = HAT + V(0, -.010, 0)
    pleat = lambda c, b: col('f48ab8') if math.sin(math.atan2(c.x, c.z) * 12) > 0 else col('fbc6dc')
    m.lathe([(0, 0), (.054, 0), (.068, .040), (0, .040)], 'f48ab8', 'Paint', pos=p, rot=(-8, 0, 0), seg=24, smooth=False, exact=True, colorfn=pleat)
    m.ball(.068, 'c98a4a', 'Paint', pos=p + V(0, .040, -.004), scale=(1.02, .40, 1.02), rot=(-8, 0, 0))
    # swirl of frosting
    F = 'fff0f4'
    for i, (R, y) in enumerate(((.058, .050), (.046, .072), (.032, .092), (.018, .108))):
        m.torus(R, .016 - i * .002, F, 'Plastic', pos=p + V(0, y, -.006 - i * .002), rs=8, seg=20)
    m.cyl(.010, .020, F, 'Plastic', pos=p + V(0, .122, -.012), r2=.002, seg=10)
    m.ball(.017, 'd8182a', 'Plastic', pos=p + V(.004, .136, -.010))
    m.tube([p + V(.004, .150, -.010), p + V(.010, .166, -.016), p + V(.020, .172, -.024)], .0025, '4a7a2a', 'Wood', seg=6, curve=3)
    rng = random.Random(7)
    for i in range(16):
        a = rng.uniform(0, math.tau)
        k = rng.uniform(0, 1)
        R, y = (.058, .060) if k < .4 else (.046, .082) if k < .75 else (.032, .100)
        m.box((.010, .003, .003), ('3a8ae0', 'f2c83a', '5cbf5a', 'e8483a', 'ffffff')[i % 5], 'Plastic', pos=p + V(math.sin(a) * R, y, math.cos(a) * R - .006),
              rot=(rng.uniform(-40, 40), math.degrees(a) + rng.uniform(-60, 60), 0), bevel=0)


def gingerbread(m):
    G, I = 'b8743a', 'fbf6ee'
    onesie(m, G, G)
    # icing squiggle round the face
    a = math.radians(46)
    d = V(0, math.cos(math.radians(84)), math.sin(math.radians(84)))
    c = HC + d * (HR * math.cos(a) + .016)
    r = HR * math.sin(a) * 1.02
    pts = []
    for i in range(37):
        t = i / 36 * math.tau
        rr = r + (.010 if i % 2 else -.006)
        pts.append(c + V(math.cos(t) * rr * 1.06, math.sin(t) * rr, -math.sin(t) * rr * .1))
    m.tube(pts, .004, I, 'Plastic', seg=6, closed=True)
    # gumdrop buttons down the front
    front_wrap(m, G, .060, .160, arc=100)
    for i, colr in enumerate(('e8483a', '5cbf5a', '3a8ae0')):
        m.ball(.012, colr, 'Plastic', pos=V(0, .070 + i * .034, .176 - abs(i - 1) * .004), scale=(1, 1, .6))
    # a gingerbread man to share
    h = held(1, .07, .010)
    man = [(0, .040), (.012, .036), (.014, .024), (.032, .018), (.032, .008), (.014, .008), (.020, -.030), (.008, -.034), (0, -.016),
           (-.008, -.034), (-.020, -.030), (-.014, .008), (-.032, .008), (-.032, .018), (-.014, .024), (-.012, .036)]
    m.prism(man, .010, G, 'Paint', pos=h, rot=(0, 40, 0), bevel=.002)
    from mathutils import Euler
    R = Euler((0, math.radians(40), 0), 'YXZ').to_matrix()
    for o, rr in ((V(-.005, .032, .007), .0025), (V(.005, .032, .007), .0025), (V(0, .012, .007), .003), (V(0, .000, .007), .003)):
        m.ball(rr, I, 'Plastic', pos=h + R @ o)


def doughnut(m):
    # a giant iced ring doughnut round the middle
    ice = 'f48ab8'

    def icing(c, _):
        return col(ice) if c.y > -.012 + .008 * math.sin(math.atan2(c.x, c.z) * 7) else col('d8964a')
    m.torus(.160, .048, 'd8964a', 'Paint', pos=V(0, .095, -.010), rs=12, seg=28, scale=(1.0, .85, 1.08), colorfn=icing)
    rng = random.Random(3)
    for i in range(26):
        a = i / 26 * math.tau + rng.uniform(-.1, .1)
        e = rng.uniform(.25, 1.25)
        q = V(math.sin(a) * (.160 + math.cos(e) * .046), .095 + math.sin(e) * .040, math.cos(a) * (.160 + math.cos(e) * .046) * 1.08 - .010)
        m.box((.012, .004, .004), ('3a8ae0', 'f2c83a', '5cbf5a', 'ffffff', 'e8483a')[i % 5], 'Plastic', pos=q, rot=(0, rng.uniform(0, 180), rng.uniform(-30, 30)), bevel=0)
    # and a wee one on the head
    m.torus(.032, .016, 'd8964a', 'Paint', pos=HAT + V(.020, .014, .010), rot=(-10, 0, 14), rs=8, seg=14,
            colorfn=lambda c, b: col('7a4a2a') if c.y > -.002 else col('d8964a'))


TYPES = [
    T('Baker', 'ginger', baker),
    T('Shortbread', 'black', shortbread),
    T('Scone', 'dun', scone),
    T('Porridge', 'brindle', porridge),
    T('Tablet', 'red', tablet),
    T('Teapot', 'white', teapot),
    T('Tea Cosy', 'silver', tea_cosy, price=2),
    T('Jam Jar', 'ginger', jam_jar),
    T('Pancake Stack', 'black', pancake_stack, price=2),
    T('Cupcake', 'white', cupcake),
    T('Gingerbread', 'dun', gingerbread),
    T('Doughnut', 'red', doughnut),
]
