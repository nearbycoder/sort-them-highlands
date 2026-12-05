"""The Wee Coo Emporium: building pieces, shelving, machines, the Tartan Tower and the Bothy office.
blender -b -P blender/shop.py   (writes game/Assets/Models/Shop/*.fbx and build/previews/shop.png)

Every model keeps the name, pivot, facing and footprint that game/Assets/Editor/Build.cs relies on
(shelf grid W x D and LEVELS, screen / reel / lever spots on the machines, tower tier radii and heights...).
Material slots are the ones Build.cs maps: Paint, Plastic, Wood, Metal, Cloth, Stone, Emit, Glass, Leaves, Knit, Tartan*.
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bmesh
from kit import *
from wardrobe import star_outline

GREEN, GREEND, GREENL = '2f4a36', '213628', '4a6a50'   # shelving paint
OAK, OAKD, OAKL = 'a8743f', '6e4526', 'c99a62'
WALNUT = '5a3a22'
BRASS, BRASSD = 'd8a94a', '9a7430'
CHROME = 'c9ccd2'
IRON = '2a2622'
CREAM, STONE, STONED = 'f1e7d3', 'e4dccb', 'b9ae98'
LIME = 'ede5d3'           # lime-washed plaster
SAGE = '8a9c84'           # painted dado band
TEAL, TEALD = '2f6f6a', '1f4a47'
RED = 'b23a3a'
INK = '2b1d14'
TERRA = 'b9653a'

# Shelf grid shared with the game: a unit is W wide, D deep; coos stand on boards at LEVELS (y of top surface).
W, D, H = 1.00, .46, 2.16
LEVELS = [.10, .52, .94, 1.36, 1.78]


# ---- geometry helpers ------------------------------------------------------------------------------
def _finish_bm(m, b, color, mat, caps=(), **kw):
    if caps:
        for f in caps:
            f.normal_update()
        bmesh.ops.triangulate(b, faces=list(caps), quad_method='BEAUTY', ngon_method='BEAUTY')
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    kw.setdefault('smooth', False)
    return m.add(b, color, mat, kw.pop('rot', (0, 0, 0)), kw.pop('pos', (0, 0, 0)), **kw)


def sweep(m, prof, path, color, mat, closed=True, **kw):
    """Moulding: a closed profile [(d, z)] swept along a path [(x, y)] in the XY plane with mitred corners.
    d is the offset to the right of the direction of travel (outward for an anticlockwise path), z is depth (+z = front)."""
    P = [Vector(p) for p in path]
    n = len(P)
    segs = n if closed else n - 1
    nrm = []
    for i in range(segs):
        t = (P[(i + 1) % n] - P[i]).normalized()
        nrm.append(Vector((t.y, -t.x)))
    off = []
    for i in range(n):
        a = nrm[i - 1] if closed else nrm[max(i - 1, 0)]
        c = nrm[i % segs] if closed else nrm[min(i, segs - 1)]
        mv = (a + c).normalized()
        off.append(mv / max(.3, mv.dot(c)))
    b = bmesh.new()
    rings = [[b.verts.new((P[i].x + off[i].x * d, P[i].y + off[i].y * d, z)) for d, z in prof] for i in range(n)]
    k = len(prof)
    for i in range(segs):
        A, B = rings[i], rings[(i + 1) % n]
        for j in range(k):
            jj = (j + 1) % k
            b.faces.new((A[j], A[jj], B[jj], B[j]))
    caps = [] if closed else [b.faces.new(rings[0]), b.faces.new(rings[-1][::-1])]
    return _finish_bm(m, b, color, mat, caps, **kw)


def rect(w, h, cx=0, cy=0):
    """Anticlockwise rectangle path (so sweep's +d is outward)."""
    return [(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2), (cx + w / 2, cy + h / 2), (cx - w / 2, cy + h / 2)]


def prism_x(m, outline, x0, x1, color, mat, **kw):
    """A profile [(z, y)] extruded along X from x0 to x1 (ends capped, concave profiles fine)."""
    b = bmesh.new()
    A = [b.verts.new((x0, y, z)) for z, y in outline]
    B = [b.verts.new((x1, y, z)) for z, y in outline]
    k = len(outline)
    for j in range(k):
        jj = (j + 1) % k
        b.faces.new((A[j], A[jj], B[jj], B[j]))
    caps = [b.faces.new(A), b.faces.new(B[::-1])]
    return _finish_bm(m, b, color, mat, caps, **kw)


def prism_z(m, outline, z0, z1, color, mat, **kw):
    """An outline [(x, y)] extruded along Z from z0 to z1."""
    b = bmesh.new()
    A = [b.verts.new((x, y, z0)) for x, y in outline]
    B = [b.verts.new((x, y, z1)) for x, y in outline]
    k = len(outline)
    for j in range(k):
        jj = (j + 1) % k
        b.faces.new((A[j], A[jj], B[jj], B[j]))
    caps = [b.faces.new(A), b.faces.new(B[::-1])]
    return _finish_bm(m, b, color, mat, caps, **kw)


def offset_poly(pts, e):
    """Grow a simple polygon by e (mitred)."""
    area = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
    s = 1 if area > 0 else -1
    P = [Vector(p) for p in pts]
    n = len(P)
    out = []
    for i in range(n):
        t0 = (P[i] - P[i - 1]).normalized(); t1 = (P[(i + 1) % n] - P[i]).normalized()
        n0 = Vector((t0.y, -t0.x)) * s; n1 = Vector((t1.y, -t1.x)) * s
        mv = (n0 + n1).normalized()
        out.append(tuple(P[i] + mv * e / max(.35, mv.dot(n1))))
    return out


def arc(cx, cy, r, a0, a1, k):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / k)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / k))) for i in range(k + 1)]


def limewash(off=(0, 0, 0), floor_dirt=.08, base=None):
    """Vertex colour for plaster: patchy lime, a touch of grime near the floor and smoke near the roof."""
    off = Vector(off)

    def f(c, fc):
        p = c + off
        n = noise.noise(p * .55) * .6 + noise.noise(p * 1.9 + Vector((3, 1, 7))) * .25
        k = 1 + .07 * n
        k *= 1 - floor_dirt * max(0, 1 - p.y / .7) ** 1.5
        k *= 1 - .05 * max(0, (p.y - 5.0) / 1.0)
        warm = (1.0, .995 - .01 * n, .985 - .02 * n)
        return tuple(min(1, fc[i] * k * warm[i]) for i in range(3))
    return f


def raised_panel(m, w, h, pos, color, mat='Paint', depth=.018, moulding=True, **kw):
    """Fielded panel with a small bolection moulding round it, on a +z face."""
    x, y, z = pos
    m.box((w - .03, h - .03, depth), color, mat, pos=(x, y, z + depth / 2), bevel=min(.014, depth * .7), **kw)
    if moulding:
        sweep(m, [(0, 0), (.012, 0), (.012, .006), (.004, .014), (0, .014)], rect(w, h, x, y), color, mat, pos=(0, 0, z))


# ---- shelving ---------------------------------------------------------------------------------------------
def shelf_unit():
    """Painted green dresser bay: beadboard back, oak shelves with rounded nosing, brass label rails, a moulded cornice.
    Footprint W x D (x +-.5, z +-.23, front +z), boards' top surfaces at LEVELS, cornice top 2.255."""
    m = Model('ShelfUnit', 'Shop', ao=.7, aodist=.45)
    # carcass sides (abut the next unit at x = +-.5) with a rounded face-frame stile at the front
    for s in (-1, 1):
        m.box((.05, H, D - .03), GREEN, 'Paint', pos=(s * (W / 2 - .025), H / 2, -.015), bevel=.004)
        m.box((.052, H - .02, .03), GREEN, 'Paint', pos=(s * (W / 2 - .026), H / 2 - .01, D / 2 - .016), bevel=.012, seg=2)
        # framed panel on the outside of the side, seen at the end of a block
        for y0, y1 in ((.12, 1.08), (1.12, 2.04)):
            sweep(m, [(0, 0), (.03, 0), (.03, .006), (.0, .006)], [(y0, -D / 2 + .05), (y1, -D / 2 + .05), (y1, D / 2 - .07), (y0, D / 2 - .07)],
                  GREEND, 'Paint', pos=(s * (W / 2), 0, 0), rot=(0, 0, 0), matrix=_side_matrix(s))
        # plinth block under the stile
        m.box((.056, .1, .036), GREEND, 'Paint', pos=(s * (W / 2 - .028), .05, D / 2 - .016), bevel=.008, seg=2)
    # beadboard back: tongue-and-groove boards with chamfered edges, painted cream
    m.box((W - .1, H - .02, .012), 'd8c4a0', 'Paint', pos=(0, H / 2, -D / 2 + .006), bevel=0)
    nb = 8
    bw = (W - .1) / nb
    for i in range(nb):
        m.box((bw - .002, H - .06, .01), 'f6e8cc', 'Paint', pos=(-W / 2 + .05 + bw * (i + .5), H / 2, -D / 2 + .016), bevel=.0035, vary=.025)
    # shelves: oak boards with a rounded nose, a green lip, and a pair of brass rails the label plate clips onto
    for i, y in enumerate(LEVELS):
        m.box((W - .1, .026, D - .035), OAKL, 'Wood', pos=(0, y - .013, -.0135), bevel=.01, seg=2, vary=.07, grain=0)
        m.box((W - .1, .046, .018), GREEN, 'Paint', pos=(0, y - .03, D / 2 - .012), bevel=.006, seg=2)
        for yy in (y - .049, y - .011):
            m.cyl(.0032, W - .12, BRASS, 'Metal', pos=(0, yy, D / 2 - .0035), rot=(0, 0, 90), seg=6)
        for s in (-1, 1):
            m.cyl(.006, .008, BRASSD, 'Metal', pos=(s * (W / 2 - .062), y - .03, D / 2 - .002), rot=(90, 0, 0), seg=8)
    # toe kick, recessed and dark
    m.box((W - .1, .08, .02), GREEND, 'Paint', pos=(0, .04, D / 2 - .03), bevel=.004)
    # cornice: frieze board, bead, cove and a square top, one moulding across the unit
    cove = [(.29 - .04 * math.cos(math.radians(t)), 2.185 + .04 * math.sin(math.radians(t))) for t in range(0, 91, 15)]
    prof = [(-D / 2, 2.13), (.236, 2.13), (.236, 2.15), (.244, 2.152), (.25, 2.16), (.25, 2.183)] + cove + [(.302, 2.225), (.302, 2.255), (-D / 2, 2.255)]
    prism_x(m, prof, -W / 2, W / 2, GREEN, 'Paint')
    # a thin brass bead under the cornice
    m.cyl(.004, W - .02, BRASS, 'Metal', pos=(0, 2.133, .238), rot=(0, 0, 90), seg=8)
    return m


def _side_matrix(s):
    """Panel mouldings drawn in (y, z) on the outside face of a shelf side at x = s * W/2."""
    # sweep() draws in XY with depth on Z; map (x, y, z) -> (s * (W/2 + z), x, y)
    return Matrix(((0, 0, s, s * W / 2), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))


def label_plate():
    """Brass label holder clipped to the shelf lip; the game writes the name on it."""
    m = Model('LabelPlate', 'Shop', ao=.4, aodist=.05)
    m.box((.20, .052, .008), BRASS, 'Metal', bevel=.0035, seg=2)
    m.box((.186, .040, .002), CREAM, 'Paint', pos=(0, 0, .0045), bevel=0)
    for s in (-1, 1):
        m.cyl(.004, .004, BRASSD, 'Metal', pos=(s * .088, 0, .006), rot=(90, 0, 0), seg=8)
    return m


