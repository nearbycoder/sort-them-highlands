from wardrobe import *
from catalogue import T

CATEGORY = 'Warriors'
RED, YEL, BLU, WHT = 'c8302e', 'f2c53a', '2b4e9a', 'f6f2ea'
IRON, BRONZE, WOOD, TOYWOOD = '9aa0a8', 'c8903a', 'a8743e', 'd9b88a'


# ---- local helpers ---------------------------------------------------------------------------------
def blob(m, r, c, mat='Cloth', pos=(0, 0, 0), scale=(1, 1, 1), rot=(0, 0, 0), seg=12, rings=6, **kw):
    """A low-poly UV sphere (Part.ball can't go below 1280 tris once it's bigger than 3 cm)."""
    prof = [(math.sin(math.pi * i / rings) * r, -math.cos(math.pi * i / rings) * r) for i in range(rings + 1)]
    m.lathe(prof, c, mat, pos=pos, rot=rot, scale=scale, seg=seg, exact=True, **kw)


def circle(r, n=16):
    return [(math.cos(i / n * math.tau) * r, math.sin(i / n * math.tau) * r) for i in range(n)]


def wedge(r, a0, a1, n=5):
    return [(0, 0)] + [(math.cos(math.radians(a0 + (a1 - a0) * i / n)) * r, math.sin(math.radians(a0 + (a1 - a0) * i / n)) * r) for i in range(n + 1)]


def wrap_pt(y, a, y0=.080, y1=.180, r=.150, out=.004):
    """A point on the surface of wardrobe.front_wrap (same maths), a little proud of it."""
    t = (y - y0) / (y1 - y0)
    rr = r * (1 + .06 * math.sin(t * math.pi)) - max(0, t - .75) * .10 + out
    a = math.radians(a)
    return V(math.sin(a) * rr * 1.04, y, math.cos(a) * rr * 1.08 + .010)


def wrap_stripe(m, y, color, y0=.080, y1=.180, arc=146, h=.007, mat='Cloth'):
    pts = [wrap_pt(y, (i / 8 - .5) * arc, y0, y1) for i in range(9)]
    m.tube(pts, .003, color, mat, seg=6, flat=h / .003)


def on_wrap(m, outline, color, y, a, y0=.080, y1=.180, mat='Cloth', depth=.004):
    m.prism(outline, depth, color, mat, pos=wrap_pt(y, a, y0, y1, out=.001), rot=(0, a, 0))


SHIELD_AT, SHIELD_YAW = V(.192, .118, .055), 68


def round_shield(m, r, face, paint=None, boss=IRON, rim=None, pos=SHIELD_AT, yaw=SHIELD_YAW):
    """A round shield carried on the right side, its face turned out and forwards. paint(m, c, R) adds decals."""
    R = Matrix.Rotation(math.radians(yaw), 3, 'Y')
    p = V(pos)
    m.prism(circle(r, 20), .010, face, 'Wood', pos=p, rot=(0, yaw, 0))
    if rim: m.torus(r, .005, rim, 'Metal', seg=20, rs=5, matrix=Matrix.Translation(p) @ R.to_4x4() @ Matrix.Rotation(math.pi / 2, 4, 'X'))
    if paint: paint(m, p + R @ V(0, 0, .0052), R)
    if boss: blob(m, r * .24, boss, 'Metal', pos=p + R @ V(0, 0, .006), scale=(1, 1, .6), rot=(0, yaw, 0), seg=12, rings=6)


def toy_sword(m, base, tip, blade=TOYWOOD, guard=WOOD, w=.010, guard_w=.060, grip=.045):
    """A wooden practice sword: flat blade, crossguard, grip and pommel."""
    base, tip = V(base), V(tip)
    d = (tip - base).normalized()
    g = base + d * grip
    side = d.cross(V(0, 0, 1)).normalized()
    L = (tip - d * w - g).length
    m.box((w * 2, L, w * .7), blade, 'Wood', bevel=.002, matrix=Matrix.Translation((g + tip - d * w) / 2) @ V(0, 1, 0).rotation_difference(d).to_matrix().to_4x4())
    m.cyl(w * 1.0, w * 1.6, blade, 'Wood', pos=tip - d * w * .3, r2=.001, seg=4, matrix=Matrix.Translation(tip - d * w * .2) @ V(0, 1, 0).rotation_difference(d).to_matrix().to_4x4() @ Matrix.Diagonal((1, 1, .35, 1)))
    m.beam(g - side * guard_w / 2, g + side * guard_w / 2, .0065, guard, 'Wood', seg=6)
    m.beam(base, g, .0065, '5a3a22', 'Cloth', seg=6)
    blob(m, .011, guard, 'Wood', pos=base, seg=8, rings=4)


