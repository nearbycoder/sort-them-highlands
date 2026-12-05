"""Costume pieces for wee coos. Every function takes the coo Model first and adds parts to it.

All positions are Unity space (x right, y up, z = the way the coo faces), metres, matching coo.py.
Useful landmarks on a standard coo (head_scale 1):
    crown of head  (0, .322, .095)   hats sit here; the horns leave the head at x = +-.07, y = .26
    forehead       (0, .275, .170)   eyes (+-.037, .216, .188)   muzzle tip (0, .168, .238)
    neck/scarf     y = .150, ring radius ~ .105 round (0, .150, .045)
    body           centre (0, .118, -.018), half-size (.125, .100, .123); belly front z ~ .14
    back           (0, .190, -.120)      sides x = +-.13     ground y = 0
Materials: 'Paint' (matte), 'Cloth', 'Metal' (shiny), 'Plastic' (glossy), 'Glass', 'Emit' (glows), 'Wood', 'Fur', 'Skin'.
Colours are hex strings or (r, g, b) 0..1.
"""
import math, random
from kit import *
from mathutils import Vector
from mathutils.bvhtree import BVHTree

CROWN = Vector((0, .322, .095))
NECK = Vector((0, .150, .045))
EYEL, EYER = Vector((-.037, .216, .188)), Vector((.037, .216, .188))
MUZZLE = Vector((0, .168, .238))
BACK = Vector((0, .190, -.120))
CHEST = Vector((0, .120, .135))
GOLD, SILVER, BLACK, WHITE, CREAM = 'e8b33a', 'c9ccd2', '24201e', 'f6f2ea', 'f4e9d2'


def V(*a):
    return Vector(a if len(a) == 3 else a[0])


# ---- patterns -------------------------------------------------------------------------------------
# Real tartan is a texture: use mat=TARTAN_RED / TARTAN_GREEN / TARTAN_PURPLE or KNIT with a white colour and uvs=12.
TARTAN_RED, TARTAN_GREEN, TARTAN_PURPLE, KNIT = 'TartanRed', 'TartanGreen', 'TartanPurple', 'Knit'


def tartan_parts(mat):
    return dict(mat=mat, uvs=12)


def tartan(base='b23a3a', stripe1='2b4a2a', stripe2='1d2a4a', line='e8c34a', scale=1.0):
    """A colorfn painting a tartan check in world x/y (works on anything roughly facing forwards or sideways)."""
    b, s1, s2, ln = col(base), col(stripe1), col(stripe2), col(line)

    def fn(c, _):
        u, v = (c.x + c.z * .7) * 60 / scale, c.y * 60 / scale
        def band(t):
            t = t % 4.0
            return 1 if t < 1.2 else 2 if 2.0 < t < 2.5 else 3 if 3.3 < t < 3.45 else 0
        a, d = band(u), band(v)
        k = b
        for q in (a, d):
            if q == 1: k = mixc(k, s1, .55)
            elif q == 2: k = mixc(k, s2, .6)
            elif q == 3: k = mixc(k, ln, .7)
        return k
    return fn


def stripes(c1, c2, axis='y', freq=40, phase=0.0):
    a, b = col(c1), col(c2)
    i = 'xyz'.index(axis)
    return lambda c, _: a if math.sin(c[i] * freq + phase) > 0 else b


def spots(base, spot, freq=45, size=.45):
    a, b = col(base), col(spot)
    return lambda c, _: b if noise.noise(Vector((c.x * freq, c.y * freq, c.z * freq))) > size else a


# ---- hats -----------------------------------------------------------------------------------------
def tam(m, color='2f5e86', band='b23a3a', pompom='b23a3a', tilt=-14, pos=CROWN, size=1.0, check=None, mat='Cloth'):
    """Scottish bonnet: a floppy disc with a toorie pompom on top and a dicing band."""
    p = V(pos)
    k = size
    m.lathe([(0, .042 * k), (.05 * k, .040 * k), (.085 * k, .028 * k), (.092 * k, .016 * k), (.08 * k, .006 * k), (.05 * k, .004 * k), (0, .004 * k)],
            'ffffff' if mat != 'Cloth' else color, mat, pos=p, rot=(tilt, 0, 8), colorfn=check, uvs=12)
    m.cyl(.058 * k, .016 * k, band, 'Cloth', pos=p + V(0, -.002, 0), rot=(tilt, 0, 8), colorfn=stripes('f4f0e6', band, 'x', 220) if check is None else None)
    m.ball(.022 * k, pompom, 'Cloth', pos=p + V(.010 * k, .046 * k, -.010 * k))


