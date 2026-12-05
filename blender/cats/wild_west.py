from wardrobe import *
from catalogue import T

CATEGORY = 'Wild West'
RED, YEL, BLU, PNK, WHT = 'c8302e', 'f2c53a', '2b4e8a', 'e86aa0', 'f6f2ea'
LEATHER, SUEDE, ROPE = '6a4024', 'c99a6a', 'c9a46a'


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


def on_wrap(m, outline, color, y, a, y0=.080, y1=.180, mat='Cloth', depth=.004):
    m.prism(outline, depth, color, mat, pos=wrap_pt(y, a, y0, y1, out=.001), rot=(0, a, 0))


def stetson(m, color, band, pos=CROWN, brim=.118, crown_r=.054, h=.064, curl=.042, tilt=-8, droop=0.0):
    """Cowboy hat: the brim rolls up at the sides and dips front and back; the crown has a pinched crease."""
    p = V(pos) + V(0, -.004, 0)
    R = Euler((math.radians(tilt), 0, 0), 'YXZ').to_matrix()
    n, radii = 24, (crown_r * .96, (crown_r + brim) * .5, brim * .92, brim)
    verts = []
    for r in radii:
        t = (r - radii[0]) / (brim - radii[0])
        for i in range(n):
            a = i / n * math.tau
            sx, cz = math.sin(a), math.cos(a)
            y = curl * (sx * sx) * t * t - droop * (cz * cz) * t * t + (.004 if r == brim else 0)
            verts.append(p + R @ V(sx * r, y, cz * r * .92))
    faces = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(radii) - 1) for i in range(n)]
    m.poly(verts, faces, color, 'Cloth', recalc=False)
    m.poly([v + R @ V(0, -.005, 0) for v in verts], [f[::-1] for f in faces], color, 'Cloth', recalc=False)
    m.lathe([(crown_r, 0), (crown_r * .98, h * .65), (crown_r * .82, h), (crown_r * .3, h * .92), (0, h * .78)], color, 'Cloth', pos=p,
            rot=(tilt, 0, 0), scale=(.88, 1, 1.08), seg=16, exact=True)
    m.cyl(crown_r * 1.01, .012, band, 'Cloth', pos=p + R @ V(0, .010, 0), rot=(tilt, 0, 0), scale=(.88, 1, 1.08), seg=16)


def kerchief(m, color=RED, dots=None):
    """A neckerchief knotted under the chin, the point hanging over the chest."""
    a, b, c = V(-.050, .152, .150), V(.050, .152, .150), V(0, .092, .178)
    m.poly([a, b, c], [(0, 1, 2)], color, 'Cloth', smooth=False)
    m.poly([a + V(0, 0, -.004), b + V(0, 0, -.004), c + V(0, 0, -.004)], [(0, 2, 1)], color, 'Cloth', smooth=False)
    blob(m, .013, color, pos=V(0, .150, .158), scale=(1.2, .9, .8), seg=8, rings=4)
    if dots:
        for d in (V(-.018, .135, .160), V(.016, .132, .161), V(0, .112, .169), V(-.004, .144, .156)):
            m.prism(circle(.004, 8), .004, dots, 'Cloth', pos=d + V(0, 0, .002), rot=(-25, 0, 0))


def boots(m, color, trim=None):
    for s in (-1, 1):
        q = V(s * .068, .0, .058)
        m.cyl(.035, .052, color, 'Cloth', pos=q + V(0, .030, 0), r2=.037, seg=12)
        blob(m, .032, color, 'Cloth', pos=q + V(0, .014, .022), scale=(1, .55, 1.3), seg=10, rings=5)
        if trim: m.prism(star_outline(.010), .004, trim, 'Cloth', pos=q + V(s * .036, .032, 0), rot=(0, s * 90, 0))


# ---- the costumes --------------------------------------------------------------------------------
def cowboy(m):
    stetson(m, '8a5a32', '4a2a18')
    kerchief(m, RED)
    front_wrap(m, SUEDE, .080, .175, arc=150)
    # coiled lasso on the hip
    for i in range(3):
        m.torus(.040 - i * .002, .0055, ROPE, 'Cloth', pos=V(.158 + i * .004, .085 + i * .004, .020 - i * .006), rot=(0, 0, 80), seg=18, rs=6)
    m.tube([V(.162, .050, .050), V(.170, .030, .080), V(.168, .012, .100)], .005, ROPE, 'Cloth', curve=3, seg=6)


