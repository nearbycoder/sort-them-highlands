from wardrobe import *
from catalogue import T

CATEGORY = 'Jobs'
NAVY, HIVIS, HIORANGE, REFL = '1d2f52', 'd8f03a', 'f2823a', 'e6e8ec'


# ---- work-wear pieces ------------------------------------------------------------------------------
def coat_white(m, pocket_pens=True):
    front_wrap(m, 'f6f6f4', .060, .178, arc=190, lapels='f6f6f4', buttons_='c9ccd2')
    if pocket_pens:
        for i, c in enumerate(('3a8fd6', 'e8402e')):
            m.beam(V(.060 + i * .010, .118, .160), V(.060 + i * .010, .148, .156), .0035, c, 'Plastic', seg=6)


def stethoscope(m):
    m.tube([V(-.050, .148, .130), V(-.060, .110, .150), V(-.030, .085, .165), V(0, .080, .168)], .007, '3a6ad6', 'Plastic', curve=3, seg=6)
    m.tube([V(.050, .148, .130), V(.055, .120, .152)], .007, '3a6ad6', 'Plastic', seg=6)
    m.torus(.108, .007, '3a6ad6', 'Plastic', pos=V(0, .152, .050), rs=6, seg=20, scale=(1.08, 1, 1.05), arc=.5, rot=(0, 180, 0))
    m.cyl(.020, .010, SILVER, 'Metal', pos=V(0, .078, .174), rot=(90, 0, 0), seg=12)


def hivis_vest(m, color=HIVIS):
    a, s = col(color), col(REFL)
    front_wrap(m, color, .062, .176, arc=190, colorfn=lambda q, _: s if abs(q.y - .090) < .010 or abs(q.y - .140) < .008 else a)


def puppy(m, pos, coat_='f2e2c0', patch='a8703a', k=1.0):
    p = V(pos)
    m = _Scaled(m, p, k)
    m.ball(.032, coat_, 'Cloth', pos=p, scale=(1, .9, 1.15))
    h = p + V(0, .040, .020)
    m.ball(.028, coat_, 'Cloth', pos=h)
    m.ball(.014, coat_, 'Cloth', pos=h + V(0, -.008, .024), scale=(1.1, .8, 1))
    m.ball(.006, BLACK, 'Plastic', pos=h + V(0, -.002, .038))
    for s in (-1, 1):
        m.ball(.016, patch, 'Cloth', pos=h + V(s * .028, -.006, -.002), scale=(.5, 1.3, .8), rot=(0, 0, s * 20))
        m.ball(.005, BLACK, 'Plastic', pos=h + V(s * .012, .008, .024))
    m.cyl(.010, .020, WHITE, 'Cloth', pos=p + V(.018, -.020, .030), seg=8)
    m.tube([p + V(0, .010, -.034), p + V(0, .030, -.046)], [.006, .004], patch, 'Cloth', seg=6)


class _Scaled:
    """Wraps a Model so a little prop can be drawn at any size around a pivot (positions and sizes scaled by k)."""
    def __init__(self, m, pivot, k):
        self.m, self.p, self.k = m, V(pivot), k

    def _q(self, pos):
        return self.p + (V(pos) - self.p) * self.k

    def ball(self, r, c, mat, pos=(0, 0, 0), **kw):
        return self.m.ball(r * self.k, c, mat, pos=self._q(pos), **kw)

    def cyl(self, r, h, c, mat, pos=(0, 0, 0), **kw):
        return self.m.cyl(r * self.k, h * self.k, c, mat, pos=self._q(pos), **kw)

    def tube(self, pts, r, c, mat, **kw):
        r = [x * self.k for x in r] if isinstance(r, (list, tuple)) else r * self.k
        return self.m.tube([self._q(q) for q in pts], r, c, mat, **kw)


# ---- types -----------------------------------------------------------------------------------------
def doctor(m):
    coat_white(m)
    stethoscope(m)
    # head mirror on a band
    m.torus(.092, .007, '2b2b33', 'Cloth', pos=V(0, .284, .095), rot=(-18, 0, 0), rs=6, seg=20, scale=(1.08, 1, 1.02))
    q = V(-.010, .312, .180)
    m.cyl(.040, .008, 'eef2f6', 'Metal', pos=q, rot=(66, 0, 0), seg=16, bevel=.002)
    m.torus(.040, .005, '8a8f99', 'Metal', pos=q, rot=(66, 0, 0), rs=6, seg=16)
    m.cyl(.007, .010, '2b2b33', 'Plastic', pos=q + V(0, .004, .004), rot=(66, 0, 0), seg=8)
    # doctor's bag on the floor
    b = V(-.165, .050, .140)
    m.box((.120, .090, .075), '2b201a', 'Plastic', pos=b + V(0, .010, 0), rot=(0, 25, 0), bevel=.018, seg=2, taper=(.85, .9))
    m.torus(.024, .006, '2b201a', 'Plastic', pos=b + V(0, .060, 0), rot=(90, 25, 0), arc=.5, rs=6, seg=10)
    m.box((.040, .014, .078), GOLD, 'Metal', pos=b + V(0, .050, 0), rot=(0, 25, 0), bevel=.003)


