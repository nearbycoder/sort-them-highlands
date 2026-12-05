from wardrobe import *
from catalogue import T
from onesies import bead, hold

CATEGORY = 'Sports'


# ---- patterns and kit ---------------------------------------------------------------------------------------
def argyle(c1, c2, line=None, k=36):
    a, b, ln = col(c1), col(c2), col(line) if line else None

    def fn(c, _):
        u, v = c.x * k, c.y * k * .75
        i, j = math.floor(u + v), math.floor(u - v)
        return a if (i + j) % 2 == 0 else b
    return fn


def panel(m, color, y0=.080, y1=.180, arc=150, colorfn=None, r=.150, n=24, rows=10, mat='Cloth'):
    """wardrobe.front_wrap with a finer grid, so painted stripes stay crisp."""
    verts, faces = [], []
    for j in range(rows + 1):
        t = j / rows
        y = y0 + (y1 - y0) * t
        rr = r * (1 + .06 * math.sin(t * math.pi)) - max(0, t - .75) * .10
        for i in range(n + 1):
            a = math.radians((i / n - .5) * arc)
            verts.append((math.sin(a) * rr * 1.04, y, math.cos(a) * rr * 1.08 + .010))
    for j in range(rows):
        for i in range(n):
            q = j * (n + 1) + i
            faces.append((q, q + n + 1, q + n + 2, q + 1))
    m.poly(verts, faces, color, mat, recalc=False, colorfn=colorfn)
    m.poly([(x * .985, y, z * .985) for x, y, z in verts], [f[::-1] for f in faces], color, mat, recalc=False, colorfn=colorfn)


def jersey(m, color, colorfn=None, collar_c=None, num=None, ink=WHITE, arc=175, y0=.060):
    panel(m, color, y0, .178, arc=arc, colorfn=colorfn)
    if collar_c:
        m.torus(.104, .008, collar_c, 'Cloth', pos=(0, .176, .052), rs=6, scale=(1.10, .8, 1.06))
    if num:
        m.text(num, .045, ink, pos=(0, .112, .184), rot=(-4, 180, 0), depth=.004)


def sweatband(m, color, y=.288):
    m.torus(.094, .011, color, 'Cloth', pos=(0, y, .098), rot=(-18, 0, 0), rs=6, scale=(1.08, 1, 1.02))


def visor_cap(m, color, peak=None):
    p = CROWN + V(0, -.020, 0)
    m.torus(.092, .012, color, 'Cloth', pos=p + V(0, -.002, .004), rot=(-14, 0, 0), rs=6, scale=(1.08, 1, 1.05))
    bead(m, .070, peak or color, 'Cloth', pos=p + V(0, .002, .090), scale=(.95, .10, .70), rot=(-18, 0, 0))


def backwards_cap(m, color, peak):
    p = CROWN + V(0, -.004, 0)
    bead(m, .068, color, 'Cloth', pos=p + V(0, .006, -.004), scale=(1.05, .72, 1.08), rot=(-8, 0, 0), seg=12, rings=6)
    bead(m, .058, peak, 'Cloth', pos=p + V(0, -.006, -.072), scale=(.95, .12, .85), rot=(10, 0, 0))
    bead(m, .010, peak, 'Cloth', pos=p + V(0, .054, -.004))


# ---- types ------------------------------------------------------------------------------------------------
def golf_bag(m):
    b = BACK + V(.040, -.050, -.030)
    m.cyl(.038, .150, '2f5a32', 'Cloth', pos=b, rot=(-22, 0, -18), seg=12, bevel=.006)
    m.cyl(.041, .022, WHITE, 'Cloth', pos=b + V(.020, .066, -.026), rot=(-22, 0, -18), seg=12)
    for i, (dx, dz, c) in enumerate(((-.012, .006, '9a6a3a'), (.014, -.004, SILVER), (.0, -.024, '24201e'))):
        t = b + V(.032 + dx, .108 + i * .010, -.048 + dz)
        m.beam(t + V(-.014, -.040, .016), t, .005, SILVER, 'Metal', seg=6)
        m.box((.022, .020, .030), c, 'Wood' if i == 0 else 'Metal', pos=t + V(0, .008, .004), bevel=.006)
    m.tube([b + V(-.030, .060, .030), V(.08, .24, .02), V(.11, .17, .10)], .005, '24201e', 'Cloth', curve=3, flat=.5, seg=6)


