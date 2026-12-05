from wardrobe import *
from catalogue import T

CATEGORY = 'Sweet Shop'
PNK, MINT, LAV, LEMON, CREAM_, RED, WHT = 'f4a6c0', 'a8e0c0', 'c6a8e8', 'f8e07a', 'fbf0d8', 'd8343a', 'f6f2ea'
SPRINKLES = ['e8505a', 'f2c53a', '5ab0e8', '7ad07a', 'ffffff', 'c070d8']


# ---- local helpers ---------------------------------------------------------------------------------
def blob(m, r, c, mat='Cloth', pos=(0, 0, 0), scale=(1, 1, 1), rot=(0, 0, 0), seg=12, rings=6, **kw):
    """A low-poly UV sphere (Part.ball can't go below 1280 tris once it's bigger than 3 cm)."""
    prof = [(math.sin(math.pi * i / rings) * r, -math.cos(math.pi * i / rings) * r) for i in range(rings + 1)]
    m.lathe(prof, c, mat, pos=pos, rot=rot, scale=scale, seg=seg, exact=True, **kw)


def circle(r, n=16):
    return [(math.cos(i / n * math.tau) * r, math.sin(i / n * math.tau) * r) for i in range(n)]


def sprinkle(m, pos, rng, size=.010):
    m.box((size, .0028, .0028), rng.choice(SPRINKLES), 'Plastic', pos=pos, rot=(rng.uniform(-30, 30), rng.uniform(0, 180), rng.uniform(-30, 30)), bevel=0)


def scoop(m, c, r, color, drips=8, seed=0):
    """A round scoop of ice cream with a drippy skirt."""
    blob(m, r, color, 'Plastic', pos=c, scale=(1.05, .82, 1.05), seg=14, rings=7)
    rng = random.Random(seed)
    for i in range(drips):
        a = i / drips * math.tau + rng.uniform(-.2, .2)
        L = rng.uniform(.9, 1.6)
        blob(m, r * .26, color, 'Plastic', pos=c + V(math.sin(a) * r * .94, -r * .40 - r * .10 * L, math.cos(a) * r * .94), scale=(1, L, 1), seg=8, rings=4)


def macaron(m, c, r, shell, filling=CREAM_, rot=(0, 0, 0)):
    R = Euler([math.radians(a) for a in rot], 'YXZ').to_matrix()
    for s in (-1, 1):
        prof = [(r * .90, .006), (r, .010), (r * .96, .020), (r * .70, .028), (0, .030)]
        m.lathe([(x, y * s) for x, y in prof], shell, 'Paint', pos=c, rot=rot, seg=12, exact=True)
        m.torus(r * .97, .0045, shell, 'Paint', pos=c + R @ V(0, s * .009, 0), rot=rot, seg=12, rs=3)
    m.cyl(r * .88, .012, filling, 'Plastic', pos=c, rot=rot, seg=12)


