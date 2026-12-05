from wardrobe import *
from catalogue import T
from onesies import bead, hold, open_hood, hood_point, suit, paws
from mathutils import Matrix

CATEGORY = 'Winter & Hogmanay'
SNOW = 'f6f8fa'


def _fluff(c, _):
    return col('ffffff') if noise.noise(V(c) * 80) > 0 else col('e8ecf0')


def fur_trim_hat(m, color, trim=SNOW, pompom=SNOW, flop=.0, h=.10):
    """A rounded winter hat with a thick fluffy band (Father Frost / elf style)."""
    p = CROWN + V(0, -.012, -.006)
    if flop:
        m.tube([p + V(0, .010, 0), p + V(0, h * .7, -.010), p + V(.020, h, -.050), p + V(.060, h * .75, -.090)], [.064, .048, .026, .012], color, 'Cloth', curve=3, seg=14)
        bead(m, .022, pompom, 'Cloth', pos=p + V(.064, h * .72, -.094), colorfn=_fluff)
    else:
        bead(m, .072, color, 'Cloth', pos=p + V(0, .020, 0), scale=(1.05, 1.0, 1.05), seg=14, rings=7)
    m.torus(.076, .018, trim, 'Fur', pos=p + V(0, .004, 0), rot=(-8, 0, 0), rs=6, seg=18, scale=(1.06, 1, 1.04), colorfn=_fluff)


def mitten(m, pos, color, cuff=SNOW):
    p = V(pos)
    bead(m, .026, color, 'Cloth', pos=p, scale=(.9, 1.25, .75), seg=10, rings=5)
    bead(m, .011, color, 'Cloth', pos=p + V(.020, -.004, .006), scale=(1, 1.4, .8), rot=(0, 0, -30), seg=8, rings=4)
    m.cyl(.022, .014, cuff, 'Cloth', pos=p + V(0, -.034, 0), seg=10)


def candy_cane(m, base, h=.16):
    b = V(base)
    pts = [b, b + V(0, h, 0), b + V(0, h + .028, -.020), b + V(0, h + .010, -.044)]
    fn = lambda c, _: col('e8202a') if math.sin((c.y + c.z) * 160) > 0 else col(SNOW)
    m.tube(pts, .009, SNOW, 'Plastic', curve=4, seg=8, colorfn=fn)


def antlers(m):
    for s in (-1, 1):
        b = V(s * .040, .318, .060)
        main = [b, b + V(s * .040, .060, -.010), b + V(s * .060, .120, -.030), b + V(s * .050, .165, -.040)]
        m.tube(main, [.011, .010, .008, .006], '8a5a32', 'Wood', curve=3, seg=8)
        for t, d in ((1, V(s * -.010, .050, .030)), (2, V(s * .045, .040, .010))):
            q = main[t]
            m.tube([q, q + d * .6, q + d], [.008, .006, .004], '8a5a32', 'Wood', curve=2, seg=6)
    m.tube([V(-.10, .265, .090), V(-.06, .318, .080), V(0, .330, .080), V(.06, .318, .080), V(.10, .265, .090)], .007, 'c2203a', 'Cloth', curve=3, seg=6)


def bell_collar(m, color='c2203a', n=3):
    m.torus(.110, .012, color, 'Cloth', pos=(0, .166, .045), rs=6, scale=(1.08, 1, 1.04))
    for i in range(n):
        a = math.radians((i - (n - 1) / 2) * 30)
        p = V(math.sin(a) * .122, .146, math.cos(a) * .118 + .050)
        m.lathe([(0, -.012), (.014, -.010), (.010, .004), (.004, .010), (0, .012)], GOLD, 'Metal', pos=p, seg=10, exact=True)


