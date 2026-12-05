"""Shelf labels and category signs, painted into two atlases for the game.
Run after the coo icons exist:  uv run --with pillow python blender/labels.py
Writes game/Assets/Textures/Labels.png, Signs.png and atlas.json (key -> [u0, v0, u1, v1], v up)."""
import os, json
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = os.path.join(ROOT, 'game', 'Assets')
FONT = os.path.join(A, 'Fonts', 'Fredoka-SemiBold.ttf')
BODY = os.path.join(A, 'Fonts', 'Nunito-ExtraBold.ttf')
data = json.load(open(os.path.join(A, 'Resources', 'Data', 'coos.json')))
INK, GREEN, CREAM, GOLD = (43, 32, 26), (47, 74, 54), (246, 238, 220), (190, 140, 40)


def icon(cat, t):
    p = os.path.join(A, 'Resources', 'CooIcons', cat['folder'], t['id'] + '.png')
    return Image.open(p).convert('RGBA') if os.path.exists(p) else None


def fit(draw, text, font_path, max_w, size, min_size=10):
    while size > min_size:
        f = ImageFont.truetype(font_path, size)
        if draw.textlength(text, font=f) <= max_w: return f
        size -= 2
    return ImageFont.truetype(font_path, min_size)


atlas = {}
# ---- labels: cream card with the coo's picture and its name -----------------------------------
LW, LH, COLS = 409, 88, 10
types = [(c, t) for c in data['categories'] if c['id'] != 'tower' for t in c['types']]
rows = (len(types) + COLS - 1) // COLS
SH = 4096
lab = Image.new('RGBA', (4096, SH), CREAM + (255,))
d = ImageDraw.Draw(lab)
for i, (c, t) in enumerate(types):
    x, y = (i % COLS) * LW, (i // COLS) * LH
    d.rectangle((x, y, x + LW - 1, y + LH - 1), fill=CREAM)
    d.rectangle((x + 3, y + 3, x + LW - 4, y + LH - 4), outline=(214, 196, 160), width=2)
    ic = icon(c, t)
    if ic:
        ic = ic.resize((LH + 10, LH + 10), Image.LANCZOS)
        lab.alpha_composite(ic, (x + 2, y - 6))
    name = t['name']
    f = fit(d, name, FONT, LW - LH - 22, 40, 18)
    tw = d.textlength(name, font=f)
    tx = x + LH + 6 + (LW - LH - 16 - tw) / 2
    d.text((tx, y + LH / 2), name, font=f, fill=INK, anchor='lm')
    atlas[c['id'] + '/' + t['id']] = [x / 4096, 1 - (y + LH) / SH, (x + LW) / 4096, 1 - y / SH]
lab.convert('RGB').save(os.path.join(A, 'Textures', 'Labels.png'))

# ---- signs: painted board with the category name and three of its coos ---------------------------
SW, SHh, SC = 1024, 347, 4
cats = data['categories']
srows = (len(cats) + SC - 1) // SC
SAH = 4096 if srows * SHh > 2048 else 2048
sig = Image.new('RGBA', (4096, SAH), CREAM + (255,))
bgp = os.path.join(ROOT, 'art', 'gen', 'sign_bg.png')
bg = Image.open(bgp).convert('RGBA').resize((SW, SHh), Image.LANCZOS) if os.path.exists(bgp) else None
d = ImageDraw.Draw(sig)
for i, c in enumerate(cats):
    x, y = (i % SC) * SW, (i // SC) * SHh
    if bg:
        sig.alpha_composite(bg, (x, y))
    else:
        d.rectangle((x, y, x + SW - 1, y + SHh - 1), fill=CREAM)
        d.rectangle((x + 16, y + 16, x + SW - 17, y + SHh - 17), outline=GREEN, width=8)
    ics = [icon(c, t) for t in c['types'][:3]]
    for k, ic in enumerate(ics):
        if not ic: continue
        s = 190 if k == 1 else 150
        ic = ic.resize((s, s), Image.LANCZOS)
        cx = x + 175 + (k - 1) * 92
        cy = y + SHh // 2 - s // 2 + (0 if k == 1 else 22)
        if k == 1: continue
        sig.alpha_composite(ic, (cx - s // 2, cy))
    if ics and len(ics) > 1 and ics[1]:
        ic = ics[1].resize((200, 200), Image.LANCZOS)
        sig.alpha_composite(ic, (x + 175 - 100, y + SHh // 2 - 112))
    name = c['name']
    f = fit(d, name, FONT, SW - 400, 104, 40)
    tx = x + 330 + (SW - 370 - d.textlength(name, font=f)) / 2
    shadow = Image.new('RGBA', (SW, SHh), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).text((tx - x + 3, SHh / 2 + 4), name, font=f, fill=(0, 0, 0, 70), anchor='lm')
    sig.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(3)), (x, y))
    d.text((tx, y + SHh / 2), name, font=f, fill=GREEN, anchor='lm')
    n = sum(t['count'] for t in c['types'])
    sub = f"{len(c['types'])} kinds  ·  {n} coos"
    fs = ImageFont.truetype(BODY, 30)
    d.text((tx + (d.textlength(name, font=f) - d.textlength(sub, font=fs)) / 2, y + SHh / 2 + 70), sub, font=fs, fill=GOLD, anchor='lm')
    atlas['sign:' + c['id']] = [x / 4096, 1 - (y + SHh) / SAH, (x + SW) / 4096, 1 - y / SAH]
sig.convert('RGB').save(os.path.join(A, 'Textures', 'Signs.png'))
json.dump(atlas, open(os.path.join(A, 'Textures', 'atlas.json'), 'w'), indent=0)
print('labels', len(types), 'signs', len(cats))