def sheriff(m):
    stetson(m, '2a2420', 'c9ccd2')
    front_wrap(m, LEATHER, .080, .178, arc=150)
    q = wrap_pt(.135, 30, out=.003)
    m.prism(star_outline(.026, 5, .5), .006, GOLD, 'Metal', pos=q, rot=(0, 30, 0), bevel=.0015)
    for i in range(5):
        a = i / 5 * math.tau
        blob(m, .0045, GOLD, 'Metal', pos=q + Euler((0, math.radians(30), 0), 'YXZ').to_matrix() @ V(math.sin(a) * .026, math.cos(a) * .026, .002), seg=6, rings=3)
    m.tube([V(-.030, .158, .150), V(0, .145, .165), V(.030, .158, .150)], .0025, '2a2420', 'Cloth', curve=3, seg=4)
    blob(m, .009, '4ab0b0', 'Glass', pos=V(0, .140, .170), scale=(1, 1, .5), seg=8, rings=4)
    moustache(m, 'd8d0c0', 'curly')


def bandit(m):
    stetson(m, '24201e', '5a4a3a', curl=.030)
    mask(m, '24201e')
    kerchief(m, RED, dots=WHT)
    # money sack
    q = V(.170, .085, .110)
    blob(m, .048, 'c9a46a', 'Cloth', pos=q, scale=(1, 1.05, 1), seg=14, rings=8)
    m.cyl(.016, .022, 'c9a46a', 'Cloth', pos=q + V(0, .055, 0), r2=.022, seg=10)
    m.torus(.017, .004, '6a4024', 'Cloth', pos=q + V(0, .048, 0), seg=10, rs=4)
    m.text('$', .050, '2f7a3a', pos=q + V(.022, .000, .042), rot=(0, 210, 0), depth=.006)


def rodeo_rider(m):
    stetson(m, WHT, RED, curl=.048)
    front_wrap(m, RED, .080, .175, arc=150)
    for y in (.100, .130):
        on_wrap(m, star_outline(.010), WHT, y, -20)
        on_wrap(m, star_outline(.010), WHT, y + .015, 20)
    # hobby horse between the front legs, head poking out at the right
    h = V(.160, .225, .225)
    k = 1.35
    m.beam(V(.140, .165, .150), V(.090, .006, -.170), .008, 'b07a42', 'Wood', seg=8)
    blob(m, .034 * k, '8a5a32', 'Cloth', pos=h, scale=(.8, .9, 1.0), seg=12, rings=6)
    blob(m, .026 * k, '8a5a32', 'Cloth', pos=h + V(.004, -.020, .036) * k, scale=(.9, .85, 1.2), rot=(30, 0, 0), seg=12, rings=6)
    blob(m, .018 * k, 'f1d0a8', 'Cloth', pos=h + V(.006, -.036, .060) * k, scale=(1, .8, 1), seg=10, rings=5)
    for s in (-1, 1):
        m.cyl(.008 * k, .022 * k, '8a5a32', 'Cloth', pos=h + V(s * .016, .036, -.010) * k, r2=.002, rot=(-10, 0, -s * 15), seg=6)
        blob(m, .0055, '17110f', 'Eye', pos=h + V(s * .024, .006, .016) * k, seg=6, rings=3)
    for i in range(5):
        blob(m, .010 * k, '2a2420', 'Fur', pos=h + V(-.004, .028 - i * .016, -.026 - i * .006) * k, scale=(.8, 1.3, 1), seg=6, rings=4)
    m.torus(.026 * k, .003, RED, 'Cloth', pos=h + V(.004, -.020, .040) * k, rot=(60, 0, 0), seg=12, rs=4, scale=(.9, 1, 1.2))


def prospector(m):
    stetson(m, '7a6a55', '4a3a2a', curl=.008, droop=.030, brim=.108)
    m.box((.020, .018, .004), 'a89070', 'Cloth', pos=CROWN + V(.030, .040, .040), rot=(-30, 20, 10), bevel=.001)
    beard(m, 'f4efe6', .07)
    moustache(m, 'f4efe6', 'flat')
    for s in (-1, 1):
        m.tube([V(s * .050, .200, .090), V(s * .060, .150, .150), V(s * .055, .060, .165)], .006, RED, 'Cloth', curve=3, seg=5, flat=.4)
    # gold pan full of nuggets
    q, rot = V(.180, .120, .175), (55, 30, 0)
    m.lathe([(0, 0), (.040, 0), (.056, .012), (.060, .016), (.056, .014), (.038, .004), (0, .004)], '5a5f66', 'Metal', pos=q, rot=rot, seg=16, exact=True)
    R = Euler([math.radians(a) for a in rot], 'YXZ').to_matrix()
    for x, z, r in ((-.012, .006, .010), (.014, -.008, .008), (.002, -.020, .007), (.020, .014, .006)):
        blob(m, r, GOLD, 'Metal', pos=q + R @ V(x, .010, z), scale=(1.2, .8, 1), seg=6, rings=4)
    # pickaxe slung on the back
    m.beam(V(-.110, .060, -.120), V(.060, .260, -.140), .006, 'b07a42', 'Wood', seg=6)
    m.tube([V(.000, .300, -.130), V(.050, .262, -.140), V(.110, .200, -.140)], [.004, .008, .004], '5a5f66', 'Metal', curve=3, seg=6)


