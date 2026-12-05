from wardrobe import *
from catalogue import T
from onesies import bead, hold
from sports import panel
from mathutils import Matrix

CATEGORY = 'Castle & Crown'
ERMINE = 'f6f2ea'


# ---- royal pieces -----------------------------------------------------------------------------------------
def _ermine(c, _):
    return col('24201e') if noise.noise(V(c) * 70) > .45 else col(ERMINE)


def robe(m, color, length=.175, spread=1.95, trim=True):
    """A floor-length royal robe hanging from the shoulders round the back and sides, ermine hem and collar."""
    rows, cols = 5, 14
    pts = []
    for j in range(rows + 1):
        t = j / rows
        y = .198 - t * length
        r = .110 + t * .072
        for i in range(cols + 1):
            a = (i / cols - .5) * 2 * spread
            pts.append(V(math.sin(a) * r * 1.06, y, -math.cos(a) * r * 1.10 - .012))
    faces = [(j * (cols + 1) + i, j * (cols + 1) + i + 1, (j + 1) * (cols + 1) + i + 1, (j + 1) * (cols + 1) + i) for j in range(rows) for i in range(cols)]
    m.poly(pts, faces, color, 'Cloth', recalc=False)
    m.poly([p * .985 for p in pts], [f[::-1] for f in faces], mixc(col(color), (1, 1, 1), .25), 'Cloth', recalc=False)
    if trim:
        hem = pts[rows * (cols + 1):]
        m.tube(hem, .014, ERMINE, 'Fur', seg=6, exact=True, colorfn=_ermine)
        for e in (0, cols):
            m.tube([pts[j * (cols + 1) + e] for j in range(rows + 1)], .012, ERMINE, 'Fur', seg=6, exact=True, colorfn=_ermine)
    m.torus(.106, .018, ERMINE if trim else color, 'Fur', pos=(0, .192, .006), rs=6, scale=(1.08, .7, 1.06), colorfn=_ermine if trim else None)


def ermine_cape(m, color, length=.17):
    robe(m, color, length + .005)


def big_crown(m, color=GOLD, gem='c2203a', r=.056, h=.052, points=5, cap=None, pos=CROWN):
    p = V(pos) + V(0, -.006, 0)
    if cap:
        bead(m, r * .95, cap, 'Cloth', pos=p + V(0, h * .35, 0), scale=(1, .8, 1))
    m.cyl(r + .004, h * .55, color, 'Metal', pos=p + V(0, h * .22, 0), r2=r + .010, seg=16, caps=False)
    m.torus(r + .004, .007, color, 'Metal', pos=p, rs=6, seg=16)
    for i in range(points):
        a = i / points * math.tau
        q = p + V(math.sin(a) * (r + .010), h * .55, math.cos(a) * (r + .010))
        m.cyl(.014, h * .55, color, 'Metal', pos=q, r2=.001, seg=6)
        bead(m, .008, 'ffffff', 'Metal', pos=q + V(0, h * .33, 0), seg=8, rings=4)
        g = p + V(math.sin(a) * (r + .012), h * .18, math.cos(a) * (r + .012))
        bead(m, .008, gem if i % 2 == 0 else '2f6ad8', 'Glass', pos=g, scale=(1, 1, .6), rot=(0, math.degrees(a), 0), seg=8, rings=4)


def circlet(m, color=GOLD, gem='2f6ad8', y=.300):
    m.torus(.094, .007, color, 'Metal', pos=(0, y, .090), rot=(-16, 0, 0), rs=6, scale=(1.08, 1, 1.04))
    for i in range(3):
        a = math.radians((i - 1) * 24)
        q = V(math.sin(a) * .100, y + .012 + (.010 if i == 1 else 0), .090 + math.cos(a) * .096 - .010)
        m.cyl(.008, .022 if i == 1 else .016, color, 'Metal', pos=q, r2=.001, rot=(-16, 0, 0), seg=6)
    bead(m, .009, gem, 'Glass', pos=(0, y + .006, .190), scale=(1, 1, .6), seg=8, rings=4)