# ---- types ------------------------------------------------------------------------------------------------------
def father_frost(m):
    blue = '2f6ad8'
    fur_trim_hat(m, blue, h=.09)
    bead(m, .052, SNOW, 'Fur', pos=V(0, .110, .178), scale=(1.15, 1.5, .7), seg=12, rings=6, colorfn=_fluff)
    bead(m, .034, SNOW, 'Fur', pos=(0, .138, .198), scale=(1.6, .5, .6), colorfn=_fluff)
    front_wrap(m, blue, .040, .170, arc=170)
    m.box((.030, .130, .008), SNOW, 'Fur', pos=(0, .100, .184), bevel=.006, colorfn=_fluff)
    m.torus(.150, .014, SNOW, 'Fur', pos=(0, .044, .000), rs=6, seg=22, scale=(1.04, 1, 1.12), colorfn=_fluff)
    q = hold(.05, -.10)
    m.beam(q, q + V(.004, .330, -.030), .008, 'c8ccd8', 'Metal', seg=8)
    m.prism([(math.sin(i * math.pi / 6) * (.032 if i % 2 == 0 else .012), math.cos(i * math.pi / 6) * (.032 if i % 2 == 0 else .012)) for i in range(12)],
            .008, 'bfe6ff', 'Glass', pos=q + V(.004, .350, -.032), rot=(0, 45, 0))


def elf(m):
    fur_trim_hat(m, '2a9a4a', 'c2203a', GOLD, flop=1, h=.13)
    for s in (-1, 1):
        m.tube([V(s * .110, .226, .088), V(s * .140, .240, .080), V(s * .172, .262, .070)], [.014, .010, .002], 'e7a998', 'Skin', curve=2, seg=8, flat=.5)
    for i in range(12):
        a = math.radians(-110 + i * 20)
        b = V(math.sin(a) * .112, .172, math.cos(a) * .110 + .046)
        tip = V(math.sin(a) * .148, .128, math.cos(a) * .146 + .040)
        c = '2a8a4a' if i % 2 else 'c2203a'
        w = V(math.cos(a) * .020, 0, -math.sin(a) * .020)
        m.poly([b - w, b + w, tip], [(0, 1, 2)], c, 'Cloth')
        m.poly([b - w, b + w, tip], [(0, 2, 1)], c, 'Cloth')
    front_wrap(m, 'c2203a', .060, .165, arc=170, buttons_=GOLD)
    belt(m, '24201e', GOLD, .080)
    candy_cane(m, hold(.05, -.07))


def snowman(m):
    top_hat(m, '24201e', 'c2203a', h=.09)
    m.cyl(.010, .060, 'f08a1a', 'Paint', pos=(0, .178, .260), r2=.002, rot=(90, 0, 0), seg=8)
    scarf(m, 'c2203a', stripe='2f8a4a')
    for i in range(3):
        bead(m, .011, '24201e', 'Paint', pos=(0, .105 - i * .028, .183 - i * .006), scale=(1, 1, .5), seg=8, rings=4)
    for s in (-1, 1):
        b = V(s * .140, .135, .040)
        tip = b + V(s * .110, .085, -.010)
        m.beam(b, tip, .006, '6a4426', 'Wood', seg=6)
        for d in (V(s * .030, .030, .006), V(s * .036, -.008, -.004)):
            mid = b + (tip - b) * .65
            m.beam(mid, mid + d, .004, '6a4426', 'Wood', seg=6)


def reindeer(m):
    antlers(m)
    bead(m, .022, 'ff2a2a', 'Emit', pos=(0, .176, .240), seg=10, rings=5)
    bell_collar(m)


