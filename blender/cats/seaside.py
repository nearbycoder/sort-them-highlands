from wardrobe import *
from catalogue import T

CATEGORY = 'Seaside'
SEA, NAVY, SAND, YELLOW, CORAL, TEAL = '2f8fb5', '1d2f52', 'e2c48a', 'f2c22e', 'f07a5a', '2fb5a0'


# ---- seaside props ---------------------------------------------------------------------------------
def fish(m, pos, color='8fb8c8', fin='5a8aa0', size=1.0, rot=(0, 0, 0)):
    p = V(pos)
    k = size
    m.ball(.030 * k, color, 'Plastic', pos=p, scale=(.45, 1, .62), rot=rot)
    m.poly([p + V(0, .026 * k, 0), p + V(0, .050 * k, .018 * k), p + V(0, .050 * k, -.018 * k)], [(0, 1, 2)], fin, 'Plastic', smooth=False, recalc=False)
    m.poly([p + V(0, .026 * k, 0), p + V(0, .050 * k, -.018 * k), p + V(0, .050 * k, .018 * k)], [(0, 1, 2)], fin, 'Plastic', smooth=False, recalc=False)
    for s in (-1, 1):
        m.ball(.004 * k, BLACK, 'Plastic', pos=p + V(s * .012 * k, -.016 * k, .006 * k))


def sou_wester(m, color=YELLOW):
    """Fisher's oilskin hat: a rounded crown and a brim that sweeps long down the back."""
    p = CROWN + V(0, -.010, -.006)
    m.ball(.070, color, 'Plastic', pos=p + V(0, .010, 0), scale=(1.06, .80, 1.08), rot=(-10, 0, 0))
    prof = [(0, .002), (.070, .002), (.110, -.012), (.135, -.030), (.137, -.022), (.110, -.004), (.070, .010), (0, .010)]
    m.lathe(prof, color, 'Plastic', pos=p + V(0, -.012, -.030), rot=(-16, 0, 0), scale=(1.0, 1, 1.12), seg=24)
    m.cyl(.072, .012, mixc(col(color), (0, 0, 0), .18), 'Plastic', pos=p + V(0, -.002, 0), rot=(-10, 0, 0), seg=16)


def lifebuoy(m, pos, rot=(0, 0, 0), R=.060, r=.020, c1='e8402e', c2=WHITE):
    a = col(c1)
    b = col(c2)
    m.torus(R, r, c1, 'Plastic', pos=pos, rot=rot, seg=24, rs=10, colorfn=lambda c, _: a if math.sin(math.atan2(c.x - pos[0], c.z - pos[2] if abs(rot[0]) < 45 else c.y - pos[1]) * 2) > 0 else b)


def spade(m, pos, color='3a8fd6'):
    p = V(pos)
    m.beam(p, p + V(.004, .17, -.01), .007, 'e8402e', 'Plastic', seg=8)
    m.box((.050, .060, .010), color, 'Plastic', pos=p + V(0, -.020, 0), bevel=.006, taper=.75)
    m.box((.040, .012, .016), 'e8402e', 'Plastic', pos=p + V(.004, .175, -.01), bevel=.005)


def shell(m, pos, color='f6c2c0', size=1.0, rot=(0, 0, 0)):
    """Scallop shell: a fan prism."""
    k = size
    out = [(0, -.004 * k)] + [(math.sin(math.radians(a)) * .016 * k * (1 + .08 * (i % 2)), math.cos(math.radians(a)) * .016 * k * (1 + .08 * (i % 2)))
                             for i, a in enumerate(range(-60, 61, 15))]
    m.prism(out, .006 * k, color, 'Plastic', pos=pos, rot=rot, bevel=.0015)


def flower(m, pos, color='f07ab0', centre='f2b632', size=1.0, rot=(0, 0, 0)):
    m.prism(star_outline(.016 * size, n=5, inner=.62), .004 * size, color, 'Plastic', pos=pos, rot=rot, bevel=.0015)
    m.cyl(.005 * size, .004 * size, centre, 'Plastic', pos=V(pos) + V(0, 0, .003), rot=(90 + rot[0], rot[1], rot[2]), seg=8)


