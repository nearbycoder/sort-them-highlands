"""Builds every wee coo type: blender -b -P blender/catalogue.py [-- module ...] [--sheets] [--icons]

Each module in blender/cats/ defines CATEGORY (display name) and TYPES, a list of
    T('Name', fur, build_fn, **coo_kwargs)
where build_fn(m) adds the costume to the coo Model m. Writes one FBX per type to
game/Assets/Models/Coos/<Category>/<Name>.fbx (with a lighter _LOD1 mesh), a portrait
sheet per category in build/previews/, icons in game/Assets/Resources/CooIcons/, and
game/Assets/Resources/Data/coos.json for the game.
"""
import sys, os, json, importlib, math, random, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cats'))
from kit import *
import coo as C
import bpy, bmesh

# Shop order: categories run round the walls in this order. Tower is the Tartan Tower in the middle.
ORDER = ['highland_games', 'folklore', 'weather', 'baking', 'fruits', 'garden', 'seaside', 'pirates', 'space', 'music',
         'jobs', 'sports', 'halloween', 'royals', 'winter', 'onesies', 'countries', 'circus', 'wild_west', 'warriors',
         'sweets', 'party', 'cosy', 'heroes', 'tower']


class T:
    # Names shown in game that differ from the name the id (and model files) are built from.
DISPLAY = {"Tug o' War": 'Tug of War', 'Guiser': 'Trick-or-Treater', 'Neep Lantern': 'Turnip Lantern', 'Irn Coo': 'Fizzy Orange', 'Pinata Basher': 'Piñata Basher'}


def __init__(self, name, fur, build=None, count=None, price=None, **kw):
        self.name, self.fur, self.build, self.count, self.price, self.kw = name, fur, build, count, price, kw


def slug(s):
    return re.sub(r'[^A-Za-z0-9]+', '', s.title())


def lod(m, ratio=.22, target=700):
    """A lighter copy of the finished mesh for coos far away: about `target` triangles, kept symmetric so the face stays even."""
    ob = m.objs[0]
    lo = ob.copy()
    lo.data = ob.data.copy()
    lo.name = ob.name + '_LOD1'
    ob.name = ob.name.replace('_LOD0', '') + '_LOD0'
    bpy.context.scene.collection.objects.link(lo)
    n = sum(len(p.vertices) - 2 for p in ob.data.polygons)
    d = lo.modifiers.new('d', 'DECIMATE'); d.ratio = min(ratio, target / max(1, n))
    d.use_symmetry, d.symmetry_axis = True, 'X'   # Blender X is the coo's left-right
    return lo


def build_type(cat, t, folder):
    m = C.coo(t.name, t.fur, folder=folder, **t.kw)
    if t.build: t.build(m)
    m.finish(export=False)
    lo = lod(m)
    objs = m.objs + [lo]
    path = os.path.join(MODELS, folder, slug(t.name) + '.fbx')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, apply_unit_scale=True, apply_scale_options='FBX_SCALE_ALL',
                             axis_forward='-Z', axis_up='Y', bake_space_transform=True, object_types={'MESH'}, use_mesh_modifiers=True,
                             mesh_smooth_type='OFF', colors_type='SRGB', add_leaf_bones=False, bake_anim=False)
    lo.hide_render = True
    m.lodobj = lo
    return m