def nurse(m):
    # folded nurse's cap with a heart, blue tunic, fob watch
    p = CROWN + V(0, .004, .010)
    m.box((.150, .056, .080), WHITE, 'Cloth', pos=p + V(0, .022, 0), rot=(-20, 0, 0), bevel=.012, taper=(.85, .5), seg=2)
    m.box((.164, .020, .086), WHITE, 'Cloth', pos=p + V(0, -.002, .008), rot=(-20, 0, 0), bevel=.006)
    heart = [(0, -.014), (.012, -.002), (.014, .008), (.008, .014), (0, .009), (-.008, .014), (-.014, .008), (-.012, -.002)]
    m.prism([(x * 1.5, y * 1.5) for x, y in heart], .006, 'e84a6a', 'Plastic', pos=p + V(0, .030, .048), rot=(-20, 0, 0), bevel=.0015)
    front_wrap(m, '5a9ad6', .060, .176, arc=180, colorfn=lambda q, _: col(WHITE) if q.y > .166 else col('5a9ad6'))
    w = V(-.060, .140, .152)
    m.cyl(.016, .006, SILVER, 'Metal', pos=w, rot=(90, 0, 0), seg=16, bevel=.002)
    m.cyl(.013, .002, WHITE, 'Paint', pos=w + V(0, 0, .004), rot=(90, 0, 0), seg=16)
    m.box((.004, .022, .003), SILVER, 'Metal', pos=w + V(0, .018, 0), bevel=0)


def firefighter(m):
    RED = 'd8302a'
    p = CROWN + V(0, -.016, -.004)
    m.lathe([(0, .072), (.044, .066), (.068, .044), (.076, .014), (.078, -.004), (0, -.004)], RED, 'Plastic', pos=p, rot=(-8, 0, 0), seg=20)
    m.lathe([(.070, 0), (.100, -.010), (.120, -.026), (.112, -.026), (.070, -.012)], RED, 'Plastic', pos=p + V(0, -.004, -.020), rot=(-14, 0, 0), scale=(.95, 1, 1.15), seg=20)
    m.box((.012, .022, .120), RED, 'Plastic', pos=p + V(0, .066, -.006), rot=(-8, 0, 0), bevel=.005)
    sh = p + V(0, .050, .072)
    m.prism([(0, .034), (.026, .022), (.022, -.016), (0, -.030), (-.022, -.016), (-.026, .022)], .008, GOLD, 'Metal', pos=sh, rot=(-18, 0, 0), bevel=.003)
    m.prism(star_outline(.012, n=6, inner=.55), .004, RED, 'Plastic', pos=sh + V(0, .002, .006), rot=(-18, 0, 0))
    a, s, y = col('2b2b33'), col(REFL), col(HIVIS)
    front_wrap(m, '2b2b33', .060, .178, arc=190, buttons_=None,
               colorfn=lambda q, _: s if abs(q.y - .085) < .006 else y if abs(q.y - .085) < .016 else s if abs(q.y - .140) < .006 else y if abs(q.y - .140) < .015 else a)
    # hose and brass nozzle
    m.tube([V(.140, .030, .050), V(.170, .060, .140), V(.130, .120, .200), V(.080, .160, .230)], .016, 'c8a050', 'Cloth', curve=3, seg=10)
    m.cyl(.018, .040, BRASS_, 'Metal', pos=V(.068, .168, .238), rot=(60, 0, 30), r2=.010, seg=12)


BRASS_ = 'e8b33a'