def beads(m, colors, y=.150, R=.112, r=.007):
    """A bead necklace round the neck: a torus painted in alternating bead colours."""
    cs = [col(c) for c in colors]
    m.torus(R, r, colors[0], 'Plastic', pos=V(0, y, .045), seg=28, rs=6, scale=(1.05, 1, 1.05),
            colorfn=lambda c, _: cs[int((math.atan2(c.x, c.z - .045) + 4) * 9) % len(cs)])


def starfish(m, pos, color=CORAL, size=1.0, rot=(0, 0, 0)):
    m.prism(star_outline(.026 * size, inner=.42), .010 * size, color, 'Plastic', pos=pos, rot=rot, bevel=.003)


# ---- types -----------------------------------------------------------------------------------------
def fisher(m):
    sou_wester(m)
    front_wrap(m, YELLOW, .070, .180, arc=170, buttons_='e8e2d0')
    # rod over the shoulder with a fish on the line
    a, tip = V(.12, .08, .16), V(-.15, .44, .18)
    m.beam(a, tip, .009, '6b4a2a', 'Wood', r2=.005)
    m.cyl(.016, .014, SILVER, 'Metal', pos=V(.115, .11, .16), rot=(0, 0, 90), seg=12)
    m.tube([tip, tip + V(-.03, -.08, .02), tip + V(-.05, -.14, .02)], .0025, 'f4f4f4', 'Plastic', curve=2)
    fish(m, tip + V(-.05, -.19, .02), color='5aa8d0', fin='f2b632', size=1.6)


def lighthouse_keeper(m):
    # striped lighthouse tower worn as a tall hat, with a glowing lamp room on top
    p = CROWN + V(0, -.006, -.004)
    r, w = col('d83a32'), col(WHITE)
    m.cyl(.064, .016, '2b2b33', 'Paint', pos=p, rot=(-6, 0, 0), seg=16, bevel=.003)
    m.cyl(.052, .110, 'd83a32', 'Paint', pos=p + V(0, .062, -.004), r2=.040, rot=(-6, 0, 0), seg=16,
          colorfn=lambda c, _: r if math.sin((c.y - p.y) * 95) > 0 else w)
    m.cyl(.054, .008, '2b2b33', 'Paint', pos=p + V(0, .118, -.010), rot=(-6, 0, 0), seg=16)
    m.cyl(.032, .034, 'fff1a6', 'Emit', pos=p + V(0, .138, -.012), rot=(-6, 0, 0), seg=12)
    for i in range(6):
        a = i / 6 * math.tau
        m.beam(p + V(math.sin(a) * .033, .121, math.cos(a) * .033 - .012), p + V(math.sin(a) * .033, .155, math.cos(a) * .033 - .014), .003, '2b2b33', 'Paint', seg=6)
    m.cyl(.040, .022, '2b2b33', 'Paint', pos=p + V(0, .166, -.014), r2=.004, rot=(-6, 0, 0), seg=12)
    # cable-knit fisherman's jumper and a lantern
    front_wrap(m, 'ffffff', .070, .178, arc=170, mat=KNIT, colorfn=lambda c, _: col(NAVY))
    lp = held(1, .03, -.02)
    m.cyl(.020, .040, 'fff1a6', 'Emit', pos=lp, seg=12)
    m.cyl(.025, .008, '2b2b33', 'Metal', pos=lp + V(0, .024, 0), seg=12)
    m.cyl(.025, .008, '2b2b33', 'Metal', pos=lp + V(0, -.024, 0), seg=12)
    m.torus(.014, .003, '2b2b33', 'Metal', pos=lp + V(0, .040, 0), rot=(90, 0, 0), rs=6, seg=12)