def top_hat(m, color=BLACK, band='b23a3a', h=.11, pos=CROWN, tilt=-6, brim=.085, crown=.052):
    p = V(pos)
    m.cyl(brim, .008, color, 'Cloth', pos=p, rot=(tilt, 0, 0), bevel=.003)
    m.cyl(crown, h, color, 'Cloth', pos=p + V(0, h / 2, -.004), r2=crown * 1.08, rot=(tilt, 0, 0), bevel=.004)
    m.cyl(crown * 1.02, .018, band, 'Cloth', pos=p + V(0, .016, -.001), rot=(tilt, 0, 0))


def cone_hat(m, color='6a3d9a', h=.16, r=.06, pos=CROWN, tilt=-10, brim=0.0, trim=None, star=None, bend=0.0):
    """Wizard / party / witch hat. bend flops the tip backwards."""
    p = V(pos)
    pts = [p + V(0, h * t, -bend * t * t * h) for t in (0, .35, .7, 1.0)]
    m.tube(pts, [r, r * .62, r * .3, .004], color, 'Cloth', seg=16, curve=3)
    if brim: m.cyl(brim, .008, color, 'Cloth', pos=p + V(0, .002, 0), rot=(tilt, 0, 0), bevel=.003)
    if trim: m.torus(r * .98, .008, trim, 'Cloth', pos=p + V(0, .006, 0), rs=8)
    if star: m.prism(star_outline(.018), .006, star, 'Plastic', pos=p + V(0, h * .45, r * .55), rot=(-12, 0, 0))


def star_outline(r, n=5, inner=.45):
    return [(math.sin(i * math.pi / n) * (r if i % 2 == 0 else r * inner), math.cos(i * math.pi / n) * (r if i % 2 == 0 else r * inner)) for i in range(2 * n)]


def cap(m, color='7a6a55', peak=None, pos=CROWN, tilt=-8, check=None, button=True, flat=True):
    """Flat cap (tweed) when flat, else a baseball cap."""
    p = V(pos) + V(0, -.004, 0)
    peak = peak or color
    if flat:
        m.ball(.072, color, 'Cloth', pos=p + V(0, .012, -.004), scale=(1.05, .36, 1.15), rot=(tilt, 0, 0), colorfn=check)
        m.ball(.052, peak, 'Cloth', pos=p + V(0, .004, .062), scale=(1.1, .18, .8), rot=(tilt - 6, 0, 0), colorfn=check)
    else:
        m.ball(.066, color, 'Cloth', pos=p + V(0, .006, -.004), scale=(1.05, .72, 1.08), rot=(tilt, 0, 0))
        m.ball(.058, peak, 'Cloth', pos=p + V(0, -.002, .070), scale=(.95, .12, .85), rot=(tilt - 4, 0, 0))
        if button: m.ball(.009, peak, 'Cloth', pos=p + V(0, .054, -.004))


def beret(m, color='24201e', pos=CROWN, tilt=-8, roll=14):
    p = V(pos)
    m.ball(.078, color, 'Cloth', pos=p + V(.012, .014, -.004), scale=(1.0, .32, 1.0), rot=(tilt, 0, roll))
    m.cyl(.006, .014, color, 'Cloth', pos=p + V(.016, .044, -.004))


def beanie(m, color='c84a3a', cuff=None, pompom=None, pos=CROWN):
    p = V(pos)
    m.ball(.070, color, 'Cloth', pos=p + V(0, -.004, -.008), scale=(1.06, .85, 1.08), rot=(-10, 0, 0), colorfn=stripes(color, mixc(col(color), (0, 0, 0), .12), 'x', 260))
    m.cyl(.074, .024, cuff or color, 'Cloth', pos=p + V(0, -.020, -.004), rot=(-10, 0, 0), bevel=.006)
    if pompom: m.ball(.024, pompom, 'Cloth', pos=p + V(0, .058, -.016))


