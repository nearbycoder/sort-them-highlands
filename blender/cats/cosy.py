from wardrobe import *
from catalogue import T

CATEGORY = 'Cosy Nights'
FLAME = 'ffcf4a'


def solid(c):
    k = col(c)
    return lambda *_: k


def bands(colors, axis=1, freq=60):
    cs = [col(c) for c in colors]
    return lambda c, _: cs[int(math.floor(c[axis] * freq)) % len(cs)]


def flame(m, p, s=1.0):
    m.ball(.010 * s, FLAME, 'Emit', pos=p, scale=(1, 1.8, 1))
    m.ball(.005 * s, 'fff6d0', 'Emit', pos=p + V(0, -.004 * s, .004 * s), scale=(1, 1.6, 1))


def blanket(m, color='ffffff', mat=KNIT, colorfn=None, y0=.240, length=.125, arc=200, edge=None):
    """A blanket round the shoulders: hangs down the back and wraps the sides, face and chest left clear."""
    pts, rows, cols_ = [], 5, 10
    for j in range(rows + 1):
        t = j / rows
        for i in range(cols_ + 1):
            a = math.radians((i / cols_ - .5) * arc)
            r = .104 + t * .046
            pts.append(V(math.sin(a) * r * 1.10, y0 - t * length - abs(math.sin(a)) * .030, -.020 - math.cos(a) * r))
    faces = [(j * (cols_ + 1) + i, j * (cols_ + 1) + i + 1, (j + 1) * (cols_ + 1) + i + 1, (j + 1) * (cols_ + 1) + i) for j in range(rows) for i in range(cols_)]
    m.poly(pts, faces, color, mat, recalc=False, colorfn=colorfn, uvs=12)
    m.poly([p * .985 + V(0, .002, 0) for p in pts], [f[::-1] for f in faces], color, mat, recalc=False, colorfn=colorfn, uvs=12)
    # rolled top edge
    top = [pts[i] + V(0, .004, 0) for i in range(cols_ + 1)]
    m.tube(top, .011, color, mat, curve=2, colorfn=colorfn, uvs=12)
    if edge:
        bot = [pts[rows * (cols_ + 1) + i] for i in range(cols_ + 1)]
        m.tube(bot, .006, edge, 'Cloth', curve=2)


# ---- types -------------------------------------------------------------------------------------
def sleepy(m):
    # long floppy striped nightcap flopping over to one side
    c = CROWN + V(0, -.010, -.006)
    pts = [c, c + V(.010, .060, -.006), c + V(.050, .095, -.010), c + V(.100, .085, -.004), c + V(.130, .040, .010)]
    m.tube(pts, [.060, .044, .028, .015, .006], '3a6ab0', 'Cloth', curve=4, seg=16,
           colorfn=lambda q, _: col('3a6ab0') if int((q - c).length * 55) % 2 == 0 else col('f4f0e6'))
    m.torus(.060, .012, 'f4f0e6', 'Cloth', pos=c + V(0, .002, 0), rot=(-8, 0, 0), seg=16, rs=6)
    m.ball(.020, 'f4f0e6', 'Cloth', pos=pts[-1] + V(.004, -.012, .004))
    # chamberstick with a candle
    p = V(.115, .070, .140)
    m.cyl(.040, .008, 'e8b33a', 'Metal', pos=p, seg=16, bevel=.003)
    m.torus(.014, .0045, 'e8b33a', 'Metal', pos=p + V(.040, .010, 0), rot=(90, 0, 0), seg=10, rs=6)
    m.cyl(.016, .012, 'e8b33a', 'Metal', pos=p + V(0, .010, 0), seg=12)
    m.cyl(.012, .060, 'fbf3dc', 'Paint', pos=p + V(0, .046, 0), seg=12)
    m.ball(.008, 'fbf3dc', 'Paint', pos=p + V(.009, .060, .006), scale=(.7, 1.6, .7))
    flame(m, p + V(0, .088, 0))