def pelt_hood(m, color, ear=None):
    p = V(0, .225, .088)
    blob(m, .128, color, 'Cloth', pos=p + V(0, .004, 0), scale=(1.06, 1.06, 1.0), seg=18, rings=10)
    m.torus(.082, .015, color, 'Cloth', pos=p + V(0, -.010, .088), rot=(82, 0, 0), seg=16, rs=6, scale=(1.05, 1, 1.0))


# ---- the costumes --------------------------------------------------------------------------------
def viking(m):
    # round iron helmet with a nose guard (the coo brings its own horns), painted shield, braided beard
    helmet(m, IRON, rim='7a5a3a')
    for a in (0, 90):
        m.torus(.081, .0055, '7a5a3a', 'Metal', pos=CROWN + V(0, -.020, -.004), rot=(-8, a, 90), seg=12, rs=4, arc=.5)
    m.box((.016, .060, .008), IRON, 'Metal', pos=V(0, .285, .182), rot=(-14, 0, 0), bevel=.003)

    def paint(m, c, R):
        for i, k in enumerate((RED, YEL, RED, YEL)):
            m.prism(wedge(.072, i * 90, i * 90 + 90), .002, k, 'Paint', pos=c, rot=(0, SHIELD_YAW, 0))
    round_shield(m, .078, '7a5a3a', paint, rim='5a5f66')
    for s in (-1, 1):
        pts = [V(s * .022, .128, .205), V(s * .026, .098, .210), V(s * .024, .068, .205)]
        for i, q in enumerate(pts):
            blob(m, .013 - i * .002, 'd86a2a', 'Fur', pos=q, scale=(1, 1.3, 1), seg=8, rings=4)
        blob(m, .007, GOLD, 'Metal', pos=pts[-1] + V(0, -.016, 0), scale=(1, 1.4, 1), seg=6, rings=3)


def shieldmaiden(m):
    # winged helmet, golden plaits, sky-blue cape and a blue swirl shield
    helmet(m, 'd8dce4', rim=GOLD)
    for s in (-1, 1):
        for i in range(3):
            blob(m, .030 - i * .004, WHT, 'Cloth', pos=CROWN + V(s * (.082 + i * .006), .012 + i * .022, -.020 - i * .010), scale=(.35, 1.0 + i * .2, 1.4),
                 rot=(0, 0, -s * (30 + i * 14)), seg=10, rings=5)
    for s in (-1, 1):
        pts = [V(s * .088, .250, .110), V(s * .094, .215, .135), V(s * .090, .180, .150), V(s * .084, .148, .160)]
        for i, q in enumerate(pts):
            blob(m, .014, 'f0c860', 'Fur', pos=q, scale=(1, 1.25, 1), seg=8, rings=4)
        m.torus(.008, .003, BLU, 'Cloth', pos=pts[-1] + V(0, -.010, 0), seg=8, rs=4)
    cape(m, '7cb0e0', WHT, length=.15)

    def paint(m, c, R):
        m.prism(circle(.072, 20), .002, BLU, 'Paint', pos=c, rot=(0, SHIELD_YAW, 0))
        for i in range(3):
            a0 = i * 120
            pts = [c + R @ V(math.cos(math.radians(a0 + t * 12)) * (.016 + t * .0045), math.sin(math.radians(a0 + t * 12)) * (.016 + t * .0045), .002) for t in range(12)]
            m.tube(pts, .004, WHT, 'Paint', seg=4, flat=.4)
    round_shield(m, .076, WHT, paint, boss=GOLD, rim=GOLD)


