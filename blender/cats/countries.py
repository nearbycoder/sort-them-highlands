from wardrobe import *
from catalogue import T

CATEGORY = 'Around the World'
RED, WHT, BLU, GRN, YEL = 'd8343a', 'f6f2ea', '2b4ea2', '1f8a4a', 'f2c53a'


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


def kerchief(m, color=RED, y=.168, z=.150):
    m.poly([V(-.042, y, z), V(.042, y, z), V(0, y - .052, z + .016)], [(0, 1, 2)], color, 'Cloth', smooth=False)
    m.poly([V(-.042, y, z - .004), V(.042, y, z - .004), V(0, y - .052, z + .012)], [(0, 2, 1)], color, 'Cloth', smooth=False)
    blob(m, .012, color, pos=V(0, y - .002, z + .004), scale=(1.2, .9, .8), seg=8, rings=4)


def clogs(m, color='f2c53a', mat='Wood', pom=None):
    for s in (-1, 1):
        blob(m, .036, color, mat, pos=V(s * .068, .018, .070), scale=(.62, .52, 1.25), seg=12, rings=6)
        if pom: blob(m, .016, pom, 'Cloth', pos=V(s * .068, .028, .112), seg=8, rings=5)


def pleated_skirt(m, color, y0, y1, r0, r1, n=26, mat='Cloth'):
    """A flared skirt with crisp knife pleats (alternating radii, flat shaded)."""
    verts = []
    for y, r in ((y0, r0), (y1, r1)):
        for i in range(n):
            a = i / n * math.tau
            k = r * (1 if i % 2 == 0 else .93)
            verts.append((math.sin(a) * k * 1.03, y, math.cos(a) * k * 1.10 - .006))
    faces = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    m.poly(verts, faces, color, mat, smooth=False, recalc=False)
    m.poly(verts, [f[::-1] for f in faces], color, mat, smooth=False, recalc=False)


# ---- flags ---------------------------------------------------------------------------------------
def flag(m, bands, horiz=False, extra=None, top=(-.118, .455, -.105), base=(-.088, .175, -.100), w=.084, h=.056, side=-1):
    """A little flag on a stick poking up behind the coo's left shoulder; bands run from the hoist."""
    a, b = V(base), V(top)
    m.beam(a, b + V(0, .008, 0), .0045, '7a4a2a', 'Wood', seg=6)
    blob(m, .0085, GOLD, 'Metal', pos=b + V(0, .014, 0), seg=8, rings=4)
    c = b + V(side * (w / 2 + .004), -h / 2 - .002, 0)
    n = len(bands)
    for i, k in enumerate(bands):
        if horiz:
            m.box((w, h / n, .004), k, 'Cloth', pos=c + V(0, h / 2 - (i + .5) * h / n, 0), bevel=0)
        else:
            m.box((w / n, h, .004), k, 'Cloth', pos=V(b.x + side * (.004 + (i + .5) * w / n), c.y, c.z), bevel=0)
    if extra: extra(m, c, w, h, side)


def decal(m, outline, color, pos, depth=.0066, mat='Cloth'):
    m.prism(outline, depth, color, mat, pos=pos)


def f_japan(m, c, w, h, s): decal(m, circle(.016), 'c8202e', c)
def f_mexico(m, c, w, h, s): decal(m, circle(.009, 10), '8a5a2a', c)
def f_india(m, c, w, h, s): decal(m, circle(.007, 10), '1d2a7a', c, depth=.0068)


def f_usa(m, c, w, h, s):
    decal(m, [(-w * .22, -h * .23), (w * .22, -h * .23), (w * .22, h * .23), (-w * .22, h * .23)], '1d2a6a', c + V(-s * w * .28, h * .27, 0))
    for i in range(3):
        decal(m, star_outline(.0045), WHT, c + V(-s * w * .28 + (i - 1) * .011, h * .27 + (.004 if i % 2 else -.004), 0), depth=.0074)


def f_brazil(m, c, w, h, s):
    decal(m, [(-w * .42, 0), (0, h * .40), (w * .42, 0), (0, -h * .40)], YEL, c)
    decal(m, circle(.011, 12), '1d3a8a', c, depth=.0074)