def golfer(m):
    chk = tartan('c23a3a', '24201e', '2f5a32', 'e8c34a', .8)
    cap(m, 'c23a3a', check=chk)
    front_wrap(m, 'f2c823', .075, .175, arc=165)
    m.poly([V(-.040, .178, .168), V(.040, .178, .168), V(0, .130, .185)], [(0, 1, 2)], '2f5e86', 'Cloth')
    collar(m, WHITE, .168)
    golf_bag(m)
    # club held at the side, head down by the tee
    a, b = hold(.04, .07), V(.080, .012, .280)
    m.beam(a, b, .0055, SILVER, 'Metal', seg=8)
    m.beam(a + (a - b).normalized() * .006, a + (b - a) * .16, .0085, '24201e', 'Cloth', seg=8)
    bead(m, .026, '7a4a2a', 'Wood', pos=b + V(-.014, .008, .006), scale=(1.3, .75, 1), rot=(0, -20, 0))
    m.cyl(.006, .022, WHITE, 'Plastic', pos=(-.055, .011, .262), r2=.002, seg=6)
    bead(m, .017, 'ffffff', 'Plastic', pos=(-.055, .036, .262))


def curler(m):
    tam(m, '2f5a32', '2f5a32', 'c23a3a', mat=TARTAN_GREEN)
    scarf(m, 'c23a3a', stripe='f4f0e6')
    st = V(-.040, 0, .262)
    m.lathe([(0, 0), (.054, 0), (.062, .010), (.062, .030), (.054, .042), (0, .042)], '8e8a86', 'Rock', pos=st, seg=20,
            colorfn=lambda c, _: col('6e6a68') if abs(c.y - .021) < .006 else col('9a9692'))
    m.cyl(.040, .006, 'c23a3a', 'Plastic', pos=st + V(0, .044, 0), seg=16)
    m.tube([st + V(0, .046, -.018), st + V(0, .066, -.012), st + V(0, .068, .016), st + V(0, .060, .040)], .007, 'c23a3a', 'Plastic', curve=3, seg=8)
    a, b = V(.160, .022, .270), V(.150, .330, .050)
    m.beam(a, b, .007, '2b2b2e', 'Plastic', seg=8)
    m.box((.040, .018, .090), 'c23a3a', 'Cloth', pos=a + V(0, -.006, .010), rot=(0, 0, 0), bevel=.007)
    m.box((.034, .008, .084), '24201e', 'Cloth', pos=a + V(0, -.016, .010), bevel=.003)


def footballer(m):
    jersey(m, 'c23a3a', stripes('c23a3a', 'f6f2ea', 'x', 55), collar_c='f6f2ea')
    m.box((.06, .055, .004), 'f6f2ea', 'Cloth', pos=(0, .112, .186), bevel=.002)
    m.text('9', .050, 'c23a3a', pos=(0, .110, .189), rot=(0, 180, 0), depth=.004)
    b = V(-.020, .042, .248)
    m.ball(.042, 'f6f2ea', 'Plastic', pos=b, sub=2, colorfn=lambda c, _: col('24201e') if noise.noise(V(c) * 90) > .35 else col('f6f2ea'))


def rugby(m):
    helmet(m, '1d2a4a', mat='Cloth', r=.084)
    for s_ in (-1, 1):
        bead(m, .030, '1d2a4a', 'Cloth', pos=(s_ * .110, .250, .105), scale=(.5, 1.1, 1))
    m.tube([V(-.07, .26, .12), V(-.05, .16, .175), V(0, .145, .185), V(.05, .16, .175), V(.07, .26, .12)], .005, '1d2a4a', 'Cloth', curve=3, seg=6)
    jersey(m, '2f7a3a', stripes('2f7a3a', 'f2c23a', 'y', 95), collar_c=WHITE)
    q = hold(.06, .02)
    m.lathe([(0, -.058), (.018, -.046), (.032, -.022), (.037, 0), (.032, .022), (.018, .046), (0, .058)], '9a4e24', 'Plastic', pos=q, rot=(70, 20, 0), seg=12,
            colorfn=lambda c, _: col(WHITE) if abs((c - q).dot(V(0, .34, .94).normalized()) - .030) < .006 else col('9a4e24'))


def tennis(m):
    visor_cap(m, WHITE, '3aa860')
    sweatband(m, '3aa860', .275)
    jersey(m, WHITE, collar_c='3aa860')
    collar(m, WHITE, .170)
    h = hold(.03, -.02)
    top = h + V(.020, .160, -.010)
    m.beam(h, h + V(.010, .080, -.005), .008, 'f6f2ea', 'Plastic', seg=8)
    m.beam(h + V(-.001, -.005, 0), h + V(.001, .040, -.002), .010, '2f5e86', 'Cloth', seg=8)
    m.torus(.058, .008, '2f5e86', 'Plastic', pos=top, rot=(90, 0, 4), rs=6, seg=18, scale=(.78, 1, 1))
    grid = lambda c, _: col('e8e4dc') if (abs((c.x * 110) % 1 - .5) < .14 or abs((c.y * 110) % 1 - .5) < .14) else col('b8b4ac')
    m.cyl(.055, .002, 'e8e4dc', 'Cloth', pos=top, rot=(90, 0, 4), seg=16, scale=(.78, 1, 1), colorfn=grid)
    bead(m, .022, 'd8ec3a', 'Cloth', pos=(-.150, .110, .150))


