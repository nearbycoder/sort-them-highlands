from wardrobe import *
from catalogue import T

CATEGORY = 'Circus'
RED, YEL, BLU, PNK, WHT = 'd8343a', 'f2c53a', '2b6ac8', 'e86aa0', 'f6f2ea'


# ---- local helpers ---------------------------------------------------------------------------------
def blob(m, r, c, mat='Cloth', pos=(0, 0, 0), scale=(1, 1, 1), rot=(0, 0, 0), seg=12, rings=6, **kw):
    """A low-poly UV sphere (Part.ball can't go below 1280 tris once it's bigger than 3 cm)."""
    prof = [(math.sin(math.pi * i / rings) * r, -math.cos(math.pi * i / rings) * r) for i in range(rings + 1)]
    m.lathe(prof, c, mat, pos=pos, rot=rot, scale=scale, seg=seg, exact=True, **kw)


def circle(r, n=16):
    return [(math.cos(i / n * math.tau) * r, math.sin(i / n * math.tau) * r) for i in range(n)]


def wrap_pt(y, a, y0=.080, y1=.180, r=.150, out=.004):
    """A point on the surface of wardrobe.front_wrap (same maths), a little proud of it."""
    t = (y - y0) / (y1 - y0)
    rr = r * (1 + .06 * math.sin(t * math.pi)) - max(0, t - .75) * .10 + out
    a = math.radians(a)
    return V(math.sin(a) * rr * 1.04, y, math.cos(a) * rr * 1.08 + .010)


def wrap_stripe(m, y, color, y0=.080, y1=.180, arc=146, h=.007, mat='Cloth'):
    pts = [wrap_pt(y, (i / 8 - .5) * arc, y0, y1) for i in range(9)]
    m.tube(pts, .003, color, mat, seg=6, flat=h / .003)


def on_wrap(m, outline, color, y, a, y0=.080, y1=.180, mat='Cloth'):
    """A flat appliqué (star, diamond, spot) stuck onto a front_wrap."""
    m.prism(outline, .004, color, mat, pos=wrap_pt(y, a, y0, y1, out=.001), rot=(0, a, 0))


def pleated_skirt(m, color, y0, y1, r0, r1, n=26, mat='Cloth', color2=None):
    """A flared skirt/tutu with crisp knife pleats (alternating radii, flat shaded)."""
    verts = []
    for y, r in ((y0, r0), (y1, r1)):
        for i in range(n):
            a = i / n * math.tau
            k = r * (1 if i % 2 == 0 else .92)
            verts.append((math.sin(a) * k * 1.03, y, math.cos(a) * k * 1.10 - .006))
    faces = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    m.poly(verts, faces, color, mat, smooth=False, recalc=False)
    m.poly(verts, [f[::-1] for f in faces], color2 or color, mat, smooth=False, recalc=False)


def striped_tub(m, pos, r0, r1, h, c1, c2, n=12, rot=(0, 0, 0)):
    """A popcorn-box style tub with crisp vertical candy stripes."""
    M = Matrix.Translation(V(pos)) @ Euler([math.radians(a) for a in rot], 'YXZ').to_matrix().to_4x4()
    for i in range(n):
        a0, a1 = i / n * math.tau, (i + 1) / n * math.tau
        vs = [V(math.sin(a0) * r0, 0, math.cos(a0) * r0), V(math.sin(a1) * r0, 0, math.cos(a1) * r0),
              V(math.sin(a1) * r1, h, math.cos(a1) * r1), V(math.sin(a0) * r1, h, math.cos(a0) * r1)]
        vs = [M @ v for v in vs]
        k = c1 if i % 2 else c2
        m.poly(vs, [(0, 1, 2, 3)], k, 'Paint', smooth=False, recalc=False)
        m.poly(vs, [(3, 2, 1, 0)], k, 'Paint', smooth=False, recalc=False)
    m.cyl(r0, .003, c1, 'Paint', pos=M @ V(0, .0015, 0), rot=rot, seg=12)


