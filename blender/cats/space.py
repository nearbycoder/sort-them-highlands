from wardrobe import *
from catalogue import T

CATEGORY = 'Space'
SUIT, GREY, LIGHT = 'f4f4f6', '8a8f99', 'cfeaff'
HEADC = V(0, .215, .085)


# ---- space costume pieces --------------------------------------------------------------------------
def space_helmet(m, shell=SUIT, rim='b8c0cc'):
    """Open-faced bubble helmet: a thick white shell round the back of the head with a padded rim framing the face."""
    outer = [(0, -.150), (.075, -.136), (.122, -.098), (.148, -.045), (.154, .005), (.150, .045), (.142, .072)]
    inner = [(r * .93, y * .93) for r, y in outer[::-1]]
    m.lathe(outer + inner, shell, 'Plastic', pos=HEADC + V(0, .004, 0), rot=(90 - 8, 0, 0), seg=24)
    m.torus(.142, .016, rim, 'Plastic', pos=HEADC + V(0, .004 + .072 * math.sin(math.radians(8)), .072), rot=(90 - 8, 0, 0), seg=24, rs=8)


def control_panel(m, y=.105, colors=('e8402e', 'f2c22e', '3a8fd6', '4fb04a')):
    c = V(0, y, .165)
    m.box((.085, .050, .016), 'dfe3ea', 'Plastic', pos=c, bevel=.005)
    for i, k in enumerate(colors):
        m.cyl(.008, .008, k, 'Plastic', pos=c + V(-.027 + i * .018, .010 if i % 2 else -.006, .010), rot=(90, 0, 0), seg=10)


def antenna(m, base, tip, ball='f2643a', r=.004, glow=True):
    m.beam(base, tip, r, GREY, 'Metal', seg=6)
    m.ball(r * 3.2, ball, 'Emit' if glow else 'Plastic', pos=tip)


def flag(m, pole_base, h=.30, color='3a8fd6', mark=WHITE):
    b = V(pole_base)
    t = b + V(0, h, 0)
    m.beam(b, t, .005, SILVER, 'Metal', seg=8)
    m.ball(.008, SILVER, 'Metal', pos=t)
    vs = [t + V(0, -.006, 0), t + V(.090, -.006, .012), t + V(.090, -.066, .012), t + V(0, -.066, 0)]
    m.poly(vs, [(0, 1, 2, 3)], color, 'Cloth', recalc=False, smooth=False)
    m.poly(vs, [(0, 3, 2, 1)], color, 'Cloth', recalc=False, smooth=False)
    m.prism(star_outline(.020), .004, mark, 'Plastic', pos=t + V(.045, -.036, .009), rot=(0, -8, 0))


# ---- types -----------------------------------------------------------------------------------------
def astronaut(m):
    space_helmet(m)
    front_wrap(m, SUIT, .062, .172, arc=180)
    control_panel(m)
    m.cyl(.018, .004, '2f4f8a', 'Plastic', pos=V(-.085, .140, .128), rot=(90, -35, 0), seg=16)
    m.prism(star_outline(.010), .004, WHITE, 'Plastic', pos=V(-.087, .140, .131), rot=(0, -35, 0))
    backpack(m, SUIT, 'dfe3ea', h=.11)
    for s in (-1, 1):
        m.cyl(.036, .016, 'dfe3ea', 'Plastic', pos=V(s * .068, .040, .058), seg=12)