def legionary(m):
    # steel galea with a red crest, segmented armour, red cape and the big curved scutum
    helmet(m, 'c9ccd2', crest=RED, rim=GOLD)
    for s in (-1, 1):
        m.box((.010, .040, .030), 'c9ccd2', 'Metal', pos=V(s * .080, .270, .150), rot=(0, s * 20, s * 8), bevel=.003)
    front_wrap(m, 'a8adb5', .080, .180, arc=150)
    for y in (.098, .122, .146):
        wrap_stripe(m, y, GOLD, mat='Metal', h=.0035)
    cape(m, RED, '8a1a1a', length=.16)
    # scutum: a tall curved board
    c, yaw = V(.200, .125, .060), 70
    R = Matrix.Rotation(math.radians(yaw), 3, 'Y')
    verts, faces = [], []
    for j, y in enumerate((-.090, .090)):
        for i in range(7):
            a = math.radians((i / 6 - .5) * 70)
            verts.append(c + R @ V(math.sin(a) * .060, y, (math.cos(a) - 1) * .060))
    faces = [(i, i + 1, i + 8, i + 7) for i in range(6)]
    m.poly(verts, faces, RED, 'Paint', recalc=False)
    m.poly([v - R @ V(0, 0, .006) for v in verts], [f[::-1] for f in faces], '8a1a1a', 'Paint', recalc=False)
    for y in (-.088, .088):
        m.tube([c + R @ V(math.sin(math.radians(a)) * .061, y, (math.cos(math.radians(a)) - 1) * .060 + .002) for a in range(-35, 36, 10)], .0035, GOLD, 'Metal', seg=4)
    blob(m, .016, GOLD, 'Metal', pos=c + R @ V(0, 0, .004), scale=(1, 1, .6), rot=(0, yaw, 0), seg=10, rings=5)
    for d in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        m.beam(c + R @ V(d[0] * .020, d[1] * .020, .003), c + R @ V(d[0] * .045, d[1] * .070, .003 - abs(d[0]) * .012), .003, GOLD, 'Metal', seg=4)


def spartan(m):
    # bronze helmet with a tall arching red crest, red cloak, bronze round shield with a lambda
    helmet(m, BRONZE, rim='a8702a')
    m.box((.014, .050, .008), BRONZE, 'Metal', pos=V(0, .288, .180), rot=(-14, 0, 0), bevel=.003)
    pts = [V(0, .355, .150), V(0, .405, .100), V(0, .420, .030), V(0, .400, -.040), V(0, .345, -.080)]
    m.tube(pts, .008, RED, 'Fur', curve=3, seg=8, flat=3.2)
    m.tube([q + V(0, -.012, 0) for q in pts[1:4]], .010, '24201e', 'Cloth', curve=3, seg=6, flat=.6)
    cape(m, RED, '8a1a1a', length=.17)

    def paint(m, c, R):
        m.prism([(-.040, -.035), (-.026, -.035), (0, .028), (.026, -.035), (.040, -.035), (.008, .040), (-.008, .040)], .002, RED, 'Paint', pos=c, rot=(0, SHIELD_YAW, 0))
    round_shield(m, .085, BRONZE, paint, boss=None, rim='a8702a')


def samurai(m):
    # black kabuto with a gold crescent and flared neck guard, red lacquer armour, wooden bokken
    helmet(m, '2a2624', mat='Plastic', rim=GOLD)
    p = CROWN + V(0, -.024, -.010)
    m.lathe([(.082, .006), (.098, -.012), (.112, -.032), (.106, -.034), (.090, -.016), (.078, 0)], '2a2624', 'Plastic', pos=p, rot=(-8, 0, 0), seg=16, exact=True)
    for y in (-.012, -.024):
        m.torus(.096 + (-y) * .7, .0025, GOLD, 'Cloth', pos=p + V(0, y, 0), rot=(-8, 0, 0), seg=16, rs=4)
    f = V(0, .318, .168)
    for s in (-1, 1):
        m.tube([f, f + V(s * .030, .040, .012), f + V(s * .060, .095, .010)], [.007, .006, .003], GOLD, 'Metal', curve=3, seg=6, flat=.45)
    m.cyl(.011, .006, RED, 'Metal', pos=f + V(0, .002, .004), rot=(72, 0, 0), seg=10)
    front_wrap(m, 'b8202e', .080, .180, arc=150)
    for y in (.098, .120, .142, .164):
        wrap_stripe(m, y, GOLD if y == .098 else '1d2a4a', h=.003)
    # curved wooden bokken
    a, b = V(.150, .055, .170), V(.205, .390, .140)
    pts = [a.lerp(b, t) + V(.018 * math.sin(t * math.pi), 0, 0) for t in (0, .25, .5, .75, 1)]
    m.tube(pts, .0075, TOYWOOD, 'Wood', curve=3, seg=6, flat=.45)
    m.cyl(.016, .004, '24201e', 'Wood', pos=a.lerp(b, .17) + V(.008, 0, 0), rot=(0, 0, -10), seg=10)


