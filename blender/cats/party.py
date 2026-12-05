from wardrobe import *
from catalogue import T

CATEGORY = 'Party'
PINK, YEL, BLU, GRN, PUR, ORA, RED = 'ef5d9a', 'f6c632', '3a8fe0', '4cbf6a', '9a5ad8', 'f28a2e', 'e0443a'
RAINBOW = [RED, ORA, YEL, GRN, BLU, PUR, PINK]


def solid(c):
    k = col(c)
    return lambda *_: k


def sparkle(base, glint='ffffff', freq=160, amt=.62):
    a, b = col(base), col(glint)
    return lambda c, _: mixc(a, b, .7) if noise.noise(Vector((c.x * freq, c.y * freq, c.z * freq))) > amt * .5 else a


def bands(colors, axis=1, freq=60):
    cs = [col(c) for c in colors]
    return lambda c, _: cs[int(math.floor(c[axis] * freq)) % len(cs)]


def party_hat(m, c1=PINK, c2=YEL, pompom='ffffff', pos=None, h=.12, r=.042, roll=-14):
    p = V(pos) if pos else CROWN + V(.012, -.006, -.004)
    prof = []
    for i in range(6):
        for e in (.02, .98):
            t = (i + e) / 6
            prof.append((max(.003, r * (1 - t)), h * t))
    m.lathe(prof, c1, 'Cloth', pos=p, rot=(-10, 0, roll), seg=16, colorfn=lambda c, _: col(c1) if int(c.y / h * 6 + .5) % 2 == 0 else col(c2))
    m.torus(r * 1.02, .006, c2, 'Cloth', pos=p + V(0, .003, 0), rot=(-10, 0, roll), seg=16, rs=6)
    tip = p + V(math.sin(math.radians(-roll)) * h, math.cos(math.radians(roll)) * h, -.02)
    m.ball(.017, pompom, 'Cloth', pos=tip)


def cake(m, pos, sponge='f6d7a8', icing='fbe7ef', drip=PINK):
    p = V(pos)
    m.cyl(.052, .006, 'f4f2ee', 'Plastic', pos=p + V(0, -.003, 0), seg=16, bevel=.002)
    m.cyl(.044, .040, sponge, 'Cloth', pos=p + V(0, .020, 0), seg=16, bevel=.004)
    m.cyl(.045, .012, icing, 'Cloth', pos=p + V(0, .040, 0), seg=16, bevel=.005)
    for i in range(8):
        a = i / 8 * math.tau
        m.ball(.008, drip, 'Plastic', pos=p + V(math.sin(a) * .044, .034, math.cos(a) * .044), scale=(1, 1.6, 1))
    for i in range(6):
        a = i / 6 * math.tau + .3
        m.ball(.006, 'e0443a', 'Plastic', pos=p + V(math.sin(a) * .030, .048, math.cos(a) * .030))
    m.cyl(.0055, .036, '7ec8f0', 'Plastic', pos=p + V(0, .064, 0), seg=8, colorfn=bands(['7ec8f0', 'ffffff'], 1, 120))
    m.ball(.009, 'ffcf4a', 'Emit', pos=p + V(0, .090, 0), scale=(1, 1.7, 1))


def birthday(m):
    party_hat(m, PINK, YEL, 'ffffff', h=.13, r=.046)
    cake(m, (.105, .062, .145))


def disco(m):
    # big sparkly afro, horns poke out of the sides
    sh = []
    for i in range(16):
        a = i / 16 * math.tau
        sh.append(('ball', (math.sin(a) * .094, .300 + math.cos(a * 3) * .010, .066 + math.cos(a) * .078), .050))
    sh.append(('ball', (0, .352, .056), .088))
    sh.append(('ball', (0, .312, .124), .064))
    m.blend(sh, 'd84fb8', 'Metal', tris=800, colorfn=sparkle('d84fb8', 'ffe0fa', 110, .45))
    # pointy-collared shirt with a gold medallion
    front_wrap(m, 'f2a93a', .075, .175, arc=150)
    collar(m, 'fff0c8', y=.170)
    medal(m, GOLD, GOLD, y=.110)
    # glitter ball held high on the near side
    p = V(.125, .145, .120)
    m.lathe([(0, -.042), (.022, -.036), (.036, -.021), (.042, 0), (.036, .021), (.022, .036), (0, .042)], 'dfe3ea', 'Metal', pos=p,
            seg=12, smooth=False, exact=True, colorfn=sparkle('cfd4dc', 'ffffff', 90, .4))
    m.cyl(.006, .012, '9aa0a8', 'Metal', pos=p + V(0, .046, 0), seg=8)