def ruff(m, color=WHITE, y=.168, n=14):
    for i in range(n):
        a = i / n * math.tau
        bead(m, .026, color, 'Cloth', pos=(math.sin(a) * .112, y, math.cos(a) * .108 + .046), scale=(.6, .75, 1.1), rot=(0, math.degrees(a), 0), seg=8, rings=4)


def tabard(m, c1, c2):
    quart = lambda c, _: col(c1) if (c.x > 0) == (c.y > .120) else col(c2)
    panel(m, c1, .040, .178, arc=110, colorfn=quart, n=16, rows=8)


def flag(m, pole_a, pole_b, cloth, emblem=None, w=.09, h=.06):
    pole_a, pole_b = V(pole_a), V(pole_b)
    m.beam(pole_a, pole_b, .005, '8a5a32', 'Wood', seg=6)
    bead(m, .010, GOLD, 'Metal', pos=pole_b, seg=8, rings=4)
    t = pole_b + V(0, -.012, 0)
    vs = [t, t + V(.006, 0, w), t + V(.004, -h, w * .92), t + V(0, -h, 0)]
    m.poly(vs, [(0, 1, 2, 3)], cloth, 'Cloth', recalc=False, smooth=False)
    m.poly([v + V(-.003, 0, 0) for v in vs], [(3, 2, 1, 0)], cloth, 'Cloth', recalc=False, smooth=False)
    return t + V(.006, -h / 2, w / 2)


def lion_badge(m, pos, color='c2203a', field=GOLD, rot=(0, 0, 0), size=1.0):
    """A shield with a rampant-ish lion blob on it (simple, original)."""
    k = size
    out = [(-.040 * k, .045 * k), (.040 * k, .045 * k), (.040 * k, -.005 * k), (.020 * k, -.035 * k), (0, -.048 * k), (-.020 * k, -.035 * k), (-.040 * k, -.005 * k)]
    m.prism(out, .010, field, 'Paint', pos=pos, rot=rot, bevel=.003)
    M = Matrix.Translation(V(pos)) @ Euler([math.radians(a) for a in rot], 'YXZ').to_matrix().to_4x4()
    for p, r_, sc in (((0, .006, .007), .014, (1, 1.2, .4)), ((.010, .024, .007), .009, (1, 1, .4)), ((-.012, -.016, .007), .008, (1, 1.4, .4)),
                      ((.014, -.016, .007), .008, (1, 1.4, .4)), ((-.016, .020, .007), .006, (1, 1.6, .4))):
        bead(m, r_ * k, color, 'Paint', pos=M @ V(p[0] * k, p[1] * k, p[2]), scale=sc, rot=rot, seg=8, rings=4)


# ---- types ---------------------------------------------------------------------------------------------------
def king(m):
    big_crown(m, cap='b2202e', r=.058, h=.060)
    ermine_cape(m, 'b2202e', .19)
    q = hold(.05, -.06)
    m.beam(q, q + V(.004, .220, -.030), .007, GOLD, 'Metal', seg=8)
    bead(m, .020, GOLD, 'Metal', pos=q + V(.004, .228, -.031), seg=10, rings=5)
    bead(m, .012, 'c2203a', 'Glass', pos=q + V(.004, .250, -.033), seg=8, rings=4)
    bead(m, .010, GOLD, 'Metal', pos=(0, .130, .170))


def queen(m):
    big_crown(m, GOLD, '2f6ad8', r=.050, h=.070, points=7, cap='6a2a8a')
    ermine_cape(m, '6a2a8a', .19)
    for i in range(11):
        a = math.radians(-60 + i * 12)
        bead(m, .009, 'fbf6ee', 'Plastic', pos=(math.sin(a) * .112, .152 - math.cos(a * 1.3) * .018, math.cos(a) * .112 + .052), seg=8, rings=4)
    q = hold(.05, .0)
    bead(m, .034, GOLD, 'Metal', pos=q, seg=12, rings=6)
    m.torus(.034, .004, 'e8e0c8', 'Metal', pos=q, rot=(90, 0, 30), rs=6, seg=16)
    m.beam(q + V(0, .032, 0), q + V(0, .060, 0), .004, GOLD, 'Metal', seg=6)
    m.beam(q + V(-.012, .050, 0), q + V(.012, .050, 0), .004, GOLD, 'Metal', seg=6)