def alien(m):
    for s in (-1, 1):
        base = CROWN + V(s * .030, -.002, .004)
        m.tube([base, base + V(s * .012, .050, .006), base + V(s * .040, .095, .020)], .005, '86bb5c', 'Plastic', curve=3, seg=6)
        m.ball(.017, 'f2e04a', 'Emit', pos=base + V(s * .042, .100, .021))
    # third eye on the brow
    m.ball(.019, WHITE, 'Plastic', pos=V(0, .288, .175), scale=(1, 1.1, .5))
    m.ball(.011, BLACK, 'Plastic', pos=V(0, .289, .184), scale=(1, 1.1, .5))
    m.ball(.0035, WHITE, 'Plastic', pos=V(.003, .293, .189))
    # silver space-collar with fins and a glowing gem
    m.torus(.110, .016, 'c9ccd2', 'Metal', pos=V(0, .150, .045), rs=8, seg=24, scale=(1.08, .9, 1.05))
    for s in (-1, 1):
        m.poly([V(s * .060, .162, .120), V(s * .130, .230, .080), V(s * .100, .158, .060)], [(0, 1, 2)], 'c9ccd2', 'Metal', smooth=False)
        m.poly([V(s * .060, .162, .120), V(s * .100, .158, .060), V(s * .130, .230, .080)], [(0, 1, 2)], 'c9ccd2', 'Metal', smooth=False)
    m.ball(.016, 'c86ae8', 'Emit', pos=V(0, .140, .162), scale=(1, 1.2, .6))
    belt(m, 'c9ccd2', 'c86ae8')


def rocket(m):
    RED = 'e8402e'
    # nose cone hat with a porthole
    p = CROWN + V(0, -.012, -.004)
    m.lathe([(.070, 0), (.068, .040), (.056, .085), (.034, .125), (.010, .155), (0, .160)], RED, 'Plastic', pos=p, seg=20,
            colorfn=lambda c, _: col(WHITE) if .035 < c.y - p.y < .060 else col(RED))
    m.torus(.019, .005, SILVER, 'Metal', pos=p + V(0, .075, .062), rot=(90 - 25, 0, 0), rs=6, seg=12)
    m.cyl(.016, .004, '8fd2e8', 'Plastic', pos=p + V(0, .075, .060), rot=(90 - 25, 0, 0), seg=12)
    # three fins on the back and a flame out of the tail
    for a in (-55, 55, 180):
        r = math.radians(a)
        o = V(math.sin(r), 0, math.cos(r))
        b = V(0, .040, -.040) + o * .125
        out = [b + V(0, .130, 0), b + o * .110 + V(0, .010, 0), b + o * .115 + V(0, -.040, 0), b + V(0, -.010, 0)]
        m.poly(out, [(0, 1, 2, 3)], RED, 'Plastic', smooth=False)
        m.poly(out, [(0, 3, 2, 1)], RED, 'Plastic', smooth=False)
    fl = V(0, .070, -.165)
    m.cyl(.040, .020, SILVER, 'Metal', pos=fl + V(0, 0, .010), rot=(90, 0, 0), r2=.030, seg=16)
    m.cyl(.034, .110, 'f2a03a', 'Emit', pos=fl + V(0, -.010, -.060), rot=(-90 - 10, 0, 0), r2=.004, seg=12)
    m.cyl(.020, .070, 'fff1a6', 'Emit', pos=fl + V(0, -.004, -.034), rot=(-90 - 10, 0, 0), r2=.003, seg=10)
    front_wrap(m, WHITE, .062, .170, arc=150, colorfn=lambda c, _: col(RED) if abs(c.y - .115) < .012 else col(WHITE))


def moon_walker(m):
    # gold mirrored visor, chunky moon boots and a planted flag
    m.ball(.080, 'f2c84a', 'Metal', pos=V(0, .240, .168), scale=(1.30, .42, .60))
    m.torus(.106, .008, SUIT, 'Plastic', pos=V(0, .232, .090), rot=(-6, 0, 0), rs=6, seg=20, scale=(1.05, 1, 1.05))
    for x in (-1, 1):
        for z in (-1, 1):
            p = V(x * .068, 0, z * .070 - .012)
            m.cyl(.040, .050, SUIT, 'Plastic', pos=p + V(0, .030, 0), r2=.036, seg=12, bevel=.006)
            m.cyl(.042, .012, GREY, 'Plastic', pos=p + V(0, .006, .004), seg=12, bevel=.003)
            m.torus(.037, .006, 'c9ccd2', 'Plastic', pos=p + V(0, .052, 0), rs=6, seg=12)
    flag(m, V(-.150, .000, .120), h=.34)
    front_wrap(m, SUIT, .070, .172, arc=160, colorfn=lambda c, _: col('3a8fd6') if abs(c.x) < .012 else col(SUIT))