def f_canada(m, c, w, h, s):
    leaf = [(0, .016), (.004, .009), (.010, .011), (.008, .004), (.014, .003), (.006, -.004), (.008, -.009), (.002, -.007), (.001, -.015),
            (-.001, -.015), (-.002, -.007), (-.008, -.009), (-.006, -.004), (-.014, .003), (-.008, .004), (-.010, .011), (-.004, .009)]
    decal(m, leaf, 'd8343a', c)


def f_swiss(m, c, w, h, s):
    decal(m, [(-.016, -.0045), (.016, -.0045), (.016, .0045), (-.016, .0045)], WHT, c)
    decal(m, [(-.0045, -.016), (.0045, -.016), (.0045, .016), (-.0045, .016)], WHT, c)


def f_china(m, c, w, h, s):
    decal(m, star_outline(.010), YEL, c + V(-s * w * .26, h * .18, 0))
    for i in range(3):
        decal(m, star_outline(.004), YEL, c + V(-s * (w * .10 - (i % 2) * .004), h * (.34 - i * .17), 0))


def f_greece(m, c, w, h, s):
    q = c + V(-s * w * .30, h * .25, 0)
    decal(m, [(-w * .20, -h * .25), (w * .20, -h * .25), (w * .20, h * .25), (-w * .20, h * .25)], '1d4aa2', q)
    decal(m, [(-w * .20, -.0025), (w * .20, -.0025), (w * .20, .0025), (-w * .20, .0025)], WHT, q, depth=.0074)
    decal(m, [(-.0025, -h * .25), (.0025, -h * .25), (.0025, h * .25), (-.0025, h * .25)], WHT, q, depth=.0074)


# ---- the costumes --------------------------------------------------------------------------------
def parisian(m):
    beret(m, '24201e')
    front_wrap(m, WHT, .080, .180)
    for y in (.094, .116, .138):
        wrap_stripe(m, y, '22346e')
    # baguette tucked under the right arm
    rot = (-58, 0, -14)
    p = V(.170, .150, .065)
    m.lathe([(0, -.120), (.010, -.114), (.016, -.090), (.018, 0), (.016, .090), (.010, .114), (0, .120)], 'd9a356', 'Paint', pos=p, rot=rot, seg=10, exact=True)
    d = Euler([math.radians(a) for a in rot], 'YXZ').to_matrix() @ V(0, 1, 0)
    for t in (-.07, -.025, .02, .065):
        blob(m, .010, 'f1d79a', 'Paint', pos=p + d * t + V(.012, .008, .006), scale=(1, .45, 1.8), rot=rot, seg=8, rings=4)
    flag(m, ['2b4ea2', WHT, RED])


def gondolier(m):
    # straw boater with a red ribbon
    p = CROWN + V(0, .004, -.004)
    m.cyl(.104, .007, 'e6cb84', 'Cloth', pos=p, rot=(-8, 0, 0), bevel=.003)
    m.cyl(.060, .040, 'e6cb84', 'Cloth', pos=p + V(0, .022, -.002), rot=(-8, 0, 0), bevel=.004)
    m.cyl(.0615, .014, 'c8202e', 'Cloth', pos=p + V(0, .012, -.002), rot=(-8, 0, 0))
    for s in (-1, 1):
        m.tube([p + V(s * .012, .010, -.062), p + V(s * .022, -.020, -.078), p + V(s * .028, -.050, -.080)], .005, 'c8202e', 'Cloth', flat=.35, curve=3)
    front_wrap(m, WHT, .080, .180)
    for y in (.094, .116, .138, .160):
        wrap_stripe(m, y, 'c8202e')
    belt(m, '24201e', '24201e', y=.072)
    # the long gondola oar, standing beside the coo
    a, b = V(.185, .015, .150), V(.160, .430, .085)
    m.beam(a, b, .008, 'b07a42', 'Wood', seg=8)
    m.box((.034, .110, .008), 'b07a42', 'Wood', pos=a + V(.002, .045, .010), rot=(-8, 0, 0), bevel=.003)
    blob(m, .012, '7a4a2a', 'Wood', pos=b, seg=8, rings=4)
    flag(m, [GRN, WHT, RED])