def category_sign():
    """Hanging board: icon on the left, name on the right (the game adds both on a quad at z = .026)."""
    m = Model('CategorySign', 'Shop', ao=.5, aodist=.2)
    m.box((1.30, .44, .05), CREAM, 'Paint', bevel=.006)
    m.box((1.34, .48, .03), GREEND, 'Paint', pos=(0, 0, -.012), bevel=.01)
    # moulded green frame proud of the face, gilt slip inside it
    sweep(m, [(0, -.02), (.035, -.02), (.035, .022), (.02, .034), (.004, .034), (0, .028)], rect(1.30, .44), GREEN, 'Paint')
    sweep(m, [(-.002, .02), (.004, .02), (.004, .03), (-.002, .027)], rect(1.30, .44), BRASS, 'Metal')
    for s in (-1, 1):
        m.beam((s * .55, .28, 0), (s * .55, 1.6, 0), .005, '3a3530', 'Metal', seg=6)
        m.torus(.018, .004, BRASS, 'Metal', pos=(s * .55, .27, 0), rot=(0, 0, 90), seg=10, rs=5)
        m.box((.05, .03, .02), BRASS, 'Metal', pos=(s * .55, .245, -.012), bevel=.006)
    return m


def pendant_lamp():
    """Green enamel factory shade with a white liner, brass gallery and a cloth flex."""
    m = Model('PendantLamp', 'Shop', ao=.5, aodist=.2)
    m.beam((0, .06, 0), (0, 1.4, 0), .0055, '2a2622', 'Cloth', seg=6)
    m.cyl(.035, .03, BRASS, 'Metal', pos=(0, 1.385, 0), seg=12, bevel=.006)        # ceiling rose
    m.lathe([(0, .07), (.018, .07), (.02, .05), (.034, .04), (.036, 0), (0, 0)], BRASS, 'Metal', pos=(0, -.03, 0), seg=16)
    outer = [(.034, -.03), (.05, -.04), (.075, -.065), (.12, -.11), (.175, -.17), (.215, -.218), (.232, -.242)]
    inner = [(p[0] - .006, p[1] - .004) for p in outer[::-1]]
    m.lathe(outer + inner, '2c5a3e', 'Plastic', seg=24, exact=True)
    liner = [(r - .008, y - .006) for r, y in outer[1:]]
    m.lathe(liner + [(r - .004, y - .002) for r, y in liner[::-1]], 'fff3d6', 'Emit', seg=24, exact=True)
    m.torus(.233, .0055, BRASS, 'Metal', pos=(0, -.244, 0), seg=24, rs=4, exact=True)
    m.cyl(.022, .05, BRASSD, 'Metal', pos=(0, -.07, 0), seg=12)
    m.ball(.055, 'fff6d8', 'Emit', pos=(0, -.15, 0), scale=(1, 1.15, 1))
    return m


def wall_lamp():
    m = Model('WallLamp', 'Shop', ao=.5, aodist=.2)
    m.cyl(.06, .02, BRASS, 'Metal', pos=(0, 0, .01), rot=(90, 0, 0), seg=16, bevel=.005)
    m.tube([(0, 0, .02), (0, .02, .14), (0, .07, .2)], .008, BRASS, 'Metal', curve=3)
    m.lathe([(.02, 0), (.09, -.10), (.1, -.11), (.02, -.02)], 'f6e7c6', 'Emit', pos=(0, .17, .2), seg=16)
    m.torus(.1, .004, BRASS, 'Metal', pos=(0, .06, .2), seg=16, rs=5)
    return m


# ---- the barn --------------------------------------------------------------------------------------------
def plaster(m, size, pos, color=LIME, sub=4, **kw):
    """A block of lime-washed wall, subdivided so the vertex colour can carry patchiness and floor grime."""
    m.box(size, color, 'Stone', pos=pos, bevel=0, sub=sub, uvs=.5, colorfn=limewash(pos), vary=0, **kw)


def wall_panel(name, window=False, door=False, w=4.0, h=6.0):
    """A 4 m bay of the barn wall, seen from inside (faces +z, body z -.3..0). Lime-washed rubble walls,
    a sage dado band with an oak rail, oak skirting, a picture rail at 5.25 m and a heavy oak wall plate."""
    m = Model(name, 'Shop', ao=.55, aodist=.6)
    if window:
        ww, wy0, wy1 = 2.6, 2.4, 5.0
        plaster(m, (w, wy0, .3), (0, wy0 / 2, -.15))
        plaster(m, (w, h - wy1, .3), (0, (h + wy1) / 2, -.15), sub=3)
        for s in (-1, 1):
            plaster(m, ((w - ww) / 2, wy1 - wy0, .3), (s * (w + ww) / 4, (wy0 + wy1) / 2, -.15), sub=3)
        # exposed oak lintel over the opening
        m.box((ww + .6, .2, .31), OAKD, 'Wood', pos=(0, wy1 + .1, -.145), bevel=.015, seg=2, grain=0)
        # deep oak sill and apron
        m.box((ww + .24, .05, .34), OAK, 'Wood', pos=(0, wy0 - .025, -.07), bevel=.012, seg=2, grain=0)
        m.box((ww + .12, .08, .022), OAK, 'Wood', pos=(0, wy0 - .09, .011), bevel=.008, seg=2, grain=0)
        # painted frame set back in the reveal: outer frame, two stout mullions, a meeting rail, slim glazing bars
        zf = -.2
        fy = (wy0 + wy1) / 2
        for s in (-1, 1):
            m.box((.1, wy1 - wy0, .1), GREEN, 'Paint', pos=(s * (ww / 2 - .05), fy, zf), bevel=.012, seg=2)
        m.box((ww, .1, .1), GREEN, 'Paint', pos=(0, wy1 - .05, zf), bevel=.012, seg=2)
        m.box((ww, .1, .12), GREEN, 'Paint', pos=(0, wy0 + .05, zf + .01), bevel=.014, seg=2)
        cw = (ww - .2 - .14) / 3            # three lights between two mullions
        xs = [-ww / 2 + .1 + cw / 2 + i * (cw + .07) for i in range(3)]
        for i in (1, 2):
            m.box((.07, wy1 - wy0 - .2, .09), GREEN, 'Paint', pos=(-ww / 2 + .1 + i * cw + (i - .5) * .07, fy, zf), bevel=.012, seg=2)
        mid = wy0 + .1 + (wy1 - wy0 - .2) / 2
        m.box((ww - .2, .07, .09), GREEN, 'Paint', pos=(0, mid, zf), bevel=.012, seg=2)
        hh = (wy1 - wy0 - .2 - .07) / 2
        for x in xs:
            m.box((.03, wy1 - wy0 - .2, .05), GREEN, 'Paint', pos=(x, fy, zf + .005), bevel=.008, seg=1)
            for half in (0, 1):
                y0 = wy0 + .1 + half * (hh + .07)
                for k in (1, 2):
                    m.box((cw, .03, .05), GREEN, 'Paint', pos=(x, y0 + k * hh / 3, zf + .005), bevel=.008, seg=1)
        # panes: each a slightly different sheet of old glass, sky-bright at the top, glen-green low down
        for x in xs:
            for half in (0, 1):
                y0 = wy0 + .1 + half * (hh + .07)
                for kx in (-1, 1):
                    for ky in range(3):
                        py = y0 + (ky + .5) * hh / 3
                        t = (py - wy0) / (wy1 - wy0)
                        c = mixc(hexc('b9d0c4'), hexc('eef5f6'), t ** .8)
                        m.box((cw / 2, hh / 3, .006), c, 'Glass', pos=(x + kx * cw / 4, py, zf - .03), bevel=0, vary=.04)
    elif door:
        dw, dh = 2.0, 3.0
        plaster(m, (w, h - dh, .3), (0, (h + dh) / 2, -.15))
        for s in (-1, 1):
            plaster(m, ((w - dw) / 2, dh, .3), (s * (w + dw) / 4, dh / 2, -.15), sub=3)
        # oak linings in the reveal
        for s in (-1, 1):
            m.box((.04, dh, .3), OAK, 'Wood', pos=(s * (dw / 2 - .02), dh / 2, -.15), bevel=.004, grain=1)
        m.box((dw, .04, .3), OAK, 'Wood', pos=(0, dh - .02, -.15), bevel=.004, grain=0)
        # moulded architrave with plinth blocks and a keystone
        arch = [(-.005, 0), (.13, 0), (.13, .02), (.115, .032), (.06, .036), (.03, .044), (.01, .044), (-.005, .03)]
        sweep(m, arch, [(dw / 2, .2), (dw / 2, dh), (-dw / 2, dh), (-dw / 2, .2)], OAK, 'Wood', closed=False)
        for s in (-1, 1):
            m.box((.15, .2, .05), OAKD, 'Wood', pos=(s * (dw / 2 + .06), .1, .025), bevel=.01, seg=2)
        m.box((.22, .26, .06), OAKD, 'Wood', pos=(0, dh + .08, .03), bevel=.012, seg=2, taper=(1.25, 1))
        m.box((dw, .012, .3), '6a6058', 'Stone', pos=(0, .006, -.15), bevel=.003)       # worn stone threshold
    else:
        plaster(m, (w, h, .3), (0, h / 2, -.15), sub=6)
    # dado band (sage limewash) with an oak rail; shallow, the shelving stands 2 cm off the wall
    if not door:
        m.box((w, 1.0, .004), SAGE, 'Stone', pos=(0, .5, .002), bevel=0, sub=2, uvs=.5, colorfn=limewash((0, .5, 0), .12), vary=0)
        prism_x(m, [(0, .97), (.012, .975), (.018, .99), (.018, 1.01), (.012, 1.025), (0, 1.03)], -w / 2, w / 2, OAK, 'Wood')
        prism_x(m, [(0, 0), (.024, 0), (.024, .1), (.018, .11), (.008, .125), (0, .13)], -w / 2, w / 2, GREEND, 'Paint')
    else:
        for s in (-1, 1):
            x0, x1 = (-w / 2, -1.13) if s < 0 else (1.13, w / 2)
            m.box((x1 - x0, 1.0, .004), SAGE, 'Stone', pos=((x0 + x1) / 2, .5, .002), bevel=0, uvs=.5, colorfn=limewash(((x0 + x1) / 2, .5, 0), .12), vary=0)
            prism_x(m, [(0, .97), (.012, .975), (.018, .99), (.018, 1.01), (.012, 1.025), (0, 1.03)], x0, x1, OAK, 'Wood')
            prism_x(m, [(0, 0), (.024, 0), (.024, .1), (.018, .11), (.008, .125), (0, .13)], x0, x1, GREEND, 'Paint')
    # picture rail (the sign rods hang from it) and the oak wall plate the trusses sit on
    prism_x(m, [(0, 5.225), (.016, 5.23), (.026, 5.245), (.026, 5.26), (.012, 5.275), (0, 5.275)], -w / 2, w / 2, OAK, 'Wood')
    m.box((w, .2, .14), OAKD, 'Wood', pos=(0, h - .1, .07 - .001), bevel=.02, seg=2, grain=0)
    m.box((w, .04, .03), OAKD, 'Wood', pos=(0, h - .22, .015), bevel=.008, grain=0)
    return m


def column():
    m = Model('Column', 'Shop', ao=.6, aodist=.5)
    m.box((.32, 6.0, .32), OAKD, 'Wood', pos=(0, 3.0, 0), bevel=.03, seg=2, grain=1)
    m.box((.40, .3, .40), STONED, 'Stone', pos=(0, .15, 0), bevel=.03, seg=2)
    for s in (-1, 1):
        m.beam((0, 5.0, 0), (s * .9, 5.9, 0), .07, OAKD, 'Wood', square=True, bevel=.012)
    return m


def strap(m, a, b_, w=.07, t=.012, side=1, bolts=2):
    """A black iron strap with bolt heads laid on the +z (side=1) or -z face of a timber at depth .14."""
    a, b_ = Vector((a[0], a[1], 0)), Vector((b_[0], b_[1], 0))
    d = b_ - a
    ang = math.degrees(math.atan2(d.y, d.x))
    for s in (-1, 1):
        z = s * (.14 + t / 2)
        m.box((d.length, w, t), IRON, 'Metal', pos=((a + b_) / 2 + Vector((0, 0, z))), rot=(0, 0, ang), bevel=.003)
        for i in range(bolts):
            p = a + d * ((i + .5) / bolts)
            m.cyl(.016, .012, '3a3430', 'Metal', pos=(p.x, p.y, s * (.14 + t + .005)), rot=(90, 0, 0), seg=6, bevel=.003)


