from wardrobe import *
from catalogue import T

CATEGORY = 'Pirates'
WOOD, WOODD, IRON, PARCH = '8a5a32', '5e3b20', '2e2e33', 'efdcae'
GHOST = ('bfeee2', 'eafff8', '7cc4b8')   # custom pale fur for the ghost


# ---- pirate costume pieces -------------------------------------------------------------------------
def tricorn(m, color=BLACK, trim=GOLD, pos=CROWN, R=.118, h=.058, tilt=-8, mat='Cloth', badge=True):
    """Three-cornered hat: three upturned brim walls meeting in points, one point to the front."""
    p = V(pos) + V(0, -.006, 0)
    rot = (tilt, 0, 0)
    m.ball(.064, color, mat, pos=p + V(0, .016, -.004), scale=(1, .80, 1), rot=rot)
    n = 8
    bottoms, tops, ring = [], [], []
    for k in range(3):
        for i in range(n + (1 if k == 2 else 0)):
            t = i / n
            th = math.radians(k * 120 + t * 120)
            rb = R * (1 - .42 * math.sin(math.pi * t))
            bottoms.append(V(math.sin(th) * rb, 0, math.cos(th) * rb))
            rt = rb + .012 * math.sin(math.pi * t)
            tops.append(V(math.sin(th) * rt, .004 + h * math.sin(math.pi * t) ** .7, math.cos(th) * rt))
    N = len(bottoms)
    verts = bottoms + tops + [V(0, 0, 0)]
    faces = [(i, i + 1, N + i + 1, N + i) for i in range(N - 1)] + [(N * 2, i + 1, i) for i in range(N - 1)]
    m.poly(verts, faces, color, mat, pos=p, rot=rot, recalc=False)
    m.poly([v * .99 + V(0, .002, 0) for v in verts], [f[::-1] for f in faces], color, mat, pos=p, rot=rot, recalc=False)
    if trim:
        m.tube(tops, .005, trim, 'Cloth', pos=p, rot=rot, seg=6)
    if badge:
        q = p + V(0, .040, .056)
        m.ball(.014, WHITE, 'Plastic', pos=q, scale=(1, 1.05, .45), rot=rot)
        for s in (-1, 1):
            m.beam(q + V(-.016 * s, -.024, .004), q + V(.016 * s, -.004, .004), .0035, WHITE, 'Plastic', seg=6)


def bandana(m, color='c23a3a', colorfn=None, tails=True):
    """Pirate headscarf pulled down over the crown, knotted at the side with two tails."""
    p = CROWN + V(0, -.030, -.012)
    m.ball(.090, color, 'Cloth', pos=p, scale=(1.10, .74, 1.12), rot=(-20, 0, 0), colorfn=colorfn)
    m.torus(.088, .010, color, 'Cloth', pos=p + V(0, -.012, .006), rot=(-20, 0, 0), rs=8, seg=20, scale=(1.08, 1, 1.08), colorfn=colorfn)
    if tails:
        k = p + V(-.090, -.012, -.030)
        m.ball(.020, color, 'Cloth', pos=k, colorfn=colorfn)
        m.tube([k, k + V(-.022, -.030, .010), k + V(-.026, -.070, .016)], [.016, .014, .007], color, 'Cloth', flat=.35, curve=2, colorfn=colorfn)
        m.tube([k, k + V(-.016, -.035, -.024), k + V(-.012, -.062, -.034)], [.016, .014, .007], color, 'Cloth', flat=.35, curve=2, colorfn=colorfn)


def eyepatch(m, side=1):
    e = EYER if side > 0 else EYEL
    m.ball(.026, BLACK, 'Cloth', pos=e + V(0, .004, .020), scale=(1.1, 1.0, .35))
    m.torus(.112, .004, BLACK, 'Cloth', pos=V(0, .236, .090), rot=(-14, 0, side * 22), rs=6, seg=20, scale=(1, 1, 1.05))