def knight(m):
    helmet(m, SILVER, visor=None, r=.084, rim='8a8e96')
    m.box((.016, .050, .010), '8a8e96', 'Metal', pos=CROWN + V(0, -.040, .086), rot=(-14, 0, 0), bevel=.004)
    for i in range(5):
        bead(m, .026 - i * .002, ('c2203a', 'e8402a')[i % 2], 'Cloth', pos=CROWN + V(.0, .072 + i * .012 - i * i * .004, .010 - i * .028),
             scale=(.6, 1.7, 1.0), rot=(-20 - i * 22, 0, 0), seg=8, rings=4)
    tabard(m, 'c2203a', 'f6f2ea')
    s = V(.170, .120, .120)
    m.prism([(-.058, .060), (.058, .060), (.058, .000), (.030, -.045), (0, -.064), (-.030, -.045), (-.058, .000)], .012, '2f5e86', 'Paint', pos=s, rot=(0, 72, 0), bevel=.004)
    m.prism([(-.058, .060), (.058, .060), (.058, .000), (.030, -.045), (0, -.064), (-.030, -.045), (-.058, .000)], .010, SILVER, 'Metal', pos=s + V(-.004, 0, -.001), rot=(0, 72, 0), scale=(1.08, 1.08, 1))
    m.box((.012, .090, .006), 'f6f2ea', 'Paint', pos=s + V(.008, .000, .003), rot=(0, 72, 0), bevel=.002)
    m.box((.080, .012, .006), 'f6f2ea', 'Paint', pos=s + V(.008, .022, .003), rot=(0, 72, 0), bevel=.002)


def jester(m):
    p = CROWN + V(0, -.010, 0)
    bead(m, .070, 'c2203a', 'Cloth', pos=p, scale=(1.05, .55, 1.05), seg=12, rings=6,
         colorfn=lambda c, _: col('c2203a') if c.x > 0 else col('f2c23a'))
    for i, (dx, c) in enumerate(((-1, 'f2c23a'), (0, '2f5e86'), (1, 'c2203a'))):
        base = p + V(dx * .040, .020, -.006)
        tip = p + V(dx * .140, .040 if dx else .110, -.030 if dx else -.060)
        mid = p + V(dx * .075, .110 if dx else .090, .000 if dx else -.010)
        m.tube([base, mid, tip], [.030, .020, .006], c, 'Cloth', curve=4, seg=10)
        bead(m, .013, GOLD, 'Metal', pos=tip + V(0, -.012, 0), seg=8, rings=4)
    for i in range(10):
        a = math.radians(-100 + i * 22)
        c = ('c2203a', 'f2c23a', '2f5e86')[i % 3]
        b = V(math.sin(a) * .112, .172, math.cos(a) * .110 + .046)
        tip = V(math.sin(a) * .150, .120, math.cos(a) * .150 + .040)
        m.poly([b + V(-math.cos(a) * .022, 0, math.sin(a) * .022), b + V(math.cos(a) * .022, 0, -math.sin(a) * .022), tip], [(0, 1, 2)], c, 'Cloth')
        m.poly([b + V(-math.cos(a) * .022, 0, math.sin(a) * .022), b + V(math.cos(a) * .022, 0, -math.sin(a) * .022), tip], [(0, 2, 1)], c, 'Cloth')
        bead(m, .008, GOLD, 'Metal', pos=tip, seg=8, rings=4)