def gingerbread(m):
    ice = 'fbf6ee'
    m.torus(.094, .010, ice, 'Plastic', pos=(0, .288, .098), rot=(-18, 0, 0), rs=6, scale=(1.08, 1, 1.02),
            colorfn=lambda c, _: col('e8202a') if math.sin(math.atan2(c.x, c.z - .1) * 10) > .3 else col(ice))
    q = hold(.07, .045) + V(.012, 0, 0)
    k = 1.55
    out = []
    for i in range(32):
        a = i / 32 * math.tau
        # a gingerbread person: head, arms, legs as a radial profile
        r = .022
        x, y = math.sin(a), math.cos(a)
        if y > .55: r = .050 if abs(x) < .45 else .034
        elif abs(x) > .75 and y > -.1: r = .062
        elif y < -.5: r = .062 if abs(x) > .15 else .030
        else: r = .038
        out.append((x * r * k, y * r * k))
    M = (0, 72, 0)
    m.prism(out, .012, 'b8743a', 'Plastic', pos=q, rot=M, bevel=.004)
    Mx = Matrix.Translation(q) @ Euler([math.radians(a) for a in M], 'YXZ').to_matrix().to_4x4()
    for p_, c in (((-.016, .048), '24201e'), ((.016, .048), '24201e'), ((0, .016), 'e8202a'), ((0, -.004), '2a8a4a'), ((0, -.024), 'e8202a')):
        bead(m, .007, c, 'Plastic', pos=Mx @ V(p_[0] * k, p_[1] * k, .008), scale=(1, 1, .5), rot=M, seg=8, rings=4)
    m.tube([Mx @ V(-.014 * k, .034 * k, .007), Mx @ V(0, .028 * k, .008), Mx @ V(.014 * k, .034 * k, .007)], .0025, ice, 'Plastic', curve=3, seg=6)
    for s in (-1, 1):
        m.tube([Mx @ V(s * .050 * k, .018 * k, .007), Mx @ V(s * .058 * k, .010 * k, .007), Mx @ V(s * .050 * k, .002 * k, .007)], .0025, ice, 'Plastic', curve=2, seg=6)
    apron(m, 'f2c4d4', pocket='e8202a', y0=.040, y1=.160)


def present(m):
    red, rib = 'd8283a', GOLD
    fn = lambda c, _: col(rib) if abs(c.x) < .018 or abs(c.z - .000) < .018 else col(red)
    m.box((.330, .180, .340), red, 'Paint', pos=(0, .095, -.006), bevel=.016, colorfn=fn)
    for s in (-1, 1):
        m.tube([V(0, .190, .110), V(s * .040, .230, .120), V(s * .070, .215, .140), V(s * .030, .195, .135), V(0, .190, .130)], .014, rib, 'Plastic', curve=3, seg=8, closed=True)
        m.tube([V(0, .186, .150), V(s * .030, .150, .165), V(s * .040, .118, .162)], .008, rib, 'Plastic', curve=3, flat=.4, seg=6)
    bead(m, .016, rib, 'Plastic', pos=(0, .196, .140), seg=10, rings=5)
    m.box((.336, .186, .034), rib, 'Paint', pos=(0, .095, -.006), bevel=.004)
    m.box((.034, .186, .346), rib, 'Paint', pos=(0, .095, -.006), bevel=.004)
    m.box((.050, .034, .004), SNOW, 'Paint', pos=(.110, .070, .166), rot=(0, 0, -8), bevel=.002)
    m.beam((.088, .074, .166), (.040, .100, .166), .0015, rib, 'Cloth', seg=6)


def reveller(m):
    cone_hat(m, '7a3ac0', h=.15, r=.050, tilt=-6)
    m.tube([CROWN + V(0, .000, 0), CROWN + V(0, .15, 0)], .001, '7a3ac0', 'Cloth', seg=6)
    for i in range(4):
        m.torus(.044 - i * .010, .006, GOLD, 'Cloth', pos=CROWN + V(0, .020 + i * .032, 0), rs=6, seg=12)
    bead(m, .020, GOLD, 'Cloth', pos=CROWN + V(0, .156, 0), seg=10, rings=5)
    sash(m, mat=TARTAN_RED)
    q = hold(.06, .0)
    top = q + V(.010, .150, .030)
    m.beam(q, top, .0035, '8a8e96', 'Metal', seg=6)
    m.beam(q + (top - q) * .55, top, .006, '5a5050', 'Metal', seg=6)
    bead(m, .018, 'fff6c0', 'Emit', pos=top, seg=8, rings=4)
    for i in range(10):
        a = i / 10 * math.tau
        d = V(math.sin(a), math.cos(a) * .9 + .1, math.sin(a * 1.7) * .5).normalized()
        L = .055 if i % 2 else .038
        m.beam(top + d * .008, top + d * L, .0025, ('ffd84a', 'fff2b0')[i % 2], 'Emit', r2=.0006, seg=6)
    candy = ['e8202a', '2a8ae8', 'f2c23a', '3aa860']
    for i in range(7):
        a = i * 2.1
        bead(m, .007, candy[i % 4], 'Plastic', pos=CROWN + V(math.sin(a) * .09, .02 + (i % 3) * .05, math.cos(a) * .07), scale=(1.8, .4, 1), rot=(i * 30, i * 50, 0), seg=6, rings=3)


