"""Finds surfaces that would flicker (z-fight) in game: faces from different parts of a model lying in the same plane
and overlapping. Run: blender -b -P blender/zfight.py -- [Model ...]   (default: every shop model)."""
import bpy, bmesh, sys, os, glob
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
files = sorted(glob.glob(os.path.join(ROOT, 'game/Assets/Models/Shop/*.fbx')))
if args: files = [f for f in files if os.path.splitext(os.path.basename(f))[0] in args]

EPS_D = .0012      # planes closer than this (metres) fight
MIN_AREA = 4e-5    # ignore slivers smaller than ~6 mm square


def islands(bm):
    lab = {}
    k = 0
    for f in bm.faces:
        if f in lab: continue
        stack = [f]
        lab[f] = k
        while stack:
            g = stack.pop()
            for e in g.edges:
                for h in e.link_faces:
                    if h not in lab:
                        lab[h] = k
                        stack.append(h)
        k += 1
    return lab


def poly2d(f, n):
    # project onto the plane's two tangent axes
    t = n.orthogonal().normalized()
    b = n.cross(t)
    return [(v.co.dot(t), v.co.dot(b)) for v in f.verts]


def inside(p, poly):
    x, y = p
    c = False
    for i in range(len(poly)):
        (x1, y1), (x2, y2) = poly[i], poly[i - 1]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c


def probes(poly):
    # the middle and points part-way to each corner: faces that merely share an edge never test inside each other
    cx = sum(p[0] for p in poly) / len(poly)
    cy = sum(p[1] for p in poly) / len(poly)
    return [(cx, cy)] + [(cx + (x - cx) * .6, cy + (y - cy) * .6) for x, y in poly]


def really(a, b):
    return any(inside(p, b) for p in probes(a)) or any(inside(p, a) for p in probes(b))


def overlap(a, b):
    ax0, ax1 = min(p[0] for p in a), max(p[0] for p in a)
    ay0, ay1 = min(p[1] for p in a), max(p[1] for p in a)
    bx0, bx1 = min(p[0] for p in b), max(p[0] for p in b)
    by0, by1 = min(p[1] for p in b), max(p[1] for p in b)
    w = min(ax1, bx1) - max(ax0, bx0)
    h = min(ay1, by1) - max(ay0, by0)
    return w * h if w > 0 and h > 0 else 0


report = []
for path in files:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=path)
    name = os.path.splitext(os.path.basename(path))[0]
    hits = []
    for ob in [o for o in bpy.context.scene.objects if o.type == 'MESH']:
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        bm.transform(ob.matrix_world)
        bm.faces.ensure_lookup_table()
        lab = islands(bm)
        buckets = {}
        for f in bm.faces:
            if f.calc_area() < MIN_AREA: continue
            n = f.normal.normalized()
            if n.length < .5: continue
            # bucket by facing and plane offset: only faces looking the same way fight (back-to-back ones are culled)
            nk = tuple(round(c, 1) for c in n)
            d = n.dot(f.calc_center_median())
            buckets.setdefault((nk, round(d / EPS_D)), []).append((f, n))
        for key, fs in buckets.items():
            if len(fs) < 2: continue
            for i in range(len(fs)):
                for j in range(i + 1, len(fs)):
                    a, na = fs[i]
                    b, nb = fs[j]
                    if lab[a] == lab[b]: continue
                    pa, pb = poly2d(a, na), poly2d(b, na)
                    ar = overlap(pa, pb)
                    if ar > MIN_AREA and really(pa, pb) and not (na.z < -.9 and a.calc_center_median().z < .002):   # undersides on the floor never show
                        c = a.calc_center_median()
                        hits.append((ar, tuple(round(x, 3) for x in c) + tuple(round(x) for x in na), ob.data.materials[a.material_index].name if ob.data.materials else '?',
                                     ob.data.materials[b.material_index].name if ob.data.materials else '?'))
        bm.free()
    if hits:
        hits.sort(reverse=True)
        report.append((name, hits))

for name, hits in report:
    print(f'ZFIGHT {name}: {len(hits)} overlapping coplanar face pairs; worst at', ', '.join(f'{c} ({m1}/{m2}, {a * 1e4:.1f} cm2)' for a, c, m1, m2 in hits[:3]))
print(f'ZFIGHT checked {len(files)} models, {len(report)} with problems')