def teddy(m, p, fur='a8703e', snout='e8c69a'):
    p = V(p)
    m.ball(.032, fur, 'Cloth', pos=p, scale=(1, 1.1, .85))
    h = p + V(0, .046, .006)
    m.ball(.028, fur, 'Cloth', pos=h)
    for s in (-1, 1):
        m.ball(.011, fur, 'Cloth', pos=h + V(s * .022, .021, -.004), scale=(1, 1, .6))
        m.ball(.012, fur, 'Cloth', pos=p + V(s * .028, .012, .016), scale=(1, 1.4, 1))
        m.ball(.004, '1c1816', 'Plastic', pos=h + V(s * .010, .008, .024))
    m.ball(.012, snout, 'Cloth', pos=h + V(0, -.006, .024), scale=(1.2, .9, .8))
    m.ball(.004, '1c1816', 'Plastic', pos=h + V(0, -.002, .034))
    m.ball(.010, 'c8323a', 'Cloth', pos=p + V(0, .022, .024), scale=(1.4, .7, .5))


def pyjamas(m):
    front_wrap(m, '9ccdf0', .060, .178, arc=180)
    for k in range(-4, 5):
        a = math.radians(k * 19)
        pts = []
        for j in range(6):
            t = j / 5
            y = .064 + .108 * t
            rr = .150 * (1 + .06 * math.sin(t * math.pi)) - max(0, t - .75) * .10 + .004
            pts.append(V(math.sin(a) * rr * 1.04, y, math.cos(a) * rr * 1.08 + .010))
        m.tube(pts, .0042, '2f5e9e', 'Cloth', seg=5, flat=.5, exact=True)
    collar(m, '3a6ab0', y=.172)
    for i in range(3):
        m.ball(.007, '3a6ab0', 'Plastic', pos=(.020, .080 + i * .030, .160 - abs(i - 1) * .004), scale=(1, 1, .5))
    teddy(m, (.115, .085, .140))
    # sleep mask pushed up on the brow
    m.ball(.052, '2f5e9e', 'Cloth', pos=V(0, .318, .118), scale=(1.45, .42, .55), rot=(-40, 0, 0))
    for s in (-1, 1):
        m.ball(.012, 'f4f0e6', 'Cloth', pos=V(s * .030, .330, .140), scale=(1.6, .5, .4), rot=(-40, 0, s * 8))


def book(m, p, cover='b23a3a', ang=(0, 0, 0), w=.070, h=.090, open_=True):
    p = V(p)
    if open_:
        for s in (-1, 1):
            m.box((w, h, .006), cover, 'Cloth', pos=p + V(s * w * .47, 0, -.010), rot=(ang[0], ang[1] + s * 18, ang[2]), bevel=.002)
            m.box((w * .92, h * .92, .012), 'fbf6e8', 'Paint', pos=p + V(s * w * .45, 0, -.002), rot=(ang[0], ang[1] + s * 18, ang[2]), bevel=.002)
        m.tube([p + V(.004, h * .45, .006), p + V(.006, -h * .2, .010), p + V(.004, -h * .62, .006)], .003, 'e8b33a', 'Cloth', flat=.3, curve=2)
    else:
        m.box((w, .022, h), cover, 'Cloth', pos=p, rot=ang, bevel=.003)
        m.box((w * .94, .018, h * .96), 'fbf6e8', 'Paint', pos=p + V(.003, 0, 0), rot=ang, bevel=.001)


def bookworm(m):
    glasses(m, '6b3a2a', 'cfe8f4', 'round', r=.024)
    # a little stack of books balanced on the head
    book(m, CROWN + V(0, .008, -.010), '3a6ab0', (-8, 12, 0), .110, .090, open_=False)
    book(m, CROWN + V(.004, .030, -.010), '4a8a4a', (-8, -10, 0), .100, .080, open_=False)
    book(m, CROWN + V(-.002, .050, -.012), 'e8b33a', (-8, 30, 0), .085, .070, open_=False)
    # and one open in front, pages towards us
    book(m, (.100, .110, .175), 'b23a3a', (-25, 25, 0))


def knitter(m):
    # knitted bobble hat and scarf, needles through a yarn ball, a scarf in progress
    p = CROWN + V(0, -.006, -.006)
    m.lathe([(.064, 0), (.066, .020), (.058, .050), (.034, .072), (0, .078)], 'e86a8a', KNIT, pos=p, rot=(-10, 0, 0), seg=16, uvs=12)
    m.torus(.064, .012, 'f4f0e6', KNIT, pos=p + V(0, .004, 0), rot=(-10, 0, 0), seg=16, rs=6, uvs=12)
    m.ball(.026, 'f4f0e6', KNIT, pos=p + V(0, .082, -.012), uvs=12)
    y = V(.120, .075, .135)
    m.ball(.040, '4fb0a8', KNIT, pos=y, uvs=12)
    for i in range(3):
        m.torus(.040, .003, '3a8a84', 'Cloth', pos=y, rot=(i * 60, 30, 70), seg=16, rs=4)
    for s in (-1, 1):
        a, b = y + V(-.050, .040 + s * .008, .010 * s), y + V(.040, .140 + s * .006, .020 * s)
        m.beam(a, b, .0045, 'c9a46a', 'Wood', seg=8)
        m.ball(.008, 'e86a8a', 'Plastic', pos=b)
    # half-knitted scarf dangling from the needles
    pts = [y + V(-.010, .110, .02), y + V(-.020, .060, .045), y + V(-.015, .010, .060), y + V(-.010, -.040, .055)]
    m.tube(pts, .020, 'e8b33a', KNIT, flat=.25, curve=3, uvs=12, colorfn=bands(['e8b33a', 'f4f0e6'], 1, 50))