def first_footer(m):
    top_hat(m, '2a2a30', '2f5e86', h=.07, brim=.090)
    scarf(m, mat=TARTAN_GREEN)
    q = hold(.07, -.04)
    m.cyl(.040, .040, 'c9a46a', 'Wood', pos=q, r2=.046, seg=12, colorfn=lambda c, _: col('a8844a') if math.sin(c.y * 300) > 0 else col('c9a46a'))
    m.torus(.040, .005, 'a8844a', 'Wood', pos=q + V(0, .020, 0), rot=(0, 0, 90), rs=6, seg=14, arc=.5)
    for i in range(3):
        m.rock((.036, .030, .034), '2a2826', pos=q + V(-.012 + i * .012, .024 + (i % 2) * .008, -.010 + i * .008), seed=7 + i, bevel=.004)
    tin = V(-.150, .120, .150)
    m.cyl(.042, .040, 'ffffff', TARTAN_RED, pos=tin, seg=14, uvs=12, rot=(0, 0, 10))
    m.cyl(.045, .010, 'c2203a', 'Paint', pos=tin + V(-.004, .024, 0), seg=14, bevel=.003, rot=(0, 0, 10))
    for i in range(3):
        m.box((.022, .008, .034), 'e8c27a', 'Plastic', pos=tin + V(-.006 + i * .008, .034 + i * .006, -.004 + i * .010), rot=(10 * i, 30 * i, 10), bevel=.003)


def snowballer(m):
    beanie(m, '2aa8a0', SNOW, SNOW)
    for s in (-1, 1):
        bead(m, .040, 'f25a9a', 'Fur', pos=(s * .128, .236, .088), scale=(.75, 1, 1), seg=12, rings=6)
    scarf(m, '2aa8a0', stripe=SNOW)
    q = hold(.07, .02)
    bead(m, .040, SNOW, 'Plastic', pos=q + V(0, .030, 0), seg=12, rings=6, colorfn=_fluff)
    mitten(m, q + V(.012, -.018, .012), 'f25a9a')
    for i, p in enumerate(((-.07, .028, .25), (-.03, .028, .27), (-.05, .074, .26))):
        bead(m, .030, SNOW, 'Plastic', pos=p, seg=12, rings=6, colorfn=_fluff)


def hot_toddy(m):
    knit_c = 'c84a3a'
    beanie(m, knit_c, 'f4e2c8', 'f4e2c8')
    scarf(m, 'ffffff', mat=KNIT)
    q = hold(.06, .0)
    m.cyl(.034, .062, 'f6f2ea', 'Plastic', pos=q, r2=.036, seg=14, bevel=.004,
          colorfn=lambda c, _: col('c84a3a') if math.sin((c.y - q.y) * 300) > .2 and abs(c.y - q.y) < .02 else col('f6f2ea'))
    m.torus(.018, .005, 'f6f2ea', 'Plastic', pos=q + V(.030, .000, -.006), rot=(90, 60, 0), rs=6, seg=12, arc=.62)
    m.cyl(.031, .004, '9a5a22', 'Glass', pos=q + V(0, .028, 0), seg=14)
    m.cyl(.014, .003, 'f2d23a', 'Plastic', pos=q + V(.014, .033, .010), rot=(60, 20, 0), seg=10)
    for i in range(3):
        b = q + V(-.012 + i * .012, .040, 0)
        m.tube([b, b + V(.008, .020, 0), b + V(-.006, .040, 0), b + V(.004, .060, 0)], [.004, .005, .004, .002], 'ffffff', 'Glass', curve=3, seg=6)