def helmet(m, color=SILVER, pos=CROWN, mat='Metal', r=.078, visor=None, crest=None, spike=False, rim=None):
    p = V(pos) + V(0, -.020, -.004)
    m.lathe([(0, .074), (.04, .068), (.066, .046), (.078, .012), (.080, -.012), (.072, -.012), (0, -.012)], color, mat, pos=p, scale=(r / .078,) * 3, rot=(-8, 0, 0), curve=2)
    if rim: m.torus(.079 * r / .078, .007, rim, mat, pos=p + V(0, -.008, 0), rot=(-8, 0, 0), rs=8)
    if visor: m.ball(.070, visor, 'Glass', pos=p + V(0, -.004, .030), scale=(1.02, .55, .7), rot=(-8, 0, 0))
    if crest: m.box((.014, .060, .110), crest, 'Cloth', pos=p + V(0, .090, -.006), rot=(-8, 0, 0), bevel=.006)
    if spike: m.cyl(.010, .050, color, mat, pos=p + V(0, .095, -.010), r2=.001, rot=(-8, 0, 0))


def crown(m, color=GOLD, gem='c23a4a', pos=CROWN, r=.050, h=.042, points=6):
    p = V(pos) + V(0, -.004, 0)
    for i in range(points):
        a = i / points * math.tau
        q = p + V(math.sin(a) * r, h * .55, math.cos(a) * r)
        m.cyl(.010, h * .5, color, 'Metal', pos=q + V(0, h * .1, 0), r2=.002, seg=8)
        m.ball(.007, gem if i % 2 else 'ffffff', 'Glass', pos=q + V(0, h * .4, 0))
    m.cyl(r + .006, h * .5, color, 'Metal', pos=p + V(0, .006, 0), caps=False, bevel=0)
    m.torus(r + .006, .006, color, 'Metal', pos=p, rs=8)


def wide_hat(m, color='c9a46a', band='7a4a2a', pos=CROWN, brim=.13, crown_r=.058, h=.06, curl=.02, tilt=-6, dent=True):
    """Cowboy / sombrero / sun hat / ranger: a wide brim that can curl up at the sides."""
    p = V(pos) + V(0, -.006, 0)
    prof = [(0, .004), (brim * .45, .002), (brim * .8, .002 + curl * .2), (brim, curl), (brim * 1.02, curl + .004), (brim * .8, curl * .2 + .010), (brim * .45, .011), (0, .011)]
    m.lathe(prof, color, 'Cloth', pos=p, rot=(tilt, 0, 0), scale=(1, 1, .9))
    m.lathe([(crown_r, 0), (crown_r * .98, h * .7), (crown_r * .8, h), (0, h * (.8 if dent else 1.0))], color, 'Cloth', pos=p + V(0, .008, 0), rot=(tilt, 0, 0))
    m.cyl(crown_r * 1.01, .012, band, 'Cloth', pos=p + V(0, .016, 0), rot=(tilt, 0, 0))


def chef_hat(m, color=WHITE, pos=CROWN, h=.09):
    p = V(pos)
    m.cyl(.058, .03, color, 'Cloth', pos=p + V(0, .012, -.004), rot=(-8, 0, 0))
    for i in range(6):
        a = i / 6 * math.tau
        m.ball(.036, color, 'Cloth', pos=p + V(math.sin(a) * .036, h * .75, math.cos(a) * .036 - .006))
    m.ball(.040, color, 'Cloth', pos=p + V(0, h * .85, -.006))


def hard_hat(m, color='f2b632', pos=CROWN):
    p = V(pos) + V(0, -.012, 0)
    m.lathe([(0, .066), (.045, .060), (.068, .036), (.074, .006), (.066, .006), (0, .006)], color, 'Plastic', pos=p, rot=(-8, 0, 0), curve=2)
    m.ball(.070, color, 'Plastic', pos=p + V(0, .006, .030), scale=(1.1, .1, 1.05), rot=(-8, 0, 0))
    m.box((.014, .012, .118), color, 'Plastic', pos=p + V(0, .066, 0), rot=(-8, 0, 0), bevel=.005)