def earring(m, side=-1, color=GOLD, r=.014):
    m.torus(r, .003, color, 'Metal', pos=V(side * .122, .200, .095), rot=(0, 90, 0), rs=6, seg=12)


def coat(m, color='a8262e', trim=GOLD, lapels=None):
    front_wrap(m, color, .062, .178, arc=180, lapels=lapels or trim, buttons_=trim)
    for s in (-1, 1):
        m.tube([V(s * .110, .178, .095), V(s * .150, .120, .060), V(s * .155, .060, .040)], .006, trim, 'Cloth', curve=2)


def parrot(m, pos, color='3aa84a', wing='2f6fd0', belly='f2c22e', face='e8402e', scale=1.0, yaw=0):
    """A chunky parrot sitting upright, facing forwards."""
    k = scale
    p = V(pos)
    rot = (0, yaw, 0)
    R = Euler((0, math.radians(yaw), 0), 'YXZ').to_matrix()
    q = lambda x, y, z: p + R @ V(x * k, y * k, z * k)
    m.ball(.032 * k, color, 'Plastic', pos=q(0, .030, 0), scale=(.9, 1.25, .95), rot=rot)
    m.ball(.022 * k, belly, 'Plastic', pos=q(0, .022, .014), scale=(.85, 1.2, .6), rot=rot)
    m.ball(.026 * k, face, 'Plastic', pos=q(0, .078, .004), rot=rot)
    m.cyl(.011 * k, .026 * k, '2b2b33', 'Plastic', pos=q(0, .072, .032), r2=.002, rot=(100, yaw, 0), seg=8)
    for s in (-1, 1):
        m.ball(.008 * k, WHITE, 'Plastic', pos=q(s * .016, .086, .016), scale=(1, 1, .6), rot=rot)
        m.ball(.0045 * k, BLACK, 'Plastic', pos=q(s * .018, .087, .020), rot=rot)
        m.ball(.018 * k, wing, 'Plastic', pos=q(s * .026, .028, -.006), scale=(.45, 1.4, .9), rot=(10, yaw, s * 8))
    m.tube([q(0, .010, -.020), q(0, -.020, -.040), q(0, -.050, -.050)], [.014 * k, .010 * k, .004 * k], wing, 'Plastic', flat=.4, curve=2)
    m.tube([q(-.006, .006, -.022), q(-.010, -.024, -.046), q(-.012, -.048, -.058)], [.008 * k, .006 * k, .003 * k], face, 'Plastic', flat=.4, curve=2)


def plume(m, base, color=WHITE, k=1.0, side=1):
    pts = [base, base + V(side * .030 * k, .050 * k, -.020 * k), base + V(side * .050 * k, .080 * k, -.070 * k), base + V(side * .045 * k, .070 * k, -.130 * k)]
    m.tube(pts, [.008 * k, .026 * k, .022 * k, .004 * k], color, 'Cloth', flat=.35, curve=3, seg=10)


def cutlass(m, hilt, tip, blade=SILVER, guard=GOLD):
    h, t = V(hilt), V(tip)
    d = (t - h).normalized()
    mid = h.lerp(t, .5) + V(.012, 0, 0)
    m.tube([h + d * .018, mid, t], [.016, .019, .004], blade, 'Metal', flat=.22, curve=3, seg=8)
    m.torus(.022, .004, guard, 'Metal', pos=h + d * .010, rot=(0, 90, 0), arc=.55, seg=10, rs=6)
    m.beam(h - d * .040, h + d * .012, .007, '4a2a1a', 'Wood', seg=8)
    m.ball(.010, guard, 'Metal', pos=h - d * .044)