def graduate(m):
    p = CROWN + V(0, -.004, -.004)
    m.cyl(.060, .036, '1f1d24', 'Cloth', pos=p + V(0, .014, 0), rot=(-8, 0, 0), seg=16)
    m.box((.150, .008, .150), '1f1d24', 'Cloth', pos=p + V(0, .036, 0), rot=(-8, 45, 0), bevel=.003)
    m.ball(.008, GOLD, 'Cloth', pos=p + V(0, .042, 0))
    m.tube([p + V(0, .042, 0), p + V(.050, .040, .030), p + V(.078, .030, .050), p + V(.082, -.010, .052)], .0035, GOLD, 'Cloth', curve=3)
    m.cyl(.008, .030, GOLD, 'Cloth', pos=p + V(.082, -.022, .052), r2=.004, seg=8)
    # rolled diploma with a red ribbon
    q = V(.112, .108, .140)
    m.cyl(.017, .135, 'f6efdc', 'Paint', pos=q, rot=(0, 20, 78), seg=12)
    m.torus(.018, .004, 'c8323a', 'Cloth', pos=q, rot=(0, 20, 78), seg=12, rs=6)
    for s in (-1, 1):
        m.tube([q + V(0, -.012, .012), q + V(s * .010, -.030, .020)], .003, 'c8323a', 'Cloth', flat=.4)


def veil(m, color='fbf8f4', length=.23):
    pts, rows, cols_ = [], 5, 8
    for j in range(rows + 1):
        t = j / rows
        for i in range(cols_ + 1):
            a = (i / cols_ - .5) * math.radians(230)
            r = .070 + t * .080
            pts.append(V(math.sin(a) * r, .325 - t * length, .060 - math.cos(a) * r * (1.0 + t * .1)))
    faces = [(j * (cols_ + 1) + i, j * (cols_ + 1) + i + 1, (j + 1) * (cols_ + 1) + i + 1, (j + 1) * (cols_ + 1) + i) for j in range(rows) for i in range(cols_)]
    m.poly(pts, faces, color, 'Cloth', recalc=False, colorfn=spots(color, 'eae2da', 120, .35))
    m.poly([p + V(0, 0, .003) for p in pts], [f[::-1] for f in faces], color, 'Cloth', recalc=False)


def bouquet(m, pos, cols_=('fbf8f4', 'f7b6c8', 'fbf8f4', 'f7b6c8', 'fde7a0')):
    p = V(pos)
    m.lathe([(.004, -.050), (.022, -.008), (.026, 0)], '6aa45a', 'Cloth', pos=p, seg=12)
    for i in range(7):
        a = i / 6 * math.tau
        q = p + (V(math.sin(a) * .024, .010, math.cos(a) * .024) if i < 6 else V(0, .020, 0))
        m.ball(.016, cols_[i % len(cols_)], 'Cloth', pos=q)
    m.tube([p + V(-.02, -.02, .02), p + V(-.01, -.06, .03), p + V(-.02, -.09, .02)], .004, 'f7b6c8', 'Cloth', flat=.4, curve=3)


def bride(m):
    veil(m)
    # flower circlet between the horns
    for i in range(9):
        a = i / 9 * math.tau
        m.ball(.012 if i % 2 else .014, 'fbf8f4' if i % 2 else 'f7b6c8', 'Cloth', pos=CROWN + V(math.sin(a) * .056, -.004, math.cos(a) * .056 - .004))
    m.cyl(.006, .004, GOLD, 'Metal', pos=CROWN + V(0, -.002, .062))
    front_wrap(m, 'fbf8f4', .060, .170, arc=140, colorfn=spots('fbf8f4', 'efe6dc', 90, .3))
    bouquet(m, (.110, .145, .150))


def groom(m):
    top_hat(m, '24201e', 'f6f2ea', h=.10)
    front_wrap(m, '24201e', .065, .175, arc=170, lapels='3a3533')
    front_wrap(m, 'f6f2ea', .110, .178, arc=46, r=.153)
    bowtie(m, '24201e', y=.155)
    p = V(.060, .155, .168)
    for i in range(5):
        a = i / 5 * math.tau
        m.ball(.009, 'e03a4a', 'Cloth', pos=p + V(math.sin(a) * .008, math.cos(a) * .008, 0))
    m.ball(.007, '4a8a3a', 'Cloth', pos=p + V(.010, -.014, -.002), scale=(1, 1.6, .5))


