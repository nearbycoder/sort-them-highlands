from wardrobe import *
from catalogue import T

CATEGORY = 'Highland Games'
RED, GREEN, BLUE = TARTAN_RED, TARTAN_GREEN, TARTAN_PURPLE


def bagpipes(m, side=1, mat=RED):
    """Tartan bag under one arm, three drones over the shoulder, chanter in front."""
    b = V(side * .115, .125, .085)
    m.ball(.048, 'ffffff', mat, pos=b, scale=(.8, 1.0, 1.25), uvs=12)
    for i, (dx, L) in enumerate(((.00, .16), (.03, .13), (.06, .11))):
        a = b + V(side * (-.01 + dx * .3), .03, -.02 - dx * .4)
        tip = a + V(side * (.03 + dx), L, -.05 - dx * .5)
        m.beam(a, tip, .006, '2b201a', 'Wood', seg=8)
        m.cyl(.010, .016, 'f2ecd8', 'Plastic', pos=tip, seg=10)
    m.beam(b + V(-side * .02, -.01, .04), b + V(-side * .06, -.08, .08), .006, '2b201a', 'Wood', seg=8)
    m.tube([b + V(0, .03, -.02), b + V(side * .03, .09, -.06), b + V(side * .06, .14, -.08)], .004, 'c23a3a', 'Cloth', curve=3)


def caber(m):
    m.cyl(.022, .36, '9a6a3a', 'Wood', pos=(.085, .19, .10), rot=(0, 0, 6), seg=10, bevel=.004)
    m.cyl(.023, .004, 'd9b57a', 'Wood', pos=(.085 - .019, .37, .10), rot=(0, 0, 6), seg=10)


def piper(m):
    tam(m, '1d2a4a', 'b23a3a', 'b23a3a')
    kilt(m, RED)
    front_wrap(m, '24201e', .085, .175, lapels='24201e', buttons_=SILVER)
    bagpipes(m, 1)


def caber_tosser(m):
    headband(m, 'f4f0e6', knot=False)
    kilt(m, GREEN, sporran=False)
    front_wrap(m, 'f4f0e6', .085, .175)
    caber(m)


def hammer_thrower(m):
    kilt(m, BLUE)
    front_wrap(m, 'f4f0e6', .085, .175)
    m.beam((.10, .07, .13), (.12, .26, .17), .006, 'c9a46a', 'Wood')
    m.ball(.034, '5a5f66', 'Metal', pos=(.12, .27, .17))


def stone_putter(m):
    headband(m, 'b23a3a')
    kilt(m, RED, sporran=False)
    m.rock((.09, .08, .09), '9a968e', pos=(.105, .135, .110), seed=4, bevel=.01)


def dancer(m):
    tam(m, '1d2a4a', '2f5a32', 'b23a3a', size=.9)
    front_wrap(m, '2a4a2e', .085, .175, buttons_=GOLD)
    kilt(m, RED)
    medal(m)
    for s in (-1, 1):
        m.ball(.011, GOLD, 'Metal', pos=(s * .05, .13, .158), scale=(1, 1, .5))


def drum_major(m):
    # tall black feather bonnet
    m.lathe([(0, 0), (.072, 0), (.078, .06), (.074, .14), (.050, .175), (0, .18)], '1c1a1a', 'Fur', pos=CROWN + V(0, -.020, -.004))
    m.ball(.016, 'f4f0e6', 'Cloth', pos=CROWN + V(-.07, .09, .02), scale=(.6, 2.4, .6))
    sash(m, mat=BLUE)
    front_wrap(m, 'b23a3a', .085, .180, buttons_=GOLD, arc=170)
    kilt(m, GREEN)
    m.beam((.10, .03, .14), (.11, .30, .15), .007, '2b201a', 'Wood')
    m.ball(.022, GOLD, 'Metal', pos=(.11, .31, .15))


def tug_of_war(m):
    headband(m, '2f5e86')
    kilt(m, BLUE, sporran=False)
    pts = [V(-.20, .12, .19), V(-.05, .125, .175), V(.10, .12, .16), V(.16, .10, .10), V(.20, .06, .02)]
    m.tube(pts, .012, 'c9a46a', 'Cloth', curve=4, colorfn=stripes('c9a46a', 'a88a50', 'x', 160))


def sack_racer(m):
    headband(m, 'e8b33a')
    m.lathe([(.0, .0), (.15, .0), (.155, .06), (.145, .14), (.12, .20), (.135, .215), (0, .2)], 'b89a6a', 'Cloth', pos=(0, 0, -.01),
            scale=(1.05, 1, 1.15), colorfn=spots('b89a6a', 'a3865a', 70, .3), smooth=True)
    m.text('6', .05, '6b3a2a', pos=(0, .10, .175), rot=(0, 180, 0), depth=.004)


def champion(m):
    tam(m, '2f5a32', 'b23a3a', 'e8b33a', mat=GREEN)
    medal(m, GOLD, 'b23a3a')
    sash(m, mat=RED)
    p = held(1)
    m.lathe([(0, 0), (.028, 0), (.012, .015), (.010, .045), (.040, .06), (.046, .10), (.040, .11), (0, .105)], GOLD, 'Metal', pos=p + V(0, -.01, .02), seg=20)
    for s in (-1, 1):
        m.torus(.016, .004, GOLD, 'Metal', pos=p + V(s * .047, .085, .02), rot=(0, 0, 90), arc=.6)


def referee(m):
    cap(m, '6a5f52')
    front_wrap(m, 'f4f0e6', .060, .175, arc=170, colorfn=stripes('f4f0e6', '24201e', 'x', 70))
    m.tube([V(-.04, .155, .13), V(0, .12, .16), V(.04, .155, .13)], .002, 'b23a3a', 'Cloth', curve=3)
    m.box((.022, .012, .028), SILVER, 'Metal', pos=(0, .112, .168), bevel=.004)


def hill_runner(m):
    headband(m, '4f7a3a', knot=False)
    front_wrap(m, '2f5e86', .070, .175)
    m.box((.07, .05, .004), WHITE, 'Paint', pos=(0, .115, .158), bevel=.002)
    m.text('42', .028, '24201e', pos=(0, .115, .161), rot=(0, 180, 0), depth=.003)


def clan_chief(m):
    tam(m, '1d2a4a', '1d2a4a', '1d2a4a', size=1.05)
    for i in range(3):
        m.ball(.012, 'f4f0e6' if i == 1 else '7a5a3a', 'Cloth', pos=CROWN + V(.055 + i * .010, .070 + i * .012, -.02), scale=(.5, 3.2, .5), rot=(0, 0, -20 - i * 8))
    m.cyl(.012, .006, SILVER, 'Metal', pos=CROWN + V(.06, .03, .03), rot=(90, 0, 0))
    sash(m, mat=RED)
    kilt(m, RED)
    m.cyl(.018, .006, SILVER, 'Metal', pos=(-.07, .175, .12), rot=(70, 0, 0), bevel=.002)


TYPES = [
    T('Piper', 'ginger', piper),
    T('Caber Tosser', 'red', caber_tosser),
    T('Hammer Thrower', 'dun', hammer_thrower),
    T('Stone Putter', 'brindle', stone_putter),
    T('Highland Dancer', 'white', dancer),
    T('Drum Major', 'black', drum_major),
    T('Tug o\' War', 'ginger', tug_of_war),
    T('Sack Racer', 'dun', sack_racer),
    T('Champion', 'red', champion, price=2),
    T('Referee', 'silver', referee),
    T('Hill Runner', 'brindle', hill_runner),
    T('Clan Chief', 'ginger', clan_chief, price=2),
]