# ---- types -----------------------------------------------------------------------------------------
def captain(m):
    tricorn(m, '1e1c22', GOLD, R=.128, h=.064)
    coat(m, 'b0262e', GOLD)
    # hook hand and a curly moustache
    hp = held(1, .02, -.02)
    m.cyl(.026, .030, GOLD, 'Metal', pos=hp, r2=.020, rot=(70, 0, 0), seg=12)
    m.torus(.022, .005, SILVER, 'Metal', pos=hp + V(0, .040, .032), rot=(0, 90, 0), arc=.6, seg=12, rs=6)
    m.beam(hp + V(0, .005, .018), hp + V(0, .040, .028), .005, SILVER, 'Metal', seg=6)
    moustache(m, '2b201a')


def parrot_pal(m):
    parrot(m, CROWN + V(.004, .008, -.004), scale=1.45)
    front_wrap(m, '2f4f8a', .070, .172, arc=150, buttons_=GOLD)
    earring(m, -1)
    earring(m, 1)


def deckhand(m):
    beanie(m, '2f4f8a', cuff='243e6e')
    front_wrap(m, WHITE, .062, .178, arc=180, colorfn=stripes(WHITE, 'c23a3a', 'y', 95))
    # swabbing the deck: a mop with its head on the floor, and a wooden bucket
    a, b = V(.110, .290, .110), V(.170, .040, .250)
    m.beam(a, b, .007, 'b08a5a', 'Wood', seg=8)
    m.cyl(.022, .022, 'c23a3a', 'Cloth', pos=b, seg=10)
    for i in range(7):
        ang = i / 7 * math.tau
        m.tube([b + V(0, -.004, 0), b + V(math.sin(ang) * .040, -.025, math.cos(ang) * .040), b + V(math.sin(ang) * .070, -.036, math.cos(ang) * .070)],
               [.012, .011, .009], 'e8e0cc', 'Cloth', curve=2, seg=6)
    bq = V(-.160, .040, .150)
    m.cyl(.040, .075, WOOD, 'Wood', pos=bq, r2=.046, seg=16)
    for y in (-.022, .022):
        m.torus(.044 + y * .12, .004, IRON, 'Metal', pos=bq + V(0, y, 0), rs=6, seg=16)
    m.cyl(.040, .004, '8fc8e0', 'Plastic', pos=bq + V(0, .032, 0), seg=16)


def lookout(m):
    # a crow's-nest barrel on the head, with a mast and a black flag
    p = CROWN + V(0, -.010, -.006)
    m.lathe([(.064, 0), (.072, .030), (.066, .062), (0, .062)], WOOD, 'Wood', pos=p, seg=16,
            colorfn=lambda c, _: col(WOODD) if math.sin(math.atan2(c.x, c.z - p.z) * 16) > .7 else col(WOOD))
    for y in (.010, .052):
        m.torus(.070 if y < .03 else .068, .004, IRON, 'Metal', pos=p + V(0, y, 0), rs=6, seg=16)
    m.beam(p + V(0, .060, 0), p + V(0, .200, 0), .006, WOODD, 'Wood', seg=8)
    fl = p + V(0, .196, 0)
    m.poly([fl, fl + V(.075, -.012, .010), fl + V(0, -.050, 0)], [(0, 1, 2)], '1e1c22', 'Cloth', smooth=False, recalc=False)
    m.poly([fl, fl + V(0, -.050, 0), fl + V(.075, -.012, .010)], [(0, 1, 2)], '1e1c22', 'Cloth', smooth=False, recalc=False)
    m.ball(.008, WHITE, 'Plastic', pos=fl + V(.026, -.022, .006), scale=(1, 1, .4))
    e = EYER + V(0, .004, .030)
    d = V(.25, .12, 1).normalized()
    segs = [(.026, .070, '6b3a1f', 'Cloth'), (.021, .070, 'd9a441', 'Metal'), (.017, .065, 'd9a441', 'Metal')]
    cur = e
    for r, L, c, mt in segs:
        m.beam(cur, cur + d * L, r, c, mt, seg=12)
        m.torus(r + .001, .003, 'b8862a', 'Metal', pos=cur + d * L, rot=(math.degrees(math.asin(-d.y)) + 90, math.degrees(math.atan2(d.x, d.z)), 0), rs=6, seg=12)
        cur = cur + d * L
    front_wrap(m, '2f5a3a', .070, .172, arc=150, buttons_=GOLD)


