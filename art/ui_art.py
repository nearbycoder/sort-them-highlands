"""UI art for Sort Them Highlands: 9-slice frames, ribbon, glow ring and key glyphs.
Run: uv run --with pillow --with numpy art/ui_art.py
Everything is drawn white/neutral where it should be tinted in USS, and drawn at 4x then shrunk for smooth edges."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
UI = ROOT / 'game/Assets/UI/Art'
KEYS = ROOT / 'game/Assets/Resources/Keys'
FONT = str(ROOT / 'game/Assets/Fonts/Fredoka-SemiBold.ttf')
UI.mkdir(parents=True, exist_ok=True)
KEYS.mkdir(parents=True, exist_ok=True)
SS = 4


def canvas(w, h):
    return Image.new('RGBA', (w * SS, h * SS), (0, 0, 0, 0))


def done(im, w, h):
    return im.resize((w, h), Image.LANCZOS)


def rr(d, box, r, fill, outline=None, width=0):
    d.rounded_rectangle([v * SS for v in box], r * SS, fill=fill, outline=outline, width=width * SS)


def shadow(im, box, r, off=(0, 4), blur=6, alpha=90):
    s = canvas(im.width // SS, im.height // SS)
    d = ImageDraw.Draw(s)
    b = (box[0] + off[0], box[1] + off[1], box[2] + off[0], box[3] + off[1])
    rr(d, b, r, (0, 0, 0, alpha))
    s = s.filter(ImageFilter.GaussianBlur(blur * SS))
    return Image.alpha_composite(s, im)


def vgrad(w, h, top, bot):
    a = np.linspace(0, 1, h * SS)[:, None, None]
    c = np.array(top, float) * (1 - a) + np.array(bot, float) * a
    return Image.fromarray(np.broadcast_to(c, (h * SS, w * SS, 4)).astype(np.uint8), 'RGBA')


def masked(fill_img, mask):
    out = Image.new('RGBA', fill_img.size, (0, 0, 0, 0))
    out.paste(fill_img, (0, 0), mask)
    return out


def mask_rr(w, h, box, r):
    m = Image.new('L', (w * SS, h * SS), 0)
    ImageDraw.Draw(m).rounded_rectangle([v * SS for v in box], r * SS, fill=255)
    return m


# ---- button: a chunky bevelled pill with a darker lip underneath (tinted in USS) ----------------
def button(name, w=192, h=144, r=34, lip=10):
    im = canvas(w, h)
    d = ImageDraw.Draw(im)
    body = (6, 6, w - 6, h - 6 - lip)
    rr(d, (6, 6 + lip, w - 6, h - 6), r, (150, 150, 150, 255))            # the lip
    face = masked(vgrad(w, h, (255, 255, 255, 255), (222, 222, 222, 255)), mask_rr(w, h, body, r))
    im = Image.alpha_composite(im, face)
    d = ImageDraw.Draw(im)
    hl = (body[0] + 10, body[1] + 6, body[2] - 10, body[1] + (body[3] - body[1]) * .45)
    gl = masked(Image.new('RGBA', im.size, (255, 255, 255, 70)), mask_rr(w, h, hl, r - 10))
    im = Image.alpha_composite(im, gl)
    im = shadow(im, (6, 10, w - 6, h - 4), r, (0, 3), 4, 70)
    done(im, w, h).save(UI / f'{name}.png')


# ---- card: rounded tile with a soft lip, for slots and upgrade cards --------------------------------
def card(name, s=128, r=26, lip=6):
    im = canvas(s, s)
    d = ImageDraw.Draw(im)
    rr(d, (5, 5 + lip, s - 5, s - 5), r, (200, 200, 200, 255))
    face = masked(vgrad(s, s, (255, 255, 255, 255), (238, 238, 238, 255)), mask_rr(s, s, (5, 5, s - 5, s - 5 - lip), r))
    im = Image.alpha_composite(im, face)
    im = shadow(im, (5, 8, s - 5, s - 3), r, (0, 3), 4, 60)
    done(im, s, s).save(UI / f'{name}.png')


def disc(name, s=128, lip=6):
    im = canvas(s, s)
    d = ImageDraw.Draw(im)
    d.ellipse([5 * SS, (5 + lip) * SS, (s - 5) * SS, (s - 5) * SS], fill=(196, 196, 196, 255))
    m = Image.new('L', im.size, 0)
    ImageDraw.Draw(m).ellipse([5 * SS, 5 * SS, (s - 5) * SS, (s - 5 - lip) * SS], fill=255)
    im = Image.alpha_composite(im, masked(vgrad(s, s, (255, 255, 255, 255), (230, 230, 230, 255)), m))
    done(im, s, s).save(UI / f'{name}.png')


# ---- panel: cream parchment with a forest-green frame and a brass inline --------------------------
def panel(name='panel', s=400, r=44):
    im = canvas(s, s)
    d = ImageDraw.Draw(im)
    rr(d, (10, 14, s - 10, s - 6), r, (24, 40, 30, 255))                   # lip
    rr(d, (10, 10, s - 10, s - 14), r, (40, 66, 50, 255))                  # frame
    rr(d, (22, 22, s - 22, s - 26), r - 12, (220, 176, 86, 255))           # brass line
    paper = vgrad(s, s, (255, 249, 234, 255), (246, 234, 208, 255))
    rng = np.random.default_rng(3)
    n = (rng.random((s * SS, s * SS)) * 10 - 5).astype(np.int16)
    a = np.array(paper).astype(np.int16)
    a[..., :3] = np.clip(a[..., :3] + n[..., None], 0, 255)
    paper = Image.fromarray(a.astype(np.uint8), 'RGBA')
    im = Image.alpha_composite(im, masked(paper, mask_rr(s, s, (26, 26, s - 26, s - 30), r - 16)))
    im = shadow(im, (10, 16, s - 10, s - 2), r, (0, 6), 10, 110)
    done(im, s, s).save(UI / f'{name}.png')


# ---- a darker translucent card for the HUD ------------------------------------------------------------
def hudcard(name='hud', s=128, r=30):
    im = canvas(s, s)
    d = ImageDraw.Draw(im)
    rr(d, (4, 4, s - 4, s - 4), r, (255, 255, 255, 255))
    inner = masked(Image.new('RGBA', im.size, (255, 255, 255, 0)), mask_rr(s, s, (7, 7, s - 7, s - 7), r - 3))
    # body slightly transparent, rim fully opaque so it reads as a rim when tinted
    body = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(body).rounded_rectangle([7 * SS, 7 * SS, (s - 7) * SS, (s - 7) * SS], (r - 3) * SS, fill=(225, 225, 225, 255))
    im = Image.alpha_composite(im, body)
    done(im, s, s).save(UI / f'{name}.png')


# ---- tartan ribbon banner ------------------------------------------------------------------------------
def tartan(w, h, scale=1.0):
    base = np.zeros((h, w, 3), float)
    red, green, navy, gold, black = (178, 34, 48), (24, 84, 52), (28, 40, 82), (232, 190, 80), (24, 18, 22)
    base[:] = red
    sett = [(green, 14), (red, 6), (navy, 10), (red, 22), (black, 3), (red, 6), (gold, 2), (red, 6), (black, 3), (red, 22)]
    total = sum(s for _, s in sett)
    stripe = []
    for c, n in sett:
        stripe += [c] * n
    stripe = np.array(stripe, float)
    ix = (np.arange(w) / scale).astype(int) % total
    iy = (np.arange(h) / scale).astype(int) % total
    warp = stripe[ix][None, :, :]
    weft = stripe[iy][:, None, :]
    # twill: alternate which thread is on top along diagonals
    yy, xx = np.mgrid[0:h, 0:w]
    twill = (((xx // max(1, int(scale))) + (yy // max(1, int(scale)))) // 2) % 2
    out = np.where(twill[..., None] == 0, warp, weft) * .62 + (warp + weft) / 2 * .38
    return out


def ribbon(name='ribbon', w=480, h=150):
    W, H = w * SS, h * SS
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # tails
    tail = (120, 20, 34, 255)
    for side in (0, 1):
        x0 = 0 if side == 0 else W
        s = 1 if side == 0 else -1
        pts = [(x0, 40 * SS), (x0 + s * 90 * SS, 40 * SS), (x0 + s * 90 * SS, 128 * SS), (x0, 128 * SS), (x0 + s * 34 * SS, 84 * SS)]
        d.polygon(pts, fill=tail)
        d.polygon([(x0 + s * 62 * SS, 112 * SS), (x0 + s * 90 * SS, 128 * SS), (x0 + s * 90 * SS, 112 * SS)], fill=(70, 10, 20, 255))
    t = tartan(W, H, scale=SS * 2.6)
    tex = Image.fromarray(np.clip(t, 0, 255).astype(np.uint8), 'RGB').convert('RGBA')
    m = Image.new('L', (W, H), 0)
    ImageDraw.Draw(m).rounded_rectangle([62 * SS, 12 * SS, W - 62 * SS, 112 * SS], 14 * SS, fill=255)
    im.paste(tex, (0, 0), m)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([62 * SS, 12 * SS, W - 62 * SS, 112 * SS], 14 * SS, outline=(240, 200, 96, 255), width=4 * SS)
    d.rounded_rectangle([70 * SS, 20 * SS, W - 70 * SS, 104 * SS], 10 * SS, outline=(255, 236, 170, 120), width=2 * SS)
    # darken so cream text pops
    dark = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(dark).rounded_rectangle([66 * SS, 16 * SS, W - 66 * SS, 108 * SS], 12 * SS, fill=(30, 0, 8, 70))
    im = Image.alpha_composite(im, dark)
    im = shadow(im, (60, 14, w - 60, h - 30), 14, (0, 6), 6, 100)
    done(im, w, h).save(UI / f'{name}.png')


def ring(name='ring', s=160):
    im = canvas(s, s)
    glow = canvas(s, s)
    ImageDraw.Draw(glow).rounded_rectangle([14 * SS, 14 * SS, (s - 14) * SS, (s - 14) * SS], 34 * SS, outline=(255, 214, 90, 255), width=12 * SS)
    glow = glow.filter(ImageFilter.GaussianBlur(7 * SS))
    im = Image.alpha_composite(im, glow)
    ImageDraw.Draw(im).rounded_rectangle([16 * SS, 16 * SS, (s - 16) * SS, (s - 16) * SS], 32 * SS, outline=(255, 226, 120, 255), width=6 * SS)
    done(im, s, s).save(UI / f'{name}.png')


def tab(name='tab', w=160, h=112, r=26):
    im = canvas(w, h)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([4 * SS, 4 * SS, (w - 4) * SS, (h + 40) * SS], r * SS, fill=(255, 255, 255, 255))
    done(im, w, h).save(UI / f'{name}.png')


def speech_tail(name='tail', s=64):
    im = canvas(s, s)
    ImageDraw.Draw(im).polygon([(8 * SS, 0), (56 * SS, 0), (14 * SS, 56 * SS)], fill=(255, 255, 255, 255))
    done(im, s, s).save(UI / f'{name}.png')


def pattern(name='pattern', s=256):
    """Faint thistles and wee hearts to tile behind menus."""
    im = canvas(s, s)
    d = ImageDraw.Draw(im)
    def thistle(cx, cy, k):
        c = (255, 255, 255, 255)
        d.ellipse([(cx - 9 * k) * SS, (cy - 2 * k) * SS, (cx + 9 * k) * SS, (cy + 14 * k) * SS], fill=c)
        for i in range(-2, 3):
            d.polygon([((cx + i * 4 * k) * SS, (cy + 2 * k) * SS), ((cx + i * 7 * k) * SS, (cy - 16 * k) * SS), ((cx + (i * 4 + 3) * k) * SS, (cy + 2 * k) * SS)], fill=c)
        d.line([(cx * SS, (cy + 14 * k) * SS), (cx * SS, (cy + 30 * k) * SS)], fill=c, width=int(3 * k * SS))
    def heart(cx, cy, k):
        c = (255, 255, 255, 255)
        d.ellipse([(cx - 8 * k) * SS, (cy - 6 * k) * SS, cx * SS, (cy + 2 * k) * SS], fill=c)
        d.ellipse([cx * SS, (cy - 6 * k) * SS, (cx + 8 * k) * SS, (cy + 2 * k) * SS], fill=c)
        d.polygon([((cx - 8 * k) * SS, (cy - 1 * k) * SS), ((cx + 8 * k) * SS, (cy - 1 * k) * SS), (cx * SS, (cy + 10 * k) * SS)], fill=c)
    thistle(64, 52, 1.2)
    thistle(192, 180, 1.2)
    heart(192, 60, 1.0)
    heart(64, 190, 1.0)
    im = done(im, s, s)
    a = np.array(im)
    a[..., 3] = (a[..., 3].astype(float) * .07).astype(np.uint8)   # faint: the tint can't be trusted to fade it
    Image.fromarray(a, 'RGBA').save(UI / f'{name}.png')


def fade(name, w, h, horizontal):
    a = np.linspace(1, 0, w if horizontal else h)
    arr = np.zeros((h, w, 4), np.uint8)
    arr[..., :3] = 255
    arr[..., 3] = (a[None, :] if horizontal else a[:, None]) * 255
    Image.fromarray(arr, 'RGBA').save(UI / f'{name}.png')


# ---- key glyphs ------------------------------------------------------------------------------------------
def keycap(label, wmin=88, h=88, dark=False, fs=44):
    font = ImageFont.truetype(FONT, fs * SS)
    tw = font.getbbox(label)[2] - font.getbbox(label)[0]
    w = max(wmin, tw // SS + 44)
    im = canvas(w, h)
    d = ImageDraw.Draw(im)
    face, lip, ink = ((255, 248, 232, 255), (196, 170, 128, 255), (52, 40, 34, 255))
    rr(d, (3, 9, w - 3, h - 3), 18, lip)
    rr(d, (3, 3, w - 3, h - 11), 18, face)
    bb = font.getbbox(label)
    d.text(((w * SS - (bb[2] - bb[0])) / 2 - bb[0], ((h - 8) * SS - (bb[3] - bb[1])) / 2 - bb[1]), label, font=font, fill=ink)
    return done(im, w, h)


def mouse(which, h=88):
    w = 66
    im = canvas(w, h)
    d = ImageDraw.Draw(im)
    body = (8, 6, w - 8, h - 6)
    d.rounded_rectangle([v * SS for v in body], 26 * SS, fill=(255, 248, 232, 255), outline=(196, 170, 128, 255), width=4 * SS)
    mid = w / 2
    d.line([(mid * SS, 6 * SS), (mid * SS, 38 * SS)], fill=(196, 170, 128, 255), width=3 * SS)
    d.line([(8 * SS, 38 * SS), ((w - 8) * SS, 38 * SS)], fill=(196, 170, 128, 255), width=3 * SS)
    hot = (232, 160, 40, 255)
    if which == 'L':
        d.rounded_rectangle([10 * SS, 8 * SS, (mid - 1.5) * SS, 37 * SS], 22 * SS, fill=hot, corners=(True, False, False, False))
    elif which == 'R':
        d.rounded_rectangle([(mid + 1.5) * SS, 8 * SS, (w - 10) * SS, 37 * SS], 22 * SS, fill=hot, corners=(False, True, False, False))
    else:
        d.rounded_rectangle([(mid - 5) * SS, 14 * SS, (mid + 5) * SS, 32 * SS], 5 * SS, fill=hot)
    return done(im, w, h)


def padbtn(label, color, h=88, round_=True):
    w = 88 if round_ else 120
    im = canvas(w, h)
    d = ImageDraw.Draw(im)
    if round_:
        d.ellipse([4 * SS, 8 * SS, (w - 4) * SS, (h - 2) * SS], fill=tuple(int(c * .6) for c in color[:3]) + (255,))
        d.ellipse([4 * SS, 4 * SS, (w - 4) * SS, (h - 8) * SS], fill=color)
    else:
        rr(d, (4, 10, w - 4, h - 4), 24, tuple(int(c * .6) for c in color[:3]) + (255,))
        rr(d, (4, 4, w - 4, h - 12), 24, color)
    font = ImageFont.truetype(FONT, (40 if round_ else 34) * SS)
    bb = font.getbbox(label)
    d.text(((w * SS - (bb[2] - bb[0])) / 2 - bb[0], ((h - 10) * SS - (bb[3] - bb[1])) / 2 - bb[1]), label, font=font, fill=(255, 255, 255, 255))
    return done(im, w, h)


def keys():
    for k in ['E', 'Q', 'R', 'F', '1', '2', '3', 'Tab', 'Esc', 'Shift', 'Ctrl', 'Space', 'Enter']:
        keycap(k).save(KEYS / f'k_{k.lower()}.png')
    mouse('L').save(KEYS / 'k_lmb.png')
    mouse('R').save(KEYS / 'k_rmb.png')
    mouse('M').save(KEYS / 'k_scroll.png')
    padbtn('A', (92, 178, 72, 255)).save(KEYS / 'p_a.png')
    padbtn('B', (214, 70, 62, 255)).save(KEYS / 'p_b.png')
    padbtn('X', (58, 120, 210, 255)).save(KEYS / 'p_x.png')
    padbtn('Y', (232, 182, 40, 255)).save(KEYS / 'p_y.png')
    for k in ['LB', 'RB', 'LT', 'RT', 'L3', 'R3']:
        padbtn(k, (70, 74, 82, 255), round_=False).save(KEYS / f'p_{k.lower()}.png')
    im = padbtn('', (70, 74, 82, 255))
    d = ImageDraw.Draw(im)
    for yy in (30, 40, 50):
        d.rounded_rectangle([26, yy - 3, 62, yy + 3], 3, fill=(255, 255, 255, 255))
    im.save(KEYS / 'p_menu.png')
    im = padbtn('', (70, 74, 82, 255))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([24, 22, 52, 46], 4, outline=(255, 255, 255, 255), width=4)
    d.rounded_rectangle([36, 34, 64, 58], 4, fill=(70, 74, 82, 255), outline=(255, 255, 255, 255), width=4)
    im.save(KEYS / 'p_view.png')
    for k, s in [('left', '◀'), ('up', '▲'), ('right', '▶')]:
        im = padbtn('', (70, 74, 82, 255))
        d = ImageDraw.Draw(im)
        c = 44
        tri = {'left': [(30, c - 4), (56, c - 20), (56, c + 12)], 'up': [(c, 24), (c - 16, 52), (c + 16, 52)], 'right': [(58, c - 4), (32, c - 20), (32, c + 12)]}[k]
        d.polygon(tri, fill=(255, 255, 255, 255))
        im.save(KEYS / f'p_{k}.png')


button('button')
card('card')
disc('disc')
panel()
hudcard()
ribbon()
ring()
tab()
speech_tail()
pattern()
fade('fadeB', 8, 256, False)
fade('fadeL', 512, 8, True)
keys()
print('ui art done:', sorted(p.name for p in UI.glob('*.png')), len(list(KEYS.glob('*.png'))), 'keys')