def main():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    mods = [a for a in argv if not a.startswith('--')] or ORDER
    sheets = '--nosheets' not in argv
    icons = '--icons' in argv
    data_path = os.path.join(ROOT, 'game', 'Assets', 'Resources', 'Data', 'coos.json')
    part_dir = os.path.join(ROOT, 'build', 'cats')
    os.makedirs(part_dir, exist_ok=True)
    for mid in mods:
        try:
            mod = importlib.import_module(mid)
        except ModuleNotFoundError:
            print('SKIP', mid, flush=True)
            continue
        reset()
        folder = 'Coos/' + slug(mod.CATEGORY)
        built = []
        rng = random.Random(mid)
        entry = {'id': mid, 'name': mod.CATEGORY, 'folder': slug(mod.CATEGORY), 'types': []}
        for t in mod.TYPES:
            m = build_type(mod.CATEGORY, t, folder)
            built.append(m)
            cnt = t.count or rng.choice([8, 9, 10, 10, 11, 12, 12, 14])
            entry['types'].append({'id': slug(t.name), 'name': DISPLAY.get(t.name, t.name), 'fur': t.fur if isinstance(t.fur, str) else 'custom',
                                   'count': cnt, 'price': t.price or 1})
        tmp = os.path.join(part_dir, mid + '.json.tmp')
        json.dump(entry, open(tmp, 'w'), indent=1)
        os.replace(tmp, os.path.join(part_dir, mid + '.json'))  # atomic, so parallel builds can't clobber each other
        print(f'CATEGORY {mod.CATEGORY}: {len(built)} types, {sum(x["count"] for x in entry["types"])} coos', flush=True)
        C.preview_materials()   # glossy eyes and horns in the sheets and the in-game icons
        if sheets:
            portraits(os.path.join(ROOT, 'build', 'previews', f'cat_{mid}.png'), size=300, cols=6, models=built)
        if icons:
            icon_renders(built, mod.CATEGORY)
    bycat = {}
    for k in ORDER:
        f = os.path.join(part_dir, k + '.json')
        if os.path.exists(f): bycat[k] = json.load(open(f))
    data = {'categories': [bycat[k] for k in ORDER if k in bycat]}
    os.makedirs(os.path.dirname(data_path), exist_ok=True)
    tmp = data_path + '.tmp'
    json.dump(data, open(tmp, 'w'), indent=1)
    os.replace(tmp, data_path)
    print('TOTAL', sum(len(c['types']) for c in data['categories']), 'types',
          sum(t['count'] for c in data['categories'] for t in c['types']), 'coos', flush=True)


def icon_renders(models, catname):
    """Transparent 256px three-quarter portraits for the inventory list, labels and signs."""
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE'
    sc.render.film_transparent = True
    sc.view_settings.view_transform = 'Standard'
    sc.render.resolution_x = sc.render.resolution_y = 256
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGBA'
    cam = sc.camera
    if cam is None:
        cam = bpy.data.objects.new('icam', bpy.data.cameras.new('icam'))
        sc.collection.objects.link(cam)
        sc.camera = cam
    cam.data.lens = 70
    if not any(o.type == 'LIGHT' for o in sc.objects):
        for rot, e in (((40, 10, 40), 3.2), ((65, 0, -140), 1.2), ((-30, 0, 180), .6)):
            s = bpy.data.objects.new('isun', bpy.data.lights.new('isun', 'SUN'))
            s.data.energy = e
            s.data.angle = math.radians(8)
            s.rotation_euler = [math.radians(a) for a in rot]
            sc.collection.objects.link(s)
    if sc.world is None:
        w = bpy.data.worlds.new('iw')
        sc.world = w
        w.use_nodes = True
        bgn = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
        bgn.inputs[0].default_value = (.93, .88, .80, 1)
        bgn.inputs[1].default_value = .9
    out = os.path.join(ROOT, 'game', 'Assets', 'Resources', 'CooIcons', slug(catname))
    os.makedirs(out, exist_ok=True)
    allobj = [o for m in models for o in m.objs]
    for m in models:
        for o in allobj: o.hide_render = o not in m.objs
        mn, mx = Vector((1e9,) * 3), Vector((-1e9,) * 3)
        for o in m.objs:
            for c in o.bound_box:
                wv = o.matrix_world @ Vector(c)
                mn = Vector(map(min, mn, wv)); mx = Vector(map(max, mx, wv))
        ctr = (mn + mx) / 2
        r = (mx - mn).length / 2
        d = r / math.tan(math.radians(14)) * .92
        yawr, pr = math.radians(-24), math.radians(10)
        dirv = Vector((math.sin(yawr) * math.cos(pr), -math.cos(yawr) * math.cos(pr), math.sin(pr)))
        cam.location = ctr + dirv * d
        cam.rotation_euler = (-dirv).to_track_quat('-Z', 'Y').to_euler()
        bpy.context.view_layer.update()
        sc.render.filepath = os.path.join(out, slug(m.name) + '.png')
        bpy.ops.render.render(write_still=True)
    sc.render.film_transparent = False


if __name__ == '__main__':
    main()