def police(m):
    """Tall custodian helmet with a star badge, smart tunic, whistle chain."""
    p = CROWN + V(0, -.018, -.006)
    m.lathe([(0, .150), (.020, .148), (.034, .134), (.054, .098), (.068, .050), (.076, .012), (.082, 0), (0, 0)], NAVY, 'Cloth', pos=p, rot=(-8, 0, 0), seg=20)
    m.cyl(.018, .016, SILVER, 'Metal', pos=p + V(0, .156, -.022), rot=(-8, 0, 0), r2=.012, seg=12)
    m.ball(.010, SILVER, 'Metal', pos=p + V(0, .166, -.024))
    m.torus(.080, .008, NAVY, 'Cloth', pos=p + V(0, .004, 0), rot=(-8, 0, 0), rs=6, seg=20)
    m.cyl(.076, .010, '24201e', 'Plastic', pos=p + V(0, .006, 0), rot=(-8, 0, 0), seg=20)
    m.prism(star_outline(.026, n=8, inner=.72), .006, SILVER, 'Metal', pos=p + V(0, .060, .066), rot=(-16, 0, 0), bevel=.002)
    m.cyl(.011, .004, NAVY, 'Plastic', pos=p + V(0, .061, .070), rot=(90 - 16, 0, 0), seg=12)
    front_wrap(m, NAVY, .060, .178, arc=190, lapels=NAVY, buttons_=SILVER)
    m.tube([V(-.060, .150, .136), V(-.050, .120, .158), V(-.020, .110, .162)], .0025, SILVER, 'Metal', curve=2, seg=6)
    m.box((.018, .010, .010), SILVER, 'Metal', pos=V(-.014, .110, .164), bevel=.003)
    # chequered band at the neck
    w, b = col(WHITE), col('24201e')
    m.torus(.106, .012, WHITE, 'Cloth', pos=V(0, .162, .045), rs=6, seg=28, scale=(1.08, .7, 1.05),
            colorfn=lambda q, _: w if (math.floor(math.atan2(q.x, q.z - .045) * 8) + math.floor(q.y * 160)) % 2 else b)


def postie(m):
    RED = 'd8302a'
    cap(m, NAVY, NAVY, flat=False, button=False)
    m.box((.036, .014, .006), RED, 'Plastic', pos=CROWN + V(0, .028, .064), rot=(-30, 0, 0), bevel=.002)
    # big red bag on the hip with letters peeking out, strap across the chest
    sash(m, RED)
    b = V(.150, .085, .060)
    m.box((.060, .110, .120), RED, 'Cloth', pos=b, rot=(0, 0, 4), bevel=.016, seg=2)
    m.box((.064, .046, .124), 'b82420', 'Cloth', pos=b + V(.002, .036, 0), rot=(0, 0, 4), bevel=.012, seg=2)
    for i, (z, c) in enumerate(((-.030, WHITE), (.000, 'f2e6c4'), (.030, 'cfe4f6'))):
        m.box((.006, .060, .040), c, 'Paint', pos=b + V(-.016, .068 + i * .004, z), rot=(0, 0, 4 - i * 6), bevel=.001)
    # a letter held out
    lt = V(-.120, .170, .190)
    m.box((.070, .048, .004), WHITE, 'Paint', pos=lt, rot=(-10, 20, 12), bevel=.001)
    m.box((.014, .016, .002), RED, 'Paint', pos=lt + V(.022, .012, .003), rot=(-10, 20, 12), bevel=0)
    front_wrap(m, '8ab0d8', .060, .174, arc=170)


def farmer(m):
    wide_hat(m, 'e8cc80', 'c23a3a', brim=.125, curl=.010, h=.050, dent=False)
    DEN = '3f6fa8'
    front_wrap(m, DEN, .040, .150, arc=150, buttons_=None)
    for s in (-1, 1):
        m.tube([V(s * .050, .150, .155), V(s * .065, .195, .110), V(s * .070, .215, .040)], .008, DEN, 'Cloth', curve=2, seg=6, flat=.4)
        m.cyl(.008, .004, GOLD, 'Metal', pos=V(s * .050, .148, .160), rot=(90, 0, 0), seg=8)
    m.box((.050, .035, .004), '355e92', 'Cloth', pos=V(0, .118, .168), bevel=.002)
    # pitchfork
    a, b = V(-.140, .000, .170), V(-.170, .400, .110)
    m.beam(a, b, .007, 'b08a5a', 'Wood', seg=8)
    d = (b - a).normalized()
    m.beam(b - V(.035, 0, 0), b + V(.035, 0, 0), .005, '8a8f99', 'Metal', seg=6)
    for x in (-.033, 0, .033):
        m.beam(b + V(x, 0, 0), b + V(x, .080, -.012), .004, '8a8f99', 'Metal', r2=.002, seg=6)
    m.tube([V(.035, .182, .205), V(.050, .170, .215), V(.065, .174, .206)], .003, 'e8cc80', 'Plastic', curve=2, seg=4)