def balloon(m, top, c, r=.044):
    p = V(top)
    m.ball(r, c, 'Plastic', pos=p, scale=(1, 1.18, 1))
    m.cyl(.008, .012, c, 'Plastic', pos=p + V(0, -r * 1.18 - .004, 0), r2=.003, seg=8)
    m.ball(.008, 'ffffff', 'Plastic', pos=p + V(-r * .4, r * .55, r * .6), scale=(1, 1.4, .5))
    return p + V(0, -r * 1.18 - .010, 0)


def balloon_bunch(m):
    hand = V(.110, .125, .135)
    for top, c, r in (((.12, .52, .10), RED, .046), ((.20, .45, .06), YEL, .042), ((.05, .46, .16), BLU, .042), ((.17, .38, .17), GRN, .036)):
        knot = balloon(m, top, c, r)
        mid = (hand + knot) / 2 + V(.008, 0, 0)
        m.tube([knot, mid, hand], .0018, 'f6f2ea', 'Cloth', seg=6, curve=3)
    m.ball(.010, 'f6f2ea', 'Cloth', pos=hand)
    # a little ribbon bow on the head
    for s in (-1, 1):
        m.ball(.020, RED, 'Cloth', pos=CROWN + V(s * .022, .004, .010), scale=(1.2, .8, .4), rot=(0, 0, s * 20))
    m.ball(.010, RED, 'Cloth', pos=CROWN + V(0, .004, .012))


def paper_crown(m, color=GRN, pos=None, r=.054, h=.036, n=8):
    p = V(pos) if pos else CROWN + V(0, -.010, -.004)
    verts, faces = [], []
    for i in range(n * 2 + 1):
        a = i / (n * 2) * math.tau
        y = h if i % 2 == 0 else h * .45
        verts += [V(math.sin(a) * r, 0, math.cos(a) * r), V(math.sin(a) * r, y, math.cos(a) * r)]
    for i in range(n * 2):
        q = i * 2
        faces.append((q, q + 2, q + 3, q + 1))
    m.poly([p + v for v in verts], faces, color, 'Paint', recalc=False)
    m.poly([p + v * .97 for v in verts], [f[::-1] for f in faces], color, 'Paint', recalc=False)


def confetti_popper(m):
    paper_crown(m, YEL)
    # popper tube aimed up and out, a fountain of confetti and streamers
    base, tip = V(.120, .085, .130), V(.190, .160, .180)
    m.beam(base, tip, .022, GOLD, 'Metal', r2=.032, seg=12, colorfn=bands([GOLD, PINK], 1, 45))
    m.cyl(.006, .03, 'f6f2ea', 'Cloth', pos=base + V(0, -.018, -.01), seg=6)
    rng = random.Random(7)
    d = (tip - base).normalized()
    for i in range(30):
        t = .03 + rng.random() * .20
        sp = .015 + t * .55
        q = tip + d * t + V(rng.uniform(-sp, sp), rng.uniform(-sp, sp) * .8, rng.uniform(-sp, sp) * .6)
        m.box((.014, .014, .003), RAINBOW[i % 7], 'Paint', pos=q, rot=(rng.uniform(0, 90), rng.uniform(0, 90), rng.uniform(0, 90)), bevel=0)
    for k, c in enumerate((PINK, BLU, YEL)):
        a = k * 1.3
        pts = [tip + d * (.02 + .03 * j) + V(math.sin(a + j * 1.6) * .022 * j / 3 + (k - 1) * .02 * j / 3, .01 * j, math.cos(a + j * 1.6) * .018) for j in range(6)]
        m.tube(pts, .004, c, 'Paint', curve=3, flat=.25)