def matsuri_dancer(m):
    # happi coat in indigo with white collar bands, and a hachimaki with the red sun on the front
    front_wrap(m, '2a3f7a', .065, .182, arc=170, lapels=WHT)
    wrap_stripe(m, .074, WHT, .065, .182, arc=170, h=.006)
    headband(m, WHT)
    m.cyl(.012, .004, 'c8202e', 'Cloth', pos=(0, .312, .186), rot=(72, 0, 0))
    # round uchiwa fan
    q = V(.168, .205, .150)
    m.beam(V(.150, .070, .145), q + V(0, -.040, 0), .004, '7a4a2a', 'Wood', seg=6)
    m.prism(circle(.046, 18), .004, WHT, 'Paint', pos=q, rot=(0, 35, 0))
    m.prism(circle(.026, 14), .0062, 'c8202e', 'Paint', pos=q, rot=(0, 35, 0))
    m.torus(.046, .003, '7a4a2a', 'Wood', pos=q, rot=(90, 35, 0), seg=18, rs=5)
    flag(m, [WHT], extra=f_japan)


def mariachi(m):
    # big black sombrero with gold trim, lifted clear of the horns
    p = CROWN + V(0, .006, -.006)
    wide_hat(m, '2a2420', 'e8b33a', pos=p, brim=.150, crown_r=.052, h=.090, curl=.045, tilt=-6)
    m.torus(.152, .0045, 'e8b33a', 'Metal', pos=p + V(0, .040, 0), rot=(-6, 0, 0), seg=28, rs=5, scale=(1, 1, .9))
    front_wrap(m, '2a2420', .090, .178, arc=130, buttons_=GOLD)
    bowtie(m, 'c8202e', y=.150)
    # a pair of maracas
    for s, k in ((1, 'e8b33a'), (-1, 'c8202e')):
        h0 = V(s * (.135 if s > 0 else .085), .070, .170)
        h1 = h0 + V(s * .014, .055, .020)
        m.beam(h0, h1, .0045, 'f6f2ea', 'Paint', seg=6)
        blob(m, .026, k, 'Plastic', pos=h1 + V(s * .010, .022, .006), scale=(1, 1.2, 1))
        m.torus(.0255, .004, '2f8a4a', 'Plastic', pos=h1 + V(s * .010, .022, .006), seg=12, rs=5)
    flag(m, ['1f7a45', WHT, 'c8302e'], extra=f_mexico)


def ballpark_fan(m):
    cap(m, '1d2a5a', peak='c8202e', flat=False)
    front_wrap(m, WHT, .080, .180)
    m.text('7', .052, 'c8202e', pos=wrap_pt(.128, 0, out=.002) + V(0, 0, .001), rot=(0, 180, 0), depth=.004)
    wrap_stripe(m, .174, '1d2a5a')
    # giant foam finger
    q = V(.170, .185, .125)
    m.box((.060, .062, .036), YEL, 'Plastic', pos=q, rot=(0, 25, -8), bevel=.014, seg=2)
    m.beam(q + V(-.004, .020, 0), q + V(-.012, .118, -.004), .015, YEL, 'Plastic', seg=10)
    blob(m, .015, YEL, 'Plastic', pos=q + V(-.012, .118, -.004), seg=10, rings=5)
    m.beam(q + V(-.024, .012, .010), q + V(-.044, .030, .020), .011, YEL, 'Plastic', seg=8)
    m.beam(q + V(0, -.060, 0), q + V(0, -.020, 0), .024, YEL, 'Plastic', seg=10)
    m.text('#1', .026, '1d2a5a', pos=q + V(.008, -.004, .020), rot=(0, 205, -8), depth=.004)
    flag(m, ['c8202e', WHT] * 3 + ['c8202e'], horiz=True, extra=f_usa)