def ruff(m, colors, y=.158, R=.104, n=13, size=.024):
    """A clown's ruffled collar: a ring of flattened discs round the neck."""
    for i in range(n):
        a = (i / (n - 1) - .5) * math.radians(230)
        blob(m, size, colors[i % len(colors)], pos=V(math.sin(a) * R * 1.08, y, math.cos(a) * R + .040), scale=(1, 1, .38),
             rot=(-25, math.degrees(a), 0), seg=10, rings=4)


# ---- the costumes --------------------------------------------------------------------------------
def ringmaster(m):
    top_hat(m, 'c8202e', GOLD, h=.115)
    front_wrap(m, 'c8202e', .075, .182, arc=150, lapels='24201e', buttons_=GOLD)
    for s in (-1, 1):
        m.tube([wrap_pt(.150, s * 30, .075, .182), wrap_pt(.150, s * 52, .075, .182)], .003, GOLD, 'Metal', seg=6)
    bowtie(m, '24201e', y=.150)
    moustache(m, '24201e', 'curly')
    # gold-rimmed megaphone
    q = V(.165, .150, .150)
    m.lathe([(.010, -.050), (.014, -.040), (.024, .000), (.040, .040), (.044, .046), (.036, .044), (0, .040)], 'c8202e', 'Plastic', pos=q, rot=(78, 0, -30), seg=14, exact=True)
    m.torus(.041, .004, GOLD, 'Metal', pos=q + Euler((math.radians(78), 0, math.radians(-30)), 'YXZ').to_matrix() @ V(0, .043, 0), rot=(78, 0, -30), seg=14, rs=5)


def clown(m):
    # rainbow wig puffs, big red nose, ruff collar, tiny hat with a daisy
    for s in (-1, 1):
        for (x, y, z), k in (((.088, .298, .030), RED), ((.112, .262, .010), YEL), ((.070, .325, .000), BLU), ((.120, .225, .000), '2fa84a')):
            blob(m, .034, k, 'Fur', pos=V(s * x, y, z), seg=10, rings=6)
    blob(m, .026, 'e8202e', 'Plastic', pos=MUZZLE + V(0, .006, .010), seg=12, rings=6)
    ruff(m, [WHT, YEL, PNK])
    front_wrap(m, BLU, .070, .165, arc=150)
    for y, a, k in ((.090, -30, YEL), (.110, 20, RED), (.135, -10, WHT), (.095, 45, '2fa84a'), (.125, -50, PNK)):
        on_wrap(m, circle(.010, 10), k, y, a, .070, .165)
    p = CROWN + V(.020, .006, -.010)
    m.cyl(.042, .006, '2fa84a', 'Cloth', pos=p, rot=(-8, 0, 16), seg=14)
    m.cyl(.026, .040, '2fa84a', 'Cloth', pos=p + V(-.005, .020, 0), rot=(-8, 0, 16), seg=12)
    m.prism(star_outline(.014, 8, .55), .004, WHT, 'Cloth', pos=p + V(-.002, .020, .027), rot=(-8, 0, 16))
    blob(m, .005, YEL, pos=p + V(-.002, .020, .030), seg=6, rings=3)


def juggler(m):
    # three clubs tumbling in an arc over the head, harlequin waistcoat
    c0 = V(0, .300, .120)
    for i, a in enumerate((-58, 0, 58)):
        r = math.radians(a)
        q = c0 + V(math.sin(r) * .185, math.cos(r) * .135, .02)
        rot = (0, 0, -a * 2.2 + 30)
        m.lathe([(0, -.040), (.007, -.038), (.008, -.012), (.016, .016), (.018, .032), (.012, .044), (0, .047)], WHT, 'Plastic', pos=q, rot=rot, seg=10, exact=True)
        d = Euler((0, 0, math.radians(rot[2])), 'YXZ').to_matrix() @ V(0, 1, 0)
        m.cyl(.0175, .010, [RED, BLU, YEL][i], 'Plastic', pos=q + d * .022, rot=rot, seg=10)
        m.cyl(.009, .007, [RED, BLU, YEL][i], 'Plastic', pos=q - d * .038, rot=rot, seg=8)
    front_wrap(m, BLU, .080, .180, arc=150)
    dia = [(0, .016), (.011, 0), (0, -.016), (-.011, 0)]
    for y, a, k in ((.100, -36, YEL), (.100, 0, RED), (.100, 36, YEL), (.130, -18, RED), (.130, 18, RED), (.130, -54, RED), (.130, 54, RED), (.158, 0, YEL), (.158, -36, YEL), (.158, 36, YEL)):
        on_wrap(m, dia, k, y, a)
    beanie(m, RED, cuff=YEL, pompom=YEL)