def star(m):
    """A big shining star costume: a five-point star frame behind the head."""
    g = col('f6c832')
    sp = V(0, .225, .020)
    m.prism(star_outline(.200, inner=.48), .030, 'f6c832', 'Plastic', pos=sp, bevel=.008)
    m.prism(star_outline(.150, inner=.48), .010, 'fff0a0', 'Emit', pos=sp + V(0, 0, -.018))
    for s, (x, y) in ((1, (.160, .330)), (-1, (-.170, .090)), (1, (.130, .060))):
        m.prism(star_outline(.022, n=4, inner=.3), .006, 'fff6c0', 'Emit', pos=sp + V(x, y - .225, .030))
    m.torus(.110, .014, 'f6c832', 'Plastic', pos=V(0, .150, .045), rs=8, seg=24, scale=(1.06, .9, 1.04))
    for s in (-1, 1):
        m.ball(.012, 'f39aa6', 'Skin', pos=V(s * .062, .190, .176), scale=(1.3, .7, .3))


def ringed_planet(m):
    a, b, c = col('f6d68a'), col('e89a4a'), col('fbefd0')
    rc = V(0, .115, -.010)
    m.torus(.215, .040, 'f6d68a', 'Plastic', pos=rc, rot=(14, 0, -10), seg=36, rs=6, scale=(1, .18, 1.05),
            colorfn=lambda q, _: [a, b, c][int(((q - rc).length - .17) * 70) % 3])
    # a little moon orbiting on a wire over the head
    p = CROWN + V(0, -.004, -.006)
    m.tube([p + V(-.020, 0, 0), p + V(-.050, .090, -.010), p + V(-.010, .140, -.010)], .0025, GREY, 'Metal', curve=3, seg=6)
    mp = p + V(-.004, .150, -.010)
    m.ball(.030, 'dcdad4', 'Plastic', pos=mp, colorfn=spots('dcdad4', 'a8a49a', 80, .4))
    m.cyl(.072, .012, GREY, 'Metal', pos=p + V(0, -.004, 0), seg=16, rot=(-8, 0, 0))


def robot(m):
    MT = 'b8bec8'
    p = CROWN + V(0, .012, -.006)
    m.box((.132, .074, .120), MT, 'Metal', pos=p + V(0, .006, 0), bevel=.012, seg=2)
    m.box((.098, .030, .010), '2b2b33', 'Plastic', pos=p + V(0, .010, .061), bevel=.004)
    for s in (-1, 1):
        m.ball(.009, '6af2e0', 'Emit', pos=p + V(s * .024, .010, .066), scale=(1.2, 1, .5))
    antenna(m, p + V(0, .040, 0), p + V(0, .095, 0), 'e8402e', r=.005)
    for s in (-1, 1):
        q = V(s * .118, .232, .090)
        m.cyl(.020, .030, MT, 'Metal', pos=q, rot=(0, 0, 90), seg=12, bevel=.004)
        m.cyl(.008, .012, 'f2c22e', 'Plastic', pos=q + V(s * .018, 0, 0), rot=(0, 0, 90), seg=8)
    c = V(0, .110, .150)
    m.box((.150, .110, .030), MT, 'Metal', pos=c, bevel=.010, seg=2)
    m.cyl(.020, .006, '2b2b33', 'Plastic', pos=c + V(-.035, .018, .016), rot=(90, 0, 0), seg=16)
    m.beam(c + V(-.035, .018, .020), c + V(-.022, .030, .020), .002, 'e8402e', 'Plastic', seg=6)
    for i, k in enumerate(('e8402e', 'f2c22e', '4fb04a')):
        m.box((.016, .012, .008), k, 'Plastic', pos=c + V(.020 + i * .022 - .012, .020, .016), bevel=.003)
    for i in range(3):
        m.box((.090, .006, .006), '6a707a', 'Metal', pos=c + V(0, -.016 - i * .014, .016), bevel=.002)
    # springy hose arms
    for s in (-1, 1):
        m.tube([V(s * .080, .120, .140), V(s * .140, .090, .120), V(s * .150, .040, .110)], .014, '8a909a', 'Metal', curve=3, seg=8,
               colorfn=stripes('8a909a', 'c9ccd2', 'y', 300))
        m.ball(.020, MT, 'Metal', pos=V(s * .150, .036, .112))