def samba_star(m):
    # carnival feather fan, a sparkly tiara band and a feather boa
    base = V(0, .300, .030)
    cols = ['2fa84a', YEL, '2b6ac8', 'e0508a', '2fa84a', YEL, '2b6ac8', 'e0508a', '2fa84a']
    for i, k in enumerate(cols):
        a = math.radians(-72 + i * 18)
        L = .135 - abs(i - 4) * .006
        d = V(math.sin(a), math.cos(a), -.25)
        blob(m, .046, k, 'Cloth', pos=base + d * L * .62, scale=(.42, L / .085, .14), rot=(-12, 0, -math.degrees(a)), seg=10, rings=5)
        blob(m, .010, WHT, 'Cloth', pos=base + d * L * 1.10, seg=8, rings=4)
    m.torus(.074, .009, GOLD, 'Metal', pos=CROWN + V(0, -.010, -.004), rot=(-12, 0, 0), seg=18, rs=6)
    for x in (-.03, 0, .03):
        m.prism(star_outline(.014 if x == 0 else .009), .006, GOLD, 'Metal', pos=V(x, .318 + (.008 if x == 0 else 0), .168), rot=(-12, 0, 0))
    for i in range(11):
        a = (i / 11 - .5) * 2.2
        blob(m, .019, ['e0508a', YEL][i % 2], 'Cloth', pos=V(math.sin(a) * .118, .160 + math.cos(a) * .010, math.cos(a) * .112 + .035), seg=8, rings=5)
    flag(m, [GRN], extra=f_brazil)


def bhangra_dancer(m):
    # wound turban with a starched fan (turra) and a jewel, sparkly waistcoat, dhol drum
    p = CROWN + V(0, -.004, -.004)
    for i, (k, R) in enumerate((('f28c28', .072), ('e0508a', .066), ('f28c28', .058))):
        m.torus(R, .016, k, 'Cloth', pos=p + V(0, .006 + i * .018, -i * .002), rot=(-10 + i * 6, 0, i * 4), seg=16, rs=8, scale=(1.06, 1, 1.05))
    blob(m, .052, 'f28c28', pos=p + V(0, .040, -.006), scale=(1, .55, 1), seg=14, rings=6)
    fan = [(0, 0)] + [(math.cos(math.radians(a)) * .060, math.sin(math.radians(a)) * .060 + .0) for a in range(30, 151, 15)]
    m.prism(fan, .006, 'e0508a', 'Cloth', pos=p + V(.010, .060, -.020), rot=(0, 10, -12))
    blob(m, .011, '2fa84a', 'Glass', pos=p + V(0, .040, .072), seg=8, rings=4)
    m.torus(.012, .003, GOLD, 'Metal', pos=p + V(0, .040, .070), rot=(80, 0, 0), seg=10, rs=4)
    front_wrap(m, '1d2a5a', .085, .180, arc=130, lapels=GOLD, buttons_=GOLD)
    # dhol drum slung on the right side
    d = V(.168, .110, .095)
    m.cyl(.042, .090, 'd8343a', 'Paint', pos=d, rot=(0, 0, 90), seg=16, r2=.044)
    for s in (-1, 1):
        m.cyl(.045, .006, 'f4e9d2', 'Cloth', pos=d + V(s * .046, 0, 0), rot=(0, 0, 90), seg=16)
    for i in range(6):
        a = i / 6 * math.tau
        m.tube([d + V(-.044, math.sin(a) * .045, math.cos(a) * .045), d + V(.044, math.sin(a + .52) * .045, math.cos(a + .52) * .045)], .0022, GOLD, 'Cloth', seg=4)
    m.tube([V(.150, .200, .040), d + V(-.020, .042, -.020)], .004, GOLD, 'Cloth', seg=4)
    m.tube([d + V(.050, .010, .030), d + V(.080, .060, .070), d + V(.070, .110, .070)], .0045, '7a4a2a', 'Wood', curve=3, seg=6)
    flag(m, ['f28c28', WHT, '1f8a4a'], horiz=True, extra=f_india)


