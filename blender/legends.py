"""The one-off coos: five Hall of Hooves legends, the Wee You, and Old Hamish the boss.
blender -b -P blender/legends.py   ->  game/Assets/Models/Coos/Legends/*.fbx, build/previews/legends.png"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cats'))
from kit import *
from wardrobe import *
import coo as C
from catalogue import lod, slug
import bpy

FOLDER = 'Coos/Legends'


def remat(m, new, only=('Fur',)):
    for p in m.parts:
        p.mats = [new if x in only else x for x in p.mats]


def golden(m):
    remat(m, 'Gold', ('Fur', 'Paint'))
    # a gold star pinned to the fringe, standing proud of the fur
    y = .292
    m.prism(star_outline(.022), .006, 'fff2a0', 'Gold', pos=V(0, y, front_z(m, 0, y) + .002), rot=(-14, 0, 0), bevel=.0015)


def crystal(m):
    remat(m, 'Crystal')
    # a cluster of crystal points growing out of the crown and shoulders
    for i, (x, y, z, s) in enumerate(((.05, .318, .02, 1), (-.06, .306, -.01, .8), (.0, .332, -.03, .75), (.10, .215, -.06, .7), (-.10, .205, -.08, .65))):
        rot = (10 * (i % 3 - 1), 0, -math.degrees(math.atan2(x, .12)) * .9)
        m.cyl(.012 * s, .055 * s, 'c8f0ff', 'Crystal', pos=(x, y, z), rot=rot, seg=6, r2=.001)
        m.cyl(.0125 * s, .016 * s, 'a8e4fa', 'Crystal', pos=(x, y - .022 * s, z), rot=rot, seg=6)


def bronze(m):
    remat(m, 'Bronze', ('Fur', 'Paint', 'Plastic'))
    # a laurel wreath round the horns
    for s in (-1, 1):
        for k in range(7):
            a = k / 6
            x, z = s * (.012 + a * .062), .135 - a * .075
            y = .318 - a * a * .03
            m.ball(.013, '8a5a2a', 'Bronze', pos=V(x, y, z), scale=(1.6, .45, .85), rot=(-20, s * (20 + a * 50), s * 25))
    m.ball(.010, 'c08a4a', 'Bronze', pos=V(0, .322, .140), scale=(1.2, .8, 1))


def moonbeam(m):
    remat(m, 'Moon')
    m.prism([(math.cos(t) * .04, math.sin(t) * .04) for t in [i / 16 * math.pi * 1.6 - .3 for i in range(17)]] +
            [(math.cos(t) * .028 + .012, math.sin(t) * .028 + .004) for t in [(16 - i) / 16 * math.pi * 1.6 - .3 for i in range(17)]],
            .008, 'fff6c0', 'Moon', pos=CROWN + V(0, .03, -.01))
    for i in range(5):
        a = i / 5 * math.tau
        m.prism(star_outline(.012), .004, 'fff6c0', 'Moon', pos=(math.cos(a) * .17, .2 + math.sin(a * 2) * .04, math.sin(a) * .17))


def granny(m):
    remat(m, 'Knit')
    scarf(m, 'f4d36a', stripe='6a9a5a')
    # knitting needles stuck in a ball of wool on its back
    m.ball(.04, 'ffffff', 'Knit', pos=(0, .25, -.08), uvs=10)
    for s in (-1, 1):
        m.beam((s * .01, .24, -.08), (s * .05, .33, -.05), .004, 'c9ccd2', 'Metal', seg=6)
        m.ball(.008, 'e04a4a', 'Plastic', pos=(s * .05, .335, -.05), sub=1)


def wee_you(m):
    cap(m, '4a5a3a', flat=True, check=spots('4a5a3a', '3a4a2e', freq=120, size=.3))
    apron(m, '2f5e3a', pocket='24452c')
    m.box((.035, .02, .004), 'f2ecd8', 'Paint', pos=(.045, .13, .185), rot=(0, 20, 0), bevel=.002)
    m.text('ME', .012, 'b23a3a', pos=(.045, .127, .188), rot=(0, 20, 0), depth=.002)
    scarf(m, 'ffffff', mat=TARTAN_RED)


def hamish(m):
    cap(m, '6a5a42', flat=True, check=spots('6a5a42', '4a3e2e', freq=120, size=.3))
    glasses(m, '3a2a1a', style='round')
    moustache(m, 'e9e1d2', style='curly')
    front_wrap(m, '5a4a32', .085, .18, lapels='4a3a28', buttons_=GOLD)
    m.tube([(.06, .13, .19), (.03, .115, .2), (0, .12, .2)], .002, GOLD, 'Metal', curve=3)


LEGENDS = [
    ('Golden Coo', ('e8b84a', 'fbe08a', 'a8761e'), golden, {}),
    ('Crystal Coo', ('9fd8f0', 'e4f8ff', '5fa8d0'), crystal, {}),
    ('Bronze Bull', ('a8683a', 'd0945a', '6a3a1a'), bronze, {'body_scale': (1.08, 1.05, 1.08)}),
    ('Moonbeam Coo', ('dfe4ff', 'ffffff', 'a0a8d8'), moonbeam, {}),
    ('Grannys Coo', ('e07a90', 'f8b0c0', 'b04a60'), granny, {}),
    ('Wee You', 'ginger', wee_you, {}),
    ('Hamish', 'silver', hamish, {'head_scale': 1.08, 'fringe': 1.2}),
]


def export(m, lo):
    objs = m.objs + [lo]
    path = os.path.join(MODELS, FOLDER, slug(m.name) + '.fbx')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, apply_unit_scale=True, apply_scale_options='FBX_SCALE_ALL',
                             axis_forward='-Z', axis_up='Y', bake_space_transform=True, object_types={'MESH'}, use_mesh_modifiers=True,
                             mesh_smooth_type='OFF', colors_type='SRGB', add_leaf_bones=False, bake_anim=False)
    lo.hide_render = True


if __name__ == '__main__':
    reset()
    built = []
    for name, fur, fn, kw in LEGENDS:
        m = C.coo(name, fur, folder=FOLDER, **kw)
        fn(m)
        m.finish(export=False)
        lo = lod(m)
        export(m, lo)
        built.append(m)
    C.preview_materials()
    portraits(os.path.join(ROOT, 'build', 'previews', 'legends.png'), size=320, cols=4, models=built)
    print('LEGENDS done', flush=True)