def sailor(m):
    # white 'dixie cup' sailor hat
    p = CROWN + V(0, -.004, -.004)
    m.cyl(.066, .044, WHITE, 'Cloth', pos=p + V(0, .020, 0), rot=(-10, 0, 0), r2=.072, seg=16)
    m.lathe([(.066, 0), (.090, .012), (.096, .036), (.084, .040), (.070, .018)], WHITE, 'Cloth', pos=p + V(0, .002, 0), rot=(-10, 0, 0), seg=20)
    m.cyl(.061, .012, NAVY, 'Cloth', pos=p + V(0, .010, 0), rot=(-10, 0, 0), seg=16)
    # big square sailor collar at the back with white piping, knotted kerchief in front
    for s in (-1, 1):
        m.poly([V(s * .02, .200, .110), V(s * .105, .182, .045), V(s * .125, .130, -.040), V(s * .02, .158, -.090)],
               [(0, 1, 2, 3)], NAVY, 'Cloth', recalc=True)
    m.poly([V(-.125, .130, -.040), V(.125, .130, -.040), V(.110, .060, -.130), V(-.110, .060, -.130)], [(0, 1, 2, 3)], NAVY, 'Cloth')
    m.poly([V(-.125, .132, -.044), V(.125, .132, -.044), V(.110, .062, -.134), V(-.110, .062, -.134)], [(0, 3, 2, 1)], NAVY, 'Cloth')
    m.tube([V(-.112, .066, -.128), V(-.122, .126, -.040), V(.122, .126, -.040), V(.112, .066, -.128)], .004, WHITE, 'Cloth')
    front_wrap(m, NAVY, .070, .172, arc=160, lapels=WHITE)
    scarf(m, NAVY, tail=False)
    m.ball(.020, 'd83a32', 'Cloth', pos=V(0, .128, .158), scale=(1.2, .8, .6))
    for s in (-1, 1):
        m.tube([V(0, .128, .160), V(s * .018, .095, .168), V(s * .026, .070, .166)], .009, 'd83a32', 'Cloth', flat=.35, curve=2)
    # anchor badge
    q = V(-.075, .100, .148)
    m.beam(q + V(0, .022, 0), q + V(0, -.020, 0), .003, GOLD, 'Metal', seg=6)
    m.torus(.016, .003, GOLD, 'Metal', pos=q + V(0, -.006, 0), rot=(90, 0, 0), arc=.5, seg=8, rs=6)
    m.torus(.005, .002, GOLD, 'Metal', pos=q + V(0, .026, 0), rot=(90, 0, 0), seg=8, rs=6)


def diver(m):
    """Old brass diving helmet: dome, chunky face-port ring, side portholes, breastplate and air hose."""
    BR, BRD = 'd9a441', 'a8762a'
    h = V(0, .215, .085)
    m.lathe([(0, .132), (.060, .124), (.110, .095), (.135, .045), (.138, .000)], BR, 'Metal', pos=h + V(0, -.002, -.012), seg=24)
    m.torus(.088, .018, BR, 'Metal', pos=V(0, .212, .208), rot=(90 - 10, 0, 0), seg=24, rs=10)
    for i in range(8):
        a = i / 8 * math.tau
        m.ball(.008, BRD, 'Metal', pos=V(math.sin(a) * .096, .212 + math.cos(a) * .096 * .98, .208 + math.cos(a) * .017))
    for s in (-1, 1):
        q = h + V(s * .132, -.010, -.010)
        m.cyl(.034, .016, BR, 'Metal', pos=q, rot=(0, 0, 90), seg=16)
        m.cyl(.026, .006, '8fd2e8', 'Plastic', pos=q + V(s * .010, 0, 0), rot=(0, 0, 90), seg=16)
    # breastplate collar
    m.lathe([(.120, .118), (.150, .108), (.168, .085), (.160, .075), (.120, .095)], BR, 'Metal', pos=(0, 0, .030), scale=(1, 1, 1.05), seg=24)
    for i in range(10):
        a = i / 10 * math.tau
        m.ball(.007, BRD, 'Metal', pos=V(math.sin(a) * .158, .092, .030 + math.cos(a) * .165))
    m.tube([h + V(0, .060, -.120), h + V(.04, .020, -.200), V(.14, .06, -.22), V(.22, .02, -.10)], .013, '4a4a4a', 'Plastic', curve=3,
           colorfn=stripes('4a4a4a', '6a6a6a', 'y', 220))