def princess(m):
    pink = 'f28ab8'
    p = CROWN + V(0, -.012, -.010)
    m.tube([p, p + V(0, .090, -.030), p + V(0, .200, -.060)], [.058, .034, .004], pink, 'Cloth', curve=3, seg=14)
    m.torus(.056, .008, GOLD, 'Metal', pos=p + V(0, .004, 0), rs=6, seg=16)
    tip = p + V(0, .200, -.060)
    m.tube([tip, tip + V(.03, -.030, -.040), tip + V(.050, -.120, -.090), tip + V(.060, -.200, -.110)], [.004, .010, .016, .020], 'f8d2e4', 'Glass', curve=3, flat=.3, seg=8)
    for i in range(4):
        bead(m, .007, GOLD, 'Metal', pos=p + V(0, .03 + i * .04, .056 - i * .016 - .002), seg=8, rings=4)
    front_wrap(m, pink, .050, .175, arc=170, lapels=None)
    m.torus(.150, .010, 'f8d2e4', 'Cloth', pos=(0, .052, .000), rs=6, seg=24, scale=(1.04, 1, 1.12))


def prince(m):
    big_crown(m, GOLD, '2aa860', r=.040, h=.040, points=4, pos=CROWN + V(.020, .000, .006))
    robe(m, '2f5e86', .14, 1.6, trim=False)
    sash(m, 'f2c23a')
    q = hold(.05, -.07)
    tip = q + V(.010, .230, -.050)
    m.beam(q + V(0, .045, -.010), tip, .008, SILVER, 'Metal', seg=6, square=True)
    m.box((.060, .010, .012), GOLD, 'Metal', pos=q + V(0, .040, -.008), bevel=.004)
    m.beam(q + V(0, .040, -.008), q + V(-.001, -.002, .000), .006, '6a3a22', 'Wood', seg=6)
    bead(m, .010, GOLD, 'Metal', pos=q + V(-.001, -.006, 0), seg=8, rings=4)


def warder(m):
    p = CROWN + V(0, -.004, 0)
    bead(m, .096, '24201e', 'Cloth', pos=p + V(0, .010, 0), scale=(1.05, .20, 1.05), seg=16, rings=6)
    bead(m, .056, '24201e', 'Cloth', pos=p + V(0, .032, -.004), scale=(1, .55, 1), seg=12, rings=6)
    m.torus(.056, .006, 'c2203a', 'Cloth', pos=p + V(0, .028, -.004), rs=6, seg=16)
    ruff(m)
    front_wrap(m, 'b2202e', .050, .168, arc=175, colorfn=lambda c, _: col(GOLD) if abs(abs(c.x) - .045) < .007 or abs(c.y - .060) < .006 else col('b2202e'))
    q = hold(.05, -.08)
    top = q + V(.006, .300, -.040)
    m.beam(q, top, .006, '8a5a32', 'Wood', seg=8)
    m.cyl(.008, .060, SILVER, 'Metal', pos=top + V(0, .024, 0), r2=.001, seg=6)
    m.prism([(0, 0), (.050, .018), (.044, -.030), (0, -.020)], .006, SILVER, 'Metal', pos=top + V(.003, -.010, 0), rot=(0, 90, 0), bevel=.002)
    m.prism([(0, 0), (-.030, .010), (-.026, -.014), (0, -.010)], .006, SILVER, 'Metal', pos=top + V(.003, -.010, 0), rot=(0, 90, 0), bevel=.002)


def clarsach(m, pos):
    """A small Highland harp: curved neck, pillar and soundbox, a few strings."""
    p = V(pos)
    m.beam(p + V(0, -.040, .000), p + V(0, .090, .010), .012, '8a4a22', 'Wood', seg=8)
    m.tube([p + V(0, .090, .010), p + V(0, .108, .050), p + V(0, .092, .090), p + V(0, .070, .110)], .009, '9a5a2a', 'Wood', curve=3, seg=8)
    m.beam(p + V(0, -.044, .006), p + V(0, .072, .112), .008, '9a5a2a', 'Wood', seg=8)
    for i in range(5):
        t = (i + 1) / 6
        a = p + V(0, -.040 + .130 * t, .008 + .004 * t)
        b = a + V(0, .060 + .040 * (1 - t) - .03, .0)
        top = p + V(0, .090 + .018 * math.sin(t * math.pi), .010 + .100 * t)
        m.beam(p + V(0, -.040 + .110 * t * .6, .008 + .10 * t * .5), top, .0015, GOLD, 'Metal', seg=6)