def truss(span=26.0, rise=3.2, h=6.0):
    """King-post truss across the hall; centred on x=0, spans along x. Chamfered oak, iron straps, oak corbels at the walls."""
    m = Model('Truss', 'Shop', ao=.6, aodist=1.0)
    L = span / 2
    ch = dict(square=True, bevel=.022, seg=1)
    m.beam((-L, h, 0), (L, h, 0), .14, OAKD, 'Wood', grain=1, **ch)
    for s in (-1, 1):
        m.beam((s * L, h + .04, 0), (s * .08, h + rise, 0), .13, OAKD, 'Wood', **ch)
        m.beam((s * L * .5, h + .1, 0), (s * .1, h + rise - .35, 0), .075, OAKD, 'Wood', **ch)
        m.beam((s * L * .5, h + .1, 0), (s * L * .5, h + rise * .5 - .06, 0), .075, OAKD, 'Wood', **ch)
        # corbel where the tie beam meets the wall (the walls are 12 m from the middle)
        cx = s * (12 - .17)
        prism_z(m, [(cx + s * x, h - .14 + y) for x, y in ((-.17, 0), (.17, 0), (.17, -.6), (.05, -.6), (-.17, -.25))][::s], -.12, .12, OAKD, 'Wood')
        # straps at the joints
        strap(m, (s * (L * .5 - .18), h), (s * (L * .5 + .18), h), bolts=2)
        strap(m, (s * (L - 1.3), h), (s * (L - .9), h), bolts=1)
    m.beam((0, h - .1, 0), (0, h + rise + .02, 0), .11, OAKD, 'Wood', **ch)
    strap(m, (-.3, h), (.3, h), bolts=3)
    # king post foot: a turned boss
    m.lathe([(0, 0), (.1, 0), (.12, -.05), (.09, -.12), (.03, -.18), (0, -.19)], OAKD, 'Wood', pos=(0, h - .13, 0), seg=12)
    return m


def roof_bay(span=26.0, rise=3.2, h=6.0, depth=4.0):
    """Underside of the roof for one 4 m bay: sarking boards down both slopes, chamfered purlins and a ridge beam."""
    m = Model('RoofBay', 'Shop', ao=.5, aodist=.8)
    L = span / 2 + .4
    a = math.atan2(rise, span / 2)
    ang = math.degrees(a)
    sl = L / math.cos(a)
    bw = .16
    nb = int(sl / bw)
    r = random.Random(5)
    tones = ['c9a57a', 'bf9a6c', 'd2b084', 'c49f72', 'b89264']
    for s in (-1, 1):
        # dark backing so the gaps between boards read
        cx, cy = s * L / 2, h + rise - rise * .5 * L / (span / 2) + .17
        m.box((sl, .02, depth), '3a2a1e', 'Wood', pos=(cx, cy, 0), rot=(0, 0, -s * ang), bevel=0, grain=2)
        for i in range(nb):
            t = (i + .5) * bw
            x = s * t * math.cos(a)
            y = h + rise - rise * x * s / (span / 2) + .15 - .0
            m.box((bw - .008, .022, depth), r.choice(tones), 'Wood', pos=(x, y, 0), rot=(0, 0, -s * ang), bevel=0, vary=.05, grain=2)
        for k in (.2, .45, .7):
            px = s * L * k
            m.box((.14, .2, depth), OAKD, 'Wood', pos=(px, h + rise * (1 - k * L / (span / 2)) - .03, 0), rot=(0, 0, -s * ang), bevel=.02, grain=2)
    m.box((.22, .24, depth), OAKD, 'Wood', pos=(0, h + rise + .04, 0), bevel=.022, grain=2)
    return m


# ---- machines ---------------------------------------------------------------------------------------------
def cabinet_sides(m, outline, x, thick, color, trim=CHROME):
    """Arcade side panels: the outline [(z, y)] extruded either side, edged with a T-moulding."""
    for s in (-1, 1):
        prism_x(m, outline, s * x - thick / 2, s * x + thick / 2, color, 'Plastic')
        prism_x(m, offset_poly(outline, .008), s * x - .006, s * x + .006, trim, 'Metal')


def upgrade_machine():
    """MOO-VE UP: a chunky arcade cabinet that sells upgrades. Screen quad at (0, 1.46, .172) tilted -8 deg (Build.cs)."""
    m = Model('UpgradeMachine', 'Shop', ao=.6, aodist=.4)
    # body and head as before (the screen quad sits on the head), now with shaped side panels
    m.box((.88, 1.15, .7), TEAL, 'Plastic', pos=(0, .575, 0), bevel=.03, seg=2)
    m.box((.92, .1, .72), '1c1d20', 'Plastic', pos=(0, .05, 0), bevel=.015)
    m.box((.88, .7, .5), TEAL, 'Plastic', pos=(0, 1.45, -.1), rot=(-8, 0, 0), bevel=.04, seg=2)
    side = [(-.36, .02), (.36, .02), (.36, .95), (.52, 1.04), (.55, 1.16), (.27, 1.24), (.22, 1.73), (.3, 1.80), (.3, 2.03), (-.38, 2.03)]
    cabinet_sides(m, side, .455, .04, TEALD)
    # screen bezel: chrome ring round the black glass the game paints
    m.box((.66, .48, .02), '15171b', 'Plastic', pos=(0, 1.46, .16), rot=(-8, 0, 0), bevel=.01)
    sweep(m, [(0, -.01), (.03, -.01), (.03, .006), (.012, .016), (0, .012)], rect(.64, .46), CHROME, 'Metal', pos=(0, 1.46, .168), rot=(-8, 0, 0))
    # marquee: glowing box with the name on it
    m.box((.92, .26, .5), TEALD, 'Plastic', pos=(0, 1.92, -.08), bevel=.03, seg=2)
    m.box((.82, .2, .02), 'fff1c8', 'Emit', pos=(0, 1.92, .175), bevel=.006)
    m.text('MOO-VE UP!', .13, 'c8302c', pos=(0, 1.915, .19), rot=(0, 180, 0), depth=.012)
    m.box((.94, .035, .54), 'f2b632', 'Plastic', pos=(0, 2.06, -.08), bevel=.012)
    # speaker grille between screen and marquee
    for i in range(5):
        m.box((.3, .008, .01), '15171b', 'Plastic', pos=(0, 1.75 + i * .014, .13), bevel=0)
    # control panel with joystick and chrome-bezelled buttons
    m.box((.84, .26, .34), '263a3a', 'Plastic', pos=(0, 1.1, .38), rot=(18, 0, 0), bevel=.03, seg=2)
    m.box((.8, .02, .3), 'f2b632', 'Plastic', pos=(0, 1.225, .37), rot=(18, 0, 0), bevel=.008)
    for i, c in enumerate(('e04a4a', 'f2b632', '4aa04a')):
        p = Vector((-.2 + i * .14, 1.245, .42 - i * .0))
        m.cyl(.032, .012, CHROME, 'Metal', pos=p, rot=(18, 0, 0), seg=16, bevel=.004)
        m.cyl(.025, .03, c, 'Plastic', pos=p + Vector((0, .01, .003)), rot=(18, 0, 0), seg=16, bevel=.008)
    m.cyl(.03, .012, CHROME, 'Metal', pos=(.27, 1.24, .4), rot=(18, 0, 0), seg=12, bevel=.004)
    m.cyl(.011, .1, '24201e', 'Metal', pos=(.27, 1.29, .41), rot=(18, 0, 0), seg=8)
    m.ball(.04, 'e04a4a', 'Plastic', pos=(.27, 1.345, .43))
    # coin door: brass plate, two coin slots with lit returns
    m.box((.36, .3, .02), '1c1d20', 'Plastic', pos=(0, .66, .355), bevel=.008)
    for s in (-1, 1):
        m.box((.13, .2, .012), BRASS, 'Metal', pos=(s * .085, .66, .368), bevel=.005, seg=2)
        m.box((.012, .06, .006), '15171b', 'Plastic', pos=(s * .085, .7, .376), bevel=0)
        m.box((.05, .03, .006), 'ff6a3a', 'Emit', pos=(s * .085, .61, .376), bevel=.003)
    m.box((.84, .1, .01), CHROME, 'Metal', pos=(0, .11, .352), bevel=.004)
    # horns on top, it's a coo machine
    for s in (-1, 1):
        m.tube([(s * .3, 2.05, -.08), (s * .5, 2.09, -.08), (s * .6, 2.19, -.08)], [.06, .045, .015], 'f1e4c8', 'Plastic', curve=4)
    return m


def slot_machine():
    """The Haggis Pot: a one-armed bandit. Reel quads at (+-.21|0, 1.38, .172), lever at (.47, 1.15, 0) (Build.cs)."""
    m = Model('SlotMachine', 'Shop', ao=.6, aodist=.4)
    PLUM, PLUMD = '7a2e5a', '4e1a3a'
    m.box((.8, 1.0, .62), PLUM, 'Plastic', pos=(0, .5, 0), bevel=.05, seg=3)
    m.box((.84, .1, .66), '1c1416', 'Plastic', pos=(0, .05, 0), bevel=.02)
    m.box((.8, .75, .45), PLUM, 'Plastic', pos=(0, 1.35, -.08), bevel=.06, seg=3)
    # chrome strips down the corners
    m.box((.82, .035, .64), 'f2b632', 'Plastic', pos=(0, 1.0, 0), bevel=.012)
    m.box((.82, .02, .47), CHROME, 'Metal', pos=(0, 1.715, -.08), bevel=.008)
    # reel window: black glass in a chrome frame, gold pinstripe
    m.box((.66, .3, .02), '1a1416', 'Plastic', pos=(0, 1.38, .16), bevel=.012)
    sweep(m, [(0, -.012), (.035, -.012), (.035, .008), (.015, .02), (0, .016)], rect(.64, .28), CHROME, 'Metal', pos=(0, 1.38, .168))
    m.box((.7, .012, .01), 'f2b632', 'Plastic', pos=(0, 1.56, .145), bevel=0)
    m.box((.7, .012, .01), 'f2b632', 'Plastic', pos=(0, 1.2, .145), bevel=0)
    # dome lamp on top (the game lights it)
    m.lathe([(0, 0), (.4, 0), (.42, .06), (.36, .22), (0, .26)], 'f2b632', 'Plastic', pos=(0, 1.72, -.08), scale=(1, 1, .6), seg=24)
    m.torus(.405, .014, CHROME, 'Metal', pos=(0, 1.735, -.08), scale=(1, 1, .6), seg=32, rs=6)
    m.lathe([(0, .0), (.05, 0), (.05, .03), (.02, .06), (0, .09)], 'f2b632', 'Metal', pos=(0, 1.96, -.08), seg=12)
    # belly glass with the name, lit from behind
    m.box((.62, .26, .015), 'ffe7b0', 'Emit', pos=(0, .8, .313), bevel=.006)
    m.text('HAGGIS POT', .085, '7a1e2e', pos=(0, .8, .325), rot=(0, 180, 0), depth=.01)
    sweep(m, [(0, -.01), (.025, -.01), (.025, .006), (.01, .014), (0, .012)], rect(.62, .26), CHROME, 'Metal', pos=(0, .8, .318))
    # button deck, coin slot, payout tray
    m.box((.7, .16, .3), PLUMD, 'Plastic', pos=(0, 1.0, .32), rot=(14, 0, 0), bevel=.03, seg=2)
    for i, c in enumerate(('e04a4a', 'f2b632', 'f2b632')):
        m.cyl(.03, .02, c, 'Plastic', pos=(-.2 + i * .14, 1.085, .38), rot=(14, 0, 0), seg=12, bevel=.006)
    m.box((.1, .06, .02), CHROME, 'Metal', pos=(.24, 1.08, .4), rot=(14, 0, 0), bevel=.006)
    m.box((.04, .008, .01), '15171b', 'Plastic', pos=(.24, 1.088, .41), rot=(14, 0, 0), bevel=0)
    m.box((.5, .12, .14), CHROME, 'Metal', pos=(0, .5, .37), bevel=.03, seg=2)
    m.box((.44, .08, .1), '2a2428', 'Metal', pos=(0, .53, .38), bevel=.02)
    m.box((.66, .06, .02), BRASS, 'Metal', pos=(0, .36, .315), bevel=.006)
    # lever housing on the right side
    m.box((.06, .3, .12), CHROME, 'Metal', pos=(.44, 1.15, 0), bevel=.02, seg=2)
    m.cyl(.05, .03, CHROME, 'Metal', pos=(.465, 1.15, 0), rot=(0, 0, 90), seg=16, bevel=.006)
    return m


