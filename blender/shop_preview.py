"""Eevee mock-ups of the shop with materials that imitate Highlands/Prop and Highlands/Floor
(vertex colour x detail map, AO in vertex alpha), wired the way blender/env_textures.py proposes.

blender -b -P blender/shop_preview.py -- OUTDIR [scene ...]     scenes: shelf corner hall machines bothy props
Nothing is exported; it only renders.
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector, Matrix
import kit
from kit import Model, U2B, ROOT
import shop

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = args[0] if args else os.path.join(ROOT, 'build', 'previews')
SCENES = args[1:] or ['shelf', 'corner', 'machines', 'bothy', 'props']
os.makedirs(OUT, exist_ok=True)
TEX = os.path.join(ROOT, 'game', 'Assets', 'Textures')

# material -> (detail texture, amount, scale, spec, metal, emit, colour texture)
WIRING = {
    'Paint': ('PaintBrush', .5, 1, .12, 0, 0, None),
    'Plastic': ('PaintBrush', .2, 1, .35, 0, 0, None),
    'Wood': ('WoodGrain', .8, 1, .06, 0, 0, None),
    'Metal': ('PaintBrush', .35, 1, .6, 1, 0, None),
    'Cloth': ('Twill', .5, 3, 0, 0, 0, None),
    'Leaves': ('PaintBrush', .3, 1, 0, 0, 0, None),
    'Stone': ('Plaster', 1.0, 1, 0, 0, 0, None),
    'Emit': ('PaintBrush', .1, 1, 0, 0, 1.6, None),
    'Glass': ('PaintBrush', .05, 1, .9, 0, 0, None),
    'TartanRed': ('Twill', .4, 3, 0, 0, 0, 'TartanRed.png'),
    'TartanGreen': ('Twill', .4, 3, 0, 0, 0, 'TartanGreen.png'),
    'TartanPurple': ('Twill', .4, 3, 0, 0, 0, 'TartanPurple.png'),
    'Knit': ('Twill', .2, 3, 0, 0, 0, 'Knit.png'),
}


def img(name, colour=False):
    p = os.path.join(TEX, name if name.endswith('.png') else name + '.png')
    im = bpy.data.images.load(p, check_existing=True)
    im.colorspace_settings.name = 'sRGB' if colour else 'Non-Color'
    return im


def setup_material(m):
    det, amt, scale, spec, metal, emit, ctex = WIRING.get(m.name, ('PaintBrush', .3, 1, 0, 0, 0, None))
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N, L = nt.nodes.new, nt.links.new
    outp = N('ShaderNodeOutputMaterial')
    bsdf = N('ShaderNodeBsdfPrincipled')
    L(bsdf.outputs[0], outp.inputs[0])
    vc = N('ShaderNodeVertexColor'); vc.layer_name = 'Col'
    uv = N('ShaderNodeUVMap'); uv.uv_map = 'UVMap'
    mp = N('ShaderNodeVectorMath'); mp.operation = 'SCALE'; mp.inputs['Scale'].default_value = scale
    L(uv.outputs[0], mp.inputs[0])
    t = N('ShaderNodeTexImage'); t.image = img(det)
    L(mp.outputs[0], t.inputs[0])
    # lerp(1, 2d, amt) = 1 + (2d - 1) * amt
    k = N('ShaderNodeMath'); k.operation = 'MULTIPLY_ADD'; k.inputs[1].default_value = 2 * amt; k.inputs[2].default_value = 1 - amt
    L(t.outputs['Color'], k.inputs[0])
    col = N('ShaderNodeVectorMath'); col.operation = 'SCALE'
    L(vc.outputs['Color'], col.inputs[0]); L(k.outputs[0], col.inputs['Scale'])
    last = col.outputs[0]
    if ctex:
        c = N('ShaderNodeTexImage'); c.image = img(ctex, True)
        L(uv.outputs[0], c.inputs[0])
        mul = N('ShaderNodeVectorMath'); mul.operation = 'MULTIPLY'
        L(last, mul.inputs[0]); L(c.outputs['Color'], mul.inputs[1])
        last = mul.outputs[0]
    # vertex AO in alpha, applied softly like HLight does
    ao = N('ShaderNodeMath'); ao.operation = 'POWER'; ao.inputs[1].default_value = .85
    L(vc.outputs['Alpha'], ao.inputs[0])
    aoc = N('ShaderNodeVectorMath'); aoc.operation = 'SCALE'
    L(last, aoc.inputs[0]); L(ao.outputs[0], aoc.inputs['Scale'])
    L(aoc.outputs[0], bsdf.inputs['Base Color'])
    bsdf.inputs['Roughness'].default_value = 1 - spec * .75 if spec else .9
    bsdf.inputs['Metallic'].default_value = metal * .85
    if 'Specular IOR Level' in bsdf.inputs:
        bsdf.inputs['Specular IOR Level'].default_value = .5 if spec else .25
    if emit:
        L(vc.outputs['Color'], bsdf.inputs['Emission Color'])
        bsdf.inputs['Emission Strength'].default_value = emit * 2.5
    if m.name == 'Glass':
        bsdf.inputs['Base Color'].default_value = (.85, .95, 1, 1)


def floor_material(name='FloorPrev', a=(0.17, 0.33, 0.24), b=(0.93, 0.89, 0.80), grout=(0.55, 0.52, 0.46), size=.6, det='FloorTile'):
    """Highlands/Floor: world-space checker, per-tile tone jitter, grout lines, detail at world xz * .35 with strength .6."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    N, L = nt.nodes.new, nt.links.new
    outp = N('ShaderNodeOutputMaterial'); bsdf = N('ShaderNodeBsdfPrincipled'); L(bsdf.outputs[0], outp.inputs[0])
    geo = N('ShaderNodeNewGeometry')
    # Blender (x, y) on the floor = Unity (-x, -z); the pattern is symmetric so only the scale matters
    sc = N('ShaderNodeVectorMath'); sc.operation = 'SCALE'; sc.inputs['Scale'].default_value = 1 / size
    L(geo.outputs['Position'], sc.inputs[0])
    chk = N('ShaderNodeTexChecker'); chk.inputs['Scale'].default_value = 1.0
    chk.inputs['Color1'].default_value = (*a, 1); chk.inputs['Color2'].default_value = (*b, 1)
    L(sc.outputs[0], chk.inputs['Vector'])
    # grout: distance to the nearest tile edge
    fr = N('ShaderNodeVectorMath'); fr.operation = 'FRACTION'; L(sc.outputs[0], fr.inputs[0])
    sep = N('ShaderNodeSeparateXYZ'); L(fr.outputs[0], sep.inputs[0])
    def edge(sock):
        m1 = N('ShaderNodeMath'); m1.operation = 'SUBTRACT'; m1.inputs[0].default_value = 1; L(sock, m1.inputs[1])
        m2 = N('ShaderNodeMath'); m2.operation = 'MINIMUM'; L(sock, m2.inputs[0]); L(m1.outputs[0], m2.inputs[1])
        return m2.outputs[0]
    mn = N('ShaderNodeMath'); mn.operation = 'MINIMUM'; L(edge(sep.outputs[0]), mn.inputs[0]); L(edge(sep.outputs[1]), mn.inputs[1])
    g = N('ShaderNodeMapRange'); g.inputs['From Min'].default_value = .004 / size; g.inputs['From Max'].default_value = .007 / size
    L(mn.outputs[0], g.inputs['Value'])
    mix = N('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.inputs['A'].default_value = (*grout, 1)
    L(g.outputs[0], mix.inputs['Factor']); L(chk.outputs['Color'], mix.inputs['B'])
    # detail
    ds = N('ShaderNodeVectorMath'); ds.operation = 'SCALE'; ds.inputs['Scale'].default_value = .35
    L(geo.outputs['Position'], ds.inputs[0])
    t = N('ShaderNodeTexImage'); t.image = img(det); L(ds.outputs[0], t.inputs[0])
    k = N('ShaderNodeMath'); k.operation = 'MULTIPLY_ADD'; k.inputs[1].default_value = 1.2; k.inputs[2].default_value = .4
    L(t.outputs['Color'], k.inputs[0])
    out = N('ShaderNodeVectorMath'); out.operation = 'SCALE'; L(mix.outputs['Result'], out.inputs[0]); L(k.outputs[0], out.inputs['Scale'])
    L(out.outputs[0], bsdf.inputs['Base Color'])
    rr = N('ShaderNodeMapRange'); rr.inputs['To Min'].default_value = .9; rr.inputs['To Max'].default_value = .45
    L(g.outputs[0], rr.inputs['Value']); L(rr.outputs[0], bsdf.inputs['Roughness'])
    return m


# ---- scene building -----------------------------------------------------------------------------------------
built = {}


def model(fn, *a, **k):
    key = (fn.__name__, a, tuple(sorted(k.items())))
    if key not in built:
        r = fn(*a, **k)
        ms = r if isinstance(r, list) else [r]
        for mm in ms:
            mm.finish(export=False)
            for o in mm.objs:
                o.hide_render = o.hide_viewport = True
        built[key] = {mm.name: mm for mm in ms}
    return built[key]


def put(mm, upos, yaw=0, scale=1):
    o = mm.objs[0].copy()
    bpy.context.scene.collection.objects.link(o)
    o.hide_render = o.hide_viewport = False
    o.location = (U2B @ Vector((*upos, 1))).to_3d()
    o.rotation_euler = (0, 0, math.radians(-yaw))
    o.scale = (scale,) * 3
    for c in mm.objs[1:]:
        cc = c.copy(); bpy.context.scene.collection.objects.link(cc); cc.parent = o; cc.hide_render = False
    placed.append(o)
    return o


placed = []


def P(fn, upos, yaw=0, scale=1, *a, name=None, **k):
    d = model(fn, *a, **k)
    mm = d[name] if name else next(iter(d.values()))
    return put(mm, upos, yaw, scale)


def plane(name, size, upos, mat):
    me = bpy.data.meshes.new(name)
    x, z = size[0] / 2, size[1] / 2
    vs = [U2B @ Vector(v) for v in ((-x, 0, -z), (x, 0, -z), (x, 0, z), (-x, 0, z))]
    me.from_pydata([tuple(v) for v in vs], [], [(0, 3, 2, 1)])
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    o.location = (U2B @ Vector((*upos, 1))).to_3d()
    me.materials.append(mat)
    placed.append(o)
    return o


def clear():
    for o in placed:
        bpy.data.objects.remove(o, do_unlink=True)
    placed.clear()
    for o in [o for o in bpy.context.scene.objects if o.type in ('LIGHT', 'CAMERA')]:
        bpy.data.objects.remove(o, do_unlink=True)


def light_rig(sun=3.2, amb=.55, sun_dir=(.229, -.743, -.629)):
    sc = bpy.context.scene
    d = (U2B @ Vector((*sun_dir, 0))).to_3d().normalized()
    s = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN'))
    s.data.energy = sun; s.data.color = (1, .93, .8); s.data.angle = math.radians(3)
    s.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    sc.collection.objects.link(s)
    w = sc.world or bpy.data.worlds.new('w')
    sc.world = w
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
    bg.inputs[0].default_value = (.86, .82, .75, 1)
    bg.inputs[1].default_value = amb


def point(upos, power=120, color=(1, .82, .6), radius=.08):
    l = bpy.data.objects.new('pt', bpy.data.lights.new('pt', 'POINT'))
    l.data.energy = power; l.data.color = color; l.data.shadow_soft_size = radius
    l.location = (U2B @ Vector((*upos, 1))).to_3d()
    bpy.context.scene.collection.objects.link(l)


def camera(upos, ulook, fov=72, res=(1600, 900)):
    sc = bpy.context.scene
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.sensor_fit = 'VERTICAL'
    cam.data.angle = math.radians(fov)
    cam.data.clip_start = .03
    p = (U2B @ Vector((*upos, 1))).to_3d(); t = (U2B @ Vector((*ulook, 1))).to_3d()
    cam.location = p
    cam.rotation_euler = (t - p).to_track_quat('-Z', 'Y').to_euler()
    sc.render.resolution_x, sc.render.resolution_y = res


def render(name):
    for m in bpy.data.materials:
        if not m.get('wired') and not m.name.startswith('FloorPrev'):
            setup_material(m)
            m['wired'] = True
    sc = bpy.context.scene
    sc.render.filepath = os.path.join(OUT, name + '.png')
    bpy.ops.render.render(write_still=True)
    print('RENDER', sc.render.filepath, flush=True)


def shelves(x0, n, z, yaw=0, deco=True):
    """A block of n shelf units starting at x0 along +x, backs against a wall at z (yaw 0 faces +z)."""
    import random
    r = random.Random(int(x0 * 10))
    for i in range(n):
        x = x0 + .5 + i
        P(shop.shelf_unit, (x, 0, z), yaw)
        for lv in range(1, 5):
            P(shop.label_plate, (x, shop.LEVELS[lv] - .03, z + .236), yaw, 1.45)
        if deco:
            fn = [shop.crate, shop.wool_bale, (shop.plant,), shop.barrel][i % 4]
            if isinstance(fn, tuple):
                P(shop.plant, (x, shop.LEVELS[0] + .001, z), r.uniform(-15, 15), .42)
            else:
                P(fn, (x, shop.LEVELS[0] + .001, z), r.uniform(-15, 15), .42)
    P(shop.category_sign, (x0 + n / 2, 2.72, z + .05), yaw, 1.55)


def scene_shelf():
    floor = floor_material()
    plane('floor', (12, 12), (0, 0, 0), floor)
    for x in (-4, 0, 4):
        P(shop.wall_panel, (x, 0, -.25), 0, 1, 'WallPlain')
    shelves(-1.5, 3, 0)
    shelves(1.9, 2, 0)
    light_rig(2.2, .5, sun_dir=(.4, -.6, -.7))
    point((0, 3.0, 2.2), 260)
    point((-2, 2.6, 1.0), 80)
    camera((1.1, 1.55, 2.3), (-.2, 1.1, 0), fov=60)
    render('shelf')
    camera((.35, 1.45, .95), (-.1, .95, 0), fov=55)
    render('shelf_close')


def scene_corner():
    """The south-west corner of the hall: shelving under the windows, trusses and roof overhead."""
    floor = floor_material()
    plane('floor', (40, 30), (0, 0, 0), floor)
    Z = -12
    for i, x in enumerate((-14, -10, -6, -2, 2, 6)):
        P(shop.wall_panel, (x, 0, Z), 0, 1, ['WallPlain', 'WallWindow'][i % 2], window=i % 2 == 1)
    for z in (-10, -6, -2, 2):
        P(shop.wall_panel, (-16, 0, z), 90, 1, 'WallWindow' if z == -6 else 'WallPlain', window=z == -6)
    for x in (-12, -8, -4, 0, 4, 8):
        P(shop.truss, (x, 0, 0), 90)
    for x in (-14, -10, -6, -2, 2, 6):
        P(shop.roof_bay, (x, 0, 0), 90)
    shelves(-15.3, 3, Z + .25)
    shelves(-11.5, 4, Z + .25)
    shelves(-7.1, 3, Z + .25)
    shelves(-3.3, 3, Z + .25)
    for i in range(4):
        P(shop.shelf_unit, (-16 + .25, 0, -10.5 + i), 90)
    for x in (-14, -7, 0):
        for z in (-7, 0):
            P(shop.pendant_lamp, (x, 4.6, z))
            point((x, 4.25, z), 260)
    P(shop.frame, (-10, 4.2, Z + .03), 0, 1.6)
    P(shop.counter, (-3.25, 0, -6.0), 90)
    P(shop.plant, (-3.25, 1.06, -7.1), 0, .5)
    P(shop.bench, (-9, 0, -7))
    P(shop.barrel, (-15.4, 0, -4))
    P(shop.crate, (-15.0, 0, -2.8), 80)
    P(shop.wool_bale, (-15.0, 0, -1.6), 90)
    P(shop.rug_runner, (-6, 0, -4), 0)
    P(shop.bunting, (-12, 5.0, -4), 0)
    P(shop.bunting, (-8, 5.0, -4), 0)
    light_rig(3.0, .55)
    camera((-2.5, 1.62, -1.0), (-11, 2.6, -11.5))
    render('corner')
    camera((-4, 1.62, -3), (-6, 3.4, -12))
    render('corner_up')
    camera((-9.5, 1.62, -7.5), (-9.5, 1.5, -12), fov=72)
    render('corner_wall')


def scene_machines():
    floor = floor_material()
    plane('floor', (30, 30), (0, 0, 0), floor)
    P(shop.tartan_tower, (4, 0, 2))
    P(shop.upgrade_machine, (-1.7, 0, -1.4), 180)
    P(shop.slot_machine, (1.7, 0, -1.4), 180)
    P(shop.slot_lever, (1.7 - .47, 1.15, -1.4), 180)
    P(shop.neon_coo, (0, 4.3, 6), 180, .9)
    light_rig(3.0, .55)
    for x in (-3, 4):
        point((x, 4.25, -2), 260)
        point((x, 4.25, 3), 260)
    point((1.7, 2.1, -1.7), 60, (1, .7, .3))
    camera((0, 1.62, -5.2), (1.2, 1.3, 0))
    render('machines')
    camera((-.6, 1.62, -3.2), (-1.7, 1.3, -1.4), fov=50)
    render('machines_close')


def scene_bothy():
    bx0, bx1, bz0, bz1 = 18, 26, -4, 8
    P(shop.bothy_floor, (22, 0, 2))
    P(shop.bothy_ceiling, (22, 4.5, 2))
    for i in range(2):
        P(shop.wall_panel, (bx0 + 2 + i * 4, 0, bz1), 180, 1, 'WallWindow' if i == 0 else 'WallPlain', window=i == 0)
        P(shop.wall_panel, (bx0 + 2 + i * 4, 0, bz0), 0, 1, 'WallPlain')
    for i in range(3):
        P(shop.wall_panel, (bx1, 0, bz0 + 2 + i * 4), -90, 1, 'WallPlain' if i == 1 else 'WallWindow', window=i != 1)
    P(shop.wall_panel, (bx0, 0, 2), 90, 1, 'WallDoor', door=True)
    P(shop.wall_panel, (bx0, 0, -2), 90, 1, 'WallPlain')
    P(shop.wall_panel, (bx0, 0, 6), 90, 1, 'WallPlain')
    P(shop.bothy, (22, .003, 2), 90, name='Rug')
    P(shop.bothy, (21.6, 0, 4.2), -90, name='Desk')
    P(shop.bothy, (22.9, 0, 4.2), -90, name='Chair')
    P(shop.bothy, (bx1 - .3, 0, .2), -90, name='Fireplace')
    P(shop.bothy, (bx1 - .3, 0, .2), -90, name='Flames')
    P(shop.bothy, (23.6, 0, -1.8), 20, name='Armchair')
    P(shop.bothy, (19.2, 0, 7.3), 180, name='RecordPlayer')
    for i in range(6):
        P(shop.bothy, (20.3 + i * 1.05, 0, bz1 - .7), 180, name='Plinth')
    P(shop.frame, (22, 2.6, bz0 + .03), 0, 1.6, .75, 1.0, 'FrameTall')
    P(shop.log_basket, (bx1 - .55, 0, 1.75), -90)
    P(shop.bookcase, (19.0, 0, bz0 + .2), 0)
    P(shop.side_table, (24.4, 0, -2.6))
    P(shop.coat_stand, (18.5, 0, 4.2))
    P(shop.cowbell, (25.2, .2, .2), 0, 1.3)
    light_rig(2.2, .45)
    point((22, 3.6, 2), 380, (1, .8, .55))
    point((bx1 - .9, .6, .2), 150, (1, .55, .2))
    camera((18.6, 1.62, 1.0), (25, 1.0, 1.0))
    render('bothy')
    camera((19.0, 1.62, -2.8), (23.5, .9, 4.5))
    render('bothy_desk')


def scene_props():
    floor = floor_material()
    light_rig(2.6, .7)
    items = [(shop.crate, {}), (shop.barrel, {}), (shop.wool_bale, {}), (shop.plant, {}), (shop.sack, {}), (shop.log_basket, {}),
             (shop.bench, {}), (shop.side_table, {}), (shop.coat_stand, {}), (shop.tartan_tower, {}), (shop.slot_machine, {}), (shop.wall_panel, {"name": "WallWindow", "window": True})]
    for i, (fn, k) in enumerate(items):
        k = dict(k); nm = k.pop('name', None)
        o = P(fn, (0, 0, 0), 25, 1, *([nm] if nm else []), **k)
        bpy.context.view_layer.update()
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        mn = Vector([min(v[j] for v in bb) for j in range(3)]); mx = Vector([max(v[j] for v in bb) for j in range(3)])
        ctr = (mn + mx) / 2; rad = (mx - mn).length / 2
        light_rig(2.6, .7)
        sc = bpy.context.scene
        cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
        cam.data.lens = 60
        dirv = Vector((.45, -1, .35)).normalized()
        cam.location = ctr + dirv * rad / math.tan(math.radians(15)) * 1.05
        cam.rotation_euler = (-dirv).to_track_quat('-Z', 'Y').to_euler()
        sc.render.resolution_x = sc.render.resolution_y = 600
        render(f'prop_{i:02d}_{fn.__name__}')
        clear()


if __name__ == '__main__':
    kit.reset()
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE'
    sc.view_settings.view_transform = 'Standard'
    sc.render.image_settings.file_format = 'PNG'
    sc.eevee.taa_render_samples = 48
    for s_ in SCENES:
        globals()['scene_' + s_]()
        clear()
