from wardrobe import *
from catalogue import T

CATEGORY = 'Heroes'
# Original caped crusaders of the glen. Bold primaries; each has a suit, a chest emblem and one big signature prop.
RED, BLUE, YEL, GRN, PUR, TEAL, PINK, NAVY = 'd8342e', '2f62d0', 'f6c62a', '3aa04a', '7a3ac0', '1fa8a0', 'ef5d9a', '1f2a4a'
EMB = V(0, .098, .188)  # centre of the chest emblem


def hero_cape(m, color, lining, mat='Cloth', length=.175, sway=0.0, lift=0.0, collar=True, arc=2.7):
    """Cape tied at the neck. sway blows the hem sideways (+x), lift blows it up and back."""
    pts, rows, cols_ = [], 5, 8
    for j in range(rows + 1):
        t = j / rows
        for i in range(cols_ + 1):
            a = (i / cols_ - .5) * arc
            r = .116 + t * .072
            wave = math.sin(i * 1.7 + j) * .006 * t
            pts.append(V(math.sin(a) * r + sway * t * t, .200 - t * length + lift * t * t, -.016 - math.cos(a) * r - lift * t * .6 + wave))
    faces = [(j * (cols_ + 1) + i, j * (cols_ + 1) + i + 1, (j + 1) * (cols_ + 1) + i + 1, (j + 1) * (cols_ + 1) + i) for j in range(rows) for i in range(cols_)]
    c = 'ffffff' if mat != 'Cloth' else color
    m.poly(pts, faces, c, mat, recalc=False, uvs=12)
    m.poly([p + V(0, 0, .004) for p in pts], [f[::-1] for f in faces], lining, 'Cloth', recalc=False)
    if collar:
        m.torus(.104, .010, c, mat, pos=V(0, .196, .010), seg=16, rs=6, scale=(1.06, .7, 1.05), uvs=12, exact=True)
        for s in (-1, 1):
            m.ball(.012, GOLD, 'Metal', pos=V(s * .080, .188, .090), scale=(1, 1, .5), rot=(0, s * 40, 0))


def suit(m, color, y0=.050, y1=.178, belt_=None, buckle=GOLD):
    front_wrap(m, color, y0, y1, arc=170)
    if belt_:
        y = .066
        t = (y - y0) / (y1 - y0)
        rr = .150 * (1 + .06 * math.sin(t * math.pi)) - max(0, t - .75) * .10 + .004
        pts = [V(math.sin(a) * rr * 1.04, y, math.cos(a) * rr * 1.08 + .010) for a in [math.radians(-82 + 164 * i / 10) for i in range(11)]]
        m.tube(pts, .010, belt_, 'Cloth', seg=6, flat=.8, exact=True)
        m.box((.030, .024, .010), buckle, 'Metal', pos=V(0, y, rr * 1.08 + .016), bevel=.003)


def disc(m, r, color, pos=EMB, mat='Plastic', rim=None):
    r *= 1.25
    m.cyl(r, .006, color, mat, pos=pos, rot=(90 - 12, 0, 0), seg=16, bevel=.002)
    if rim: m.torus(r, .004, rim, 'Metal', pos=pos + V(0, 0, .001), rot=(90 - 12, 0, 0), seg=16, rs=4, exact=True)


def badge(m, outline, color, pos=EMB, depth=.006, mat='Plastic', spin=0):
    outline = [(x * 1.25, y * 1.25) for x, y in outline]
    m.prism(outline, depth, color, mat, pos=V(pos) + V(0, 0, .005), rot=(-12, 0, spin), bevel=.001)