def ninja(m):
    # black hood with a red headband, black suit with a red sash, foam stars and a wooden bo staff
    pelt_hood(m, '24201e')
    m.torus(.124, .008, RED, 'Cloth', pos=V(0, .285, .088), rot=(-14, 0, 0), seg=18, rs=6, scale=(1.08, 1, 1.0))
    for s in (-1, 1):
        m.tube([V(s * .010, .275, -.035), V(s * .030, .250, -.070), V(s * .040, .210, -.080)], .007, RED, 'Cloth', curve=3, seg=5, flat=.4)
    front_wrap(m, '24201e', .065, .182, arc=165)
    belt(m, RED, RED, y=.080)
    for a in (-20, 22):
        on_wrap(m, star_outline(.016, 4, .38), 'b8bcc4', .100, a, .065, .182, mat='Metal', depth=.004)
    m.beam(V(-.160, .040, -.110), V(.170, .440, -.040), .0065, WOOD, 'Wood', seg=8)


def clansman(m):
    # blue woad warpaint, tartan plaid and kilt, a wooden claymore taller than the coo
    for s in (-1, 1):
        for i in range(2):
            blob(m, .010, '2a5ac8', 'Skin', pos=V(s * (.066 + i * .006), .208 - i * .022, .178 - i * .012), scale=(.6, 1.0, .5), rot=(0, s * 30, s * 35), seg=8, rings=4)
    blob(m, .012, '2a5ac8', 'Skin', pos=V(0, .204, .214), scale=(1.8, .45, .4), seg=8, rings=4)
    sash(m, mat=TARTAN_GREEN)
    kilt(m, TARTAN_GREEN, sporran=True)
    toy_sword(m, V(.185, .035, .165), V(.185, .470, .145), w=.012, guard_w=.090, grip=.060)


def archer(m):
    # feathered green cap, quiver of arrows on the back, longbow in hand
    G = '3f7a3a'
    p = CROWN + V(0, .002, -.004)
    blob(m, .070, G, pos=p + V(0, .012, -.006), scale=(.95, .55, 1.35), rot=(-14, 0, 0), seg=14, rings=7)
    m.lathe([(0, 0), (.040, 0), (.010, .050), (0, .052)], G, 'Cloth', pos=p + V(0, .018, .010), rot=(-30, 0, 0), scale=(1, 1, .8), seg=10, exact=True)
    m.tube([p + V(.040, .020, -.020), p + V(.075, .070, -.060), p + V(.080, .120, -.110)], [.008, .007, .002], RED, 'Cloth', curve=3, seg=6, flat=.3)
    front_wrap(m, G, .075, .178, arc=150)
    belt(m, '6a4024', GOLD, y=.078)
    # quiver
    q0, q1 = V(-.075, .110, -.135), V(-.110, .270, -.105)
    m.beam(q0, q1, .024, '6a4024', 'Cloth', seg=10)
    for i, (dx, dz) in enumerate(((0, 0), (.012, .010), (-.010, .012))):
        t = q1 + V(dx, .040 + i * .010, dz)
        m.beam(q1 + V(dx, -.020, dz), t, .0025, TOYWOOD, 'Wood', seg=4)
        m.prism([(0, -.018), (.010, -.024), (.010, .004), (0, .008)], .002, [RED, WHT, RED][i], 'Cloth', pos=t + V(0, -.010, 0), rot=(0, 30, 0))
    m.tube([V(-.100, .190, .060), V(-.030, .200, .150), V(.060, .150, .150), V(.110, .080, .110)], .006, '6a4024', 'Cloth', curve=3, seg=5, flat=.4)
    # longbow on the right
    M = Matrix.Translation(V(.070, .210, .170)) @ Matrix.Rotation(math.radians(-25), 4, 'Y') @ Matrix.Rotation(math.radians(90), 4, 'X') @ Matrix.Rotation(math.radians(81), 4, 'Y')
    m.torus(.150, .0055, WOOD, 'Wood', seg=12, rs=6, arc=.45, matrix=M)
    t, b = M @ V(math.cos(math.radians(81)) * .150, 0, math.sin(math.radians(81)) * .150), M @ V(math.cos(math.radians(-81)) * .150, 0, math.sin(math.radians(-81)) * .150)
    m.beam(t, b, .0012, WHT, 'Cloth', seg=4)
    m.cyl(.0075, .030, '24201e', 'Cloth', pos=M @ V(.150, 0, 0), rot=(0, 0, 0), seg=8)