def striped_tube(m, pts, r, c1, c2, n=12, mat='Plastic'):
    """A candy-striped stick along a path: short alternating segments."""
    P, _ = spline(pts, [r] * len(pts), 6)
    k = max(1, len(P) // n)
    for i in range(0, len(P) - 1, k):
        seg_pts = P[i:i + k + 1]
        if len(seg_pts) > 1:
            m.tube(seg_pts, r, c1 if (i // k) % 2 == 0 else c2, mat, seg=8, caps=(i == 0 or i + k >= len(P) - 1))


def bow(m, c, color, size=1.0, rot=(0, 0, 0)):
    R = Euler([math.radians(a) for a in rot], 'YXZ').to_matrix()
    for s in (-1, 1):
        blob(m, .016 * size, color, pos=c + R @ V(s * .016 * size, 0, 0), scale=(1.2, .8, .45), rot=rot, seg=8, rings=4)
    blob(m, .007 * size, color, pos=c, seg=6, rings=3)


# ---- the costumes --------------------------------------------------------------------------------
def ice_cream(m):
    # strawberry and mint scoops for a hat, a cherry on top, sprinkles, and a cone in hand
    p = CROWN + V(0, .006, -.008)
    scoop(m, p + V(0, .020, 0), .066, PNK, drips=9, seed=1)
    scoop(m, p + V(.004, .082, -.006), .052, MINT, drips=7, seed=2)
    blob(m, .017, 'd8202e', 'Plastic', pos=p + V(.004, .132, -.004), seg=10, rings=5)
    m.tube([p + V(.004, .146, -.004), p + V(.010, .162, -.012), p + V(.020, .170, -.016)], .0022, '4a7a2a', 'Cloth', curve=3, seg=4)
    rng = random.Random(5)
    for i in range(14):
        a = rng.uniform(0, math.tau)
        e = rng.uniform(.15, .9)
        c, r = (p + V(0, .020, 0), .066) if i < 8 else (p + V(.004, .082, -.006), .052)
        sprinkle(m, c + V(math.sin(a) * math.cos(e) * r * 1.04, math.sin(e) * r * .84, math.cos(a) * math.cos(e) * r * 1.04), rng)
    q = V(.175, .070, .150)
    m.lathe([(0, 0), (.022, .080), (.025, .086), (0, .086)], 'd9a356', 'Paint', pos=q, rot=(0, 0, -8), seg=12, exact=True, smooth=False)
    for i in range(3):
        m.tube([q + V(-.004, .020 + i * .022, .010), q + V(.022, .034 + i * .022, .014)], .0018, 'b07a3a', 'Paint', seg=4)
    scoop(m, q + V(.012, .100, 0), .030, CREAM_, drips=6, seed=3)


def lollipop(m):
    # a giant swirly lollipop on a stick, with a ribbon bow, and a matching bow on the head
    top = V(.175, .390, .140)
    m.beam(V(.155, .060, .160), top - V(0, .060, 0), .0055, WHT, 'Paint', seg=8)
    yaw = 32
    Ry = Matrix.Rotation(math.radians(yaw), 3, 'Y')
    m.prism(circle(.078, 24), .022, WHT, 'Plastic', pos=top, rot=(0, yaw, 0), bevel=.004)
    for k, off in ((RED, 0), ('5ab0e8', math.pi * 2 / 3), (LEMON, math.pi * 4 / 3)):
        for side in (1, -1):
            pts = []
            for i in range(22):
                t = i / 21
                a = off + t * math.tau * 1.25
                pts.append(top + Ry @ V(math.cos(a) * .075 * t, math.sin(a) * .075 * t, side * .0115))
            m.tube(pts, .0045, k, 'Plastic', seg=4, flat=.4)
    bow(m, top - V(0, .070, -.004), 'e86aa0', 1.2, rot=(0, yaw, 0))
    bow(m, CROWN + V(.030, .020, .010), 'e86aa0', 1.4, rot=(-20, 10, -20))


def doughnut(m):
    # wearing a giant pink-iced doughnut like a rubber ring, sprinkles and all
    c, R, r = V(0, .100, -.012), .150, .052
    sc = (1.06, 1, 1.12)
    m.torus(R, r, 'd9a356', 'Paint', pos=c, seg=26, rs=10, scale=sc)
    m.torus(R, r * 1.04, PNK, 'Plastic', pos=c + V(0, .014, 0), seg=26, rs=10, scale=(sc[0], .72, sc[2]))
    rng = random.Random(7)
    for i in range(26):
        a = i / 26 * math.tau + rng.uniform(-.1, .1)
        ph = math.radians(rng.uniform(25, 140))
        rr = R + r * 1.04 * math.cos(ph)
        sprinkle(m, c + V(math.sin(a) * rr * sc[0], .014 + r * 1.04 * .72 * math.sin(ph) + .002, math.cos(a) * rr * sc[2]), rng, .012)
    for i in range(9):
        a = (i / 9 - .5) * 2.4
        blob(m, .012, PNK, 'Plastic', pos=c + V(math.sin(a) * (R + r * .9) * sc[0], -.010, math.cos(a) * (R + r * .9) * sc[2]), scale=(1, 1.6, 1), seg=8, rings=4)


def candy_floss(m):
    # a big sky-blue candy floss cloud on a striped paper cone
    a, b = V(.160, .065, .160), V(.175, .215, .160)
    m.lathe([(0, 0), (.004, .002), (.022, .150), (0, .150)], WHT, 'Paint', matrix=Matrix.Translation(a) @ V(0, 1, 0).rotation_difference(b - a).to_matrix().to_4x4(),
            seg=12, exact=True, smooth=False)
    for t in (.35, .62, .88):
        q = a.lerp(b, t)
        m.torus(.004 + .019 * t, .0025, 'e86aa0', 'Paint', pos=q, seg=12, rs=4)
    c = V(.180, .290, .150)
    rng = random.Random(4)
    for i in range(10):
        d = V(rng.uniform(-1, 1), rng.uniform(-.6, 1), rng.uniform(-1, 1)).normalized()
        blob(m, rng.uniform(.030, .042), ['a8d8f0', 'c0e4f6', 'e8c8f0'][i % 3], 'Fur', pos=c + d * .040, seg=10, rings=6)
    blob(m, .058, 'b8e0f4', 'Fur', pos=c, seg=12, rings=7)
    bow(m, CROWN + V(-.030, .020, .010), '5ab0e8', 1.2, rot=(-20, -10, 20))


def macaron_stack(m):
    # a wobbly tower of macarons for a hat, and one to nibble
    p = CROWN + V(0, .012, -.004)
    macaron(m, p, .062, PNK, rot=(-10, 0, 6))
    macaron(m, p + V(-.006, .040, -.004), .052, MINT, rot=(-6, 0, -8))
    macaron(m, p + V(.002, .074, -.008), .042, LAV, rot=(-12, 0, 10))
    macaron(m, p + V(.004, .102, -.010), .032, LEMON, filling='e86aa0', rot=(-4, 0, -6))
    macaron(m, V(.175, .125, .150), .036, 'f2a65a', filling='7a4a2a', rot=(18, 0, -22))


def gumball(m):
    # a gumball-machine hat: a globe of gumballs on a red base with a chrome cap, coin slot and chute
    p = CROWN + V(0, -.004, -.006)
    m.cyl(.058, .034, RED, 'Plastic', pos=p + V(0, .012, 0), r2=.050, rot=(-8, 0, 0), seg=16, bevel=.004)
    m.box((.026, .022, .008), 'c9ccd2', 'Metal', pos=p + V(0, .014, .056), rot=(-8, 0, 0), bevel=.002)
    m.box((.012, .004, .010), '24201e', 'Metal', pos=p + V(0, .018, .060), rot=(-8, 0, 0), bevel=0)
    c = p + V(0, .082, -.008)
    blob(m, .052, 'e8f4fa', 'Glass', pos=c, seg=16, rings=8)
    rng = random.Random(9)
    pts = []
    for i in range(40):
        y = 1 - (i + .5) / 40 * 2
        rr = (1 - y * y) ** .5
        a = i * 2.39996
        d = V(math.cos(a) * rr, y, math.sin(a) * rr)
        if d.y > .55 or d.y < -.7: continue
        pts.append(d)
    for i, d in enumerate(pts):
        blob(m, .0135, SPRINKLES[i % 6] if SPRINKLES[i % 6] != 'ffffff' else 'f28c28', 'Plastic', pos=c + d * .046, seg=8, rings=4)
    m.cyl(.026, .018, 'c9ccd2', 'Metal', pos=c + V(0, .052, 0), r2=.018, seg=12)
    blob(m, .010, 'c9ccd2', 'Metal', pos=c + V(0, .066, 0), seg=8, rings=4)
    blob(m, .022, '5ab0e8', 'Plastic', pos=V(.168, .125, .150), seg=12, rings=6)


def chocolate_bar(m):
    # a big chunky chocolate bar, half unwrapped, and a chocolatey smudge on the nose
    q, yaw = V(.178, .170, .150), 30
    R = Matrix.Rotation(math.radians(yaw), 3, 'Y')
    m.box((.070, .150, .016), '5a3020', 'Plastic', pos=q, rot=(0, yaw, -6), bevel=.004)
    Rz = Euler((0, math.radians(yaw), math.radians(-6)), 'YXZ').to_matrix()
    for i in range(2):
        for j in range(2):
            m.box((.028, .028, .006), '6a3a26', 'Plastic', pos=q + Rz @ V(-.016 + i * .032, .036 + j * .034, .009), rot=(0, yaw, -6), bevel=.003)
    m.box((.074, .080, .020), '6a3d9a', 'Paint', pos=q + Rz @ V(0, -.038, 0), rot=(0, yaw, -6), bevel=.003)
    m.box((.076, .010, .022), GOLD, 'Metal', pos=q + Rz @ V(0, .004, 0), rot=(0, yaw, -6), bevel=.002)
    m.text('YUM', .020, GOLD, pos=q + Rz @ V(0, -.040, .011), rot=(0, 180 + yaw, 6), depth=.003)
    blob(m, .010, '5a3020', 'Plastic', pos=MUZZLE + V(.030, -.016, -.010), scale=(1.4, .8, .5), rot=(0, 40, 0), seg=8, rings=4)


def jelly_beans(m):
    # a sweetie jar crammed with jelly beans, with a bean-pile spilling over the top
    q = V(.180, .060, .140)
    m.lathe([(0, 0), (.040, 0), (.044, .006), (.044, .088), (.036, .098), (.030, .104), (0, .104)], 'e8f4fa', 'Glass', pos=q, seg=16, exact=True)
    rng = random.Random(11)
    for i in range(26):
        a = i * 2.39996
        y = .012 + (i / 26) * .078
        k = ['e8505a', 'f2c53a', '5ab0e8', '7ad07a', 'c070d8', 'f28c28'][i % 6]
        blob(m, .0085, k, 'Plastic', pos=q + V(math.cos(a) * .042, y, math.sin(a) * .042), scale=(1.6, 1, 1), rot=(0, -math.degrees(a) + 90, rng.uniform(-40, 40)), seg=8, rings=4)
    m.cyl(.034, .014, RED, 'Plastic', pos=q + V(0, .112, 0), seg=16, bevel=.003)
    m.torus(.022, .003, WHT, 'Plastic', pos=q + V(0, .119, 0), seg=12, rs=4)
    p = CROWN + V(0, .006, -.006)
    m.cyl(.050, .010, WHT, 'Cloth', pos=p, rot=(-8, 0, 0), seg=16)
    for i in range(7):
        a = i / 7 * math.tau
        k = ['e8505a', 'f2c53a', '5ab0e8', '7ad07a', 'c070d8', 'f28c28', 'e86aa0'][i]
        blob(m, .016, k, 'Plastic', pos=p + V(math.sin(a) * .030, .016 + (i % 2) * .008, math.cos(a) * .030), scale=(1.6, 1, 1), rot=(0, math.degrees(a), 0), seg=8, rings=4)
    blob(m, .018, 'e86aa0', 'Plastic', pos=p + V(0, .036, 0), scale=(1.6, 1, 1), rot=(0, 0, 20), seg=8, rings=4)


def toffee_apple(m):
    # a glossy toffee apple on a stick, and a red gingham bow
    q = V(.178, .120, .150)
    blob(m, .042, '9a2a1a', 'Plastic', pos=q, scale=(1.05, .95, 1.05), seg=14, rings=8)
    blob(m, .046, 'c8702a', 'Plastic', pos=q + V(0, -.024, 0), scale=(1.1, .35, 1.1), seg=14, rings=5)
    m.beam(q + V(0, .030, 0), q + V(.006, .175, -.004), .0045, 'd9b88a', 'Wood', seg=6)
    blob(m, .008, '7a2a1a', 'Plastic', pos=q + V(0, .040, 0), scale=(1.4, .5, 1.4), seg=8, rings=3)
    m.prism([(0, 0), (.010, .006), (.020, .002), (.010, -.004)], .002, '4a8a2a', 'Cloth', pos=q + V(.006, .044, .004), rot=(0, 30, 20))
    bow(m, V(0, .160, .158), RED, 1.8)
    for s in (-1, 1):
        m.prism([(-.004, -.004), (.004, -.004), (.004, .004), (-.004, .004)], .002, WHT, 'Cloth', pos=V(s * .028, .162, .172), rot=(0, s * 12, 0))
    bow(m, CROWN + V(.034, .020, .010), RED, 1.3, rot=(-20, 10, -20))


def candy_cane(m):
    # a giant red-and-white candy cane hooked over the shoulder, with a green ribbon bow
    pts = [V(.165, .030, .170), V(.172, .180, .150), V(.170, .310, .110), V(.150, .370, .070), V(.105, .385, .040), V(.072, .355, .020), V(.068, .320, .020)]
    striped_tube(m, pts, .014, RED, WHT, n=18)
    bow(m, V(.172, .220, .160), '3f9a4a', 1.4, rot=(0, 30, 0))
    scarf(m, '3f9a4a', tail=False)


def marshmallow(m):
    # a squishy stack of marshmallows for a hat, and one toasting on a stick
    p = CROWN + V(0, .010, -.006)
    for i, (k, dx, rz) in enumerate(((PNK, 0, 4), (WHT, .006, -6), (PNK, -.004, 8))):
        m.cyl(.040 - i * .003, .036, k, 'Cloth', pos=p + V(dx, .016 + i * .036, -i * .004), rot=(-8, 0, rz), seg=16, bevel=.010)
    a, b = V(.160, .070, .160), V(.210, .330, .200)
    m.beam(a, b, .0035, 'b07a42', 'Wood', seg=6)
    d = (b - a).normalized()
    m.cyl(.020, .032, 'e8b070', 'Cloth', pos=b - d * .010, rot=(0, 0, 0), seg=12, bevel=.008, matrix=Matrix.Translation(b - d * .012) @ V(0, 1, 0).rotation_difference(d).to_matrix().to_4x4())
    m.cyl(.0205, .010, 'a8642a', 'Cloth', seg=12, bevel=.004, matrix=Matrix.Translation(b - d * .000) @ V(0, 1, 0).rotation_difference(d).to_matrix().to_4x4())


def irn_coo(m):
    # a bottle of fizzy orange 'Irn Coo' with bubbles, and a bottle-cap hat
    q = V(.178, .055, .150)
    m.lathe([(0, 0), (.026, 0), (.028, .006), (.028, .090), (.022, .112), (.011, .132), (.010, .150), (.012, .154), (.012, .158), (0, .158)],
            'f07a1e', 'Plastic', pos=q, seg=16, exact=True)
    m.cyl(.0292, .036, '1d4aa2', 'Paint', pos=q + V(0, .052, 0), seg=16)
    m.cyl(.0295, .006, WHT, 'Paint', pos=q + V(0, .036, 0), seg=16)
    m.cyl(.0295, .006, WHT, 'Paint', pos=q + V(0, .068, 0), seg=16)
    m.text('COO', .016, WHT, pos=q + V(.010, .052, .026), rot=(0, 205, 0), depth=.003)
    m.prism(star_outline(.014, 10, .86), .008, 'c9ccd2', 'Metal', pos=q + V(0, .162, 0), rot=(90, 0, 0))
    for i, (x, y, z, r) in enumerate(((0, .182, 0, .005), (.010, .198, .004, .004), (-.006, .212, -.002, .006), (.006, .230, .002, .004))):
        blob(m, r, WHT, 'Glass', pos=q + V(x, y, z), seg=6, rings=4)
    p = CROWN + V(0, -.006, -.004)
    m.prism(star_outline(.078, 21, .88), .020, 'f07a1e', 'Plastic', pos=p + V(0, .010, 0), rot=(-78, 0, 0), bevel=.003)
    m.cyl(.054, .004, '1d4aa2', 'Paint', pos=p + V(0, .021, .002), rot=(12, 0, 0), seg=16)
    m.cyl(.040, .005, WHT, 'Paint', pos=p + V(0, .023, .002), rot=(12, 0, 0), seg=16)
    m.text('IRN', .026, '1d4aa2', pos=p + V(0, .026, .003), rot=(-78, 180, 0), depth=.003)

TYPES = [
    T('Ice Cream', 'brindle', ice_cream),
    T('Lollipop', 'ginger', lollipop),
    T('Doughnut', 'black', doughnut),
    T('Candy Floss', 'pink', candy_floss),
    T('Macaron', 'silver', macaron_stack),
    T('Gumball', 'dun', gumball),
    T('Chocolate Bar', 'white', chocolate_bar),
    T('Jelly Beans', 'red', jelly_beans),
    T('Toffee Apple', 'silver', toffee_apple),
    T('Candy Cane', 'dun', candy_cane),
    T('Marshmallow', 'red', marshmallow),
    T('Irn Coo', 'ginger', irn_coo, price=2),
]