def strongman(m):
    # leopard leotard, curly moustache, a whopping barbell held across the chest
    front_wrap(m, 'e8a94a', .070, .172, arc=140)
    for y, a in ((.090, -30), (.105, 15), (.125, -8), (.140, 35), (.150, -40), (.095, 48), (.120, -52), (.155, 10)):
        on_wrap(m, circle(.007, 8), '4a2a18', y, a, .070, .172)
    m.tube([wrap_pt(.168, -32, .070, .172), V(-.080, .210, .060), V(-.070, .200, -.040)], .007, 'e8a94a', 'Cloth', curve=3, seg=6)
    moustache(m, '24201e', 'curly')
    y, z = .135, .190
    m.beam(V(-.200, y, z), V(.200, y, z), .0065, SILVER, 'Metal', seg=8)
    for s in (-1, 1):
        blob(m, .054, '2a2624', 'Plastic', pos=V(s * .205, y, z), seg=14, rings=8)
        m.cyl(.020, .012, SILVER, 'Metal', pos=V(s * .145, y, z), rot=(0, 0, 90), seg=10)
        m.text('10', .022, WHT, pos=V(s * .205, y, z + .053), rot=(0, 180, 0), depth=.004)


def acrobat(m):
    # sequinned leotard, pink feather plume on a tiara, and a twirling gymnast's ribbon
    m.torus(.068, .007, GOLD, 'Metal', pos=CROWN + V(0, -.008, -.004), rot=(-14, 0, 0), seg=16, rs=5)
    # a fan of curled feathers sweeping back from the tiara
    for i, k in enumerate((PNK, WHT, 'b070d8', WHT, PNK)):
        a = (i - 2) * 26
        r = math.radians(a)
        q = CROWN + V(math.sin(r) * .040, .046 + math.cos(r) * .022, -.040)
        blob(m, .028, k, 'Cloth', pos=q, scale=(.40, 1.7, .30), rot=(-35, 0, -a), seg=10, rings=5)
        blob(m, .010, k, 'Cloth', pos=q + V(math.sin(r) * .040, .040 * math.cos(r), -.040), seg=6, rings=3)
    blob(m, .012, '6ad0f0', 'Glass', pos=CROWN + V(0, .010, .070), seg=8, rings=4)
    front_wrap(m, PNK, .080, .180, arc=150)
    for y, a in ((.100, -30), (.120, 0), (.100, 30), (.145, -15), (.145, 15), (.125, -50), (.125, 50)):
        on_wrap(m, star_outline(.009), GOLD, y, a, mat='Metal')
    s0, s1 = V(.150, .080, .160), V(.175, .200, .200)
    m.beam(s0, s1, .0045, WHT, 'Plastic', seg=6)
    pts = []
    for i in range(26):
        t = i / 25
        a = t * math.tau * 1.6
        c = s1 + V(.010 + .030 * t, .200 * t, -.050 * t)
        rr = .020 + .040 * t
        pts.append(c + V(math.cos(a) * rr, 0, math.sin(a) * rr))
    m.tube(pts, .0075, PNK, 'Cloth', flat=.22, seg=6)


