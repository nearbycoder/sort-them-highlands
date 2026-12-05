from wardrobe import *
from catalogue import T

CATEGORY = 'Tartan Tower'


def tiny_crown(m):
    """A wee gold crown perched between the horns of the giant topper."""
    crown(m, GOLD, 'c23a4a', r=.040, h=.036, points=5)
    m.ball(.010, 'c23a4a', 'Glass', pos=CROWN + V(0, .040, .028))


# Plain rainbow stock for the tower tiers, plus the giant bull on top (the game scales him up).
TYPES = [
    T('Heather Coo', 'heather', None, count=40),
    T('Loch Coo', 'loch', None, count=34),
    T('Sky Coo', 'sky', None, count=28),
    T('Moss Coo', 'moss', None, count=22),
    T('Dun Coo', 'dun', None, count=16),
    T('Ginger Coo', 'ginger', None, count=10),
    T('Big Red Bull', 'red', tiny_crown, count=1, price=10, head_scale=1.0),
]