def slot_lever():
    m = Model('SlotLever', 'Shop', ao=0)
    m.beam((0, 0, 0), (0, .38, 0), .014, CHROME, 'Metal', seg=10)
    m.cyl(.022, .03, CHROME, 'Metal', pos=(0, .02, 0), seg=10, bevel=.005)
    m.ball(.05, 'e04a4a', 'Plastic', pos=(0, .4, 0))
    return m


def slot_reel():
    m = Model('SlotReel', 'Shop', ao=0)
    m.cyl(.09, .16, 'f6f0e4', 'Plastic', rot=(0, 0, 90), seg=24)
    return m


def tartan_skirt(m, R, y0, y1, mat='TartanRed', pleats=28, seed=0):
    """A box-pleated tartan valance round a tier, swagged at the hem. UVs run round the skirt (whole repeats)."""
    seg = pleats * 4
    rows = 4
    rep = .45                                       # metres per tartan repeat
    k = max(1, round(2 * math.pi * R / rep)) / (2 * math.pi * R)
    verts, faces, uv = [], [], []
    for j in range(rows + 1):
        t = j / rows
        for i in range(seg + 1):
            a = 2 * math.pi * i / seg
            pl = (i % 4) in (1, 2)
            rr = R + (.012 if pl else 0) + .006 * t
            swag = (1 - abs(math.sin(a * pleats / 4))) * .045
            y = y0 + (y1 - y0) * t if j > 0 else y0 + swag
            verts.append((math.cos(a) * rr, y, math.sin(a) * rr))
            uv.append((a * R * k, y * k))
    W_ = seg + 1
    for j in range(rows):
        for i in range(seg):
            a_, b_ = j * W_ + i, j * W_ + i + 1
            faces.append((a_, a_ + W_, b_ + W_, b_))
    m.poly(verts, faces, 'ffffff', mat, uvl=uv, recalc=False, smooth=True)
    # fix winding: outward
    return m


def tartan_tower(tiers=6):
    """Rainbow cake-stand: each tier a tartan-skirted round platform. Tier i top at y = .45 + i * .5, radius 2.1 - .3 i."""
    m = Model('TartanTower', 'Shop', ao=.6, aodist=.6)
    for i in range(tiers):
        R = 2.1 - i * .3
        y = .45 + i * .5
        m.cyl(R, .08, CREAM, 'Wood', pos=(0, y - .04, 0), bevel=.022, seg=48)
        m.cyl(R - .04, .03, 'd9c9a8', 'Wood', pos=(0, y - .095, 0), seg=48, caps=False)
        m.torus(R + .004, .016, BRASS, 'Metal', pos=(0, y - .052, 0), seg=64, rs=5)
        y0 = 0.0 if i == 0 else y - .44
        tartan_skirt(m, R - .035, max(y0, .015), y - .1, seed=i)
        # little brass tassels at the swags
        n = 28
        for k in range(0, n, 2):
            a = 2 * math.pi * (k + 2) / n
            rr = R - .01
            m.cyl(.012, .05, 'f2b632', 'Metal', pos=(math.cos(a) * rr, max(y0, .015) + .02, math.sin(a) * rr), seg=6, r2=.004)
    m.cyl(.5, 3.4, RED, 'Paint', pos=(0, 1.7, 0), seg=32)
    for i in range(tiers):
        m.torus(.505, .018, BRASS, 'Metal', pos=(0, .45 + i * .5 + .02, 0), seg=40, rs=6)
    m.cyl(.55, .4, CREAM, 'Wood', pos=(0, .45 + tiers * .5 - .1, 0), bevel=.03, seg=40)
    m.torus(.555, .02, BRASS, 'Metal', pos=(0, .45 + tiers * .5 - .27, 0), seg=40, rs=6)
    m.cyl(.6, .06, BRASS, 'Metal', pos=(0, .45 + tiers * .5 + .1, 0), bevel=.02, seg=40)
    return m


def tower_plaque():
    m = Model('TowerPlaque', 'Shop', ao=.3)
    m.box((.32, .1, .012), BRASS, 'Metal', bevel=.005, seg=2)
    m.box((.29, .075, .004), '2b1d14', 'Paint', pos=(0, 0, .007), bevel=0)
    return m