def magician(m):
    # top hat with a bunny popping out, star-spangled cape, magic wand
    top_hat(m, '24201e', '6a3d9a', h=.095)
    t = CROWN + V(0, .100, -.012)
    blob(m, .026, WHT, 'Fur', pos=t + V(0, .012, 0), scale=(1.1, 1, 1), seg=12, rings=6)
    for s in (-1, 1):
        blob(m, .012, WHT, 'Fur', pos=t + V(s * .012, .052, -.004), scale=(.8, 2.8, .6), rot=(0, 0, -s * 12), seg=8, rings=5)
        blob(m, .007, 'f2b8c0', 'Skin', pos=t + V(s * .012, .052, .004), scale=(.7, 2.6, .3), rot=(0, 0, -s * 12), seg=8, rings=4)
        blob(m, .004, '17110f', 'Eye', pos=t + V(s * .010, .018, .022), seg=6, rings=3)
    blob(m, .006, 'f2a0b0', 'Skin', pos=t + V(0, .009, .026), seg=6, rings=3)
    cape(m, '3a2a6a', 'c8202e', length=.17)
    for x, y, z in ((-.12, .12, -.10), (-.06, .07, -.16), (.04, .10, -.16), (.11, .06, -.10), (-.02, .14, -.15)):
        m.prism(star_outline(.010), .004, GOLD, 'Metal', pos=V(x, y, z - .012), rot=(0, 180 + math.degrees(math.atan2(x, -z)) * -1, 0))
    bowtie(m, WHT, y=.150)
    a, b = V(.140, .080, .150), V(.190, .240, .200)
    m.beam(a, b, .0055, '24201e', 'Plastic', seg=8)
    m.beam(b, b + (b - a).normalized() * .025, .0058, WHT, 'Plastic', seg=8)
    m.prism(star_outline(.014), .005, YEL, 'Emit', pos=b + V(.010, .045, .010), rot=(0, 40, 0))


def lion_tamer(m):
    # red kepi with a gold band, frogged jacket, and a toy flaming hoop
    p = CROWN + V(0, -.004, -.004)
    m.cyl(.054, .050, 'c8202e', 'Cloth', pos=p + V(0, .020, 0), r2=.050, rot=(-10, 0, 0), seg=16, bevel=.004)
    m.cyl(.055, .010, GOLD, 'Cloth', pos=p + V(0, .002, 0), rot=(-10, 0, 0), seg=16)
    m.ball(.046, '24201e', 'Plastic', pos=p + V(0, -.004, .058), scale=(1.05, .14, .75), rot=(-16, 0, 0))
    front_wrap(m, 'c8202e', .075, .180, arc=150, buttons_=GOLD)
    for y in (.100, .122, .144):
        m.tube([wrap_pt(y, -26), wrap_pt(y, -8)], .0028, GOLD, 'Cloth', seg=5)
        m.tube([wrap_pt(y, 8), wrap_pt(y, 26)], .0028, GOLD, 'Cloth', seg=5)
    c, rot = V(.215, .190, .135), (53, 0, -90)
    R = Euler([math.radians(a) for a in rot], 'YXZ').to_matrix()
    for i in range(8):
        m.torus(.090, .008, RED if i % 2 else WHT, 'Plastic', pos=c, rot=rot, seg=4, rs=6, arc=1 / 8,
                matrix=Matrix.Translation(c) @ R.to_4x4() @ Matrix.Rotation(i * math.tau / 8, 4, 'Y'))
    for i in range(7):
        # flames round the top half of the hoop (local -x is world up), pointing outwards
        ang = math.radians(120 + i * 20)
        out = R @ V(math.cos(ang), 0, -math.sin(ang))
        for k, sc in (('f28c28', 1.0), (YEL, .62)):
            q = c + out * (.098 + .010 * sc)
            M = Matrix.Translation(q) @ V(0, 1, 0).rotation_difference(out).to_matrix().to_4x4() @ Matrix.Diagonal((.45 * sc, 1.25 * sc, .45 * sc, 1))
            m.lathe([(0, -.006), (.014, -.002), (.012, .012), (.006, .024), (0, .032)], k, 'Emit', seg=8, exact=True, matrix=M)