def tea_drinker(m):
    # knitted tea cosy for a hat, with a giant pompom
    p = CROWN + V(0, -.018, -.006)
    m.lathe([(.074, 0), (.078, .014), (.072, .050), (.050, .080), (0, .090)], 'ffffff', KNIT, pos=p, rot=(-8, 0, 0), seg=16, uvs=12,
            colorfn=bands(['d84a5a', 'f4f0e6', '4a8a4a'], 1, 45))
    m.ball(.030, 'f4c84a', KNIT, pos=p + V(0, .100, -.012), uvs=12)
    # a big mug of tea, steaming
    q = V(.115, .085, .150)
    m.lathe([(0, 0), (.036, 0), (.040, .006), (.040, .070), (.036, .072), (.033, .066), (0, .066)], '3a8fe0', 'Plastic', pos=q, seg=16)
    m.cyl(.034, .004, '8a5a32', 'Paint', pos=q + V(0, .062, 0), seg=16)
    m.torus(.020, .0065, '3a8fe0', 'Plastic', pos=q + V(.038, .036, 0), rot=(90, 0, 0), seg=12, rs=6, arc=.6)
    m.cyl(.012, .004, 'f4f0e6', 'Paint', pos=q + V(-.010, .036, .040), rot=(90, -15, 0), seg=12)
    for k, dx in enumerate((-.012, .010)):
        pts = [q + V(dx + .008 * math.sin(i * 1.5 + k), .072 + i * .020, .006 * math.cos(i * 1.5)) for i in range(5)]
        m.tube(pts, [.007, .007, .006, .004, .002], 'ffffff', 'Glass', curve=2, seg=8)


def bubble_bath(m):
    # foamy bubble crown, horns poking through
    sh = [('ball', (math.sin(i / 9 * math.tau) * .060, .322 + .010 * (i % 2), .090 + math.cos(i / 9 * math.tau) * .055), .034 + .006 * (i % 3)) for i in range(9)]
    sh += [('ball', (0, .360, .085), .040), ('ball', (.020, .392, .070), .026), ('ball', (-.016, .380, .100), .022)]
    m.blend(sh, 'fbfbff', 'Cloth', tris=600)
    for p, r in (((.150, .350, .140), .016), ((.185, .300, .110), .011), ((-.140, .380, .060), .013), ((.120, .420, .080), .009)):
        m.ball(r, 'cfe8ff', 'Glass', pos=p)
    # rubber duck
    d = V(.118, .085, .150)
    m.ball(.032, 'f6cf32', 'Plastic', pos=d, scale=(1, .8, 1.15))
    m.ball(.022, 'f6cf32', 'Plastic', pos=d + V(0, .034, .016))
    m.ball(.011, 'f08a2a', 'Plastic', pos=d + V(0, .030, .040), scale=(1.2, .5, 1))
    for s in (-1, 1):
        m.ball(.004, '1c1816', 'Plastic', pos=d + V(s * .012, .042, .032))
    m.cyl(.008, .016, 'f6cf32', 'Plastic', pos=d + V(0, .018, -.034), rot=(-60, 0, 0), r2=.003, seg=8)
    m.ball(.018, 'cfe8ff', 'Glass', pos=(.170, .200, .200))