def ufo_pilot(m):
    p = CROWN + V(0, .004, -.006)
    m.lathe([(0, -.010), (.060, -.012), (.120, -.002), (.136, .008), (.120, .016), (.070, .026), (0, .028)], 'c9ccd2', 'Metal', pos=p, rot=(-8, 0, 0), seg=28)
    m.ball(.058, '9ae0f0', 'Glass', pos=p + V(0, .024, 0), scale=(1, .82, 1), rot=(-8, 0, 0))
    for i in range(8):
        a = i / 8 * math.tau
        m.ball(.010, ['f2643a', 'f2e04a', '6af27a', '6ab4f2'][i % 4], 'Emit', pos=p + V(math.sin(a) * .128, .006 - math.cos(a) * .018, math.cos(a) * .128), scale=(1, .7, 1))
    # tractor-beam scarf
    scarf(m, '6af2e0', '2fa8c8')


def comet(m):
    """Icy comet blazing over the head with a long glowing tail streaming behind."""
    c = CROWN + V(0, .055, .030)
    m.ball(.052, 'ffb020', 'Emit', pos=c)
    m.prism(star_outline(.040, n=4, inner=.35), .010, 'ffe070', 'Emit', pos=c + V(0, 0, .046))
    pts = [c + V(0, .010, -.020), c + V(.010, .030, -.120), c + V(-.010, .030, -.220), c + V(.010, .000, -.300)]
    m.tube(pts, [.044, .036, .022, .004], '7fd8ff', 'Emit', curve=3, seg=12,
           colorfn=lambda q, _: mixc(col('ffc040'), col('2f8ae8'), min(1, max(0, (c.z - q.z) / .25))))
    for s in (-1, 1):
        pts2 = [c + V(s * .030, -.010, -.030), c + V(s * .060, .000, -.120), c + V(s * .070, -.030, -.200)]
        m.tube(pts2, [.016, .012, .003], '5ab8f0', 'Emit', curve=3, seg=8)
    scarf(m, '5ab8f0', 'e6f8ff')


def mission_control(m):
    # headset with a mic boom, shirt and tie, clipboard
    m.torus(.094, .008, '2b2b33', 'Plastic', pos=V(0, .240, .085), rot=(-90, 0, 0), arc=.5, rs=6, seg=16, scale=(1.18, 1, 1))
    for s in (-1, 1):
        m.cyl(.026, .020, '2b2b33', 'Plastic', pos=V(s * .110, .226, .088), rot=(0, 0, 90), seg=16, bevel=.004)
        m.cyl(.020, .006, '4fb04a', 'Plastic', pos=V(s * .121, .226, .088), rot=(0, 0, 90), seg=12)
    m.tube([V(-.118, .214, .100), V(-.105, .170, .170), V(-.060, .150, .222)], .004, '2b2b33', 'Plastic', curve=3, seg=6)
    m.ball(.010, '2b2b33', 'Plastic', pos=V(-.055, .150, .226))
    front_wrap(m, 'e8f0f8', .062, .176, arc=170, lapels='e8f0f8')
    tie(m, 'c23a3a')
    glasses(m, '2b2b33', lens=None, style='square')
    c = held(1, .07, .0)
    m.box((.070, .090, .006), 'b08a5a', 'Wood', pos=c, rot=(-20, -15, 0), bevel=.003)
    m.box((.058, .070, .002), WHITE, 'Paint', pos=c + V(0, -.004, .004), rot=(-20, -15, 0), bevel=0)
    m.box((.030, .010, .008), SILVER, 'Metal', pos=c + V(0, .044, .002), rot=(-20, -15, 0), bevel=.002)