def headband(m, color='e04a4a', pos=None, knot=True):
    p = V(pos) if pos else V(0, .282, .095)
    m.torus(.090, .010, color, 'Cloth', pos=p, rot=(-18, 0, 0), rs=8, scale=(1.08, 1, 1.02))
    if knot:
        m.tube([p + V(0, .012, -.090), p + V(.020, -.010, -.125), p + V(.030, -.045, -.130)], .009, color, 'Cloth', curve=3, flat=.4)
        m.tube([p + V(0, .012, -.090), p + V(-.016, -.018, -.120), p + V(-.020, -.050, -.118)], .009, color, 'Cloth', curve=3, flat=.4)


def halo(m, color=GOLD, h=.06):
    m.torus(.050, .007, color, 'Emit', pos=CROWN + V(0, h, -.01), rs=8)


def ears(m, color, inner='f2b8c0', shape='round', pos=None, size=1.0, gap=.060):
    """Animal ears on top of the head: round (bear/panda/mouse), point (fox/cat), long (bunny), floppy (dog)."""
    base = V(pos) if pos else CROWN + V(0, -.004, -.004)
    for s in (-1, 1):
        p = base + V(s * gap, 0, 0)
        if shape == 'round':
            m.ball(.030 * size, color, 'Cloth', pos=p + V(0, .018, 0), scale=(1, 1, .5))
            m.ball(.018 * size, inner, 'Cloth', pos=p + V(0, .018, .010), scale=(1, 1, .3))
        elif shape == 'point':
            m.poly([p + V(-.024 * size, 0, 0), p + V(.024 * size, 0, 0), p + V(s * .006, .060 * size, -.004), p + V(0, 0, -.016)],
                   [(0, 1, 2), (1, 3, 2), (3, 0, 2), (0, 3, 1)], color, 'Cloth', recalc=True, smooth=False)
            m.poly([p + V(-.014 * size, .006, .004), p + V(.014 * size, .006, .004), p + V(s * .005, .044 * size, .002)], [(0, 1, 2)], inner, 'Cloth', smooth=False)
        elif shape == 'long':
            m.ball(.022 * size, color, 'Cloth', pos=p + V(s * .006, .060 * size, -.008), scale=(1, 3.0, .55), rot=(-8, 0, s * -8))
            m.ball(.014 * size, inner, 'Cloth', pos=p + V(s * .006, .060 * size, .002), scale=(1, 3.0, .3), rot=(-8, 0, s * -8))
        elif shape == 'floppy':
            m.ball(.026 * size, color, 'Cloth', pos=p + V(s * .040, -.040, .006), scale=(.6, 1.9, 1.0), rot=(0, 0, s * 22))


def hood(m, color, inner=None, face=None, ear=None, ear_inner=None):
    """Animal onesie hood: a shell over the head with a round face opening, plus ears. face colours the snout patch."""
    p = V(0, .225, .088)
    m.ball(.124, color, 'Cloth', pos=p, scale=(1.02, 1.0, .98))
    m.torus(.082, .016, inner or color, 'Cloth', pos=p + V(0, -.010, .088), rot=(90 - 8, 0, 0), rs=10, scale=(1.05, 1, 1.0))
    if ear: ears(m, color, ear_inner or (inner or color), ear, pos=p + V(0, .092, -.012), gap=.070)


# ---- face -----------------------------------------------------------------------------------------
def glasses(m, color=BLACK, lens='a9d8f0', style='round', r=.022, mat='Plastic'):
    for e in (EYEL, EYER):
        c = e + V(0, .002, .022)
        if style == 'round':
            m.torus(r, .0035, color, mat, pos=c, rot=(90, 0, 0), rs=6)
        else:
            m.box((r * 2.3, r * 1.6, .005), color, mat, pos=c, bevel=.002)
        if lens: m.cyl(r * .92, .002, lens, 'Glass', pos=c + V(0, 0, -.001), rot=(90, 0, 0))
    m.tube([EYEL + V(r, .004, .024), V(0, .222, .214), EYER + V(-r, .004, .024)], .003, color, mat, curve=3)
    for s, e in ((-1, EYEL), (1, EYER)):
        m.tube([e + V(s * r, .004, .022), e + V(s * (r + .03), .010, -.020)], .003, color, mat)