def tulip_grower(m):
    # Volendam-style lace bonnet with turned-up wings, blue dress, white apron, yellow clogs and tulips
    p = CROWN + V(0, -.016, -.006)
    m.lathe([(0, .060), (.034, .056), (.062, .040), (.076, .014), (.078, -.012), (0, -.012)], WHT, 'Cloth', pos=p, rot=(-10, 0, 0), seg=16, exact=True)
    m.cyl(.008, .024, WHT, 'Cloth', pos=p + V(0, .070, -.008), r2=.002, seg=8)
    for s in (-1, 1):
        blob(m, .040, WHT, 'Cloth', pos=p + V(s * .085, .024, .010), scale=(.45, 1.25, .95), rot=(0, 0, s * -38), seg=10, rings=5)
    front_wrap(m, '2b4ea2', .085, .180, arc=150)
    apron(m, WHT, y0=.040, y1=.145)
    clogs(m)
    # bunch of tulips
    h = V(.160, .085, .150)
    for k, tip in (('d8343a', V(.180, .250, .175)), (YEL, V(.205, .225, .135)), ('e0508a', V(.150, .235, .120))):
        m.tube([h, (h + tip) / 2 + V(0, 0, .006), tip], .0035, '3f8a3a', 'Cloth', curve=3, seg=5)
        m.lathe([(0, -.006), (.012, 0), (.017, .018), (.014, .034), (.008, .030), (0, .020)], k, 'Cloth', pos=tip, seg=10, exact=True)
    blob(m, .022, '3f8a3a', 'Cloth', pos=h + V(.010, .040, .006), scale=(.5, 1.8, .3), rot=(0, 30, -20), seg=8, rings=4)
    flag(m, ['c8302e', WHT, '2b4ea2'], horiz=True)


def mountie(m):
    # campaign hat with the pinched 'lemon squeezer' crown, red serge tunic, brown cross-belt
    p = CROWN + V(0, .010, -.004)
    m.cyl(.112, .007, 'a07a48', 'Cloth', pos=p, rot=(-6, 0, 0), bevel=.003)
    m.lathe([(.060, 0), (.058, .030), (.030, .070), (.006, .084), (0, .084)], 'a07a48', 'Cloth', pos=p + V(0, .002, 0), rot=(-6, 45, 0), seg=4, exact=True, smooth=False)
    m.cyl(.0545, .012, '5a3a22', 'Cloth', pos=p + V(0, .010, 0), rot=(-6, 45, 0), seg=4)
    front_wrap(m, 'c8202e', .070, .182, arc=165, buttons_=GOLD)
    m.box((.060, .018, .012), '1d2a4a', 'Cloth', pos=wrap_pt(.176, 0, .070, .182), bevel=.004)
    sash(m, '6a4024')
    belt(m, '6a4024', GOLD, y=.074)
    flag(m, ['d8343a', WHT, 'd8343a'], extra=f_canada)


def alphorn_player(m):
    # little felt alpine hat with a feather, red waistcoat with an edelweiss, and the long alphorn
    wide_hat(m, '3f6a3a', '8a2a2a', brim=.080, crown_r=.050, h=.055, curl=.014)
    blob(m, .016, '6a5a48', 'Fur', pos=CROWN + V(-.052, .045, -.030), scale=(.7, 1.5, .7), rot=(0, 0, 25), seg=8, rings=5)
    blob(m, .012, 'd8d0c0', 'Fur', pos=CROWN + V(-.062, .068, -.034), scale=(.8, 1.2, .8), seg=8, rings=4)
    front_wrap(m, 'b8302e', .085, .180, arc=135, buttons_=SILVER)
    m.prism(star_outline(.016, 6, .35), .004, WHT, 'Cloth', pos=wrap_pt(.160, -28), rot=(0, -28, 0))
    pts = [V(.010, .150, .252), V(.040, .120, .290), V(.095, .072, .330), V(.160, .034, .365)]
    m.tube(pts, [.006, .009, .013, .018], 'b07a42', 'Wood', curve=3, seg=10)
    q = V(.188, .044, .378)
    m.lathe([(.018, -.020), (.022, -.004), (.032, .010), (.044, .020), (.046, .024), (.040, .020), (0, .012)], 'b07a42', 'Wood', pos=q, rot=(-10, 0, -55), seg=14, exact=True)
    for t, k in ((.25, '7a4a2a'), (.55, '7a4a2a')):
        i = int(t * (len(pts) - 1))
        c = pts[i].lerp(pts[i + 1], t * (len(pts) - 1) - i)
        m.torus(.011 + t * .008, .003, k, 'Wood', pos=c, rot=(0, 30, 60), seg=10, rs=4)
    flag(m, ['d8343a'], extra=f_swiss, w=.058, h=.058)