def satellite(m):
    # solar-panel wings, a dish on the head and gold foil wrapping
    for s in (-1, 1):
        m.beam(V(s * .110, .160, -.030), V(s * .180, .170, -.040), .006, GREY, 'Metal', seg=6)
        c = V(s * .270, .175, -.045)
        m.box((.180, .090, .008), '2f4f9a', 'Plastic', pos=c, rot=(0, 0, s * 8), bevel=.002,
              colorfn=lambda q, _: col('c9ccd2') if (abs(math.sin(q.x * 105)) < .12 or abs(math.sin(q.y * 105)) < .12) else col('2f4f9a'))
    p = CROWN + V(0, .010, -.010)
    m.beam(p, p + V(0, .040, .010), .008, GREY, 'Metal', seg=8)
    dp = p + V(0, .060, .020)
    m.lathe([(0, 0), (.055, .014), (.095, .044), (.098, .049), (.055, .022), (0, .008)], 'e8ecf2', 'Metal', pos=dp, rot=(-35, 0, 0), seg=20)
    m.beam(dp + V(0, .004, 0), dp + V(0, .060, .040), .003, GREY, 'Metal', seg=6)
    m.ball(.008, 'e8402e', 'Emit', pos=dp + V(0, .062, .042))
    g1, g2 = col('e8b33a'), col('f6d878')
    front_wrap(m, 'e8b33a', .062, .172, arc=170, mat='Cloth',
               colorfn=lambda q, _: g2 if noise.noise(Vector((q.x * 70, q.y * 70, q.z * 70))) > .1 else g1)


def space_cadet(m):
    T_ = '2fa8a0'
    cap(m, T_, '1d2f52', flat=False)
    m.prism(star_outline(.020), .006, 'f2c22e', 'Plastic', pos=CROWN + V(0, .040, .055), rot=(-30, 0, 0), bevel=.002)
    front_wrap(m, T_, .062, .174, arc=180, colorfn=lambda q, _: col('f2c22e') if abs(q.y - .120) < .011 else col(T_))
    belt(m, '1d2f52', 'f2c22e')
    # bubbly toy ray gun
    g = held(1, .08, .02)
    m.cyl(.016, .060, 'e8402e', 'Plastic', pos=g + V(0, .010, .020), rot=(90, 0, 0), seg=12)
    for i in range(3):
        m.torus(.019, .005, 'f2c22e', 'Plastic', pos=g + V(0, .010, .000 + i * .018), rot=(90, 0, 0), rs=6, seg=12)
    m.ball(.014, '6af2e0', 'Emit', pos=g + V(0, .010, .056))
    m.ball(.024, 'c9ccd2', 'Metal', pos=g + V(0, .010, -.012))
    m.box((.016, .040, .018), '2b2b33', 'Plastic', pos=g + V(0, -.020, -.016), rot=(-15, 0, 0), bevel=.005)


TYPES = [
    T('Astronaut', 'dun', astronaut, price=2),
    T('Alien', 'moss', alien),
    T('Rocket', 'silver', rocket),
    T('Moon Walker', 'brindle', moon_walker, legs=False),
    T('Star', 'red', star),
    T('Ringed Planet', 'heather', ringed_planet),
    T('Robot', 'ginger', robot),
    T('UFO Pilot', 'black', ufo_pilot, price=2),
    T('Comet', 'white', comet),
    T('Mission Control', 'white', mission_control),
    T('Satellite', 'dun', satellite),
    T('Space Cadet', 'ginger', space_cadet),
]