def hot_water_bottle(m):
    p = V(.110, .110, .150)
    m.box((.080, .100, .030), 'd8403a', 'Plastic', pos=p, rot=(-10, 25, 0), bevel=.012, seg=2,
          colorfn=lambda c, b: mixc(col('d8403a'), (0, 0, 0), .15) if int(c.y * 160) % 3 == 0 else col('d8403a'))
    # knitted cover on the lower half with a heart
    m.box((.088, .060, .038), 'f4e9d2', KNIT, pos=p + V(0, -.024, 0), rot=(-10, 25, 0), bevel=.012, seg=2, uvs=12)
    q = p + V(0, .068, -.010)
    m.cyl(.014, .026, 'd8403a', 'Plastic', pos=q, rot=(-10, 25, 0), seg=12)
    m.cyl(.017, .016, 'f4f0e6', 'Plastic', pos=q + V(0, .018, -.003), rot=(-10, 25, 0), seg=12, bevel=.003)
    heart = [(math.sin(t) ** 3 * .016, (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 16 * .016) for t in [i / 16 * math.tau for i in range(16)]]
    m.prism(heart, .006, 'e05a7a', 'Cloth', pos=p + V(.008, -.022, .022), rot=(-10, 25 + 180, 0))
    # fluffy earmuffs
    for s in (-1, 1):
        m.ball(.030, 'f7b6c8', 'Cloth', pos=V(s * .118, .228, .085), scale=(.6, 1, 1))
    m.tube([V(-.110, .250, .080), V(-.070, .330, .078), V(0, .352, .078), V(.070, .330, .078), V(.110, .250, .080)], .006, 'c9ccd2', 'Metal', curve=3)


def dressing_gown(m):
    gown = '2f8a8a'
    front_wrap(m, gown, .040, .180, arc=200, colorfn=lambda c, b: mixc(col(gown), (1, 1, 1), .08) if noise.noise(Vector((c.x * 90, c.y * 90, c.z * 90))) > .3 else col(gown))
    # thick shawl collar, belt tied in a bow
    m.torus(.108, .022, 'f4e9d2', 'Cloth', pos=V(0, .160, .045), rot=(12, 0, 0), rs=8, scale=(1.12, .9, 1.06))
    m.torus(.150, .010, gown, 'Cloth', pos=V(0, .085, -.004), rs=6, scale=(1.04, 1, 1.12))
    b = V(.030, .085, .168)
    for s in (-1, 1):
        m.ball(.014, gown, 'Cloth', pos=b + V(s * .016, 0, 0), scale=(1.3, .7, .5))
        m.tube([b, b + V(s * .010, -.030, .006), b + V(s * .016, -.060, .004)], .006, gown, 'Cloth', flat=.4, curve=2)
    # bunny slippers on the front feet
    for s in (-1, 1):
        f = V(s * .070, .024, .118)
        m.ball(.040, 'fbe7ef', 'Cloth', pos=f, scale=(1, .72, 1.40))
        for e in (-1, 1):
            m.ball(.008, 'fbe7ef', 'Cloth', pos=f + V(e * .014, .044, .040), scale=(1.1, 3.2, .6), rot=(-20, 0, e * 14))
        m.ball(.005, '1c1816', 'Plastic', pos=f + V(-.012, .020, .054))
        m.ball(.005, '1c1816', 'Plastic', pos=f + V(.012, .020, .054))
        m.ball(.006, 'f08aa8', 'Cloth', pos=f + V(0, .010, .058))


def yoga(m):
    headband(m, '3ac0b0', knot=False)
    # rolled mat tucked under the near arm, with a strap
    p = V(.140, .115, .030)
    m.cyl(.034, .200, 'a05ad8', 'Cloth', pos=p, rot=(90, 0, 0), seg=16, colorfn=lambda c, b: col('7a3ab0') if abs(c.x) + abs(c.z) < .01 else col('a05ad8'))
    for dz in (-.060, .060):
        m.torus(.037, .004, '3ac0b0', 'Cloth', pos=p + V(0, 0, dz), rot=(90, 0, 0), seg=16, rs=4)
    m.tube([p + V(0, .036, -.060), V(.090, .260, -.030), V(-.060, .200, .000), V(-.110, .120, .020)], .004, '3ac0b0', 'Cloth', curve=3, flat=.4)
    # sporty crop top
    front_wrap(m, '3ac0b0', .060, .120, arc=110, r=.152)


def stargazer(m):
    navy = '22305e'
    blanket(m, navy, 'Cloth', edge='f6d04a')
    for k, (deg, t, sz) in enumerate(((-70, .45, .016), (-25, .55, .013), (20, .40, .015), (65, .50, .017), (95, .40, .012), (-100, .45, .012))):
        a = math.radians(deg)
        r = .104 + t * .046 + .006
        p = V(math.sin(a) * r * 1.10, .240 - t * .125 - abs(math.sin(a)) * .030, -.020 - math.cos(a) * r)
        m.prism(star_outline(sz), .004, 'f6d04a', 'Plastic', pos=p, rot=(0, 180 - deg, k * 17))
    # brass telescope pointed up at the stars
    a, b = V(.110, .110, .160), V(.175, .235, .225)
    m.beam(a, b, .017, navy, 'Plastic', r2=.024, seg=12)
    for t in (.3, .7):
        m.beam(a + (b - a) * t, a + (b - a) * (t + .06), .021 + t * .006, 'e8b33a', 'Metal', seg=12)
    m.beam(b, b + (b - a).normalized() * .026, .030, 'e8b33a', 'Metal', seg=12)
    m.beam(a - (b - a).normalized() * .020, a, .010, 'e8b33a', 'Metal', seg=10)
    # crescent-moon brooch on the blanket edge
    m.prism([(math.cos(t) * .018, math.sin(t) * .018) for t in [i / 10 * math.pi + math.pi / 2 for i in range(11)]]
            + [(math.cos(t) * .012 + .006, math.sin(t) * .014) for t in [math.pi * 1.5 - i / 10 * math.pi for i in range(11)]],
            .005, 'f6d04a', 'Metal', pos=(-.090, .190, .095), rot=(0, 220, 0))


def jigsaw_outline(s=.070, k=.016, sides=(1, 1, -1, -1)):
    """A jigsaw piece in XY: square of size s, each side a knob (1), notch (-1) or flat (0)."""
    h = s / 2
    corners = [V(-h, -h, 0), V(h, -h, 0), V(h, h, 0), V(-h, h, 0)]
    out = []
    t0 = math.degrees(math.asin(.7))
    for i in range(4):
        A, B = corners[i], corners[(i + 1) % 4]
        u = (B - A).normalized()
        n = V(u.y, -u.x, 0)
        out.append((A.x, A.y))
        if sides[i]:
            d = sides[i]
            M = (A + B) / 2
            C = M + n * (.7 * k * d)
            for j in range(9):
                th = math.radians(180 + t0 - j / 8 * (180 + 2 * t0))
                p = C + u * (math.cos(th) * k) + n * (math.sin(th) * k * d)
                out.append((p.x, p.y))
    return out


def puzzle(m):
    m.prism(jigsaw_outline(.080, .018), .014, '3a8fe0', 'Paint', pos=(.120, .115, .150), rot=(0, 205, 8), bevel=.003)
    m.prism(jigsaw_outline(.060, .014, (1, -1, 1, 0)), .012, 'f6c632', 'Paint', pos=CROWN + V(.010, .028, .000), rot=(-70, 20, 15), bevel=.003)
    m.prism(jigsaw_outline(.055, .013, (-1, 1, 0, 1)), .010, 'e0443a', 'Paint', pos=(.150, .060, .090), rot=(0, 250, -15), bevel=.002)


def fireside(m):
    blanket(m, 'd8503e', KNIT, edge='f4e9d2')
    # toasting fork with a golden marshmallow
    a, b = V(.110, .070, .150), V(.215, .230, .250)
    m.beam(a, b, .005, 'c9ccd2', 'Metal', seg=8)
    m.beam(a, a + (a - b).normalized() * .040, .009, '8a5a32', 'Wood', seg=8)
    m.cyl(.022, .032, 'f6e6c8', 'Cloth', pos=b, rot=(0, 0, -33), seg=12, bevel=.007,
          colorfn=lambda c, k: col('c88a3a') if c.y > .006 else col('f6e6c8'))
    m.cyl(.022, .030, 'fbd0dc', 'Cloth', pos=b + (a - b).normalized() * .040, rot=(0, 0, -33), seg=12, bevel=.007)


TYPES = [
    T('Sleepyhead', 'ginger', sleepy),
    T('Pyjama Coo', 'dun', pyjamas),
    T('Bookworm', 'brindle', bookworm),
    T('Knitter', 'silver', knitter),
    T('Tea Drinker', 'red', tea_drinker),
    T('Bubble Bath', 'ginger', bubble_bath),
    T('Hot Water Bottle', 'white', hot_water_bottle),
    T('Dressing Gown', 'black', dressing_gown),
    T('Yoga Coo', 'dun', yoga),
    T('Stargazer', 'white', stargazer, price=2),
    T('Puzzler', 'black', puzzle),
    T('Fireside Snuggler', 'brindle', fireside, price=2),
]