def sunglasses(m, color=BLACK, lens='1c1c24'):
    for e in (EYEL, EYER):
        m.ball(.026, lens, 'Glass', pos=e + V(0, .002, .022), scale=(1.15, .8, .3))
    m.box((.10, .008, .01), color, 'Plastic', pos=V(0, .232, .214), bevel=.003)


def monocle(m, color=GOLD):
    c = EYER + V(0, .002, .024)
    m.torus(.022, .003, color, 'Metal', pos=c, rot=(90, 0, 0), rs=6)
    m.cyl(.021, .002, 'cfe8f4', 'Glass', pos=c, rot=(90, 0, 0))
    m.tube([c + V(.010, -.020, 0), c + V(.030, -.070, -.020), c + V(.020, -.090, -.030)], .0015, color, 'Metal', curve=3)


def mask(m, color=BLACK, ties=True):
    """Bandit / hero eye mask across the eyes."""
    m.ball(.070, color, 'Cloth', pos=V(0, .218, .152), scale=(1.25, .36, .62))
    if ties:
        m.tube([V(.07, .222, .14), V(.09, .21, .09), V(.10, .19, .07)], .006, color, 'Cloth', curve=3)


def moustache(m, color='5a3a22', style='curly'):
    p = MUZZLE + V(0, .014, -.006)
    if style == 'curly':
        for s in (-1, 1):
            m.tube([p, p + V(s * .022, -.004, -.004), p + V(s * .040, .006, -.010), p + V(s * .042, .018, -.012)], [.008, .007, .004, .002], color, 'Cloth', curve=3)
    else:
        m.ball(.026, color, 'Cloth', pos=p, scale=(1.5, .45, .6))


def beard(m, color='e9e1d2', length=.06):
    m.ball(.050, color, 'Fur', pos=V(0, .125 - length * .3, .175), scale=(1.1, 1 + length * 6, .7))


def blush(m, color='f39aa6'):
    for s in (-1, 1):
        m.ball(.012, color, 'Skin', pos=V(s * .062, .190, .176), scale=(1.3, .7, .3))


# ---- neck and body ---------------------------------------------------------------------------------
def scarf(m, color='b23a3a', stripe=None, tail=True, colorfn=None, y=.150, mat='Cloth'):
    fn = colorfn or (stripes(color, stripe, 'x', 90) if stripe else None)
    c = 'ffffff' if mat != 'Cloth' else color
    m.torus(.108, .022, c, mat, pos=V(0, y, .045), rs=10, scale=(1.10, .8, 1.04), colorfn=fn, uvs=12)
    if tail:
        m.tube([V(.055, y - .004, .145), V(.072, y - .040, .165), V(.078, y - .085, .165)], .017, c, mat, flat=.4, curve=3, colorfn=fn, uvs=12)


CHIN_Y = .121     # just under the muzzle (coo.ANCHOR['chin']); anything higher hides behind the nose


def front_z(m, x, y, default=.150):
    """How far forward the coo (fur plus whatever it is already wearing) reaches at (x, y): neckwear sits on that."""
    best = None
    for p in m.parts:
        if not p.bm.faces: continue
        hit = BVHTree.FromBMesh(p.bm).ray_cast(Vector((x, y, .6)), Vector((0, 0, -1)), .6)
        if hit[0] is not None and (best is None or hit[0].z > best): best = hit[0].z
    return best if best is not None else default


def bowtie(m, color='b23a3a', y=.140):
    """A plump bow tie under the chin: two pinched pillow wings and a knot, sitting on the chest."""
    y = min(y, CHIN_Y)
    z = front_z(m, 0, y) + .004
    p = V(0, y, z)
    for s in (-1, 1):
        m.ball(.017, color, 'Cloth', pos=p + V(s * .018, 0, -.002), scale=(1.15, .95, .45), rot=(0, s * -10, s * 8))
        m.ball(.009, color, 'Cloth', pos=p + V(s * .008, 0, .001), scale=(1.2, .9, .6))
    m.ball(.008, mixc(col(color), (0, 0, 0), .12), 'Cloth', pos=p + V(0, 0, .004), scale=(1, 1.1, .7))