def mermaid(m):
    TL, TLD = '2fbfa8', '1f8a90'
    a, b = col(TL), col(TLD)
    # big scaly tail curling up behind, ending in a wide fin
    pts = [V(0, .085, -.080), V(0, .080, -.190), V(.010, .140, -.270), V(.015, .240, -.290), V(.015, .320, -.250)]
    m.tube(pts, [.085, .068, .048, .032, .020], TL, 'Plastic', curve=3, seg=12,
           colorfn=lambda c, _: a if math.sin(c.y * 220 + math.sin(c.x * 160) * 2) > -.2 else b)
    tip = pts[-1]
    for s in (-1, 1):
        m.ball(.070, TLD, 'Plastic', pos=tip + V(s * .060, .040, .010), scale=(1, .42, .16), rot=(0, 0, s * -35), sub=2)
    # seashell tiara and pearl necklace, starfish in her fringe
    for i in range(5):
        a_ = (i - 2) / 2
        shell(m, CROWN + V(a_ * .050, .030 - abs(a_) * .016, .020 - abs(a_) * .02), 'f07ab0' if i % 2 else 'f6c2d0', 2.0 - abs(a_) * .5, rot=(-10, a_ * 30, 0))
    starfish(m, V(.068, .288, .150), 'f2b632', .8, rot=(-20, -20, 15))
    beads(m, ['fbf6ee', 'f6c2d0'])


def crab(m):
    RED, RD = 'e8502e', 'b83322'
    # stalk eyes on a red band
    m.torus(.080, .012, RED, 'Plastic', pos=V(0, .300, .080), rot=(-12, 0, 0), rs=8, seg=20)
    for s in (-1, 1):
        base = V(s * .030, .318, .110)
        m.beam(base, base + V(s * .010, .058, .008), .007, RED, 'Plastic', seg=8)
        m.ball(.020, WHITE, 'Plastic', pos=base + V(s * .012, .068, .010))
        m.ball(.010, BLACK, 'Plastic', pos=base + V(s * .014, .070, .026))
    # two huge claws held up either side
    for s in (-1, 1):
        sh = V(s * .120, .120, .090)
        el = V(s * .175, .175, .130)
        m.tube([sh, sh + V(s * .040, .030, .020), el], [.020, .018, .020], RED, 'Plastic', curve=2)
        c = el + V(s * .010, .040, .010)
        m.ball(.045, RED, 'Plastic', pos=c, scale=(.85, 1, .7), rot=(0, 0, s * -15))
        m.ball(.026, RED, 'Plastic', pos=c + V(s * -.010, .060, 0), scale=(.6, 1.5, .55), rot=(0, 0, s * 28))
        m.ball(.022, RD, 'Plastic', pos=c + V(s * .026, .055, 0), scale=(.55, 1.4, .5), rot=(0, 0, s * -18))
    # crab-shell bib
    front_wrap(m, RED, .075, .160, arc=120, mat='Plastic', colorfn=spots(RED, 'f07a50', 60, .35))


def puffin(m):
    hood(m, '24201e', inner=WHITE)
    # white face patch on the hood sides and a big striped beak on the brow
    bp = V(0, .322, .168)
    m.ball(.040, '5a6a7a', 'Plastic', pos=bp + V(0, 0, -.010), scale=(1.0, 1.15, .6))
    m.cyl(.034, .070, 'e85a2a', 'Plastic', pos=bp + V(0, -.010, .050), r2=.004, rot=(90 - 8, 0, 0), scale=(.75, 1, 1.3), seg=12)
    m.ball(.030, 'f2b632', 'Plastic', pos=bp + V(0, -.004, .016), scale=(1.0, 1.25, .7), rot=(20, 0, 0))
    for s in (-1, 1):
        m.ball(.020, WHITE, 'Plastic', pos=bp + V(s * .048, .010, -.020), scale=(1, 1, .5))
        m.ball(.010, BLACK, 'Plastic', pos=bp + V(s * .050, .012, -.012), scale=(1, 1, .5))
        m.ball(.016, 'f07a6a', 'Plastic', pos=bp + V(s * .060, -.040, -.016), scale=(1, .6, .4))
    # orange webbed feet poking out front, black wing cape
    for s in (-1, 1):
        f = V(s * .068, .006, .105)
        m.poly([f, f + V(-.030, 0, .045), f + V(0, 0, .055), f + V(.030, 0, .045)], [(0, 1, 2), (0, 2, 3)], 'e85a2a', 'Plastic', smooth=False)
    front_wrap(m, WHITE, .070, .170, arc=140)