def lion_dancer(m):
    # lion-dance head as a hood: red and gold with big googly eyes, a forehead horn and a white mane
    p = V(0, .225, .088)
    blob(m, .126, 'd8343a', pos=p, scale=(1.02, 1.0, .98), seg=18, rings=10)
    m.torus(.082, .016, GOLD, 'Cloth', pos=p + V(0, -.010, .088), rot=(82, 0, 0), seg=16, rs=8, scale=(1.05, 1, 1.0))
    for i in range(13):
        a = (i / 12 - .5) * math.radians(250)
        blob(m, .020, WHT, 'Fur', pos=p + V(math.sin(a) * .100, math.cos(a) * .098 - .008, .090 - abs(math.sin(a)) * .018), seg=8, rings=5)
    for s in (-1, 1):
        e = p + V(s * .046, .108, .058)
        blob(m, .028, WHT, 'Plastic', pos=e, scale=(1, 1, .8), seg=12, rings=6)
        blob(m, .014, '17110f', 'Plastic', pos=e + V(0, .002, .020), seg=8, rings=5)
        m.tube([e + V(-.028, .020, .000), e + V(0, .032, .006), e + V(.028, .020, 0)], .006, GOLD, 'Cloth', curve=3, seg=6)
    m.cyl(.012, .040, GOLD, 'Metal', pos=p + V(0, .128, .030), r2=.004, rot=(-30, 0, 0), seg=8)
    blob(m, .022, '2fa84a', 'Cloth', pos=p + V(0, .040, .118), seg=8, rings=5)
    cape(m, 'd8343a', GOLD, length=.15)
    flag(m, ['d8343a'], extra=f_china)


def greek_dancer(m):
    # red fez with a long tassel, white pleated fustanella, embroidered navy waistcoat, pompom shoes
    p = CROWN + V(0, -.010, -.004)
    m.cyl(.046, .060, 'b8202e', 'Cloth', pos=p + V(0, .026, 0), r2=.038, rot=(-8, 0, 0), seg=16)
    m.tube([p + V(0, .058, -.004), p + V(.032, .052, .004), p + V(.052, .020, .012), p + V(.060, -.020, .020)], [.004, .005, .006, .007],
           '24201e', 'Cloth', curve=3, seg=6)
    blob(m, .012, '24201e', 'Cloth', pos=p + V(.061, -.030, .021), scale=(1, 1.7, 1), seg=8, rings=4)
    pleated_skirt(m, 'f4f0e8', .040, .095, .168, .142)
    belt(m, 'b8202e', 'b8202e', y=.094)
    front_wrap(m, '1d2a5a', .090, .182, arc=130, lapels=GOLD)
    for y in (.110, .140):
        for s in (-1, 1):
            m.prism(star_outline(.008, 4, .4), .004, GOLD, 'Cloth', pos=wrap_pt(y, s * 40), rot=(0, s * 40, 0))
    clogs(m, 'b8202e', 'Cloth', pom='24201e')
    flag(m, ['1d4aa2', WHT] * 2 + ['1d4aa2'], horiz=True, extra=f_greece)


TYPES = [
    T('Parisian', 'ginger', parisian),
    T('Gondolier', 'white', gondolier),
    T('Matsuri Dancer', 'black', matsuri_dancer),
    T('Mariachi', 'dun', mariachi),
    T('Ballpark Fan', 'silver', ballpark_fan),
    T('Samba Star', 'ginger', samba_star, price=2),
    T('Bhangra Dancer', 'red', bhangra_dancer),
    T('Tulip Grower', 'brindle', tulip_grower),
    T('Mountie', 'dun', mountie),
    T('Alphorn Player', 'white', alphorn_player),
    T('Lion Dancer', 'black', lion_dancer, price=2),
    T('Greek Dancer', 'silver', greek_dancer),
]