def bard(m):
    bonnet = '2a7a4a'
    bead(m, .074, bonnet, 'Cloth', pos=CROWN + V(.010, .008, -.004), scale=(1.0, .34, 1.0), rot=(-8, 0, 14))
    for i in range(2):
        m.tube([CROWN + V(.040, .020, -.020), CROWN + V(.090 + i * .01, .090 + i * .02, -.050), CROWN + V(.110 + i * .02, .150 + i * .02, -.090)],
               [.010, .012, .002], ('f2c23a', 'c2203a')[i], 'Cloth', curve=3, flat=.3, seg=8)
    front_wrap(m, '6a3a8a', .060, .175, arc=170, buttons_=GOLD)
    m.torus(.106, .016, '2a7a4a', 'Cloth', pos=(0, .176, .044), rs=6, scale=(1.08, .8, 1.04))
    clarsach(m, hold(.06, .0) + V(.012, 0, -.04))


def herald(m):
    cap_c = '2f5e86'
    bead(m, .068, cap_c, 'Cloth', pos=CROWN + V(0, .006, -.006), scale=(1.06, .45, 1.06), seg=12, rings=6)
    bead(m, .012, GOLD, 'Metal', pos=CROWN + V(0, .040, -.006))
    tabard(m, '2f5e86', 'f2c23a')
    # long trumpet raised from the muzzle, with a hanging banner
    a = V(.020, .150, .245)
    b = a + V(-.095, .150, .115)
    m.beam(a, b, .006, GOLD, 'Metal', seg=8)
    m.beam(b - (b - a).normalized() * .004, b + (b - a).normalized() * .045, .007, GOLD, 'Metal', r2=.030, seg=12)
    vs = [a + (b - a) * .25, a + (b - a) * .85, a + (b - a) * .85 + V(0, -.095, 0), a + (b - a) * .55 + V(0, -.120, 0), a + (b - a) * .25 + V(0, -.095, 0)]
    m.poly(vs, [(0, 1, 2, 3, 4)], 'c2203a', 'Cloth', recalc=False, smooth=False)
    m.poly([v + V(-.002, 0, -.002) for v in vs], [(4, 3, 2, 1, 0)], 'c2203a', 'Cloth', recalc=False, smooth=False)
    lion_badge(m, (a + (b - a) * .55 + V(.004, -.055, .004)), 'c2203a', 'f2c23a', rot=(0, 45, 0), size=.75)


def painter(m):
    beret(m, '6a2a8a')
    m.cyl(.005, .016, '6a2a8a', 'Cloth', pos=CROWN + V(.016, .048, -.004))
    front_wrap(m, 'f4efe6', .050, .175, arc=175, colorfn=lambda c, _: col('e8402a') if noise.noise(V(c) * 40) > .5 else (col('2f6ad8') if noise.noise(V(c) * 40 + V(5, 0, 0)) > .5 else col('f4efe6')))
    bowtie(m, '2f5e86', .155)
    q = hold(.04, .0)
    pal = [(math.cos(a) * .056 * (1.0 if i % 8 else .7), math.sin(a) * .040) for i, a in enumerate([j / 16 * math.tau for j in range(16)])]
    m.prism(pal, .008, 'd8a868', 'Wood', pos=q, rot=(0, 70, 10), bevel=.002)
    M = Matrix.Translation(q) @ Euler([math.radians(a) for a in (0, 70, 10)], 'YXZ').to_matrix().to_4x4()
    for i, c in enumerate(('e8402a', 'f2c23a', '2f6ad8', '3aa860', 'f6f2ea')):
        a = i / 5 * 2.4 + .6
        bead(m, .010, c, 'Paint', pos=M @ V(math.cos(a) * .032, math.sin(a) * .022, .006), scale=(1, 1, .5), rot=(0, 70, 10), seg=8, rings=4)
    m.beam(q + V(-.020, .02, .03), q + V(-.010, .14, -.02), .004, '24201e', 'Wood', seg=6)
    m.cyl(.006, .02, 'e8402a', 'Cloth', pos=q + V(-.010, .145, -.022), r2=.001, rot=(-20, 0, 0), seg=6)