def surfer(m):
    BOARD = 'f2643a'
    bc = col(BOARD)
    w = col(WHITE)
    tq = col('2fb5c8')
    # board standing upright beside the coo
    p = V(-.175, .225, .040)
    m.ball(.066, BOARD, 'Plastic', pos=p, scale=(.22, 3.6, 1.0), rot=(0, -10, 6),
           colorfn=lambda c, _: w if abs(c.z - p.z + (c.y - p.y) * .08) < .007 else tq if c.y > p.y + .13 else bc)
    m.box((.004, .03, .02), '2b2b33', 'Plastic', pos=p + V(.010, -.180, -.02), rot=(0, -10, 6), bevel=.002)
    sunglasses(m, 'f2643a', '2a3a5a')
    # flower-print board shorts (a short wrap low on the body) and a shell necklace
    front_wrap(m, '2fb5c8', .070, .175, arc=170, colorfn=spots('2fb5c8', 'f6e05a', 55, .32), lapels='f6e05a')
    beads(m, ['f4e9d2', 'e8b48a', '6a4a32'], r=.008)


def lifeguard(m):
    # big red-and-white ring round the middle, sun visor, whistle
    lifebuoy(m, (0, .105, -.010), R=.175, r=.032)
    p = CROWN + V(0, -.020, 0)
    m.torus(.085, .012, 'e8402e', 'Plastic', pos=p, rot=(-10, 0, 0), rs=8, seg=20)
    m.ball(.064, 'e8402e', 'Plastic', pos=p + V(0, -.004, .088), scale=(1.05, .12, .70), rot=(-14, 0, 0))
    m.tube([V(-.040, .158, .130), V(0, .120, .165), V(.040, .158, .130)], .003, 'f2c22e', 'Cloth', curve=3)
    m.box((.018, .014, .030), 'f2c22e', 'Plastic', pos=V(0, .110, .170), bevel=.005)
    sunglasses(m, '24201e')


def swimmer(m):
    # tight rubber swim cap with flowers, goggles on, inflatable arm bands on the front legs
    p = CROWN + V(0, -.020, -.012)
    m.ball(.090, '3a8fd6', 'Plastic', pos=p, scale=(1.10, .62, 1.0), rot=(-12, 0, 0))
    for x, z, c in ((-.050, .040, 'f6e05a'), (.030, .060, 'f07ab0'), (.062, .010, WHITE), (-.012, .000, 'f07ab0')):
        flower(m, p + V(x, .062 - abs(x) * .30, z * .9), c, size=1.5, rot=(-70, 0, 0))
    for e in (EYEL, EYER):
        m.ball(.024, 'f2643a', 'Plastic', pos=e + V(0, .004, .016), scale=(1.15, .85, .45))
        m.ball(.018, '8fd2e8', 'Plastic', pos=e + V(0, .004, .022), scale=(1.15, .85, .40))
    m.torus(.105, .005, '3a8fd6', 'Plastic', pos=V(0, .220, .090), rot=(-4, 0, 0), rs=6, scale=(1.05, 1, 1.05))
    for s in (-1, 1):
        q = V(s * .072, .050, .060)
        m.torus(.036, .022, 'f2643a', 'Plastic', pos=q, rs=10, seg=16)
    # striped costume bib
    front_wrap(m, '3a8fd6', .070, .170, arc=150, colorfn=stripes('3a8fd6', 'f6f2ea', 'y', 90))