def eye_mask(m, color, mat='Cloth', tips=True):
    """Hero domino mask: a ring round each eye so the eyes still shine through."""
    for s, e in ((-1, EYEL), (1, EYER)):
        c = e + V(0, .002, .010)
        m.torus(.020, .009, 'ffffff' if mat != 'Cloth' else color, mat, pos=c, rot=(90, 0, 0), seg=10, rs=6, scale=(1.25, 1, 1), uvs=12, exact=True)
        if tips:
            m.poly([c + V(s * .022, .010, -.002), c + V(s * .048, .020, -.012), c + V(s * .024, -.008, -.002)], [(0, 1, 2)], color, 'Cloth', smooth=False)
            m.poly([c + V(s * .022, .010, -.005), c + V(s * .048, .020, -.015), c + V(s * .024, -.008, -.005)], [(0, 2, 1)], color, 'Cloth', smooth=False)
    m.box((.030, .010, .008), 'ffffff' if mat != 'Cloth' else color, mat, pos=V(0, .222, .206), bevel=.003, uvs=12)


def boots(m, color, h=.050, mat='Plastic', front_only=False):
    for x in (-1, 1):
        for z in ((1,) if front_only else (-1, 1)):
            p = V(x * .068, h / 2, z * .070 - .012)
            m.cyl(.037, h, color, mat, pos=p, seg=12, bevel=.006)


def bolt(s=.030):
    return [(-.30 * s, 1 * s), (.40 * s, 1 * s), (.05 * s, .15 * s), (.45 * s, .15 * s), (-.35 * s, -1.05 * s), (-.02 * s, -.10 * s), (-.42 * s, -.10 * s)]