def tightrope_walker(m):
    # frilly pink tutu, top-knot bow, and a dainty parasol for balance
    pleated_skirt(m, 'f6c6d8', .070, .095, .205, .150, n=30)
    pleated_skirt(m, WHT, .062, .085, .190, .145, n=30)
    front_wrap(m, '7cc0e6', .085, .180, arc=140)
    for s in (-1, 1):
        blob(m, .020, PNK, 'Cloth', pos=CROWN + V(s * .022, .022, -.020), scale=(1.2, .7, .5), rot=(0, 0, s * 20), seg=8, rings=5)
    blob(m, .010, PNK, 'Cloth', pos=CROWN + V(0, .022, -.020), seg=8, rings=4)
    h0, top = V(.150, .080, .150), V(.200, .420, .130)
    m.beam(h0, top, .004, '24201e', 'Plastic', seg=6)
    m.lathe([(0, .040), (.040, .030), (.080, .008), (.092, .000), (0, .004)], PNK, 'Cloth', pos=top + V(0, -.040, 0), rot=(0, 0, -10), seg=12, exact=True, smooth=False)
    for i in range(12):
        a = i / 12 * math.tau
        blob(m, .012, WHT, 'Cloth', pos=top + V(0, -.040, 0) + Euler((0, 0, math.radians(-10)), 'YXZ').to_matrix() @ V(math.cos(a) * .090, -.002, math.sin(a) * .090),
             scale=(1, .55, 1), seg=6, rings=3)
    blob(m, .007, WHT, 'Plastic', pos=top + V(-.001, .004, 0), seg=6, rings=3)


def balloon_seller(m):
    cap(m, 'c8202e', peak='c8202e', flat=True)
    apron(m, WHT, y0=.040, y1=.150)
    for y in (.065, .090, .115):
        m.box((.15, .007, .003), 'c8202e', 'Cloth', pos=(0, y, .170 - (y - .040) * .14), rot=(8, 0, 0), bevel=0)
    h = V(.150, .110, .160)
    base = V(.120, .440, .080)
    for off, k in ((V(0, .000, .000), RED), (V(-.068, -.028, .020), YEL), (V(.068, -.034, -.010), BLU), (V(-.030, .062, -.030), PNK),
                   (V(.040, .058, .030), '2fa84a'), (V(-.002, .020, .068), 'f28c28')):
        q = base + off
        blob(m, .040, k, 'Plastic', pos=q, scale=(1, 1.18, 1), seg=12, rings=7)
        m.cyl(.006, .010, k, 'Plastic', pos=q + V(0, -.050, 0), r2=.002, seg=6)
        m.beam(h, q + V(0, -.055, 0), .0011, 'f6f2ea', 'Cloth', seg=4)


def human_cannonball(m):
    # white crash helmet with goggles and a star, sparkly suit, and the striped toy cannon behind
    helmet(m, WHT, mat='Plastic', r=.080)
    m.prism(star_outline(.018), .006, RED, 'Plastic', pos=CROWN + V(0, .030, .070), rot=(-40, 0, 0))
    m.torus(.084, .006, '24201e', 'Cloth', pos=CROWN + V(0, -.008, -.004), rot=(-26, 0, 0), seg=18, rs=5)
    for s in (-1, 1):
        q = CROWN + V(s * .030, .010, .082)
        m.cyl(.017, .010, '5a5f66', 'Metal', pos=q, rot=(64, 0, 0), seg=12)
        m.cyl(.014, .004, '9fd8f0', 'Glass', pos=q + V(0, .003, .004), rot=(64, 0, 0), seg=12)
    front_wrap(m, WHT, .080, .180, arc=150)
    for y, a in ((.100, -25), (.130, 0), (.100, 25), (.155, -30), (.155, 30)):
        on_wrap(m, star_outline(.010), RED, y, a)
    wrap_stripe(m, .086, BLU)
    rot = (-48, 0, 0)
    R = Euler([math.radians(a) for a in rot], 'YXZ').to_matrix()
    c = V(0, .175, -.215)
    m.lathe([(0, -.120), (.050, -.120), (.056, -.100), (.050, -.090), (.046, .110), (.052, .118), (.052, .128), (.036, .128), (.036, .100), (0, .100)],
            '24201e', 'Paint', pos=c, rot=rot, seg=16, exact=True)
    for t, k in ((-.060, RED), (-.020, YEL), (.020, RED), (.060, YEL)):
        m.cyl(.0505, .022, k, 'Paint', pos=c + R @ V(0, t, 0), rot=rot, seg=16, r2=.049)
    for s in (-1, 1):
        w = V(s * .070, .055, -.170)
        m.cyl(.055, .014, RED, 'Paint', pos=w, rot=(0, 0, 90), seg=16, bevel=.003)
        m.cyl(.018, .020, YEL, 'Paint', pos=w, rot=(0, 0, 90), seg=10)