def tie(m, color='2f5e86', y=.150):
    """A neck tie: a knot under the chin and a pointed blade lying down the chest."""
    y = min(y, CHIN_Y)
    L = .066
    z0, z1 = front_z(m, 0, y - .006) + .003, front_z(m, 0, y - L) + .004
    tilt = math.degrees(math.atan2(z0 - z1, L))
    blade = [(-.0075, 0), (.0075, 0), (.016, -L * .78), (0, -L), (-.016, -L * .78)]
    m.prism(blade, .004, color, 'Cloth', pos=V(0, y - .008, z0), rot=(-tilt, 0, 0), bevel=.0012)
    m.box((.020, .015, .010), color, 'Cloth', pos=V(0, y - .002, z0 + .002), taper=.7, bevel=.004, rot=(-tilt, 0, 0))


def collar(m, color=WHITE, y=.158):
    """Two crisp shirt collar points either side of the chin."""
    y = min(y, CHIN_Y + .006)
    for s in (-1, 1):
        z = front_z(m, s * .030, y - .012) + .002
        pts = [(0, 0), (.040, .004), (.016, -.030)]
        m.prism(pts if s > 0 else [(-x, yy) for x, yy in pts], .003, color, 'Cloth', pos=V(s * .006, y, z), rot=(-18, s * 22, 0), bevel=.001)


def medal(m, color=GOLD, ribbon='2f5e86', y=.105):
    z = front_z(m, 0, y) + .004
    top = front_z(m, .030, CHIN_Y) + .002
    m.tube([V(-.030, CHIN_Y, top), V(0, y + .014, z - .002), V(.030, CHIN_Y, top)], .006, ribbon, 'Cloth', curve=3, flat=.4)
    m.cyl(.020, .006, color, 'Metal', pos=V(0, y, z), rot=(90, 0, 0), bevel=.002)
    m.cyl(.013, .007, mixc(col(color), (1, 1, 1), .25), 'Metal', pos=V(0, y, z + .001), rot=(90, 0, 0), seg=16)


def body_wrap(m, color, y0=.040, y1=.150, colorfn=None, mat='Cloth', front_open=False, bulge=1.13):
    """A garment hugging the body between two heights: shirts, jumpers, waistcoats, dresses, kilts (see kilt)."""
    prof = []
    for i in range(7):
        t = i / 6
        y = y0 + (y1 - y0) * t
        r = (.128 + .012 * math.sin(t * math.pi)) * bulge
        prof.append((r, y))
    prof = [(0, y0)] + prof + [(0, y1)] if not front_open else prof
    m.lathe(prof, color, mat, pos=(0, 0, -.004), scale=(1.06, 1, 1.13), colorfn=colorfn, smooth=True, uvs=12)


def front_wrap(m, color, y0=.080, y1=.180, arc=150, colorfn=None, mat='Cloth', r=.150, lapels=None, buttons_=None):
    """A waistcoat/bib/jacket front: a curved panel over the chest that leaves the fluffy sides and back showing."""
    n, rows = 12, 5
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
    c = 'ffffff' if mat != 'Cloth' else color
    m.poly(verts, faces, c, mat, recalc=False, colorfn=colorfn, uvs=12)
    m.poly([(x * .985, y, z * .985) for x, y, z in verts], [f[::-1] for f in faces], c, mat, recalc=False, colorfn=colorfn, uvs=12)
    if lapels:
        for s_ in (-1, 1):
            m.poly([V(s_ * .006, y1 - .004, r * 1.1), V(s_ * .055, y1 - .004, r * .98), V(s_ * .012, y0 + (y1 - y0) * .35, r * 1.13)], [(0, 1, 2)], lapels, 'Cloth', smooth=False)
            m.poly([V(s_ * .006, y1 - .004, r * 1.1 - .003), V(s_ * .055, y1 - .004, r * .98 - .003), V(s_ * .012, y0 + (y1 - y0) * .35, r * 1.13 - .003)], [(0, 2, 1)], lapels, 'Cloth', smooth=False)
    if buttons_:
        for i in range(3):
            y = y0 + (y1 - y0) * (.2 + .25 * i)
            m.ball(.008, buttons_, 'Metal', pos=V(0, y, r * 1.17 - abs(y - (y0 + y1) / 2) * .1), scale=(1, 1, .5))