def heart(s=.03):
    out = []
    for i in range(20):
        t = i / 20 * math.tau
        out.append((math.sin(t) ** 3 * s, (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 16 * s))
    return out


def circle(r, n=16, off=(0, 0)):
    return [(off[0] + math.cos(i / n * math.tau) * r, off[1] + math.sin(i / n * math.tau) * r) for i in range(n)]


# ---- heroes ------------------------------------------------------------------------------------
def thistle_head(m, p, s=1.0, rot=(0, 0, 0)):
    p = V(p)
    m.ball(.016 * s, '9a5ad8', 'Cloth', pos=p + V(0, .010 * s, 0), scale=(1, 1.1, .6))
    m.prism([(-.016 * s, .006 * s), (.016 * s, .006 * s), (.010 * s, -.012 * s), (0, -.016 * s), (-.010 * s, -.012 * s)], .008 * s, GRN, 'Cloth', pos=p, rot=rot)
    for i in range(5):
        a = (i - 2) * .45
        m.box((.004 * s, .016 * s, .004), '9a5ad8', 'Cloth', pos=p + V(math.sin(a) * .016 * s, .024 * s + math.cos(a) * .006 * s, .002), rot=(0, 0, -math.degrees(a)), bevel=0)


def captain_thistle(m):
    suit(m, PUR, belt_=GRN)
    hero_cape(m, PUR, GRN)
    eye_mask(m, PUR)
    disc(m, .026, 'f4f0e6', rim=GOLD)
    thistle_head(m, EMB + V(0, -.004, .010), 1.0, (-12, 0, 0))
    # round shield on the near side, thistle in the middle
    q = V(.140, .115, .115)
    n = V(math.sin(math.radians(55)), 0, math.cos(math.radians(55)))
    m.cyl(.068, .010, PUR, 'Plastic', pos=q, rot=(90, 55, 0), seg=16, bevel=.003)
    m.cyl(.048, .012, 'f4f0e6', 'Plastic', pos=q + n * .002, rot=(90, 55, 0), seg=16)
    m.torus(.068, .006, GOLD, 'Metal', pos=q + n * .004, rot=(90, 55, 0), seg=16, rs=4, exact=True)
    thistle_head(m, q + n * .010 + V(0, -.008, 0), 2.0, (0, 55, 0))


def mighty_moo(m):
    suit(m, RED, belt_=YEL, buckle=YEL)
    hero_cape(m, BLUE, YEL, lift=.06, length=.17)
    disc(m, .028, YEL)
    m.text('M', .034, RED, pos=EMB + V(0, -.002, .008), rot=(-12, 180, 0), depth=.004)
    # a whopping barbell hoisted on the horns
    a, b = V(-.250, .352, .070), V(.250, .352, .070)
    m.beam(a, b, .008, '9aa0a8', 'Metal', seg=8)
    for s in (-1, 1):
        for k, (r, c) in enumerate(((.052, '24201e'), (.040, RED))):
            m.cyl(r, .022, c, 'Plastic', pos=V(s * (.218 + k * .022), .352, .070), rot=(0, 0, 90), seg=16, bevel=.004)
    m.text('1T', .022, 'ffffff', pos=V(.252, .352, .070), rot=(0, -90, 0), depth=.003)


def tartan_avenger(m):
    suit(m, NAVY, belt_='3a2a22', buckle=SILVER)
    hero_cape(m, 'ffffff', '1d2a4a', mat=TARTAN_RED, length=.19, sway=.02)
    eye_mask(m, 'ffffff', TARTAN_RED)
    # saltire emblem
    disc(m, .027, '2f62d0', rim=SILVER)
    for a in (45, -45):
        m.box((.044, .008, .004), 'ffffff', 'Plastic', pos=EMB + V(0, 0, .006), rot=(-12, 0, a), bevel=0)
    # broadsword over the shoulder
    h = V(.125, .090, .135)
    tip = V(.165, .340, .010)
    m.beam(h + (h - tip).normalized() * .030, h, .007, '6b3a2a', 'Wood', seg=8)
    m.beam(h, h + (tip - h) * .06, .026, SILVER, 'Metal', r2=.026, seg=4)
    m.beam(h + (tip - h) * .05, tip, .011, 'dfe3ea', 'Metal', r2=.003, seg=4)
    m.ball(.010, GOLD, 'Metal', pos=h + (h - tip).normalized() * .034)


def hoofspeed(m):
    suit(m, '2a8fe8', belt_=YEL, buckle=YEL)
    disc(m, .028, YEL)
    badge(m, bolt(.026), RED)
    # racing goggles up on the brow
    for s in (-1, 1):
        c = V(s * .040, .298, .168)
        m.cyl(.026, .018, '5a5f66', 'Metal', pos=c, rot=(60, 0, 0), seg=14, bevel=.003)
        m.cyl(.021, .004, 'f0a030', 'Glass', pos=c + V(0, .008, .006), rot=(60, 0, 0), seg=14)
    for s in (-1, 1):
        m.tube([V(s * .064, .300, .160), V(s * .098, .290, .120), V(s * .108, .280, .080)], .006, '24201e', 'Cloth', seg=6, curve=2, exact=True)
    # long scarf streaming out behind in the slipstream
    pts = [V(.060, .190, .060), V(.040, .200, -.060), V(.070, .220, -.150), V(.050, .240, -.230), V(.080, .255, -.290)]
    m.tube(pts, .016, YEL, 'Cloth', flat=.3, curve=3)
    m.torus(.106, .016, YEL, 'Cloth', pos=V(0, .178, .040), rs=6, scale=(1.08, .8, 1.04), exact=True)
    # speed streaks
    for k, (y, L) in enumerate(((.12, .10), (.20, .08), (.06, .07))):
        m.beam(V(-.155, y, -.020 - k * .02), V(-.155, y, -.020 - k * .02 - L), .004, 'f4f0e6', 'Emit', seg=6)
    boots(m, YEL, .040)


def night_coo(m):
    dark = '2a2a38'
    # cowl over the head, horn-tip points on top, opening frames the face
    prof = [(0, .124), (.060, .110), (.104, .066), (.124, 0), (.114, -.004), (.096, .058), (.054, .098), (0, .110)]
    m.lathe([(r * 1.12, y * 1.12) for r, y in prof], dark, 'Cloth', pos=V(0, .222, .086), rot=(-50, 0, 0), seg=16)
    for s in (-1, 1):
        m.cyl(.022, .060, dark, 'Cloth', pos=V(s * .052, .360, .040), rot=(-20, 0, s * -18), r2=.002, seg=10)
    suit(m, '3a3a4a', belt_=YEL, buckle=YEL)
    hero_cape(m, dark, '4a3a6a', length=.20, arc=3.0)
    disc(m, .027, YEL)
    moon = [(math.cos(t) * .020, math.sin(t) * .020) for t in [math.pi / 2 + i / 12 * math.pi for i in range(13)]] + \
           [(math.cos(t) * .014 - .007, math.sin(t) * .016) for t in [math.pi * 1.5 - i / 12 * math.pi for i in range(13)]]
    badge(m, moon, dark, spin=-20)


def doctor_haggis(m):
    suit(m, '2a6a4a', belt_=GOLD)
    hero_cape(m, '8a2a3a', GOLD, length=.19)
    # tall stand-up collar
    pts = []
    for i in range(9):
        a = (i / 8 - .5) * 3.2
        for h in (0, 1):
            r = .110 + h * .030
            pts.append(V(math.sin(a) * r, .195 + h * .090 - abs(math.sin(a)) * .02 * h, -.020 - math.cos(a) * r))
    faces = [(i * 2, i * 2 + 2, i * 2 + 3, i * 2 + 1) for i in range(8)]
    m.poly(pts, faces, '8a2a3a', 'Cloth', recalc=False)
    m.poly([p + V(0, 0, .004) for p in pts], [f[::-1] for f in faces], GOLD, 'Cloth', recalc=False)
    # amulet emblem
    disc(m, .022, GOLD, mat='Metal')
    m.ball(.012, '3ad08a', 'Emit', pos=EMB + V(0, 0, .008), scale=(1, 1, .5))
    # glowing orbs circling the near side
    for k, (p, r) in enumerate(((V(.170, .200, .150), .016), (V(.190, .280, .080), .012), (V(.140, .330, .160), .010))):
        m.ball(r, '7af0c0', 'Emit', pos=p)
        m.torus(r * 1.7, .0025, 'd8fff0', 'Emit', pos=p, rot=(70, k * 50, 20), seg=12, rs=4, exact=True)
    monocle(m, GOLD)


def iron_hooves(m):
    steel, trim = 'b8bec8', RED

    def metal(c):
        return lambda *_: col(c)
    front_wrap(m, 'ffffff', .050, .180, arc=170, mat='Metal', colorfn=metal(steel))
    # chunky pauldrons and gauntlet-boots
    for s in (-1, 1):
        q = V(s * .132, .170, .045)
        m.lathe([(0, .046), (.034, .040), (.054, .016), (.058, 0), (0, 0)], trim, 'Metal', pos=q, rot=(0, 0, s * -50), seg=12)
        m.torus(.056, .006, steel, 'Metal', pos=q, rot=(0, 0, s * -50), seg=12, rs=4, exact=True)
        for k in range(3):
            m.ball(.006, steel, 'Metal', pos=q + V(s * (.018 + k * .010), .036 - k * .008, -.020 + k * .020))
    boots(m, steel, .050, 'Metal')
    for x in (-1, 1):
        for z in (-1, 1):
            m.torus(.037, .005, trim, 'Metal', pos=V(x * .068, .050, z * .070 - .012), seg=12, rs=4, exact=True)
    # horseshoe emblem
    disc(m, .028, trim, mat='Metal')
    shoe = [(math.cos(t) * .019, math.sin(t) * .019 - .002) for t in [-.5 + i / 12 * (math.pi + 1.0) for i in range(13)]] + \
           [(math.cos(t) * .011, math.sin(t) * .011 - .002) for t in [math.pi + .5 - i / 12 * (math.pi + 1.0) for i in range(13)]]
    badge(m, [(x, -y) for x, y in shoe][::-1], GOLD, mat='Metal')
    # steel caps on the horn tips
    for s in (-1, 1):
        m.cyl(.011, .026, steel, 'Metal', pos=V(s * .195, .328, .082), r2=.004, seg=10)


def wonder_wool(m):
    suit(m, PINK, belt_=GOLD)
    hero_cape(m, 'c23a8a', GOLD)
    # golden tiara with a star
    p = CROWN + V(0, -.012, .012)
    m.tube([p + V(-.060, -.006, -.040), p + V(-.040, .004, .010), p + V(0, .010, .030), p + V(.040, .004, .010), p + V(.060, -.006, -.040)], .007, GOLD, 'Metal', curve=3)
    m.prism(star_outline(.030), .008, GOLD, 'Metal', pos=p + V(0, .028, .036), rot=(-14, 0, 0), bevel=.002)
    m.ball(.007, RED, 'Glass', pos=p + V(0, .028, .042))
    disc(m, .026, GOLD, mat='Metal')
    badge(m, star_outline(.020), RED)
    # coiled wool lasso
    q = V(.130, .115, .120)
    for k in range(3):
        m.torus(.044 - k * .004, .0065, YEL, KNIT, pos=q + V(.002 * k, 0, 0), rot=(0, 0, 90 + k * 8), seg=16, rs=6, uvs=12, exact=True)
    m.tube([q + V(0, -.040, .010), q + V(.020, -.070, .050), q + V(.010, -.100, .090)], .0065, YEL, KNIT, curve=3, uvs=12)


def gale_force(m):
    suit(m, TEAL, belt_='f4f0e6', buckle=SILVER)
    hero_cape(m, 'f4f0e6', TEAL, sway=-.10, lift=.03, length=.18)
    disc(m, .027, 'f4f0e6')
    sw = [EMB + V(math.cos(t) * .003 * t, math.sin(t) * .003 * t, .010) for t in [i * .55 for i in range(14)]]
    m.tube(sw, .0035, TEAL, 'Plastic', seg=6)
    # a little storm cloud tagging along, with a gust coming off it
    c = V(.175, .320, .150)
    for d, r in ((V(0, 0, 0), .030), (V(.028, -.006, .004), .022), (V(-.028, -.008, 0), .022), (V(.010, .016, -.004), .022)):
        m.ball(r * 1.3, 'b8c8dc', 'Cloth', pos=c + d * 1.3, scale=(1, .85, .85))
    for k in range(3):
        pts = [c + V(-.040 - i * .022, -.020 - k * .014 - math.sin(i * 1.3) * .006, .010 + k * .006) for i in range(5)]
        m.tube(pts, .0035, '9ae8e0', 'Emit', curve=2, seg=6)
    # aviator headband with wings
    m.torus(.092, .008, TEAL, 'Cloth', pos=V(0, .280, .098), rot=(-18, 0, 0), rs=6, scale=(1.08, 1, 1.02), exact=True)
    for s in (-1, 1):
        for i in range(3):
            m.ball(.012, 'f4f0e6', 'Cloth', pos=V(s * (.100 + i * .010), .300 + i * .012, .060 - i * .010), scale=(1, 2.2 - i * .4, .5), rot=(0, 0, s * (-50 + i * 10)))


def green_glen(m):
    suit(m, '3a8a3a', belt_='7a4a2a')
    # cape made of overlapping leaves
    leaf = [(0, .030), (.012, .018), (.016, 0), (.010, -.018), (0, -.028), (-.010, -.018), (-.016, 0), (-.012, .018)]
    for j in range(4):
        n = 6 + j
        for i in range(n):
            a = (i / (n - 1) - .5) * 2.5
            r = .118 + j * .016
            p = V(math.sin(a) * r, .190 - j * .038, -.020 - math.cos(a) * r)
            c = ('4fb04a', '2f8a3a', '86c84a')[(i + j) % 3]
            m.prism(leaf, .004, c, 'Cloth', pos=p, rot=(10, 180 - math.degrees(a), 0), smooth=False)
    # leafy crown and leaf mask
    for i in range(7):
        a = (i / 6 - .5) * math.tau * .8
        m.prism(leaf, .004, ('4fb04a', '86c84a')[i % 2], 'Cloth', pos=CROWN + V(math.sin(a) * .050, .012, math.cos(a) * .050 - .006),
                rot=(-10, math.degrees(a), 0))
    eye_mask(m, '2f8a3a')
    disc(m, .026, 'f4e9d2')
    badge(m, [(x * 1.0, y * .9) for x, y in leaf], '4fb04a')


def professor_puddle(m):
    suit(m, BLUE, belt_=YEL, buckle=YEL)
    hero_cape(m, YEL, BLUE, length=.15)
    glasses(m, '24201e', 'dff2ff', 'round', r=.026)
    disc(m, .027, 'f4f0e6')
    drop = [(math.sin(t) * .016, -math.cos(t) * .016 - .002) for t in [-2.2 + i / 12 * 4.4 for i in range(13)]] + [(0, .026)]
    badge(m, drop, BLUE)
    boots(m, YEL, .055)
    # brolly
    h = V(.125, .080, .140)
    top = V(.135, .350, .110)
    m.beam(h, top, .005, '24201e', 'Metal', seg=8)
    m.torus(.012, .004, '24201e', 'Plastic', pos=h + V(-.012, 0, 0), rot=(90, 0, 0), seg=10, rs=4, arc=.5)
    prof = [(0, .040), (.040, .032), (.070, .014), (.082, 0), (.0, .0)]
    m.lathe(prof, RED, 'Plastic', pos=top + V(0, -.036, 0), seg=8, smooth=False,
            colorfn=lambda c, _: col(RED) if int((math.atan2(c.z, c.x) + 4) / (math.tau / 8)) % 2 == 0 else col('f4f0e6'))
    # a brainy pencil behind the ear
    m.beam(V(.075, .270, .040), V(.140, .250, .120), .005, YEL, 'Paint', r2=.001, seg=6)


def the_grazer(m):
    suit(m, 'f4f0e6', belt_=RED, buckle=GOLD)
    hero_cape(m, RED, PINK)
    eye_mask(m, RED)
    badge(m, heart(.034), RED, pos=EMB + V(0, .004, -.002), depth=.010)
    # a stalk of grass to chew and a daisy in hand
    m.beam(V(.020, .140, .232), V(.090, .170, .262), .0025, '6fbf4a', 'Cloth', seg=6)
    for i in range(2):
        m.box((.004, .022, .002), '6fbf4a', 'Cloth', pos=V(.080 + i * .008, .178, .258), rot=(0, 0, -30 - i * 15), bevel=0)
    q = V(.125, .200, .150)
    m.beam(V(.110, .085, .150), q, .004, '4f9a3a', 'Cloth', seg=6)
    for i in range(10):
        a = i / 10 * math.tau
        m.ball(.010, 'ffffff', 'Cloth', pos=q + V(math.sin(a) * .018, math.cos(a) * .018, .004), scale=(1, 1, .35), rot=(0, 0, -math.degrees(a)))
    m.ball(.010, YEL, 'Cloth', pos=q + V(0, 0, .008), scale=(1, 1, .5))


TYPES = [
    T('Captain Thistle', 'ginger', captain_thistle, price=2),
    T('Mighty Moo', 'white', mighty_moo),
    T('The Tartan Avenger', 'black', tartan_avenger, price=2),
    T('Hoofspeed', 'red', hoofspeed),
    T('Night Coo', 'silver', night_coo),
    T('Doctor Haggis', 'brindle', doctor_haggis),
    T('Iron Hooves', 'dun', iron_hooves),
    T('Wonder Wool', 'white', wonder_wool),
    T('Gale Force', 'silver', gale_force),
    T('Green Glen', 'ginger', green_glen),
    T('Professor Puddle', 'black', professor_puddle),
    T('The Grazer', 'dun', the_grazer),
]