def skier(m):
    beanie(m, '2f5e86', 'f6f2ea', 'f6f2ea')
    p = CROWN + V(0, -.018, .060)
    m.torus(.094, .007, '24201e', 'Cloth', pos=CROWN + V(0, -.016, -.004), rot=(-14, 0, 0), rs=6, scale=(1.08, 1, 1.05))
    m.box((.110, .040, .020), 'f6f2ea', 'Plastic', pos=p + V(0, .004, .010), rot=(-20, 0, 0), bevel=.010)
    m.box((.092, .028, .012), 'ff8a1a', 'Glass', pos=p + V(0, .004, .020), rot=(-20, 0, 0), bevel=.008)
    front_wrap(m, 'c23a3a', .070, .178, arc=175, buttons_=None)
    m.box((.010, .100, .006), 'f6f2ea', 'Cloth', pos=(0, .125, .186), bevel=.002)
    for s in (-1, 1):
        x = s * .068
        m.box((.040, .008, .40), 'e8b33a', 'Plastic', pos=(x, .008, .000), bevel=.003)
        m.box((.040, .008, .05), 'e8b33a', 'Plastic', pos=(x, .016, .214), rot=(-30, 0, 0), bevel=.003)
    for s in (-1, 1):
        top, foot = V(s * .160, .200, .130), V(s * .195, .004, .200)
        m.beam(foot, top, .005, SILVER, 'Metal', seg=6)
        m.cyl(.018, .004, '24201e', 'Plastic', pos=foot + (top - foot) * .08, seg=10)


def boxer(m):
    helmet(m, 'c2202e', mat='Plastic', r=.082)
    for s in (-1, 1):
        bead(m, .030, 'c2202e', 'Plastic', pos=(s * .108, .248, .120), scale=(.55, 1.1, 1))
    for s in (-1, 1):
        g = V(s * .135, .175, .195)
        bead(m, .046, 'c2202e', 'Plastic', pos=g, scale=(1, .95, 1.15), seg=12, rings=6)
        bead(m, .020, 'c2202e', 'Plastic', pos=g + V(-s * .036, .010, .012), scale=(1, 1.2, 1))
        m.cyl(.030, .028, WHITE, 'Cloth', pos=g + V(s * .010, -.040, -.030), rot=(30, 0, 0), seg=10)
    m.cyl(.142, .034, '24201e', 'Cloth', pos=(0, .072, -.006), scale=(1.06, 1, 1.12), caps=False, seg=24)
    m.box((.075, .050, .010), GOLD, 'Metal', pos=(0, .072, .168), bevel=.008)
    bead(m, .012, 'c2203a', 'Glass', pos=(0, .072, .174), scale=(1, 1, .5))


def cyclist(m):
    y = 'f2c823'
    bead(m, .072, y, 'Plastic', pos=CROWN + V(0, -.004, -.040), scale=(1.05, .62, 1.55), rot=(-10, 0, 0), seg=14, rings=7,
         colorfn=lambda c, _: col('24201e') if abs(c.x) < .010 or abs(abs(c.x) - .040) < .006 else col(y))
    m.tube([V(-.08, .29, .12), V(-.07, .20, .145), V(-.03, .14, .175)], .004, '24201e', 'Cloth', curve=3, seg=6)
    m.tube([V(.08, .29, .12), V(.07, .20, .145), V(.03, .14, .175)], .004, '24201e', 'Cloth', curve=3, seg=6)
    sunglasses(m, '24201e', '2a6ad8')
    jersey(m, y, lambda c, _: col('24201e') if abs(c.x) > .10 else col(y), collar_c='24201e')
    q = hold(.04, -.02)
    m.cyl(.020, .070, '3aa8e8', 'Plastic', pos=q, seg=12)
    m.cyl(.008, .014, WHITE, 'Plastic', pos=q + V(0, .040, 0), r2=.004, seg=8)