def kilt(m, mat=TARTAN_RED, y0=.030, y1=.080, sporran=True, r=.156):
    """Pleated kilt in a tartan texture, sitting outside the fur skirt."""
    seg = 28
    prof = [(r, y0), (r * .965, (y0 + y1) / 2), (r * .93, y1)]
    m.lathe(prof, 'ffffff', mat, pos=(0, 0, -.006), scale=(1.03, 1, 1.10), seg=seg, smooth=False, uvs=12, exact=True)
    m.cyl(r * .94, .012, '3a2a22', 'Cloth', pos=(0, y1 + .003, -.006), scale=(1.03, 1, 1.10))
    if sporran:
        m.ball(.026, 'f4efe6', 'Fur', pos=(0, y1 - .028, .178), scale=(1, 1.3, .6))
        m.ball(.008, '2b201a', 'Cloth', pos=(-.010, y1 - .043, .192)); m.ball(.008, '2b201a', 'Cloth', pos=(.010, y1 - .043, .192))


def apron(m, color=WHITE, pocket=None, y0=.030, y1=.165):
    """A cotton apron curving round the front of the body, with a rolled hem, a neck strap and a pocket."""
    n, rows, arc = 8, 4, 95
    verts, faces = [], []
    for j in range(rows + 1):
        t = j / rows
        y = y0 + (y1 - y0) * t
        r = .158 + .012 * (1 - t) - max(0, t - .7) * .05
        w = 1 - .28 * t
        for i in range(n + 1):
            a = math.radians((i / n - .5) * arc * w)
            verts.append((math.sin(a) * r, y, math.cos(a) * r * 1.06 - .004))
    for j in range(rows):
        for i in range(n):
            q = j * (n + 1) + i
            faces.append((q, q + 1, q + n + 2, q + n + 1))
    m.poly(verts, faces, color, 'Cloth', recalc=False, uvs=12)
    m.poly([(x * .975, y, z * .975) for x, y, z in verts], [f[::-1] for f in faces], color, 'Cloth', recalc=False, uvs=12)
    hem = [V(verts[i]) * 1.0 for i in range(n + 1)]
    m.tube(hem, .0035, mixc(col(color), (0, 0, 0), .06), 'Cloth', seg=6, exact=True)
    top = [V(verts[rows * (n + 1) + i]) for i in range(n + 1)]
    m.tube(top, .003, color, 'Cloth', seg=6, exact=True)
    m.tube([top[0], V(-.080, .200, .100), V(0, .212, .050), V(.080, .200, .100), top[-1]], .0035, color, 'Cloth', curve=3, seg=6)
    if pocket:
        yp = (y0 + y1) * .45
        m.box((.056, .032, .004), pocket, 'Cloth', pos=V(0, yp, .158 + .012 * (1 - (yp - y0) / (y1 - y0)) + .004), bevel=.0015)


def cape(m, color='c23a3a', lining='f2b632', length=.17, collar_up=False):
    pts = []
    rows, cols_ = 4, 7
    for j in range(rows + 1):
        t = j / rows
        for i in range(cols_ + 1):
            a = (i / cols_ - .5) * 2.6
            r = .105 + t * .055
            pts.append(V(math.sin(a) * r, .195 - t * length, -.010 - math.cos(a) * r - .010))
    faces = [(j * (cols_ + 1) + i, j * (cols_ + 1) + i + 1, (j + 1) * (cols_ + 1) + i + 1, (j + 1) * (cols_ + 1) + i) for j in range(rows) for i in range(cols_)]
    m.poly(pts, faces, color, 'Cloth', recalc=False)
    m.poly([p + V(0, 0, .004) for p in pts], [f[::-1] for f in faces], lining, 'Cloth', recalc=False)
    m.torus(.100, .010, color, 'Cloth', pos=V(0, .192, .010), rs=8, scale=(1.06, .7, 1.05))
    if collar_up:
        m.poly([V(-.10, .19, -.02), V(.10, .19, -.02), V(.12, .27, -.06), V(-.12, .27, -.06)], [(0, 1, 2, 3)], lining, 'Cloth', recalc=False)