def archer(m):
    g = '3a7a3a'
    p = CROWN + V(0, -.004, 0)
    m.tube([p + V(-.090, -.010, .060), p + V(0, .050, .030), p + V(.090, -.010, -.020), p + V(.040, .040, -.090)], [.020, .040, .030, .006], g, 'Cloth', curve=4, seg=10)
    m.tube([p + V(.020, .050, .010), p + V(.080, .100, -.030), p + V(.120, .130, -.080)], [.006, .010, .002], 'c2203a', 'Cloth', curve=3, flat=.3, seg=6)
    front_wrap(m, g, .060, .175, arc=170)
    belt(m, '6a4426', GOLD, .080)
    # quiver on the back
    b = BACK + V(-.040, .000, -.020)
    m.cyl(.026, .120, '8a5a32', 'Cloth', pos=b, rot=(-20, 0, 20), seg=10)
    for i in range(3):
        t = b + V(-.024 + i * .010, .068, -.024 + i * .006)
        m.beam(t, t + V(-.010, .030, -.010), .003, '8a5a32', 'Wood', seg=6)
        bead(m, .008, ('c2203a', WHITE, 'c2203a')[i], 'Cloth', pos=t + V(-.010, .032, -.010), scale=(.4, 1.5, 1), seg=6, rings=4)
    # tall bow held upright at the side
    c = hold(.05, .02)
    pts = [c + V(0, -.150, -.020), c + V(0, -.080, .020), c, c + V(0, .080, .020), c + V(0, .150, -.020)]
    m.tube(pts, [.004, .007, .008, .007, .004], '8a5a32', 'Wood', curve=3, seg=6)
    m.beam(pts[0], pts[-1], .0015, 'f6f2ea', 'Cloth', seg=6)


def falconer(m):
    tam(m, '6a4426', '6a4426', '2f5a32', size=.95)
    front_wrap(m, '2f5a32', .060, .175, arc=170, buttons_=GOLD)
    q = hold(.06, .04)
    m.cyl(.026, .060, 'b88a4a', 'Cloth', pos=q + V(0, -.020, 0), rot=(70, 0, 0), seg=10)
    bead(m, .028, 'b88a4a', 'Cloth', pos=q + V(0, .006, .020), seg=10, rings=5)
    f = q + V(0, .070, .008)
    bead(m, .034, '8a6a4a', 'Cloth', pos=f, scale=(.85, 1.15, 1), rot=(-15, 0, 0), seg=12, rings=6,
         colorfn=lambda c, _: col('f0e2c8') if c.z > f.z + .018 else col('8a6a4a'))
    h = f + V(0, .048, .006)
    bead(m, .022, '5a4632', 'Cloth', pos=h, seg=10, rings=5)
    m.cyl(.008, .018, 'f2c23a', 'Plastic', pos=h + V(0, -.004, .024), r2=.001, rot=(110, 0, 0), seg=6)
    for s in (-1, 1):
        bead(m, .005, '17110f', 'Plastic', pos=h + V(s * .012, .006, .016), seg=6, rings=4)
        bead(m, .022, '6a5238', 'Cloth', pos=f + V(s * .026, -.004, -.010), scale=(.35, 1.4, .9), rot=(-20, 0, s * 10), seg=8, rings=4)
    bead(m, .018, '6a5238', 'Cloth', pos=f + V(0, -.040, -.020), scale=(.8, 1.4, .4), rot=(30, 0, 0), seg=8, rings=4)


TYPES = [
    T('King', 'ginger', king, price=2),
    T('Queen', 'white', queen, price=2),
    T('Knight', 'dun', knight),
    T('Jester', 'black', jester),
    T('Princess', 'brindle', princess),
    T('Prince', 'red', prince),
    T('Castle Warder', 'silver', warder),
    T('Bard', 'dun', bard),
    T('Herald', 'ginger', herald),
    T('Court Painter', 'white', painter),
    T('Archer', 'brindle', archer),
    T('Falconer', 'red', falconer),
]