def treasure(m):
    crown(m, GOLD, 'c23a4a', r=.050)
    # open chest in front, spilling gold
    c = V(0, .050, .225)
    m.box((.180, .085, .100), WOOD, 'Wood', pos=c, bevel=.008)
    for x in (-.060, .060):
        m.box((.016, .088, .104), GOLD, 'Metal', pos=c + V(x, 0, 0), bevel=.003)
    m.box((.030, .026, .010), GOLD, 'Metal', pos=c + V(0, .022, .052), bevel=.003)
    hinge = c + V(0, .044, -.050)
    m.box((.180, .016, .100), WOODD, 'Wood', pos=hinge + V(0, .030, -.050 + .044), rot=(-62, 0, 0), bevel=.006)
    m.ball(.082, GOLD, 'Metal', pos=c + V(0, .040, 0), scale=(1.0, .35, .55))
    for i, (x, z, a) in enumerate(((-.05, .03, 20), (.03, .04, -30), (.06, -.01, 50), (-.02, -.02, 10), (.09, .07, 70), (-.10, .06, -40))):
        m.cyl(.014, .004, 'f2c84a', 'Metal', pos=c + V(x, .066 - abs(x) * .2, z), rot=(a, 0, a * .5), seg=12)
    m.ball(.014, 'c23a4a', 'Glass', pos=c + V(.030, .070, .010))
    m.ball(.012, '3a8fd6', 'Glass', pos=c + V(-.040, .068, -.010))
    m.tube([c + V(-.090, .060, .020), c + V(-.096, .020, .056), c + V(-.090, -.020, .060)], .007, 'fbf6ee', 'Plastic', curve=2,
           colorfn=lambda q, _: col('fbf6ee') if math.sin(q.y * 500) > 0 else col('e8e0cc'))


def cannoneer(m):
    bandana(m, '2b2b33', colorfn=spots('2b2b33', 'c23a3a', 70, .4))
    # a wee cannon on a wheeled carriage, with a stack of balls
    c = V(.205, .060, .060)
    m.box((.060, .040, .140), WOOD, 'Wood', pos=c + V(0, -.012, 0), bevel=.006)
    for z in (-.045, .045):
        for s in (-1, 1):
            m.cyl(.032, .012, WOODD, 'Wood', pos=c + V(s * .036, -.026, z), rot=(0, 0, 90), seg=12, bevel=.003)
    m.lathe([(0, -.090), (.036, -.090), (.042, -.080), (.034, -.060), (.030, .040), (.034, .050), (.034, .070), (.024, .072), (.020, .062), (0, .062)],
            IRON, 'Metal', pos=c + V(0, .028, .010), rot=(80, 0, 0), seg=16)
    m.ball(.020, IRON, 'Metal', pos=c + V(0, .040, -.085))
    for i, (x, z, y) in enumerate(((-.03, .0, 0), (.01, .0, 0), (-.01, .03, 0), (-.01, .012, .028))):
        m.ball(.020, IRON, 'Metal', pos=V(-.170 + x, .020 + y, .130 + z))
    front_wrap(m, 'e8dcc0', .062, .172, arc=170, lapels='7a4a2a')
    belt(m)