def backpack(m, color='4f7a3a', flap=None, h=.10):
    p = BACK + V(0, -.020, -.020)
    m.box((.12, h, .06), color, 'Cloth', pos=p, rot=(8, 0, 0), bevel=.018, seg=2)
    m.box((.122, h * .45, .064), flap or mixc(col(color), (0, 0, 0), .2), 'Cloth', pos=p + V(0, h * .28, .002), rot=(8, 0, 0), bevel=.016, seg=2)
    for s in (-1, 1):
        m.tube([p + V(s * .04, h * .4, .03), V(s * .07, .23, .02), V(s * .09, .17, .10), V(s * .07, .08, .10)], .006, flap or color, 'Cloth', curve=3, flat=.5)


def wings(m, color=WHITE, kind='feather', size=1.0, mat='Cloth'):
    for s in (-1, 1):
        base = V(s * .060, .190, -.110)
        if kind == 'feather':
            for i in range(4):
                a = i * 14 - 10
                L = (.11 - i * .016) * size
                m.ball(.030 * size, color, mat, pos=base + V(s * (.030 + L * .45), .030 - i * .022, -.020), scale=(L / .030 * .55, .45, .25), rot=(0, s * 25, s * a))
        elif kind == 'bat':
            m.poly([base, base + V(s * .14 * size, .09 * size, -.03), base + V(s * .12 * size, .02 * size, -.04), base + V(s * .15 * size, -.03 * size, -.04),
                    base + V(s * .08 * size, -.04 * size, -.03)], [(0, 1, 2), (0, 2, 3), (0, 3, 4)], color, mat, smooth=False)
            m.poly([base, base + V(s * .14 * size, .09 * size, -.03), base + V(s * .12 * size, .02 * size, -.04), base + V(s * .15 * size, -.03 * size, -.04),
                    base + V(s * .08 * size, -.04 * size, -.03)], [(0, 2, 1), (0, 3, 2), (0, 4, 3)], color, mat, smooth=False)
        else:  # fairy / insect
            m.ball(.05 * size, color, 'Glass', pos=base + V(s * .055 * size, .045 * size, -.03), scale=(1, 1.4, .12), rot=(0, s * 30, s * -30))
            m.ball(.035 * size, color, 'Glass', pos=base + V(s * .045 * size, -.025 * size, -.03), scale=(1, 1.2, .12), rot=(0, s * 30, s * 30))


def belt(m, color='3a2a22', buckle=GOLD, y=.075):
    m.cyl(.138, .018, color, 'Cloth', pos=V(0, y, -.004), scale=(1.04, 1, 1.12), caps=False)
    m.box((.030, .024, .006), buckle, 'Metal', pos=V(0, y, .153), bevel=.003)


def sash(m, color='2f5e86', colorfn=None, mat='Cloth'):
    pts = [V(-.11, .21, .07), V(-.03, .17, .168), V(.08, .08, .170), V(.135, .03, .08)]
    m.tube(pts, .018, 'ffffff' if mat != 'Cloth' else color, mat, curve=4, flat=.25, colorfn=colorfn, uvs=12)


def buttons(m, color=GOLD, n=3, x=0.0, y0=.065, y1=.135):
    for i in range(n):
        t = i / max(1, n - 1)
        m.ball(.008, color, 'Metal', pos=V(x, y0 + (y1 - y0) * t, .158 - abs(.1 - (y0 + (y1 - y0) * t)) * .2), scale=(1, 1, .5))


# ---- held props --------------------------------------------------------------------------------
def held(side=1, forward=.10, up=.0):
    """Where a coo 'holds' a prop: tucked against its chest on one side."""
    return V(side * .110, .110 + up, .095 + forward - .10)


def stick(m, a, b, r=.006, color='8a5a32', mat='Wood'):
    m.beam(a, b, r, color, mat, seg=8)


def sign_board(m, text, color=CREAM, ink='3a2a22', pos=None, w=.12, h=.06):
    p = V(pos) if pos else V(0, .10, .17)
    m.box((w, h, .008), color, 'Wood', pos=p, bevel=.003)
    m.text(text, h * .45, ink, pos=p + V(0, 0, .005), rot=(0, 180, 0), depth=.003)