def karaoke(m):
    # sequin jacket and a microphone with a curly cable
    front_wrap(m, 'ffffff', .065, .178, arc=170, mat='Metal', colorfn=sparkle('7a3ad0', 'e6c8ff', 150, .55), lapels='e8b33a')
    bowtie(m, 'e8b33a', y=.158)
    a, b = V(.100, .095, .185), V(.070, .150, .232)
    m.beam(a, b, .010, '24201e', 'Plastic', r2=.012, seg=10)
    m.ball(.022, 'c9ccd2', 'Metal', pos=b + (b - a).normalized() * .016, sub=1, smooth=False)
    m.torus(.0125, .004, '7a3ad0', 'Plastic', pos=b, rot=(0, 0, 0), seg=10, rs=6)
    pts = [a + V(.003 * math.sin(i * 1.9), -.008 * i, .012 * math.cos(i * 1.9) - .004 * i) for i in range(10)]
    m.tube(pts, .0025, '24201e', 'Plastic', seg=6, curve=2)
    # a pair of music notes floating by
    for p, s in ((V(.150, .300, .140), 1.5), (V(.195, .225, .120), 1.2)):
        m.ball(.012 * s, '2a2a3a', 'Plastic', pos=p, scale=(1.3, 1, .6), rot=(0, 0, 20))
        m.cyl(.0025 * s, .055 * s, '2a2a3a', 'Plastic', pos=p + V(.012 * s, .028 * s, 0), seg=6)
        m.box((.020 * s, .006 * s, .005), '2a2a3a', 'Plastic', pos=p + V(.020 * s, .052 * s, 0), rot=(0, 0, -25), bevel=0)


def pinata(m):
    # striped blindfold pushed up on the brow and a stick over the shoulder
    m.torus(.092, .011, RED, 'Cloth', pos=V(0, .286, .098), rot=(-16, 0, 0), rs=6, scale=(1.08, 1, 1.02), colorfn=bands([RED, YEL, GRN, BLU], 0, 40))
    m.beam(V(-.110, .060, .150), V(-.150, .300, .000), .008, '9a6a3a', 'Wood', seg=8, colorfn=bands(['9a6a3a', PINK], 1, 30))
    # star pinata with tissue-paper frills and tassels
    p = V(.120, .135, .145)
    m.ball(.040, PINK, 'Cloth', pos=p, scale=(1, 1, .8), colorfn=bands([PINK, YEL, BLU, GRN], 1, 70))
    for i in range(5):
        a = i / 5 * math.tau
        d = V(math.sin(a), math.cos(a), 0)
        c = RAINBOW[(i * 2) % 7]
        m.beam(p + d * .028, p + d * .085, .022, c, 'Cloth', r2=.004, seg=10, colorfn=bands([c, 'fff6e0'], 0 if abs(d.y) > .5 else 1, 90))
        m.tube([p + d * .085, p + d * .088 + V(0, -.020, 0), p + d * .085 + V(.004, -.038, 0)], .003, RAINBOW[(i * 2 + 3) % 7], 'Cloth', seg=6, curve=2)


def present(m, pos, box='3a8fe0', ribbon=GOLD, size=.085):
    p = V(pos)
    s = size
    m.box((s, s * .9, s), box, 'Paint', pos=p, rot=(0, 20, 0), bevel=.004)
    m.box((s * 1.02, s * .92, s * .22), ribbon, 'Cloth', pos=p, rot=(0, 20, 0), bevel=.002)
    m.box((s * .22, s * .92, s * 1.02), ribbon, 'Cloth', pos=p, rot=(0, 20, 0), bevel=.002)
    t = p + V(0, s * .45 + .008, 0)
    for k in (-1, 1):
        m.torus(.016, .006, ribbon, 'Cloth', pos=t + V(k * .016 * .94, .010, k * .016 * .34), rot=(90, 20, k * 25), seg=12, rs=6, scale=(1, 1, .6))
    m.ball(.009, ribbon, 'Cloth', pos=t + V(0, .004, 0))


def gift_giver(m):
    present(m, (.120, .095, .135), '3a8fe0', GOLD, .090)
    # a giant gift bow worn as a hat
    p = CROWN + V(0, .004, -.004)
    for s in (-1, 1):
        m.torus(.034, .013, PINK, 'Cloth', pos=p + V(s * .036, .022, 0), rot=(90, 0, s * 30), seg=14, rs=6, scale=(1, 1, .6))
        m.tube([p + V(s * .004, 0, .010), p + V(s * .020, -.020, .030), p + V(s * .030, -.040, .036)], .007, PINK, 'Cloth', flat=.3, curve=3)
    m.ball(.018, PINK, 'Cloth', pos=p + V(0, .012, .004))