def sandcastle(m):
    S, SD = 'e9c98a', 'c9a464'
    p = CROWN + V(0, -.012, -.010)
    sc = col(S); sd = col(SD)
    grain = lambda c, _: sd if noise.noise(Vector((c.x * 90, c.y * 90, c.z * 90))) > .35 else sc
    # bucket-shaped keep with four turrets and a flag
    m.cyl(.070, .060, S, 'Paint', pos=p + V(0, .028, 0), r2=.060, seg=16, colorfn=grain)
    for i in range(8):
        a = i / 8 * math.tau
        m.box((.020, .018, .016), S, 'Paint', pos=p + V(math.sin(a) * .055, .066, math.cos(a) * .055), rot=(0, math.degrees(a), 0), bevel=.003, colorfn=grain)
    for s in (-1, 1):
        for z in (-1, 1):
            q = p + V(s * .060, .040, z * .052)
            m.cyl(.020, .070, S, 'Paint', pos=q, r2=.017, seg=10, colorfn=grain)
            m.cyl(.022, .010, SD, 'Paint', pos=q + V(0, .038, 0), seg=10)
    m.beam(p + V(0, .060, 0), p + V(0, .130, 0), .003, '6b4a2a', 'Wood', seg=6)
    m.poly([p + V(0, .128, 0), p + V(0, .104, 0), p + V(.040, .116, .006)], [(0, 1, 2)], 'e8402e', 'Cloth', smooth=False, recalc=False)
    m.poly([p + V(0, .128, 0), p + V(.040, .116, .006), p + V(0, .104, 0)], [(0, 1, 2)], 'e8402e', 'Cloth', smooth=False, recalc=False)
    # a seaside bucket and spade
    spade(m, V(.150, .050, .110))
    bq = V(-.150, .036, .150)
    m.cyl(.040, .070, '3a8fd6', 'Plastic', pos=bq, r2=.050, seg=16)
    m.torus(.050, .004, '3a8fd6', 'Plastic', pos=bq + V(0, .034, 0), rs=6, seg=16)
    m.torus(.050, .003, 'f2c22e', 'Plastic', pos=bq + V(0, .010, 0), rot=(0, 0, 90), arc=.5, rs=6, seg=12)
    starfish(m, V(.050, .330, .110), CORAL, .7, rot=(-30, 0, 0))


def ice_cream(m):
    """A giant '99' cone held up, and a stripy ice-cream-van paper hat."""
    p = V(-.135, .165, .195)
    wc, wd = col('e2b26a'), col('b8803a')
    m.cyl(.060, .170, 'e2b26a', 'Paint', pos=p, r2=.004, rot=(180 - 10, 0, -8), seg=16,
          colorfn=lambda c, _: wd if (math.sin((c.x + c.y) * 160) > .8 or math.sin((c.x - c.y) * 160) > .8) else wc)
    top = p + V(-.012, .088, -.014)
    m.ball(.064, 'fbf3e2', 'Plastic', pos=top + V(0, .018, 0), scale=(1, .7, 1))
    m.tube([top + V(0, .040, 0), top + V(.010, .062, .004), top + V(-.004, .080, 0), top + V(.002, .094, 0)], [.052, .038, .022, .004], 'fbf3e2', 'Plastic', curve=3)
    m.beam(top + V(.014, .030, .012), top + V(.050, .120, -.010), .012, '5a3020', 'Paint', seg=8)
    m.tube([top + V(-.030, .030, .030), top + V(-.036, .000, .040), top + V(-.030, -.030, .040)], [.008, .007, .005], 'f07ab0', 'Plastic', curve=2)
    # soda-fountain cap and bow tie in pink and white
    cap(m, 'f07ab0', WHITE, flat=False)
    m.torus(.068, .006, WHITE, 'Cloth', pos=CROWN + V(0, -.002, -.008), rot=(-8, 0, 0), rs=6)
    bowtie(m, 'f07ab0')


TYPES = [
    T('Fisher', 'brindle', fisher),
    T('Lighthouse Keeper', 'dun', lighthouse_keeper),
    T('Sailor', 'ginger', sailor),
    T('Diver', 'silver', diver, price=2),
    T('Mermaid', 'white', mermaid, price=2),
    T('Crab', 'dun', crab),
    T('Puffin', 'black', puffin),
    T('Surfer', 'dun', surfer),
    T('Lifeguard', 'ginger', lifeguard),
    T('Swimmer', 'black', swimmer),
    T('Sandcastle', 'red', sandcastle),
    T('Ice Cream', 'brindle', ice_cream),
]