def peg_leg(m):
    # one wooden peg instead of a front leg, an eye patch and a long purple coat-tail scarf
    for x in (-1, 1):
        for z in (-1, 1):
            p = (x * .068, .022, z * .070 - .012)
            if x == 1 and z == 1:
                m.cyl(.026, .020, '43261a', 'Fur', pos=(p[0], .040, p[2]), r2=.030, seg=12)
                m.cyl(.012, .036, 'a87a4a', 'Wood', pos=(p[0], .016, p[2]), r2=.016, seg=10)
                m.cyl(.018, .008, '6b4a2a', 'Wood', pos=(p[0], .028, p[2]), seg=10)
            else:
                m.cyl(.030, .030, '43261a', 'Fur', pos=(p[0], .026, p[2]), r2=.033, seg=12)
                m.cyl(.031, .014, '3b2a22', 'Horn', pos=(p[0], .007, p[2]), bevel=.004, seg=12)
    eyepatch(m, 1)
    bandana(m, '6a3d9a', colorfn=spots('6a3d9a', 'f6f2ea', 80, .45))
    earring(m, -1)
    # wooden crutch under the arm
    t = V(.150, .175, .090)
    m.beam(t + V(0, -.004, 0), V(.165, .004, .150), .007, 'a87a4a', 'Wood', seg=8)
    m.beam(t + V(-.004, -.004, -.024), t + V(.004, -.004, .024), .009, '6b4a2a', 'Wood', seg=8)
    front_wrap(m, 'f6f2ea', .062, .172, arc=150)
    sash(m, 'c23a3a')


def navigator(m):
    # sideways bicorne and an unrolled treasure map
    p = CROWN + V(0, -.004, -.006)
    for s in (-1, 1):
        m.poly([p + V(-.125, 0, s * .010), p + V(.125, 0, s * .010), p + V(.080, .050, s * .006), p + V(0, .072, s * .004), p + V(-.080, .050, s * .006)],
               [(0, 1, 2, 3, 4)] if s > 0 else [(0, 4, 3, 2, 1)], '1d2f52', 'Cloth', smooth=False, recalc=False)
    m.ball(.060, '1d2f52', 'Cloth', pos=p + V(0, .012, 0), scale=(1.8, .9, .38))
    m.tube([p + V(-.125, .002, .012), p + V(-.080, .052, .012), p + V(0, .074, .012), p + V(.080, .052, .012), p + V(.125, .002, .012)], .004, GOLD, 'Cloth', curve=3, seg=6)
    m.cyl(.012, .006, GOLD, 'Metal', pos=p + V(.040, .034, .014), rot=(90, 0, 0), seg=12)
    # the map: a curled parchment held in front
    c = V(0, .095, .200)
    w, h, rows, cols_ = .190, .110, 2, 8
    vs = []
    for j in range(rows + 1):
        for i in range(cols_ + 1):
            x = (i / cols_ - .5) * w
            vs.append(c + V(x, (j / rows - .5) * h, -abs(x) * .25 + .010 * math.sin(i)))
    fs = [(j * (cols_ + 1) + i, j * (cols_ + 1) + i + 1, (j + 1) * (cols_ + 1) + i + 1, (j + 1) * (cols_ + 1) + i) for j in range(rows) for i in range(cols_)]
    m.poly(vs, fs, PARCH, 'Paint', recalc=False, rot=(0, 0, 0))
    m.poly([v + V(0, 0, -.003) for v in vs], [f[::-1] for f in fs], 'd9c08a', 'Paint', recalc=False)
    for s in (-1, 1):
        m.cyl(.011, h + .012, 'd9c08a', 'Paint', pos=c + V(s * w / 2, 0, -w * .125), seg=10)
    m.text('X', .036, 'c23a3a', pos=c + V(.040, .010, .009), rot=(0, 180, 0), depth=.003)
    m.tube([c + V(-.060, -.030, .006), c + V(-.020, .010, .008), c + V(.010, -.020, .008), c + V(.036, .008, .008)], .0025, '7a4a2a', 'Paint', curve=3, seg=6)
    m.rock((.040, .022, .006), '6aa84a', pos=c + V(-.050, .025, .006), seed=3, bevel=.002)
    front_wrap(m, '1d2f52', .110, .178, arc=170, lapels=GOLD)