def gladiator(m):
    # broad-brimmed bronze helmet with a tall feather crest, wide belt, small round shield, wooden rudis
    helmet(m, BRONZE, rim='a8702a')
    m.cyl(.098, .006, BRONZE, 'Metal', pos=CROWN + V(0, -.018, -.004), rot=(-8, 0, 0), seg=20, bevel=.002)
    for i, k in enumerate((RED, YEL, RED, YEL, RED)):
        a = (i - 2) * 24
        blob(m, .024, k, 'Cloth', pos=CROWN + V(0, .085 + math.cos(math.radians(a)) * .025, -.010 + math.sin(math.radians(a)) * .050), scale=(.35, 1.8, .7),
             rot=(a, 0, 0), seg=8, rings=5)
    for s in (-1, 1):
        blob(m, .016, WHT, 'Cloth', pos=CROWN + V(s * .078, .040, -.010), scale=(.4, 2.2, .6), rot=(0, 0, -s * 15), seg=8, rings=5)
    m.cyl(.150, .034, '6a4024', 'Cloth', pos=V(0, .085, -.008), scale=(1.03, 1, 1.10), caps=False, seg=24)
    m.cyl(.152, .006, GOLD, 'Metal', pos=V(0, .100, -.008), scale=(1.03, 1, 1.10), caps=False, seg=24)

    def paint(m, c, R):
        m.prism(circle(.045, 18), .002, RED, 'Paint', pos=c, rot=(0, SHIELD_YAW, 0))
    round_shield(m, .058, GOLD, paint, boss=GOLD, pos=V(.190, .135, .075))
    toy_sword(m, V(-.150, .070, .150), V(-.190, .250, .190), w=.010, guard_w=.040, grip=.035)


def musketeer(m):
    # wide cavalier hat with a big white plume, blue tabard with a cross, lace collar, foam rapier
    wide_hat(m, '1d2a5a', GOLD, brim=.120, crown_r=.055, h=.055, curl=.030, tilt=-10)
    for i in range(5):
        t = i / 4
        blob(m, .036 - t * .012, WHT, 'Cloth', pos=CROWN + V(.050 - t * .090, .062 + math.sin(t * math.pi) * .045, -.010 - t * .080), scale=(.7, .7, 1.6),
             rot=(0, 40 + t * 40, 0), seg=8, rings=5)
    front_wrap(m, '2b4e9a', .075, .180, arc=150)
    on_wrap(m, [(-.006, -.040), (.006, -.040), (.006, -.006), (.030, -.006), (.030, .006), (.006, .006), (.006, .028), (-.006, .028), (-.006, .006),
                (-.030, .006), (-.030, -.006), (-.006, -.006)], WHT, .122, 0)
    for s in (-1, 1):
        m.poly([V(s * .004, .166, .150), V(s * .066, .170, .126), V(s * .044, .138, .156)], [(0, 1, 2)], WHT, 'Cloth', smooth=False)
        m.poly([V(s * .004, .166, .147), V(s * .066, .170, .123), V(s * .044, .138, .153)], [(0, 2, 1)], WHT, 'Cloth', smooth=False)
    moustache(m, '24201e', 'curly')
    blob(m, .010, '24201e', 'Fur', pos=MUZZLE + V(0, -.050, -.010), scale=(1, 1.6, 1), seg=8, rings=4)
    # rapier with a gold cup guard
    a, b = V(.160, .070, .175), V(.220, .410, .195)
    d = (b - a).normalized()
    m.beam(a + d * .040, b, .0035, 'd8dce4', 'Plastic', seg=6)
    m.lathe([(0, 0), (.020, .004), (.024, .014), (0, .010)], GOLD, 'Metal', pos=a + d * .035, seg=12, exact=True,
            matrix=Matrix.Translation(a + d * .030) @ V(0, 1, 0).rotation_difference(d).to_matrix().to_4x4())
    m.beam(a, a + d * .032, .005, '5a3a22', 'Cloth', seg=6)
    blob(m, .008, GOLD, 'Metal', pos=a, seg=6, rings=3)