def counter():
    """Shop counter, 3 m long, its long axis along x and its customer side +z. Top at 1.06."""
    m = Model('Counter', 'Shop', ao=.6, aodist=.5)
    m.box((2.96, .96, .68), GREEN, 'Paint', pos=(0, .52, 0), bevel=.015)
    m.box((3.0, .1, .66), GREEND, 'Paint', pos=(0, .05, -.01), bevel=.01)          # recessed plinth
    # panelled front and ends
    for i in range(5):
        raised_panel(m, .5, .62, (-1.18 + i * .59, .56, .34), GREENL)
    for s in (-1, 1):
        m.box((.02, .62, .5), GREENL, 'Paint', pos=(s * 1.485, .56, 0), bevel=.008)
    # cock-beaded top rail and a thick oak top with a rounded edge
    m.box((2.98, .05, .7), GREEND, 'Paint', pos=(0, .975, .005), bevel=.01)
    m.box((3.1, .06, .8), OAK, 'Wood', pos=(0, 1.03, 0), bevel=.02, seg=3, grain=0)
    # cash register: brass, keys, a pop-up sign and drawer
    cx = .8
    m.box((.42, .14, .36), BRASS, 'Metal', pos=(cx, 1.13, -.02), bevel=.02, seg=2)
    m.box((.38, .16, .2), BRASS, 'Metal', pos=(cx, 1.26, -.1), rot=(-25, 0, 0), bevel=.02, seg=2)
    for r_ in range(3):
        for c_ in range(6):
            m.cyl(.013, .02, 'f1e7d3', 'Plastic', pos=(cx - .15 + c_ * .06, 1.215 + r_ * .03, .06 - r_ * .05), rot=(-25, 0, 0), seg=8)
    m.box((.3, .1, .015), '15120e', 'Paint', pos=(cx, 1.4, -.17), rot=(-10, 0, 0), bevel=.004)
    m.box((.26, .07, .01), 'f8eecf', 'Emit', pos=(cx, 1.4, -.16), rot=(-10, 0, 0), bevel=0)
    m.cyl(.02, .1, BRASSD, 'Metal', pos=(cx - .22, 1.16, .02), rot=(0, 0, 90), seg=8)
    m.ball(.025, '15120e', 'Plastic', pos=(cx - .28, 1.16, .02))
    # desk bell
    m.lathe([(0, 0), (.07, 0), (.075, .006), (.06, .04), (.03, .07), (.008, .075), (0, .075)], BRASS, 'Metal', pos=(-.6, 1.06, .1), seg=20)
    m.cyl(.008, .03, BRASSD, 'Metal', pos=(-.6, 1.15, .1), seg=8)
    m.cyl(.05, .012, '2a2420', 'Wood', pos=(-.6, 1.066, .1), seg=16)
    # a tartan shortbread tin and a jar of tablet
    m.cyl(.13, .09, 'ffffff', 'TartanRed', pos=(-1.05, 1.105, -.05), seg=24, uvs=2, caps=False)
    m.cyl(.135, .025, 'b23a3a', 'Metal', pos=(-1.05, 1.16, -.05), seg=24, bevel=.008)
    m.box((.34, .03, .24), OAKD, 'Wood', pos=(-1.32, 1.075, .12), bevel=.008, seg=2)
    for t in (-1, 1):
        m.box((.34, .04, .012), OAKD, 'Wood', pos=(-1.32, 1.1, .12 + t * .114), bevel=.004)
        m.box((.012, .04, .24), OAKD, 'Wood', pos=(-1.32 + t * .164, 1.1, .12), bevel=.004)
    for k in range(12):
        m.box((.072, .03, .05), 'efd9a4', 'Paint', pos=(-1.32 - .12 + (k % 4) * .08, 1.105, .12 - .06 + (k // 4) * .06), bevel=.006, vary=.05)
    m.box((.12, .07, .004), 'f4ecd8', 'Paint', pos=(-1.32, 1.14, .24), rot=(-20, 0, 0), bevel=.002)
    m.text('TABLET 20p', .016, INK, pos=(-1.32, 1.14, .243), rot=(-20, 180, 0), depth=.001)
    # paper bags
    for k in range(3):
        m.box((.2, .012, .28), 'c9a56e', 'Paint', pos=(.2 + k * .01, 1.066 + k * .012, .05 + k * .01), rot=(0, 6 * k - 6, 0), bevel=.003, vary=.04)
    return m


def door_leaf():
    """One leaf of the front doors (hinge at x = 0, leaf along +x, 1 m wide, 2.95 tall)."""
    m = Model('DoorLeaf', 'Shop', ao=.5, aodist=.3)
    m.box((.96, 2.07, .05), GREEND, 'Paint', pos=(.5, 1.035, 0), bevel=.006)     # inside the stiles, so the door's edge is one face
    # stiles and rails
    for x in (.06, .94):
        m.box((.12, 2.95, .07), GREEN, 'Paint', pos=(x, 1.475, 0), bevel=.012, seg=2)
    for y, hh in ((.11, .22), (1.2, .14), (2.0, .12), (2.89, .12)):
        m.box((.76, hh, .07), GREEN, 'Paint', pos=(.5, y, 0), bevel=.012, seg=2)
    m.box((.06, .88, .07), GREEN, 'Paint', pos=(.5, .7, 0), bevel=.012, seg=2)
    for x in (.29, .71):
        raised_panel(m, .32, .82, (x, .7, .02), GREENL)
    raised_panel(m, .76, .62, (.5, 1.6, .02), GREENL)
    # glazed top with glazing bars
    m.box((.76, .76, .01), 'cfe6f2', 'Glass', pos=(.5, 2.45, .0), bevel=0)
    m.box((.025, .76, .05), GREEN, 'Paint', pos=(.5, 2.45, .0), bevel=.006)
    m.box((.76, .025, .05), GREEN, 'Paint', pos=(.5, 2.45, .0), bevel=.006)
    # brass: knob, escutcheon, letter plate, kick plate
    m.box((.05, .18, .012), BRASS, 'Metal', pos=(.9, 1.3, .04), bevel=.005, seg=2)
    m.cyl(.012, .06, BRASS, 'Metal', pos=(.9, 1.32, .07), rot=(90, 0, 0), seg=10)
    m.ball(.035, BRASS, 'Metal', pos=(.9, 1.32, .105), scale=(1, 1, .7))
    m.box((.3, .08, .01), BRASS, 'Metal', pos=(.5, 1.2, .04), bevel=.004, seg=2)
    m.box((.24, .02, .012), '2a2420', 'Paint', pos=(.5, 1.2, .042), bevel=0)
    m.box((.86, .18, .006), BRASS, 'Metal', pos=(.5, .1, .038), bevel=.003)
    return m


def neon_coo():
    """Neon outline of a coo head with horns, for the gable wall."""
    m = Model('NeonCoo', 'Shop', ao=0)
    pts = [(math.sin(a) * .9, .1 + math.cos(a) * .75, 0) for a in [i / 24 * math.tau for i in range(25)]]
    m.tube(pts, .035, 'ffd86a', 'Emit', seg=8)
    for s in (-1, 1):
        m.tube([(s * .7, .6, 0), (s * 1.3, .7, 0), (s * 1.6, 1.2, 0)], .035, 'ffd86a', 'Emit', seg=8, curve=4)
        m.tube([(s * .35, .1, 0), (s * .35, -.05, 0)], .05, 'ff8fb4', 'Emit', seg=8)
    m.tube([(-.5, .9, 0), (-.2, .4, 0), (0, .75, 0), (.2, .4, 0), (.5, .9, 0)], .035, 'ff8fb4', 'Emit', seg=8, curve=3)
    m.tube([(math.sin(a) * .45, -.35 + math.cos(a) * .25, 0) for a in [i / 16 * math.tau for i in range(17)]], .035, 'ff8fb4', 'Emit', seg=8)
    m.box((3.6, 2.4, .04), '1c1a1e', 'Paint', pos=(0, .2, -.08), bevel=.02)
    sweep(m, [(0, -.03), (.06, -.03), (.06, .0), (.03, .02), (0, .01)], rect(3.6, 2.4, 0, .2), OAKD, 'Wood', pos=(0, 0, -.08))
    # stand-offs
    for x in (-1.6, 1.6):
        for y in (-.85, 1.25):
            m.cyl(.02, .06, CHROME, 'Metal', pos=(x, y, -.05), rot=(90, 0, 0), seg=8)
    return m


# ---- small props ------------------------------------------------------------------------------------------
def terracotta(m, r=.2, h=.36, color=TERRA, mat='Paint', glaze=None):
    prof = [(0, .005), (r * .72, 0), (r * .78, .02), (r * .95, h * .78), (r * 1.08, h * .8), (r * 1.1, h * .86), (r * 1.1, h), (r * 1.0, h), (r * .98, h * .9)]
    m.lathe(prof + [(0, h * .9)], color, mat, seg=24)
    if glaze:
        # a glaze band standing a few mm proud of the pot (a hair-thin one flickers against the clay at a distance)
        def side(y): return r * (.78 + .17 * (y - .02) / (h * .78 - .02))
        y0, y1 = h * .1, h * .74
        m.lathe([(side(y0) - .002, y0), (side(y1) - .002, y1), (side(y1) + .004, y1), (side(y0) + .004, y0)], glaze, 'Plastic', seg=24)


def plant(name='HeatherPot', kind='heather'):
    m = Model(name, 'Shop', ao=.6, aodist=.2)
    r = random.Random(7)
    if kind == 'heather':
        terracotta(m, .2, .36)
        m.cyl(.19, .02, '3a2a20', 'Paint', pos=(0, .335, 0), seg=20)
        # a rounded cushion of needle foliage, covered in short spires of tiny bells, green at the base, purple up top
        m.ball(.2, '4a5a30', 'Cloth', pos=(0, .4, 0), scale=(1.08, .5, 1.08), sub=2)
        m.ball(.15, '56683a', 'Cloth', pos=(.02, .46, -.02), scale=(1, .55, 1), sub=2)
        n = 70
        for i in range(n):
            a = i * 2.39996 + r.uniform(-.2, .2)
            d = .21 * math.sqrt((i + .5) / n)
            b = Vector((math.cos(a) * d, .4 + (.21 - d) * .7, math.sin(a) * d))
            out_ = Vector((math.cos(a) * d * .9, .1, math.sin(a) * d * .9)).normalized()
            t = b + (out_ * .5 + Vector((0, 1, 0))).normalized() * r.uniform(.08, .15)
            c1 = hexc(r.choice(['b07ac8', 'c48ad6', 'a868c0', 'd09ae0', '9a5ab0']))
            g = hexc('5a6a3a')
            col_ = (lambda c1_, b_, t_: lambda c, fc: mixc(g, c1_, max(0, min(1, (c.y + (t_ - b_).length / 2) / ((t_ - b_).length * .45)))))(c1, b, t)
            M = Matrix.Translation((b + t) / 2) @ Vector((0, 1, 0)).rotation_difference(t - b).to_matrix().to_4x4()
            m.cyl(.02, (t - b).length, 'ffffff', 'Cloth', matrix=M, r2=.004, seg=5, smooth=True, colorfn=col_)
    else:  # spiky fern / snake plant in a glazed pot
        terracotta(m, .2, .36, color='e8dcc4', glaze='2f6f6a')
        m.cyl(.19, .02, '3a2a20', 'Paint', pos=(0, .335, 0), seg=20)
        for i in range(14):
            a = i / 14 * math.tau + r.uniform(-.2, .2)
            L = r.uniform(.5, .9)
            m.tube([(0, .35, 0), (math.cos(a) * .12, .35 + L * .5, math.sin(a) * .12), (math.cos(a) * .32, .35 + L, math.sin(a) * .32)],
                   [.04, .03, .005], r.choice(['4f8a3a', '5f9a4a', '3f7a2f']), 'Leaves', seg=6, curve=3, flat=.25)
    return m


def wool_bale():
    """A bale of fleece in hessian with red straps. Sits on y = 0 (it used to be centred on it)."""
    m = Model('WoolBale', 'Shop', ao=.6, aodist=.3)
    m.box((.9, .52, .6), 'b59c70', 'Cloth', pos=(0, .26, 0), bevel=.09, seg=3, uvs=3)
    m.box((.82, .12, .52), 'efe6d2', 'Knit', pos=(0, .55, 0), bevel=.06, seg=3, uvs=3)
    for x in (-.25, .25):
        m.box((.06, .54, .62), RED, 'Cloth', pos=(x, .265, 0), bevel=.03, seg=2)
    m.box((.92, .04, .62), RED, 'Cloth', pos=(0, .26, 0), bevel=.015)
    return m


def crate():
    m = Model('Crate', 'Shop', ao=.6, aodist=.3)
    for y in (.05, .25, .45):
        for s in (-1, 1):
            m.box((.8, .15, .02), 'c79a62', 'Wood', pos=(0, y + .045, s * .29), bevel=.005, vary=.1, grain=0)
            m.box((.02, .15, .56), 'c79a62', 'Wood', pos=(s * .39, y + .045, 0), bevel=.005, vary=.1, grain=2)
    m.box((.76, .02, .56), 'b38a56', 'Wood', pos=(0, .01, 0))
    for s in (-1, 1):
        for t in (-1, 1):
            m.box((.05, .6, .05), '9a7246', 'Wood', pos=(s * .37, .3, t * .27), bevel=.006, grain=1)
            for y in (.1, .3, .5):
                m.cyl(.005, .004, '3a3430', 'Metal', pos=(s * .37, y, t * .3), rot=(90, 0, 0), seg=6)
    m.text('WEE COOS', .07, '3a2a20', pos=(0, .3, .301), rot=(0, 180, 0), depth=.004)
    # wood wool and a couple of balls of yarn peeking out
    m.ball(.3, 'd9b878', 'Cloth', pos=(0, .5, 0), scale=(1.2, .25, .85), sub=2)
    m.ball(.09, 'efe6d2', 'Knit', pos=(-.15, .56, .05), uvs=6)
    m.ball(.08, RED, 'Knit', pos=(.14, .56, -.06), uvs=6)
    return m


def barrel():
    """A whisky cask: staves, a bung, four iron hoops."""
    m = Model('Barrel', 'Shop', ao=.6, aodist=.3)
    prof = [(0, .015), (.265, .015), (.268, .0), (.3, .2), (.31, .4), (.3, .6), (.268, .8), (.265, .79), (.262, .77), (0, .77)]
    st = 18

    def staves(c, fc):
        a = math.atan2(c.z, c.x)
        k = int((a + math.pi) / (2 * math.pi) * st) % st
        f = .9 + .2 * ((k * 7919) % 11) / 10
        return tuple(min(1, x * f) for x in fc)
    m.lathe(prof, 'a0703e', 'Wood', seg=st * 2, smooth=True, colorfn=staves, grain=1)
    m.cyl(.262, .02, '7a5432', 'Wood', pos=(0, .775, 0), seg=36)
    for y in (.07, .27, .53, .73):
        r_ = .3 + .012 if .2 < y < .6 else .285
        m.cyl(r_ + .006, .045, IRON, 'Metal', pos=(0, y, 0), seg=36, caps=False)
    m.cyl(.025, .02, '5a3a22', 'Wood', pos=(.0, .4, .31), rot=(90, 0, 0), seg=10)
    # deep enough that its face stands clear of the curved staves everywhere (a thin one half-sinks and flickers)
    m.text('12', .06, 'efe6d2', pos=(0, .62, .302), rot=(0, 180, 0), depth=.012)
    return m


def bench():
    m = Model('Bench', 'Shop', ao=.6, aodist=.3)
    m.box((1.6, .055, .4), OAK, 'Wood', pos=(0, .4525, 0), bevel=.014, seg=2, grain=0)
    leg = [(-.17, 0), (-.08, 0), (-.06, .06), (.06, .06), (.08, 0), (.17, 0), (.12, .2), (.15, .425), (-.15, .425), (-.12, .2)]
    for s in (-1, 1):
        prism_x(m, [(x, y) for x, y in leg], s * .7 - .028, s * .7 + .028, OAKD, 'Wood')
    m.box((1.32, .07, .04), OAKD, 'Wood', pos=(0, .16, 0), bevel=.01, grain=0)
    for s in (-1, 1):
        m.box((.03, .1, .05), OAK, 'Wood', pos=(s * .76, .16, 0), bevel=.006, taper=.6)
    return m


def frame(w=1.0, h=.75, name='Frame'):
    """Gilded picture frame with a moulded profile; the game drops a painting on the inner quad (w x h at z = 0)."""
    m = Model(name, 'Shop', ao=.5, aodist=.08)
    prof = [(-.008, .004), (.0, .012), (.012, .016), (.02, .03), (.035, .034), (.05, .026), (.062, .03), (.07, .02), (.07, -.025), (-.008, -.025)]
    sweep(m, prof, rect(w, h), 'c9973a', 'Metal')
    sweep(m, [(-.012, .002), (-.004, .002), (-.004, .01), (-.012, .008)], rect(w, h), '8a6a2a', 'Metal')
    return m


# ---- the Bothy --------------------------------------------------------------------------------------------
def bothy():
    """Office furniture for Old Hamish's bothy."""
    out = []
    # partner's desk: the player sees the panelled front (+z); Hamish sits on the -z side with the drawers
    m = Model('Desk', 'Shop', ao=.6, aodist=.3)
    m.box((1.8, .06, .9), WALNUT, 'Wood', pos=(0, .79, 0), bevel=.02, seg=2, grain=0)
    m.box((1.5, .006, .64), '1f4a32', 'Cloth', pos=(0, .822, 0), bevel=.002)
    sweep(m, [(0, -.002), (.01, -.002), (.01, .004), (0, .004)], rect(1.5, .64), 'c9a04a', 'Metal', matrix=Matrix.Translation((0, .822, 0)) @ Matrix.Rotation(-math.pi / 2, 4, 'X'))
    for s in (-1, 1):
        m.box((.5, .72, .84), '6a4428', 'Wood', pos=(s * .62, .4, 0), bevel=.012, grain=1)
        m.box((.52, .06, .86), WALNUT, 'Wood', pos=(s * .62, .03, 0), bevel=.01)
        for y in (.2, .45, .66):
            m.box((.44, .2 if y < .6 else .16, .018), '7a5030', 'Wood', pos=(s * .62, y, -.429), bevel=.008, seg=2, grain=0)
            m.box((.1, .016, .02), BRASS, 'Metal', pos=(s * .62, y, -.445), bevel=.005)
        raised_panel(m, .42, .6, (s * .62, .42, .42), '7a5030', 'Wood')
    m.box((.74, .5, .03), '6a4428', 'Wood', pos=(0, .5, .36), bevel=.008)
    raised_panel(m, .64, .38, (0, .5, .375), '7a5030', 'Wood')
    # brass name plate for the player
    m.box((.24, .04, .006), BRASS, 'Metal', pos=(0, .79, .454), bevel=.003, seg=2)
    m.text('HAMISH', .024, INK, pos=(0, .789, .4575), rot=(0, 180, 0), depth=.002)
    # banker's lamp
    m.box((.16, .025, .1), BRASS, 'Metal', pos=(-.62, .837, -.2), bevel=.008, seg=2)
    m.beam((-.62, .85, -.2), (-.62, 1.08, -.2), .009, BRASS, 'Metal', seg=8)
    m.lathe([(.0, 0), (.035, 0), (.035, .006), (.0, .01)], BRASS, 'Metal', pos=(-.62, 1.08, -.2), seg=12)
    m.lathe([(.04, .12), (.12, .06), (.14, .02), (.14, 0), (.13, 0), (.11, .05), (.035, .1)], '1f6a3a', 'Glass', pos=(-.62, 1.06, -.2), scale=(1, 1, .55), seg=24)
    m.lathe([(.12, .005), (.03, .09), (.0, .09), (0, .005)], 'fff1c8', 'Emit', pos=(-.62, 1.06, -.2), scale=(1, 1, .5), seg=16)
    # ledger, ink and quill, a mug of tea and a typewriter facing Hamish
    m.box((.34, .03, .24), '6a2a2a', 'Cloth', pos=(-.15, .84, .05), rot=(0, 12, 0), bevel=.006)
    m.box((.32, .012, .22), 'f4ecd8', 'Paint', pos=(-.15, .861, .05), rot=(0, 12, 0), bevel=.003)
    m.cyl(.03, .04, '1a1d22', 'Glass', pos=(.12, .845, .15), seg=12, bevel=.006)
    m.tube([(.12, .86, .15), (.16, .95, .12), (.22, 1.02, .08)], [.004, .006, .012], 'f2ecd8', 'Cloth', curve=3, flat=.3)
    m.lathe([(0, 0), (.04, 0), (.045, .09), (.04, .09), (.036, .01), (0, .01)], 'f1e7d3', 'Plastic', pos=(.32, .825, .14), seg=16)
    m.cyl(.036, .006, '5a3018', 'Paint', pos=(.32, .9, .14), seg=12)
    m.torus(.025, .007, 'f1e7d3', 'Plastic', pos=(.368, .87, .14), rot=(90, 0, 0), seg=10, rs=5)
    # typewriter
    m.box((.4, .1, .3), '2b2b2e', 'Plastic', pos=(.45, .87, -.15), bevel=.03, seg=2)
    m.box((.4, .08, .14), '2b2b2e', 'Plastic', pos=(.45, .93, -.05), rot=(-30, 0, 0), bevel=.025, seg=2)
    for r_ in range(3):
        for c_ in range(8):
            m.cyl(.011, .012, 'efe6d2', 'Plastic', pos=(.31 + c_ * .04, .9 + r_ * .015, -.24 + r_ * .028), seg=8)
    m.cyl(.03, .5, '1a1a1c', 'Plastic', pos=(.45, .96, -.02), rot=(0, 0, 90), seg=12)
    m.box((.26, .2, .004), 'faf4e6', 'Paint', pos=(.45, 1.06, -.01), rot=(-10, 0, 0), bevel=0)
    out.append(m)

    # swivel captain's chair, back on the -z side
    m = Model('Chair', 'Shop', ao=.6, aodist=.3)
    m.cyl(.28, .05, '6a4428', 'Wood', pos=(0, .47, 0), seg=28, bevel=.015)
    m.cyl(.26, .06, 'ffffff', 'TartanRed', pos=(0, .525, .01), seg=28, bevel=.025, uvs=2)
    # bow back with spindles and a curved arm rail
    m.torus(.3, .025, '6a4428', 'Wood', pos=(0, .78, -.0), arc=.5, rot=(0, 180, 0), seg=16, rs=8)
    for i in range(7):
        a = math.pi * (i + .5) / 7
        p = Vector((math.cos(a) * .28, 0, -math.sin(a) * .28))
        m.beam(p + Vector((0, .49, 0)), p * 1.05 + Vector((0, 1.22, 0)), .011, '6a4428', 'Wood', seg=6)
    m.tube([(math.cos(math.pi * t / 10) * .29, 1.22, -math.sin(math.pi * t / 10) * .29) for t in range(11)], .035, '6a4428', 'Wood', seg=8, flat=.5)
    for s in (-1, 1):
        m.ball(.03, '6a4428', 'Wood', pos=(s * .3, .78, .0), scale=(1, .8, 1.3))
    m.cyl(.04, .36, IRON, 'Metal', pos=(0, .27, 0), seg=10)
    for i in range(5):
        a = i / 5 * math.tau
        e = Vector((math.cos(a) * .28, .05, math.sin(a) * .28))
        m.beam((0, .1, 0), e, .022, IRON, 'Metal', seg=6)
        m.ball(.025, '15120e', 'Plastic', pos=e - Vector((0, .025, 0)))
    out.append(m)

    # fireplace: whitewashed rubble surround round a real (hollow) firebox, oak mantel beam, slate hearth
    m = Model('Fireplace', 'Shop', ao=.6, aodist=.4)
    r = random.Random(3)
    ow, oy0, oy1, zf = 1.0, .08, .88, .25          # opening and front face
    # chimney breast above the mantel, plastered
    plaster(m, (1.4, 2.0, .4), (0, 2.5, -.05), sub=3)
    m.box((1.48, .08, .44), LIME, 'Stone', pos=(0, 3.46, -.04), bevel=.02, uvs=.5)
    # back and cheeks of the firebox, sooty
    m.box((2.0, 1.4, .1), '3a3430', 'Stone', pos=(0, .7, -.2), bevel=0, uvs=.5)
    m.box((ow, oy1 - oy0, .02), '1c1816', 'Paint', pos=(0, (oy0 + oy1) / 2, -.14), bevel=0)
    for s in (-1, 1):
        m.box((.04, oy1 - oy0, .42), '2a2420', 'Paint', pos=(s * (ow / 2 + .02), (oy0 + oy1) / 2, .04), rot=(0, s * 12, 0), bevel=0)
    m.box((ow + .1, .04, .42), '231e1b', 'Paint', pos=(0, oy1 + .02, .04), bevel=0)
    m.box((ow, .06, .42), '2e2724', 'Stone', pos=(0, oy0 - .03, .04), bevel=0, uvs=.5)
    # stone jambs, a lintel stone, shoulders, all limewashed with a little colour in each stone
    def stone(sz, p, base=None):
        c = hexc(r.choice(['d8cfbd', 'cfc5b2', 'e2dacb', 'c6bba6', 'd6cab2', 'bfb39e']))
        m.box(sz, c, 'Stone', pos=p, bevel=.018, seg=1, uvs=.5, vary=.03, jit=.006, rot=(r.uniform(-1.5, 1.5), 0, r.uniform(-2, 2)))
    for s in (-1, 1):
        y = 0
        while y < oy1 - .02:
            hh = min(r.uniform(.13, .22), oy1 + .02 - y)
            x = ow / 2 + .005
            while x < .96:
                ww_ = min(r.uniform(.14, .3), .965 - x)
                if ww_ > .04:
                    stone((ww_ - .016, hh - .016, .34), (s * (x + ww_ / 2), y + hh / 2, zf - .17 + r.uniform(-.012, .012)))
                x += ww_
            y += hh
    # lintel: one long stone, two shorter stones either end
    stone((1.2, .3, .35), (0, oy1 + .17, zf - .17))
    for s in (-1, 1):
        stone((.33, .3, .34), (s * .79, oy1 + .17, zf - .17))
    # oak mantel beam with corbels
    m.box((2.3, .16, .4), OAKD, 'Wood', pos=(0, 1.42, .16), bevel=.025, seg=2, grain=0)
    for s in (-1, 1):
        m.box((.14, .2, .2), OAKD, 'Wood', pos=(s * .9, 1.24, .25), bevel=.015, seg=1, taper=(1, .5))
    # slate hearth
    m.box((1.9, .05, .5), '4a4a4e', 'Stone', pos=(0, .025, .17), bevel=.012, seg=2, uvs=.5)
    # iron fire basket and logs (the Flames model sits on these)
    for s in (-1, 1):
        m.beam((s * .3, .06, .14), (s * .3, .28, .2), .015, IRON, 'Metal', seg=6)
        m.ball(.028, BRASS, 'Metal', pos=(s * .3, .3, .2))
    m.box((.56, .1, .3), IRON, 'Metal', pos=(0, .14, .05), bevel=.01)
    for i in range(4):
        m.box((.6, .01, .012), IRON, 'Metal', pos=(0, .19, -.07 + i * .08), bevel=0)
    for i, (a, b_) in enumerate((((-.25, .22, .08), (.2, .24, .0)), ((-.18, .22, -.04), (.28, .26, .1)), ((-.05, .3, .02), (.1, .3, -.08)))):
        m.beam(a, b_, .045, '5a3a22', 'Wood', seg=8)
    # on the mantel: candlesticks, a carriage clock, a dram
    for s in (-1, 1):
        x = s * .8
        m.lathe([(0, 0), (.05, 0), (.05, .012), (.02, .03), (.015, .14), (.03, .16), (.03, .17), (0, .17)], BRASS, 'Metal', pos=(x, 1.5, .2), seg=12)
        m.cyl(.014, .14, 'f6efe0', 'Paint', pos=(x, 1.74, .2), seg=8)
        m.lathe([(0, 0), (.009, .01), (0, .035)], 'ffc860', 'Emit', pos=(x, 1.81, .2), seg=6)
    m.box((.16, .2, .09), BRASS, 'Metal', pos=(.0, 1.6, .18), bevel=.012, seg=2)
    m.cyl(.055, .01, 'f4ecd8', 'Paint', pos=(0, 1.61, .227), rot=(90, 0, 0), seg=16)
    m.torus(.03, .006, BRASS, 'Metal', pos=(0, 1.71, .18), rot=(0, 0, 90), seg=10, rs=5)
    m.lathe([(0, 0), (.025, 0), (.03, .06), (0, .06)], 'e8eef0', 'Glass', pos=(.45, 1.5, .22), seg=10)
    m.cyl(.026, .025, 'c88a2a', 'Emit', pos=(.45, 1.515, .22), seg=10)
    out.append(m)

    m = Model('Flames', 'Shop', ao=0)
    fr = random.Random(9)

    def heat(lo, hi):
        lo, hi = hexc(lo), hexc(hi)
        return lambda c, fc: mixc(lo, hi, max(0, min(1, (c.y - .2) / .4)))
    for i, (x, hgt) in enumerate(((-.22, .3), (-.11, .44), (.0, .52), (.12, .4), (.23, .28))):
        tw = fr.uniform(-.07, .07)
        z = .1 + fr.uniform(-.03, .03)
        m.tube([(x, .19, z), (x - tw * .3, .19 + hgt * .3, z), (x + tw * .6, .19 + hgt * .7, z + .01), (x + tw, .19 + hgt, z + .02)],
               [.085, .07, .035, .002], 'ffffff', 'Emit', seg=10, curve=4, flat=.4, colorfn=heat('ffb030', 'ff5a14'))
    for i, (x, hgt) in enumerate(((-.15, .22), (-.03, .32), (.09, .26), (.19, .16))):
        tw = fr.uniform(-.05, .05)
        m.tube([(x, .19, .17), (x + tw * .4, .19 + hgt * .45, .175), (x + tw, .19 + hgt, .18)],
               [.06, .035, .002], 'ffffff', 'Emit', seg=8, curve=4, flat=.45, colorfn=heat('fff2b0', 'ffb83a'))
    m.box((.52, .04, .24), 'ff4a10', 'Emit', pos=(0, .2, .1), bevel=.015, seg=2)
    for i in range(14):
        m.ball(.018, fr.choice(['ff7a20', 'ffb040', 'e8400c']), 'Emit', pos=(fr.uniform(-.24, .24), .225, fr.uniform(.0, .2)), scale=(1, .6, 1))
    out.append(m)

    m = Model('RecordPlayer', 'Shop', ao=.6, aodist=.3)
    m.box((.66, .62, .46), '6a4428', 'Wood', pos=(0, .38, 0), bevel=.015, seg=2)
    for s in (-1, 1):
        raised_panel(m, .27, .44, (s * .15, .38, .23), '7a5030', 'Wood', depth=.014)
        m.cyl(.012, .02, BRASS, 'Metal', pos=(s * .03, .38, .255), rot=(90, 0, 0), seg=8)
    for s in (-1, 1):
        for t in (-1, 1):
            m.lathe([(0, 0), (.02, 0), (.03, .03), (.02, .07), (0, .07)], WALNUT, 'Wood', pos=(s * .29, 0, t * .19), seg=8)
    m.box((.7, .03, .5), WALNUT, 'Wood', pos=(0, .705, 0), bevel=.01, seg=2)
    m.box((.55, .07, .42), '5a3a22', 'Wood', pos=(0, .755, 0), bevel=.012, seg=2)
    m.cyl(.18, .012, '1a1416', 'Plastic', pos=(-.05, .796, 0), seg=32)
    for rr in (.15, .11):
        m.torus(rr, .002, '2a2426', 'Plastic', pos=(-.05, .803, 0), seg=32, rs=3)
    m.cyl(.055, .014, 'b23a3a', 'Paint', pos=(-.05, .798, 0), seg=16)
    m.cyl(.01, .03, CHROME, 'Metal', pos=(-.05, .81, 0), seg=8)
    m.tube([(.2, .8, .15), (.15, .83, .05), (.02, .82, -.04)], .008, CHROME, 'Metal', curve=3)
    m.tube([(.2, .8, -.15), (.22, .95, -.1), (.1, 1.1, .0), (-.1, 1.25, .1)], [.022, .032, .05, .07], BRASS, 'Metal', curve=3)
    m.lathe([(.07, 0), (.1, .05), (.16, .14), (.25, .25), (.3, .3), (.32, .315), (.31, .318), (.06, .01)], BRASS, 'Metal', pos=(-.1, 1.25, .1), rot=(-40, 0, 0), seg=24)
    m.lathe([(.06, .012), (.3, .312), (.29, .314), (.05, .014)], '7a5a1a', 'Metal', pos=(-.1, 1.25, .1), rot=(-40, 0, 0), seg=24)
    out.append(m)

    m = Model('Plinth', 'Shop', ao=.5, aodist=.2)
    m.box((.5, .1, .5), 'e8e0d0', 'Stone', pos=(0, .05, 0), bevel=.02, seg=2, uvs=.5)
    m.box((.44, .05, .44), 'efe8da', 'Stone', pos=(0, .125, 0), bevel=.015, seg=2, uvs=.5)
    m.box((.36, .68, .36), 'f1eadc', 'Stone', pos=(0, .49, 0), bevel=.012, seg=2, uvs=.5)
    raised_panel(m, .26, .5, (0, .49, .18), 'e6dccb', 'Stone', depth=.01)
    m.box((.44, .05, .44), 'efe8da', 'Stone', pos=(0, .855, 0), bevel=.015, seg=2, uvs=.5)
    m.box((.5, .05, .5), 'e8e0d0', 'Stone', pos=(0, .905, 0), bevel=.015, seg=2, uvs=.5)
    m.box((.4, .03, .4), '7a1e2e', 'Cloth', pos=(0, .945, 0), bevel=.012, seg=2)
    m.box((.22, .07, .008), BRASS, 'Metal', pos=(0, .7, .195), bevel=.004, seg=2)
    out.append(m)

    # wing-back armchair in hunting-green tartan on turned oak feet; seat cushion top .45
    m = Model('Armchair', 'Shop', ao=.6, aodist=.3)
    T = 'TartanGreen'
    m.box((.84, .26, .74), 'ffffff', T, pos=(0, .25, .02), bevel=.05, seg=2, uvs=2)
    m.box((.62, .1, .6), 'ffffff', T, pos=(0, .4, .06), bevel=.045, seg=3, uvs=2)
    m.box((.84, .72, .18), 'ffffff', T, pos=(0, .72, -.31), rot=(-6, 0, 0), bevel=.07, seg=2, uvs=2)
    m.box((.6, .42, .1), 'ffffff', T, pos=(0, .7, -.2), rot=(-8, 0, 0), bevel=.05, seg=2, uvs=2)
    for s in (-1, 1):
        m.box((.13, .2, .72), 'ffffff', T, pos=(s * .38, .48, .02), bevel=.05, seg=2, uvs=2)
        m.cyl(.085, .74, 'ffffff', T, pos=(s * .4, .6, .02), rot=(90, 0, 0), seg=16, uvs=2)
        m.cyl(.088, .02, '1f3a2a', 'Cloth', pos=(s * .4, .6, .39), rot=(90, 0, 0), seg=16)
        # wings
        prism_x(m, [(-.4, .55), (-.2, .62), (-.1, .8), (-.12, 1.0), (-.28, 1.06), (-.4, 1.04)], s * .42 - .05, s * .42 + .04, 'ffffff', T, uvs=2)
        for t in (-1, 1):
            m.lathe([(0, 0), (.022, 0), (.032, .05), (.026, .1), (.035, .12), (0, .12)], WALNUT, 'Wood', pos=(s * .36, 0, t * .3), seg=10)
    m.box((.84, .03, .02), '1f3a2a', 'Cloth', pos=(0, .38, .39), bevel=.01)
    out.append(m)

    m = Model('Rug', 'Shop', ao=0)
    m.box((3.0, .01, 2.0), 'ffffff', 'TartanRed', pos=(0, .005, 0), bevel=0, uvs=1.2)
    for s in (-1, 1):
        m.box((3.0, .012, .05), '5a1a1a', 'Cloth', pos=(0, .006, s * .985), bevel=.003)
        for i in range(40):
            m.box((.012, .004, .06), 'e8dcc0', 'Cloth', pos=(s * 1.53, .003, -.975 + i * 1.95 / 39), bevel=0)
    out.append(m)
    return out


def cowbell():
    """The golden bells hidden round the shop."""
    m = Model('GoldenBell', 'Shop', ao=.3, aodist=.05)
    m.lathe([(0, .16), (.04, .16), (.05, .13), (.07, .04), (.085, 0), (.08, -.006), (0, -.006)], 'f2c040', 'Metal', seg=24)
    m.torus(.025, .007, 'f2c040', 'Metal', pos=(0, .175, 0), rot=(0, 0, 90), rs=6)
    m.ball(.022, 'b8860b', 'Metal', pos=(0, -.012, 0))
    m.torus(.05, .012, 'b23a3a', 'Cloth', pos=(0, .155, 0), rs=6)
    return m


def bagpipe_bomb():
    """A grumpy set of bagpipes that wheezes, swells, then blasts the pile apart."""
    m = Model('Bagpipes', 'Shop', ao=.4, aodist=.1)
    m.ball(.11, 'ffffff', 'TartanRed', scale=(1.0, .8, 1.2), uvs=10)
    for i, (dx, L) in enumerate(((-.03, .28), (.02, .24), (.07, .2))):
        a = Vector((dx, .06, -.04))
        tip = a + Vector((dx * .5, L, -.08))
        m.beam(a, tip, .012, '2b201a', 'Wood', seg=8)
        m.cyl(.018, .03, 'f2ecd8', 'Plastic', pos=tip, seg=10)
    m.beam((0, -.02, .1), (0, -.14, .2), .012, '2b201a', 'Wood', seg=8)
    for s in (-1, 1):
        m.ball(.02, 'ffffff', 'Plastic', pos=(s * .045, .04, .125), scale=(1, 1, .5))
        m.ball(.01, '17110f', 'Plastic', pos=(s * .045, .035, .135), scale=(1, 1, .5))
        m.box((.05, .012, .01), '17110f', 'Paint', pos=(s * .045, .07, .13), rot=(0, 0, s * 20), bevel=.003)
    return m


def coin():
    m = Model('Coin', 'Shop', ao=0)
    m.cyl(.03, .006, 'f2c040', 'Metal', rot=(90, 0, 0), seg=20, bevel=.002)
    m.prism(star_outline(.016), .002, 'f8d870', 'Metal', pos=(0, 0, .004))
    return m


def lorry():
    """The delivery lorry outside the loading door that dumped the coos: its back end, doors swung open."""
    m = Model('Lorry', 'Shop', ao=.6, aodist=.8)
    # box body with ribbed sides
    m.box((2.5, 2.5, 4.0), 'f4efe6', 'Paint', pos=(0, 1.95, 0), bevel=.04, seg=2)
    for i in range(9):
        for s in (-1, 1):
            m.box((.02, 2.3, .05), 'e6e0d4', 'Paint', pos=(s * 1.255, 1.95, -1.8 + i * .45), bevel=.008)
    m.box((2.56, .48, 4.04), RED, 'Paint', pos=(0, 1.0, 0), bevel=.02)
    m.text('HIGHLAND HAULAGE', .2, 'f4efe6', pos=(1.285, 1.0, -.2), rot=(0, -90, 0), depth=.01)
    m.text('HIGHLAND HAULAGE', .2, 'f4efe6', pos=(-1.285, 1.0, -.2), rot=(0, 90, 0), depth=.01)
    # dark load space (the coos came out of here), floor, rear frame
    m.box((2.3, 2.2, .04), '2a2522', 'Paint', pos=(0, 2.0, 1.6), bevel=0)
    m.box((2.3, .06, .42), '5a4a3a', 'Wood', pos=(0, .88, 1.78), bevel=.005)
    for s in (-1, 1):
        m.box((.1, 2.5, .1), '9a9da2', 'Metal', pos=(s * 1.215, 1.95, 1.97), bevel=.015)   # stands proud of the body sides
    m.box((2.51, .12, .1), '9a9da2', 'Metal', pos=(0, 3.15, 1.97), bevel=.015)
    m.box((2.51, .14, .12), '3a3632', 'Metal', pos=(0, .78, 1.97), bevel=.02)
    # doors open flat against the sides
    for s in (-1, 1):
        m.box((.04, 2.3, 1.18), 'f4efe6', 'Paint', pos=(s * 1.29, 1.95, 1.4), bevel=.01)
        for y in (1.3, 2.6):
            m.box((.03, .05, 1.1), '9a9da2', 'Metal', pos=(s * 1.315, y, 1.4), bevel=.008)
    # bumper, lights, plate, mudflaps, wheels
    m.box((2.4, .14, .1), '2a2826', 'Metal', pos=(0, .5, 2.0), bevel=.02)
    for s in (-1, 1):
        m.box((.26, .14, .04), 'c8302c', 'Emit', pos=(s * .95, .66, 2.02), bevel=.01)
        m.box((.1, .14, .04), 'ffb040', 'Emit', pos=(s * .72, .66, 2.02), bevel=.01)
        m.box((.5, .5, .02), '1a1816', 'Plastic', pos=(s * 1.0, .35, 1.6), bevel=.005)
    m.box((.5, .11, .01), 'f2c43a', 'Paint', pos=(0, .5, 2.055), bevel=.003)
    m.text('C00 5RT', .07, '1a1816', pos=(0, .5, 2.06), rot=(0, 180, 0), depth=.003)
    for s in (-1, 1):
        for z in (-1.2, 1.0):
            m.cyl(.45, .3, '1a1816', 'Plastic', pos=(s * 1.1, .45, z), rot=(0, 0, 90), seg=24, bevel=.04)
            m.cyl(.22, .31, '8a8d92', 'Metal', pos=(s * 1.1, .45, z), rot=(0, 0, 90), seg=16, bevel=.02)
    return m


# ---- set dressing (new, optional: Build.cs places them only if the lead adds them) ----------------------
def sack():
    """A plump hessian sack of oats, tied at the neck. Pivot on the floor."""
    m = Model('Sack', 'Shop', ao=.6, aodist=.25)
    m.lathe([(0, 0), (.2, .0), (.25, .05), (.26, .25), (.22, .42), (.12, .5), (.05, .53), (.06, .6), (.09, .66), (0, .62)],
            'c8b48a', 'Cloth', seg=16, scale=(1, 1, .75), curve=3)
    m.torus(.055, .012, '8a6a3a', 'Cloth', pos=(0, .54, 0), scale=(1, 1, .75), seg=12, rs=5)
    m.text('OATS', .08, '6a2a2a', pos=(0, .25, .2), rot=(0, 180, 0), depth=.003)
    return m


def bunting(span=4.0, sag=.45, n=13):
    """A string of pennants: tartan, cream and green. Pivot at the left end, hangs along +x, faces +z."""
    m = Model('Bunting', 'Shop', ao=0)
    pts = []
    for i in range(21):
        t = i / 20
        pts.append((t * span, -sag * 4 * t * (1 - t), 0))
    m.tube(pts, .005, 'e8dcc0', 'Cloth', seg=4)
    mats = ['TartanRed', 'Cloth', 'TartanGreen', 'Cloth']
    cols = ['ffffff', 'f1e7d3', 'ffffff', '2f4a36']
    for i in range(n):
        t = (i + .5) / n
        x = t * span
        y = -sag * 4 * t * (1 - t)
        k = i % 4
        for z, f in ((.0012, (0, 1, 2)), (-.0012, (2, 1, 0))):
            m.poly([(x - .11, y, z), (x + .11, y, z), (x, y - .26, z)], [f], cols[k], mats[k], recalc=False,
                   uvl=[(x * 2, 0), (x * 2 + .44, 0), (x * 2 + .22, -.52)])
    return m


def log_basket():
    """Wicker basket of split logs for the hearth side. Pivot on the floor."""
    m = Model('LogBasket', 'Shop', ao=.6, aodist=.2)
    m.lathe([(0, .02), (.2, .02), (.24, .1), (.27, .34), (.28, .36), (.25, .36), (.22, .12), (.0, .06)], 'a8804a', 'Cloth', seg=20, scale=(1.3, 1, 1))
    for i in range(6):
        m.torus(.255 + i * .004, .006, '8a6a3a', 'Cloth', pos=(0, .1 + i * .05, 0), scale=(1.3, 1, 1), seg=24, rs=4)
    r = random.Random(4)
    for i in range(7):
        a = Vector((r.uniform(-.22, .1), .3 + (i % 3) * .07, r.uniform(-.12, .12)))
        b = a + Vector((.32, r.uniform(-.04, .06), r.uniform(-.06, .06)))
        m.beam(a, b, r.uniform(.04, .06), '6a4a2e', 'Wood', seg=7)
    m.torus(.12, .015, '8a6a3a', 'Cloth', pos=(0, .4, 0), rot=(90, 0, 0), arc=.5, seg=10, rs=5)
    return m


def bookcase():
    """Tall oak bookcase for the Bothy: 1.0 x 2.0, 0.32 deep, books in tartan and leather. Pivot floor centre, faces +z."""
    m = Model('Bookcase', 'Shop', ao=.65, aodist=.35)
    w, h, d = 1.0, 2.0, .32
    for s in (-1, 1):
        m.box((.04, h, d), '6a4428', 'Wood', pos=(s * (w / 2 - .02), h / 2, 0), bevel=.008, grain=1)
    m.box((w - .08, .03, d - .01), '6a4428', 'Wood', pos=(0, h - .015, 0), bevel=.008, grain=0)   # between the sides
    m.box((w + .06, .06, d + .04), WALNUT, 'Wood', pos=(0, h + .03, .01), bevel=.015, seg=2, grain=0)
    m.box((w - .02, .09, .02), WALNUT, 'Wood', pos=(0, .045, d / 2 - .02), bevel=.006)
    m.box((w - .08, h - .1, .015), '5a3a22', 'Wood', pos=(0, h / 2, -d / 2 + .008), bevel=0)
    r = random.Random(12)
    shelves = [.09, .55, 1.0, 1.45]
    for y in shelves + [h - .03]:
        if y > .09:
            m.box((w - .08, .025, d - .03), '7a5030', 'Wood', pos=(0, y - .0125, -.005), bevel=.006, grain=0)
    cols = ['7a1e2e', '1f4a32', '2a3a5a', '6a4a2a', 'b23a3a', '3a2a20', 'c9a56e', '4a2a4a']
    for y in shelves:
        x = -w / 2 + .05
        while x < w / 2 - .1:
            bw = r.uniform(.03, .06)
            bh = r.uniform(.24, .36)
            if r.random() < .08:
                x += .05
                continue
            tilt = 0 if r.random() > .1 else 8
            mat = 'TartanRed' if r.random() < .1 else 'Cloth'
            m.box((bw, bh, r.uniform(.18, .22)), 'ffffff' if mat != 'Cloth' else r.choice(cols), mat, pos=(x + bw / 2, y + bh / 2, .0), rot=(0, 0, tilt), bevel=.004, vary=.08)
            if mat == 'Cloth' and r.random() < .5:
                m.box((bw + .006, .012, .17), 'd8a94a', 'Metal', pos=(x + bw / 2, y + bh * .8, .0), bevel=0)
            x += bw + .003
    return m


def rug_runner():
    """Tartan runner for the shop entrance, 4 x 1.2 m, fringed. Pivot centre, on the floor."""
    m = Model('RugRunner', 'Shop', ao=0)
    m.box((4.0, .01, 1.2), 'ffffff', 'TartanGreen', pos=(0, .005, 0), bevel=0, uvs=1.2)
    for s in (-1, 1):
        m.box((4.0, .012, .04), '1a2a20', 'Cloth', pos=(0, .006, s * .59), bevel=.003)
        for i in range(24):
            m.box((.06, .004, .012), 'e8dcc0', 'Cloth', pos=(s * 2.03, .003, -.575 + i * 1.15 / 23), bevel=0)
    return m


def side_table():
    """Wee round oak table for beside the armchair: a dram, a book, a tartan coaster. Pivot on the floor."""
    m = Model('SideTable', 'Shop', ao=.6, aodist=.25)
    m.cyl(.26, .03, '7a5030', 'Wood', pos=(0, .56, 0), seg=28, bevel=.01)
    m.lathe([(0, 0), (.03, 0), (.04, .04), (.025, .1), (.03, .3), (.02, .45), (.035, .5), (0, .5)], WALNUT, 'Wood', pos=(0, .045, 0), seg=10)
    for i in range(3):
        a = i / 3 * math.tau
        m.tube([(0, .1, 0), (math.cos(a) * .12, .06, math.sin(a) * .12), (math.cos(a) * .2, .0, math.sin(a) * .2)], [.025, .02, .015], WALNUT, 'Wood', seg=6, curve=3)
    m.cyl(.045, .006, 'ffffff', 'TartanRed', pos=(.08, .578, .06), seg=12, uvs=8)
    m.lathe([(0, 0), (.032, 0), (.034, .07), (.03, .07), (.028, .006), (0, .006)], 'e8eef0', 'Glass', pos=(.08, .581, .06), seg=12)
    m.cyl(.029, .025, 'c88a2a', 'Emit', pos=(.08, .6, .06), seg=12)
    m.box((.16, .035, .22), '1f4a32', 'Cloth', pos=(-.08, .593, -.04), rot=(0, 20, 0), bevel=.006)
    m.box((.158, .028, .2), 'f4ecd8', 'Paint', pos=(-.077, .593, -.04), rot=(0, 20, 0), bevel=.003)   # page edges just show
    return m


def coat_stand():
    """Turned oak coat stand with Hamish's tweed cap, a tartan scarf and a crook. Pivot on the floor."""
    m = Model('CoatStand', 'Shop', ao=.6, aodist=.3)
    m.lathe([(0, 1.85), (.03, 1.85), (.04, 1.8), (.022, 1.75), (.022, .35), (.035, .3), (.03, .2), (0, .2)], '6a4428', 'Wood', seg=10)
    m.ball(.04, '6a4428', 'Wood', pos=(0, 1.88, 0))
    for i in range(4):
        a = i / 4 * math.tau + .4
        m.tube([(0, .22, 0), (math.cos(a) * .2, .08, math.sin(a) * .2), (math.cos(a) * .3, .0, math.sin(a) * .3)], [.03, .025, .02], '6a4428', 'Wood', seg=6, curve=3)
        m.tube([(math.cos(a) * .02, 1.68, math.sin(a) * .02), (math.cos(a) * .1, 1.7, math.sin(a) * .1), (math.cos(a) * .13, 1.76, math.sin(a) * .13)],
               .01, BRASS, 'Metal', seg=6, curve=3)
        m.ball(.016, BRASS, 'Metal', pos=(math.cos(a) * .13, 1.765, math.sin(a) * .13))
    # tweed cap on top
    m.ball(.13, '7a6a55', 'Cloth', pos=(0, 1.9, .01), scale=(1.05, .3, 1.15), rot=(-8, 0, 0))
    m.ball(.1, '6e5f4b', 'Cloth', pos=(0, 1.885, .1), scale=(1.1, .15, .8), rot=(-14, 0, 0))
    # scarf over a hook, both tails hanging
    a = 1 / 4 * math.tau + .4
    hx, hz = math.cos(a) * .12, math.sin(a) * .12
    for k, (dx, L) in enumerate(((-.07, .75), (.06, .6))):
        m.tube([(hx, 1.75, hz), (hx + dx * .5, 1.65, hz + .05), (hx + dx, 1.75 - L, hz + .07)], .04, 'ffffff', 'TartanRed', seg=6, curve=3, flat=.25, uvs=4)
    # shepherd's crook leaning on it
    m.tube([(.25, 0, .15), (.08, 1.2, .05), (.06, 1.35, .04), (.12, 1.42, .03), (.17, 1.36, .03)], .014, '8a6a44', 'Wood', seg=6, curve=4)
    return m


def bothy_floor(w=8.0, d=12.0):
    """Oak floorboards for the Bothy (8 x 12 m, x from -4 to 4, z from -6 to 6), staggered ends, a little cupped.
    Pivot at the centre of the floor, top surface at y = 0. Boards run along z."""
    m = Model('BothyFloor', 'Shop', ao=0)
    r = random.Random(21)
    bw = .18
    nx = int(w / bw)
    tones = ['83552f', '7b4f2c', '8a5a33', '7f522e', '76492a', '8d5d35']
    m.box((w, .02, d), '2a1a10', 'Wood', pos=(0, -.012, 0), bevel=0)
    for i in range(nx):
        x = -w / 2 + (i + .5) * bw
        z = -d / 2 - r.uniform(0, 2.4)
        while z < d / 2:
            L = r.uniform(1.6, 3.2)
            z0, z1 = max(z, -d / 2), min(z + L, d / 2)
            if z1 - z0 > .05:
                m.box((bw - .006, .022, z1 - z0 - .006), r.choice(tones), 'Wood', pos=(x, -.011, (z0 + z1) / 2), bevel=.004, vary=.035, grain=2)
            z += L
    return m


def bothy_ceiling(w=8.4, d=12.4):
    """Boarded ceiling and four chamfered oak beams for the Bothy, replacing the cube primitives in Build.cs.
    Pivot at the centre, ceiling underside at y = 0 (Build.cs had the ceiling slab's underside at 4.5 m); beams hang below."""
    m = Model('BothyCeiling', 'Shop', ao=.5, aodist=.5)
    r = random.Random(8)
    tones = ['c9a57a', 'bf9a6c', 'd2b084', 'c49f72']
    m.box((w, .05, d), '3a2a1e', 'Wood', pos=(0, .045, 0), bevel=0)
    bw = .15
    for i in range(int(w / bw)):
        x = -w / 2 + (i + .5) * bw
        m.box((bw - .008, .02, d), r.choice(tones), 'Wood', pos=(x, .01, 0), bevel=0, vary=.04, grain=2)
    for i in range(4):
        m.box((w - .2, .22, .2), OAKD, 'Wood', pos=(0, -.11, -4.5 + i * 3.2), bevel=.025, grain=0)
    return m


if __name__ == '__main__':
    reset()
    shelf_unit(); label_plate(); category_sign(); pendant_lamp(); wall_lamp()
    wall_panel('WallPlain'); wall_panel('WallWindow', window=True); wall_panel('WallDoor', door=True)
    column(); truss(); roof_bay(); upgrade_machine(); slot_machine(); slot_lever(); slot_reel()
    tartan_tower(); tower_plaque(); counter(); door_leaf(); neon_coo(); plant(); plant('FernPot', 'fern')
    wool_bale(); crate(); barrel(); bench(); frame(); frame(.75, 1.0, 'FrameTall'); bothy(); cowbell(); bagpipe_bomb(); coin(); lorry()
    sack(); bunting(); log_basket(); bookcase(); rug_runner(); side_table(); coat_stand(); bothy_floor(); bothy_ceiling()
    finish_all(blend=os.path.join(ROOT, 'blender', 'shop.blend'), sheet=os.path.join(ROOT, 'build', 'previews', 'shop.png'))