def builder(m):
    hard_hat(m, 'f2c22e')
    a, s = col(HIORANGE), col(REFL)
    front_wrap(m, HIORANGE, .062, .176, arc=190, colorfn=lambda q, _: s if abs(q.y - .090) < .010 or abs(q.y - .140) < .008 else a)
    # big spanner held up
    h = V(.140, .100, .160)
    t = h + V(.020, .200, .010)
    m.beam(h, t, .010, '8a8f99', 'Metal', seg=8, square=True)
    m.torus(.022, .010, '8a8f99', 'Metal', pos=t + V(0, .012, 0), rot=(90, 0, 0), arc=.75, seg=12, rs=6)
    m.torus(.014, .007, '8a8f99', 'Metal', pos=h + V(0, -.012, 0), rot=(90, 0, 0), seg=12, rs=6)
    # pencil behind the ear
    m.beam(V(-.120, .232, .070), V(-.120, .250, .140), .004, 'f2c22e', 'Paint', seg=6)


def vet(m):
    SC = '4fa88a'
    front_wrap(m, SC, .060, .176, arc=190, colorfn=lambda q, _: col('3d8a70') if abs(q.x) < .006 else col(SC))
    p = CROWN + V(0, -.014, -.006)
    m.ball(.080, SC, 'Cloth', pos=p, scale=(1.08, .62, 1.08), rot=(-12, 0, 0), colorfn=None)
    m.torus(.080, .008, SC, 'Cloth', pos=p + V(0, -.010, .004), rot=(-12, 0, 0), rs=6, seg=20)
    puppy(m, V(-.070, .110, .215), k=1.5)
    heart = [(0, -.012), (.010, -.002), (.012, .007), (.007, .012), (0, .008), (-.007, .012), (-.012, .007), (-.010, -.002)]
    m.prism(heart, .004, 'e84a6a', 'Plastic', pos=V(.070, .150, .150), rot=(0, 25, 0), bevel=.001)


def teacher(m):
    # mortarboard with tassel, specs, and a wee blackboard
    p = CROWN + V(0, .006, -.006)
    m.cyl(.058, .040, '24201e', 'Cloth', pos=p, rot=(-8, 0, 0), seg=16)
    m.box((.180, .010, .180), '24201e', 'Cloth', pos=p + V(0, .024, 0), rot=(-8, 45, 0), bevel=.003)
    m.cyl(.009, .006, 'c23a3a', 'Cloth', pos=p + V(0, .032, -.001), seg=8)
    m.tube([p + V(0, .032, 0), p + V(.050, .030, .040), p + V(.082, .010, .060), p + V(.086, -.030, .062)], .003, 'c23a3a', 'Cloth', curve=2, seg=4)
    m.cyl(.008, .026, 'c23a3a', 'Cloth', pos=p + V(.086, -.040, .062), r2=.004, seg=8)
    glasses(m, '7a4a2a', lens=None, style='round')
    b = V(-.110, .120, .190)
    m.box((.120, .090, .010), '7a4a2a', 'Wood', pos=b, rot=(0, 20, 0), bevel=.003)
    m.box((.108, .078, .004), '2f4a3a', 'Paint', pos=b + V(.002, 0, .005), rot=(0, 20, 0), bevel=0)
    m.text('ABC', .028, 'f4f0e6', pos=b + V(.003, .004, .008), rot=(0, 180 + 20, 0), depth=.002)
    front_wrap(m, 'c88a3a', .060, .174, arc=170, colorfn=lambda q, _: col('a86a2a') if math.sin(q.x * 180) * math.sin(q.y * 180) > .4 else col('c88a3a'))
    m.ball(.020, 'd8302a', 'Plastic', pos=V(.085, .110, .150))
    m.beam(V(.085, .128, .150), V(.087, .140, .148), .002, '6b4a2a', 'Wood', seg=4)


def scientist(m):
    # big goggles, lab coat and a bubbling flask
    for e in (EYEL, EYER):
        m.cyl(.028, .016, '3a8fd6', 'Plastic', pos=e + V(0, .006, .018), rot=(90, 0, 0), seg=16)
        m.cyl(.022, .004, 'b8f0e0', 'Glass', pos=e + V(0, .006, .027), rot=(90, 0, 0), seg=16)
    m.torus(.108, .006, '3a8fd6', 'Plastic', pos=V(0, .226, .090), rot=(-4, 0, 0), rs=6, seg=20, scale=(1.05, 1, 1.04))
    coat_white(m, pocket_pens=True)
    f = V(-.110, .140, .190)
    m.lathe([(0, -.040), (.034, -.040), (.040, -.030), (.034, -.006), (.012, .020), (.012, .050), (.016, .054), (0, .054)], 'dff4f8', 'Glass', pos=f, seg=16)
    m.lathe([(0, -.036), (.032, -.036), (.036, -.028), (.029, -.010), (0, -.010)], '6af27a', 'Emit', pos=f + V(0, .002, 0), seg=16)
    for i, (x, y, r) in enumerate(((0, .070, .012), (.012, .094, .009), (-.006, .114, .007))):
        m.ball(r, '9effa8', 'Emit', pos=f + V(x, y, 0))
    # frizzy experiment hair poking from the top
    for i in range(5):
        a = (i - 2) / 2
        m.tube([CROWN + V(a * .040, -.004, -.010), CROWN + V(a * .060, .040, -.010 + a * .004), CROWN + V(a * .085, .060, -.020)], [.014, .010, .003], 'e8e4dc', 'Fur', curve=2, seg=6)