def winged_hussar(m):
    # spiked helmet with a nose guard, crimson coat, and the great feathered wings rising behind
    helmet(m, 'd8dce4', spike=True, rim=GOLD)
    m.box((.012, .055, .008), 'd8dce4', 'Metal', pos=V(0, .288, .182), rot=(-14, 0, 0), bevel=.003)
    for i in range(3):
        blob(m, .050 - i * .006, 'd8dce4', 'Metal', pos=CROWN + V(0, -.030 - i * .020, -.070 - i * .012), scale=(1.1, .3, .7), rot=(30, 0, 0), seg=12, rings=5)
    front_wrap(m, '9a1a2a', .075, .182, arc=160, buttons_=GOLD)
    for y in (.105, .130, .155):
        m.tube([wrap_pt(y, -24, .075, .182), wrap_pt(y, 24, .075, .182)], .0025, GOLD, 'Cloth', seg=4)
    for s in (-1, 1):
        base = V(s * .060, .150, -.125)
        pts = [base, base + V(s * .050, .110, -.020), base + V(s * .070, .230, .000), base + V(s * .040, .320, .050)]
        m.tube(pts, .007, '7a3a22', 'Wood', curve=3, seg=6)
        for i in range(11):
            t = (i + .5) / 11
            k = int(t * 3)
            f = t * 3 - k
            q = pts[k].lerp(pts[k + 1], f)
            blob(m, .022, WHT if i % 3 else 'c9ccd2', 'Cloth', pos=q + V(s * .036, -.006, -.020), scale=(2.4, .55, .45), rot=(0, s * 30, s * (20 - t * 40)),
                 seg=8, rings=4)


def barbarian(m):
    # bear-pelt hood with a bear's face on top, fur cloak, and a whopping wooden club
    B, Bd = '6a4428', '4a2e1a'
    pelt_hood(m, B)
    c = V(0, .345, .110)
    blob(m, .040, B, 'Fur', pos=c, scale=(1.1, .7, 1.1), seg=12, rings=6)
    blob(m, .020, 'c9a47a', 'Fur', pos=c + V(0, -.006, .040), scale=(1.1, .8, 1), seg=10, rings=5)
    blob(m, .007, '24201e', 'Plastic', pos=c + V(0, .002, .060), seg=6, rings=3)
    for s in (-1, 1):
        blob(m, .016, B, 'Fur', pos=c + V(s * .040, .026, -.012), scale=(1, 1, .6), seg=8, rings=4)
        blob(m, .009, 'c9a47a', 'Fur', pos=c + V(s * .040, .026, -.004), scale=(1, 1, .4), seg=6, rings=3)
        blob(m, .006, '17110f', 'Eye', pos=c + V(s * .022, .014, .030), seg=6, rings=3)
        for j in range(3):
            m.cyl(.004, .012, WHT, 'Plastic', pos=V(s * (.050 + j * .010), .135, .150 - j * .006), r2=.0005, rot=(160, 0, 0), seg=4)
    m.tube([V(-.090, .155, .135), V(0, .135, .165), V(.090, .155, .135)], .012, Bd, 'Fur', curve=3, seg=6)
    cape(m, B, Bd, length=.17)
    a, b = V(.165, .040, .170), V(.205, .290, .150)
    d = (b - a).normalized()
    m.lathe([(0, 0), (.012, .002), (.014, .060), (.026, .150), (.034, .215), (.028, .245), (0, .252)], WOOD, 'Wood', seg=12, exact=True,
            matrix=Matrix.Translation(a) @ V(0, 1, 0).rotation_difference(d).to_matrix().to_4x4())
    for t, r in ((.18, .030), (.21, .033)):
        q = a + d * t
        blob(m, .006, '7a4a22', 'Wood', pos=q + V(r * .9, 0, .006), seg=6, rings=3)
        blob(m, .006, '7a4a22', 'Wood', pos=q + V(-.006, .010, r * .9), seg=6, rings=3)


TYPES = [
    T('Viking', 'ginger', viking),
    T('Shieldmaiden', 'red', shieldmaiden),
    T('Legionary', 'brindle', legionary),
    T('Spartan', 'dun', spartan),
    T('Samurai', 'silver', samurai, price=2),
    T('Ninja', 'black', ninja),
    T('Clansman', 'ginger', clansman, price=2),
    T('Archer', 'dun', archer),
    T('Gladiator', 'red', gladiator),
    T('Musketeer', 'white', musketeer),
    T('Winged Hussar', 'black', winged_hussar),
    T('Barbarian', 'brindle', barbarian),
]