def cactus(m):
    # cactus onesie: ribbed green hood with a pink flower, body suit and two upturned arms
    G, D = '5a9a3a', '3f7a2a'
    p = V(0, .225, .088)
    blob(m, .128, G, pos=p + V(0, .004, 0), scale=(1.06, 1.06, 1.0), seg=18, rings=10)
    m.torus(.082, .014, D, 'Cloth', pos=p + V(0, -.010, .088), rot=(82, 0, 0), seg=16, rs=6, scale=(1.05, 1, 1.0))
    for a in (-60, -30, 0, 30, 60):
        r = math.radians(a)
        m.tube([p + V(math.sin(r) * .060, .108, math.cos(r) * .020 - .060), p + V(math.sin(r) * .110, .060, -.060), p + V(math.sin(r) * .126, .000, -.040)],
               .005, D, 'Cloth', curve=3, seg=5)
    for x, y, z in ((-.06, .32, .10), (.07, .31, .11), (-.10, .26, .05), (.11, .26, .07), (0, .345, .05), (-.03, .33, -.02), (.04, .33, -.01)):
        m.cyl(.003, .014, 'fff6d8', 'Plastic', pos=(x, y, z), r2=.0005, rot=(-30 * (z > .06), 0, -x * 300), seg=4)
    q = p + V(0, .142, .000)
    for i in range(5):
        a = i / 5 * math.tau
        blob(m, .014, PNK, pos=q + V(math.sin(a) * .015, .004, math.cos(a) * .015), scale=(1, .5, 1), seg=8, rings=4)
    blob(m, .008, YEL, pos=q + V(0, .010, 0), seg=6, rings=3)
    front_wrap(m, G, .060, .182, arc=170)
    for a in (-56, -28, 0, 28, 56):
        m.tube([wrap_pt(y, a, .060, .182, out=.002) for y in (.065, .100, .135, .170)], .004, D, 'Cloth', curve=2, seg=5)
    for s in (-1, 1):
        m.tube([V(s * .120, .140, .000), V(s * .175, .140, .004), V(s * .200, .165, .006), V(s * .202, .245, .006)], .024, G, 'Cloth', curve=3, seg=10)
        blob(m, .024, G, pos=V(s * .202, .245, .006), seg=10, rings=5)


def lasso_twirler(m):
    stetson(m, 'c9a46a', '6a4024', curl=.050)
    kerchief(m, BLU, dots=WHT)
    # big loop twirling overhead, rope running down to the coo's hoof
    c = V(.050, .455, .040)
    m.torus(.130, .0055, ROPE, 'Cloth', pos=c, rot=(10, 0, -8), seg=28, rs=5)
    m.torus(.010, .006, ROPE, 'Cloth', pos=c + V(.128, -.018, .010), rot=(0, 0, 90), seg=8, rs=5)
    m.tube([V(.150, .095, .160), V(.180, .200, .150), V(.170, .320, .090), V(.178, .432, .050)], .0055, ROPE, 'Cloth', curve=4, seg=6)
    for s in (-1, 1):
        m.tube([V(s * .110, .130, .080), V(s * .128, .070, .090), V(s * .120, .020, .090)], .006, SUEDE, 'Cloth', curve=2, seg=5, flat=2)