def plate_spinner(m):
    # three spinning plates on tall sticks, a gold sequin waistcoat and a red bow tie
    for a, tip, k in ((V(.145, .085, .150), V(.225, .430, .175), RED), (V(.135, .085, .150), V(.120, .470, .110), BLU), (V(-.120, .085, .150), V(-.200, .430, .170), YEL)):
        m.beam(a, tip, .0035, WHT, 'Plastic', seg=6)
        m.lathe([(0, -.004), (.024, -.004), (.048, .005), (.052, .011), (.048, .008), (.024, .000), (0, .000)], k, 'Plastic', pos=tip + V(0, .004, 0), rot=(22, 0, 10), seg=16, exact=True)
        m.torus(.044, .002, WHT, 'Plastic', pos=tip + V(0, .010, .002), rot=(22, 0, 10), seg=16, rs=4)
        for s in (-1, 1):
            m.tube([tip + V(s * .050, .000, .000), tip + V(s * .058, .012, .010), tip + V(s * .050, .022, .015)], .0018, '8a8a96', 'Cloth', curve=2, seg=4)
    front_wrap(m, GOLD, .080, .180, arc=135, buttons_='c8202e')
    bowtie(m, 'c8202e', y=.150)


def popcorn_seller(m):
    # striped paper soda-jerk cap and a bulging striped box of popcorn
    p = CROWN + V(0, .000, -.004)
    m.prism([(-.072, 0), (.072, 0), (.052, .036), (-.052, .036)], .066, WHT, 'Cloth', pos=p, rot=(-8, 90, 0), bevel=.003)
    m.prism([(-.071, .010), (.071, .010), (.066, .018), (-.066, .018)], .0675, 'c8202e', 'Cloth', pos=p, rot=(-8, 90, 0))
    front_wrap(m, 'c8202e', .080, .180, arc=135, lapels=WHT, buttons_=WHT)
    q = V(.175, .085, .140)
    striped_tub(m, q, .036, .050, .085, 'c8202e', WHT, n=12, rot=(0, 0, -6))
    rng = random.Random(3)
    for i in range(14):
        a = rng.random() * math.tau
        r = rng.random() ** .5 * .042
        blob(m, .012 + rng.random() * .004, 'fbeec2' if i % 3 else 'f2d27a', 'Cloth', pos=q + V(math.cos(a) * r - .009, .088 + (.042 - r) * .55 + rng.random() * .010, math.sin(a) * r),
             seg=6, rings=4)
    m.text('POP', .016, 'c8202e', pos=q + V(-.004, .052, .056), rot=(0, 180, 6), depth=.003)


TYPES = [
    T('Ringmaster', 'white', ringmaster, price=2),
    T('Clown', 'dun', clown),
    T('Juggler', 'black', juggler),
    T('Strongman', 'ginger', strongman),
    T('Acrobat', 'silver', acrobat),
    T('Magician', 'red', magician, price=2),
    T('Lion Tamer', 'brindle', lion_tamer),
    T('Tightrope Walker', 'white', tightrope_walker),
    T('Balloon Seller', 'ginger', balloon_seller),
    T('Human Cannonball', 'dun', human_cannonball),
    T('Plate Spinner', 'brindle', plate_spinner),
    T('Popcorn Seller', 'black', popcorn_seller),
]