def pilot(m):
    """Old-time aviator: leather helmet with ear flaps, goggles up on the brow, long white scarf."""
    LE = '7a4a2a'
    p = V(0, .232, .088)
    m.ball(.112, LE, 'Cloth', pos=p + V(0, .020, -.010), scale=(1.06, .90, 1.0))
    for s in (-1, 1):
        m.ball(.040, LE, 'Cloth', pos=V(s * .102, .200, .110), scale=(.45, 1.15, .85))
        m.beam(V(s * .100, .170, .120), V(s * .060, .140, .150), .004, LE, 'Cloth', seg=6)
    m.torus(.106, .010, '5a3420', 'Cloth', pos=p + V(0, .010, .020), rot=(-30, 0, 0), rs=6, seg=24, scale=(1.08, 1, 1.0))
    for s in (-1, 1):
        g = V(s * .040, .304, .168)
        m.cyl(.032, .020, BRASS_, 'Metal', pos=g, rot=(90 - 40, 0, 0), seg=16)
        m.cyl(.026, .006, 'b8e0f0', 'Glass', pos=g + V(0, .008, .008), rot=(90 - 40, 0, 0), seg=16)
    m.box((.020, .008, .010), '5a3420', 'Cloth', pos=V(0, .300, .176), rot=(-40, 0, 0), bevel=.003)
    scarf(m, 'f6f2ea', tail=False)
    m.tube([V(-.070, .150, .120), V(-.140, .150, .060), V(-.190, .170, -.020), V(-.230, .150, -.090)], [.020, .020, .018, .012], 'f6f2ea', 'Cloth', flat=.3, curve=3, seg=8)
    front_wrap(m, LE, .060, .170, arc=170, lapels='e8dcc8')


def chef(m):
    p = CROWN + V(0, -.002, -.006)
    m.lathe([(0, .004), (.060, .004), (.062, .040), (.072, .052), (.086, .074), (.088, .096), (.078, .116), (.050, .128), (0, .126)],
            WHITE, 'Cloth', pos=p, rot=(-8, 0, 0), seg=20, colorfn=lambda q, _: col('e6e4de') if math.sin(math.atan2(q.x, q.z - p.z) * 8) > .75 else col(WHITE))
    m.cyl(.063, .026, 'f0eee8', 'Cloth', pos=p + V(0, .016, 0), rot=(-8, 0, 0), seg=16)
    front_wrap(m, 'f6f6f4', .060, .176, arc=190)
    for s in (-1, 1):
        for i in range(3):
            m.cyl(.007, .006, '2b2b33', 'Plastic', pos=V(s * .035, .085 + i * .028, .165 - abs(.11 - (.085 + i * .028)) * .2), rot=(90, 0, 0), seg=8)
    scarf(m, 'd8302a', tail=False, y=.158)
    m.poly([V(-.030, .160, .155), V(.030, .160, .155), V(0, .120, .172)], [(0, 1, 2)], 'd8302a', 'Cloth', smooth=False)
    # wooden spoon and whisk
    w = V(-.130, .120, .180)
    m.beam(w, w + V(-.010, .090, 0), .006, 'b08a5a', 'Wood', seg=8)
    for i in range(4):
        m.torus(.022, .0018, SILVER, 'Metal', pos=w + V(-.016, .120, 0), rot=(0, i * 45, 90), seg=12, rs=4, scale=(1, 1.6, 1))


TYPES = [
    T('Doctor', 'brindle', doctor),
    T('Nurse', 'ginger', nurse),
    T('Firefighter', 'black', firefighter, price=2),
    T('Police', 'white', police),
    T('Postie', 'dun', postie),
    T('Farmer', 'red', farmer),
    T('Builder', 'silver', builder),
    T('Vet', 'black', vet),
    T('Teacher', 'red', teacher),
    T('Scientist', 'silver', scientist),
    T('Pilot', 'dun', pilot, price=2),
    T('Chef', 'ginger', chef),
]