def chuckwagon_cook(m):
    # red spotty head bandana, apron, and a pot of beans with a wooden spoon
    p = CROWN + V(0, -.012, -.010)
    blob(m, .074, RED, pos=p, scale=(1.05, .62, 1.10), rot=(-10, 0, 0), seg=16, rings=8)
    for x, z in ((-.030, .040), (.030, .030), (0, -.010), (-.040, -.030), (.045, -.030), (0, .060)):
        m.prism(circle(.009, 8), .004, WHT, 'Cloth', pos=p + V(x, .044 - abs(x) * .3 - abs(z) * .2, z), rot=(-90 + z * 400, 0, x * 400))
    for s in (-1, 1):
        m.tube([p + V(0, .010, -.075), p + V(s * .020, -.010, -.100), p + V(s * .028, -.030, -.100)], .008, RED, 'Cloth', curve=3, seg=5, flat=.4)
    apron(m, WHT, y0=.030, y1=.150)
    q = V(.175, .070, .140)
    m.lathe([(0, -.030), (.040, -.030), (.046, -.022), (.048, .020), (.050, .024), (.044, .024), (.042, .018), (0, .018)], '2a2624', 'Metal', pos=q, seg=16, exact=True)
    m.torus(.050, .0025, '5a5f66', 'Metal', pos=q + V(0, .024, 0), rot=(90, 0, 90), seg=12, rs=4, arc=.5)
    for i in range(9):
        a = i / 9 * math.tau
        blob(m, .009, '8a3a22', 'Plastic', pos=q + V(math.cos(a) * (.012 + (i % 3) * .009), .020, math.sin(a) * (.012 + (i % 3) * .009)), scale=(1.3, .7, 1), seg=6, rings=3)
    m.beam(q + V(-.010, .015, .005), q + V(-.030, .120, -.010), .0045, 'd9a356', 'Wood', seg=6)
    blob(m, .012, 'd9a356', 'Wood', pos=q + V(-.006, .018, .006), scale=(1, .5, 1.4), seg=8, rings=4)


def line_dancer(m):
    # pink cowgirl hat with a star, fringed suede waistcoat, pink star boots
    stetson(m, PNK, WHT, curl=.050)
    m.prism(star_outline(.016), .005, WHT, 'Plastic', pos=CROWN + V(0, .044, .060), rot=(-8, 0, 0))
    front_wrap(m, SUEDE, .085, .178, arc=150)
    for i in range(13):
        a = (i / 12 - .5) * 140
        q = wrap_pt(.088, a, .085, .178, out=.002)
        m.box((.006, .030, .002), 'a8784a', 'Cloth', pos=q + V(0, -.014, 0), rot=(0, a, 0), bevel=0)
    for y, a in ((.130, -30), (.130, 30)):
        on_wrap(m, circle(.008, 10), 'e8e8ee', y, a, .085, .178, mat='Metal')
    boots(m, PNK, trim=WHT)
    kerchief(m, WHT)


def rodeo_clown(m):
    # standing in a wooden barrel held up by braces, with a battered straw hat and a big daisy
    m.lathe([(.168, .005), (.180, .050), (.184, .090), (.178, .135), (.166, .175), (.150, .175), (.160, .135), (.165, .090), (.162, .050), (.150, .005)],
            'b07a42', 'Wood', pos=(0, 0, -.012), scale=(1, 1, 1.08), seg=20, exact=True, smooth=False)
    for y, r in ((.032, .178), (.150, .176)):
        m.torus(r, .0055, '4a4a4a', 'Metal', pos=V(0, y, -.012), seg=20, rs=4, scale=(1, 1, 1.08))
    for i in range(10):
        a = i / 10 * math.tau
        m.box((.003, .150, .003), '7a4a2a', 'Wood', pos=V(math.sin(a) * .185, .090, math.cos(a) * .185 * 1.08 - .012), rot=(0, math.degrees(a), 0), bevel=0)
    for s in (-1, 1):
        m.tube([V(s * .050, .172, .158), V(s * .060, .215, .110), V(s * .065, .225, .000), V(s * .060, .172, -.150)], .006, RED, 'Cloth', curve=3, seg=5, flat=.4)
        blob(m, .006, YEL, 'Plastic', pos=V(s * .050, .170, .164), seg=6, rings=3)
    stetson(m, 'e6cb84', '2f7a3a', curl=.010, droop=.020, brim=.105)
    q = CROWN + V(.048, .028, .030)
    for i in range(6):
        a = i / 6 * math.tau
        blob(m, .010, WHT, pos=q + V(math.sin(a) * .012, math.cos(a) * .012, 0), scale=(1, 1, .4), rot=(0, 30, 0), seg=6, rings=3)
    blob(m, .007, YEL, pos=q + V(0, 0, .004), seg=6, rings=3)