def ceilidh(m):
    # flared twirling tartan skirt, white blouse, big red hair ribbon
    prof = [(.146, .118), (.152, .104), (.163, .084), (.174, .060), (.178, .048)]
    m.lathe(prof, 'ffffff', TARTAN_RED, pos=(0, 0, -.006), scale=(1.03, 1, 1.10), seg=24, exact=True, smooth=False, uvs=12,
            colorfn=None)
    m.torus(.177, .006, 'f6f2ea', 'Cloth', pos=(0, .048, -.006), scale=(1.03, 1, 1.10), seg=24, rs=6)
    m.cyl(.146, .014, '2a4a2e', 'Cloth', pos=(0, .120, -.006), scale=(1.03, 1, 1.10), caps=False)
    front_wrap(m, 'fbf8f4', .100, .178, arc=130)
    p = CROWN + V(.040, -.006, -.020)
    for s in (-1, 1):
        m.ball(.026, RED, 'Cloth', pos=p + V(s * .026, .010, 0), scale=(1.2, .8, .45), rot=(0, 0, s * 25))
        m.tube([p, p + V(s * .012, -.040, -.020), p + V(s * .020, -.080, -.030)], .008, RED, 'Cloth', flat=.3, curve=3)
    m.ball(.012, RED, 'Cloth', pos=p + V(0, .010, .004))


def limbo(m):
    # grass skirt, hibiscus by the ear, striped limbo pole
    rng = random.Random(3)
    for i in range(26):
        a = i / 26 * math.tau
        x, z = math.sin(a) * .158, math.cos(a) * .170 - .006
        c = ('6fbf4a', 'a8d65a', '4f9a3a')[i % 3]
        m.box((.022, .070, .004), c, 'Cloth', pos=(x, .060, z), rot=(rng.uniform(-6, 6) - 8 * math.cos(a), math.degrees(a), 0), taper=(.5, 1), bevel=0)
    m.cyl(.150, .014, 'c9a46a', 'Cloth', pos=(0, .098, -.006), scale=(1.03, 1, 1.12), caps=False, colorfn=bands(['c9a46a', 'a88a50'], 0, 120))
    p = V(.095, .282, .120)
    for i in range(5):
        a = i / 5 * math.tau
        m.ball(.016, 'f0507a', 'Cloth', pos=p + V(math.sin(a) * .017, math.cos(a) * .017, 0), scale=(1, 1, .4))
    m.ball(.008, YEL, 'Cloth', pos=p + V(0, 0, .006))
    m.beam(V(.085, .040, .180), V(.200, .360, .020), .010, 'ffffff', 'Paint', seg=10, colorfn=bands([RED, 'ffffff'], 1, 30))


def party_animal(m):
    sunglasses(m, '24201e', '1c1c24')
    for i in range(18):
        a = i / 18 * math.tau
        m.ball(.018, RAINBOW[i % 4 * 2 % 7], 'Cloth', pos=V(math.sin(a) * .124, .148 - math.cos(a) * .026, .040 + math.cos(a) * .122), scale=(1, .7, 1))
    # party blower unrolling from the mouth
    a = V(0, .148, .236)
    m.cyl(.008, .022, 'f6f2ea', 'Plastic', pos=a + V(0, 0, .006), rot=(90, 0, 0), seg=8)
    pts = [a + V(0, 0, .016), a + V(.004, .002, .060), a + V(.012, -.006, .092), a + V(.030, -.026, .100), a + V(.036, -.040, .084), a + V(.024, -.044, .072)]
    m.tube(pts, .011, YEL, 'Paint', curve=3, flat=.35, colorfn=bands([YEL, BLU], 2, 80))
    party_hat(m, BLU, GRN, YEL, h=.10, r=.036, roll=12, pos=CROWN + V(-.020, -.006, -.004))


TYPES = [
    T('Birthday Coo', 'ginger', birthday),
    T('Disco Diva', 'black', disco, price=2),
    T('Graduate', 'dun', graduate),
    T('Bride', 'red', bride, price=2),
    T('Groom', 'silver', groom),
    T('Balloon Bunch', 'white', balloon_bunch),
    T('Confetti Popper', 'brindle', confetti_popper),
    T('Karaoke Star', 'ginger', karaoke),
    T('Pinata Basher', 'dun', pinata),
    T('Gift Giver', 'black', gift_giver),
    T('Ceilidh Dancer', 'white', ceilidh),
    T('Limbo Champ', 'brindle', limbo),
    T('Party Animal', 'pink', party_animal),
]