def skater(m):
    backwards_cap(m, '2aa8a0', 'e8402a')
    front_wrap(m, '7a3ac0', .060, .178, arc=180)
    m.torus(.104, .016, '7a3ac0', 'Cloth', pos=(0, .176, .040), rs=6, scale=(1.10, .8, 1.06))
    for s in (-1, 1):
        m.tube([V(s * .03, .175, .155), V(s * .034, .140, .178)], .003, WHITE, 'Cloth', seg=6)
    # board carried upright at the side
    c = V(.172, .175, .130)
    deck = lambda q, _: col('e8402a') if q.y > c.y + .05 or q.y < c.y - .05 else col('f2c823')
    m.box((.012, .330, .090), 'f2c823', 'Wood', pos=c, rot=(-10, 0, 0), bevel=.010, seg=2, colorfn=deck)
    for dy in (-.115, .115):
        for dz in (-.030, .030):
            m.cyl(.014, .014, 'f6f2ea', 'Plastic', pos=c + V(.020, dy, dz), rot=(0, 0, 90), seg=10)
    for s in (-1, 1):
        m.cyl(.035, .032, '24201e', 'Plastic', pos=(s * .068, .036, .058), r2=.034, seg=10)


def shinty(m):
    helmet(m, WHITE, mat='Plastic', r=.082, rim='2f5e86')
    jersey(m, '1d4a9a', lambda c, _: col(WHITE) if min(abs(c.x - (c.y - .120) * 1.25), abs(c.x + (c.y - .120) * 1.25)) < .013 else col('1d4a9a'), collar_c=WHITE)
    # caman: a stick with a wide wedge head, held up
    a, b = hold(.06, -.07), V(.14, .38, .05)
    m.beam(a, b, .007, 'c99a5a', 'Wood', seg=8)
    m.beam(a + (b - a) * .80, b, .009, '24201e', 'Cloth', seg=8)
    m.prism([(0, 0), (.060, -.008), (.062, .030), (.008, .046)], .022, 'c99a5a', 'Wood', pos=a + V(-.010, -.035, .010), rot=(0, 90, 0), bevel=.004)
    bead(m, .018, 'f4efe6', 'Cloth', pos=(-.060, .018, .245))


def climber(m):
    helmet(m, 'f08a1a', mat='Plastic', r=.082)
    m.cyl(.016, .016, '24201e', 'Plastic', pos=CROWN + V(0, -.004, .082), rot=(82, 0, 0), seg=10)
    m.cyl(.012, .006, 'fff2a0', 'Emit', pos=CROWN + V(0, -.004, .092), rot=(82, 0, 0), seg=10)
    m.torus(.094, .005, '24201e', 'Cloth', pos=CROWN + V(0, -.008, -.002), rot=(-14, 0, 0), rs=6, scale=(1.08, 1, 1.05))
    for i in range(3):
        m.torus(.124 + i * .010, .009, '2a8ad8' if i % 2 else '1d6ab8', 'Cloth', pos=(.0, .135 + i * .004, .020), rot=(0, 0, -38 + i * 4), rs=6, seg=22, scale=(1.0, 1.0, 1.25))
    m.torus(.016, .004, SILVER, 'Metal', pos=(.115, .085, .145), rot=(80, 0, 20), rs=6, seg=12, scale=(.7, 1, 1))
    a, b = hold(.04, -.06), hold(-.02, .17)
    m.beam(a, b, .007, '24201e', 'Plastic', seg=8)
    m.tube([b + V(-.002, .004, .065), b + V(0, .012, .020), b + V(0, .010, -.030), b + V(0, -.012, -.060)], [.004, .008, .008, .004], SILVER, 'Metal', curve=3, seg=6)


def bowler(m):
    wide_hat(m, WHITE, '2f5a32', brim=.105, crown_r=.060, h=.048, curl=.0, tilt=-8)
    front_wrap(m, WHITE, .070, .178, arc=170, lapels=WHITE, buttons_='2f5a32')
    tie(m, '2f5a32', .160)
    q = hold(.05, .0)
    bead(m, .044, '3a2a22', 'Plastic', pos=q, scale=(1, 1, .92), seg=14, rings=7)
    m.cyl(.014, .004, GOLD, 'Metal', pos=q + V(.042, 0, 0), rot=(0, 0, 90), seg=12)
    bead(m, .015, 'f6f2ea', 'Plastic', pos=(-.070, .015, .245))


TYPES = [
    T('Golfer', 'ginger', golfer, price=2),
    T('Curler', 'brindle', curler, price=2),
    T('Footballer', 'black', footballer),
    T('Rugby Player', 'red', rugby),
    T('Tennis Player', 'dun', tennis),
    T('Skier', 'ginger', skier),
    T('Boxer', 'white', boxer),
    T('Cyclist', 'black', cyclist),
    T('Skater', 'red', skater),
    T('Shinty Player', 'dun', shinty),
    T('Climber', 'brindle', climber),
    T('Bowls Player', 'silver', bowler),
]