def blacksmith(m):
    cap(m, '3a3330', flat=True)
    apron(m, LEATHER, y0=.030, y1=.155)
    q = V(.175, .200, .150)
    M = Matrix.Translation(q) @ Matrix.Rotation(math.radians(35), 4, 'Y') @ Matrix.Rotation(math.radians(90), 4, 'X') @ Matrix.Rotation(math.radians(21.6), 4, 'Y')
    m.torus(.042, .011, 'b8bcc4', 'Metal', seg=14, rs=6, arc=.62, matrix=M)
    for i in range(6):
        a = math.radians(-50 + i * 20 + (40 if i > 2 else 0))
        blob(m, .0035, '3a3a40', 'Metal', pos=q + Matrix.Rotation(math.radians(35), 3, 'Y') @ V(math.sin(a) * .042, -math.cos(a) * .042, .010), seg=6, rings=3)
    m.beam(V(.160, .060, .150), q + V(-.004, -.040, -.020), .0055, 'b07a42', 'Wood', seg=6)
    # anvil at the hooves
    a = V(.060, .000, .220)
    m.box((.070, .020, .040), '3a3a40', 'Metal', pos=a + V(0, .010, 0), bevel=.004)
    m.box((.040, .022, .028), '3a3a40', 'Metal', pos=a + V(0, .030, 0), bevel=.003)
    m.box((.090, .020, .042), '4a4a52', 'Metal', pos=a + V(.004, .050, 0), bevel=.004)
    m.cyl(.018, .040, '4a4a52', 'Metal', pos=a + V(.068, .052, 0), r2=.002, rot=(0, 0, 90), scale=(1, 1, .9), seg=8)


def banjo_picker(m):
    # frayed straw hat, denim dungarees, a stalk of hay in the mouth, and a banjo
    wide_hat(m, 'e6cb84', 'e6cb84', brim=.110, crown_r=.055, h=.050, curl=-.006, dent=False)
    for i in range(10):
        a = i / 10 * math.tau + .2
        m.box((.010, .002, .014), 'd8b870', 'Cloth', pos=CROWN + V(math.sin(a) * .108, -.008, math.cos(a) * .100), rot=(-8, math.degrees(a), 0), bevel=0)
    front_wrap(m, '4a6a9a', .060, .165, arc=120)
    for s in (-1, 1):
        m.tube([wrap_pt(.160, s * 40, .060, .165), V(s * .070, .200, .060), V(s * .070, .200, -.080)], .006, '4a6a9a', 'Cloth', curve=3, seg=5, flat=.4)
        blob(m, .007, GOLD, 'Metal', pos=wrap_pt(.155, s * 40, .060, .165, out=.006), seg=6, rings=3)
    m.tube([MUZZLE + V(.020, -.022, -.004), MUZZLE + V(.055, -.020, .010), MUZZLE + V(.085, -.010, .020)], .0022, 'e6cb84', 'Cloth', curve=2, seg=4)
    # banjo slung across the front
    b, yaw = V(.150, .110, .172), 25
    Ry = Matrix.Rotation(math.radians(yaw), 3, 'Y')
    m.prism(circle(.050, 18), .016, 'c08a52', 'Wood', pos=b, rot=(0, yaw, 0))
    m.prism(circle(.043, 18), .004, WHT, 'Paint', pos=b + Ry @ V(0, 0, .007), rot=(0, yaw, 0))
    d = Ry @ V(-.60, .80, 0)
    m.beam(b + d * .045, b + d * .200, .0065, '6a4024', 'Wood', seg=6, square=True)
    m.box((.024, .038, .010), '6a4024', 'Wood', pos=b + d * .215, rot=(0, yaw, 37), bevel=.003)
    for k in (-1, 1):
        m.tube([b + Ry @ V(k * .004, -.030, .010), b + d * .200 + Ry @ V(k * .004, 0, .008)], .0008, 'e8e8ee', 'Metal', seg=4)


TYPES = [
    T('Cowboy', 'ginger', cowboy),
    T('Sheriff', 'black', sheriff, price=2),
    T('Bandit', 'dun', bandit),
    T('Rodeo Rider', 'brindle', rodeo_rider),
    T('Prospector', 'red', prospector),
    T('Cactus', 'moss', cactus),
    T('Lasso Twirler', 'red', lasso_twirler),
    T('Chuckwagon Cook', 'ginger', chuckwagon_cook),
    T('Line Dancer', 'white', line_dancer),
    T('Rodeo Clown', 'dun', rodeo_clown),
    T('Blacksmith', 'brindle', blacksmith),
    T('Banjo Picker', 'silver', banjo_picker),
]