def penguin(m):
    k, w, o = '1e2430', SNOW, 'f0a020'
    open_hood(m, k, w, trim_r=.012)
    m.cyl(.020, .036, o, 'Plastic', pos=hood_point(90, 52, 1.04) + V(0, .006, .010), r2=.002, rot=(80, 0, 0), seg=8)
    for s in (-1, 1):
        bead(m, .012, w, 'Plastic', pos=hood_point(90 + s * -28, 50, 1.02), scale=(1, 1, .5), seg=8, rings=4)
        bead(m, .006, '17110f', 'Plastic', pos=hood_point(90 + s * -28, 50, 1.06), scale=(1, 1, .5), seg=8, rings=4)
    suit(m, k, None, colorfn=lambda c, _: col(w) if abs(c.x) < .085 else col(k))
    for s in (-1, 1):
        bead(m, .034, k, 'Cloth', pos=(s * .162, .110, .060), scale=(.35, 1.4, .8), rot=(0, 0, s * -18), seg=10, rings=5)
    for x in (-1, 1):
        bead(m, .030, o, 'Plastic', pos=(x * .068, .008, .078), scale=(1, .30, 1.5), seg=10, rings=5)
    bow = 'c2203a'
    bowtie(m, bow, .160)


def christmas_tree(m):
    g, g2 = '2a7a3a', '3a8a4a'
    p = CROWN + V(0, -.012, -.004)
    for i, (r, y, h) in enumerate(((.082, .000, .070), (.066, .045, .062), (.048, .086, .056))):
        m.cyl(r, h, g if i % 2 == 0 else g2, 'Cloth', pos=p + V(0, y + h / 2, 0), r2=.010, seg=14)
    m.prism([(math.sin(i * math.pi / 5) * (.026 if i % 2 == 0 else .011), math.cos(i * math.pi / 5) * (.026 if i % 2 == 0 else .011)) for i in range(10)],
            .010, 'ffd84a', 'Emit', pos=p + V(0, .160, 0))
    rng = random.Random(4)
    cols = ['e8202a', '2a8ae8', 'f2c23a', 'e85aa8', 'f6f2ea']
    for i in range(9):
        lvl = i % 3
        r, y = ((.072, .010), (.056, .052), (.040, .090))[lvl]
        a = i * 2.3
        bead(m, .010, cols[i % 5], 'Metal', pos=p + V(math.sin(a) * r, y, math.cos(a) * r), seg=8, rings=4)
    m.tube([p + V(math.sin(t * .35) * (.080 - t * .0045), .004 + t * .0095, math.cos(t * .35) * (.080 - t * .0045)) for t in range(12)], .0035, GOLD, 'Metal', curve=2, seg=6)
    scarf(m, 'c2203a', stripe=SNOW)


TYPES = [
    T('Father Frost', 'dun', father_frost, price=2),
    T('Elf', 'ginger', elf),
    T('Snowman', 'white', snowman),
    T('Reindeer', 'brindle', reindeer),
    T('Gingerbread', 'dun', gingerbread),
    T('Present', 'ginger', present),
    T('Hogmanay Reveller', 'red', reveller, price=2),
    T('First Footer', 'black', first_footer),
    T('Snowball Fighter', 'silver', snowballer),
    T('Hot Toddy', 'red', hot_toddy),
    T('Penguin', 'white', penguin),
    T('Christmas Tree', 'brindle', christmas_tree),
]