def cook(m):
    bandana(m, WHITE, colorfn=spots(WHITE, 'c23a3a', 90, .42))
    apron(m, 'efe6d2')
    # a big black galley pot of stew with a ladle
    c = V(0, .070, .225)
    m.lathe([(0, -.040), (.050, -.040), (.064, -.020), (.066, .020), (.062, .036), (.070, .040), (.066, .044), (.058, .040), (.056, .010), (0, .010)],
            IRON, 'Metal', pos=c, seg=20)
    m.cyl(.057, .006, 'c8642a', 'Paint', pos=c + V(0, .030, 0), seg=20)
    for x, z, col_ in ((-.02, .01, 'f2c22e'), (.025, -.015, '6aa84a'), (.01, .025, 'e8402e')):
        m.ball(.011, col_, 'Plastic', pos=c + V(x, .034, z), scale=(1, .6, 1))
    for s in (-1, 1):
        m.torus(.014, .004, IRON, 'Metal', pos=c + V(s * .072, .030, 0), rot=(90, 0, 0), arc=.5, rs=6, seg=8)
    m.beam(c + V(.020, .020, -.010), c + V(.060, .150, -.050), .006, 'b8b8b8', 'Metal', seg=8)
    m.cyl(.022, .012, 'b8b8b8', 'Metal', pos=c + V(.018, .030, -.008), seg=12)


def ghost_pirate(m):
    GL, GD = 'a8f0d8', '6fcab8'
    tricorn(m, '3a3a44', GL, R=.124, badge=True)
    cape(m, GL, 'e8fff4', length=.20)
    lp = V(-.160, .190, .120)
    m.beam(lp + V(0, .060, 0), V(-.110, .140, .110), .005, '5a6a6a', 'Metal', seg=6)
    m.cyl(.034, .064, '9effc8', 'Emit', pos=lp, seg=12)
    m.cyl(.036, .012, '5a6a6a', 'Metal', pos=lp + V(0, .036, 0), r2=.016, seg=12)
    m.cyl(.036, .010, '5a6a6a', 'Metal', pos=lp + V(0, -.034, 0), seg=12)
    m.torus(.012, .003, '5a6a6a', 'Metal', pos=lp + V(0, .052, 0), rot=(90, 0, 0), rs=6, seg=10)


def swashbuckler(m):
    bandana(m, 'd8343a')
    earring(m, -1, r=.018)
    front_wrap(m, 'f6f2ea', .062, .178, arc=170, lapels='f6f2ea')
    sash(m, '2b2b33')
    cutlass(m, V(.150, .140, .160), V(.200, .420, .140))


def pirate_queen(m):
    wide_hat(m, '8a1e3a', GOLD, brim=.135, curl=.040, h=.062)
    plume(m, CROWN + V(-.050, .040, .010), 'f6f2ea', 1.2, -1)
    plume(m, CROWN + V(-.040, .040, .000), 'e88ab0', .9, -1)
    for s in (-1, 1): earring(m, s, r=.017)
    front_wrap(m, '4a2a6a', .062, .178, arc=180, lapels=GOLD, buttons_=GOLD)
    beads_y = .152
    m.torus(.112, .006, GOLD, 'Metal', pos=V(0, beads_y, .045), rs=6, seg=28, scale=(1.05, 1, 1.05))
    m.ball(.014, 'c23a4a', 'Glass', pos=V(0, beads_y - .016, .162))


TYPES = [
    T('Captain', 'ginger', captain, price=2),
    T('Parrot Pal', 'white', parrot_pal),
    T('Deckhand', 'dun', deckhand),
    T('Lookout', 'silver', lookout),
    T('Treasure Keeper', 'black', treasure),
    T('Cannoneer', 'silver', cannoneer),
    T('Peg Leg', 'brindle', peg_leg, legs=False),
    T('Navigator', 'red', navigator),
    T('Galley Cook', 'red', cook),
    T('Ghost Pirate', GHOST, ghost_pirate, price=2),
    T('Swashbuckler', 'brindle', swashbuckler),
    T('Pirate Queen', 'white', pirate_queen),
]
