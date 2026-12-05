"""The touch buttons, which double as the glyphs in prompts on a phone or tablet ("[E] Talk to Hamish" shows the tap button).
Run: uv run --with pillow art/touch_art.py
Each is a cream disc with a dark lip, like the keycaps, holding a drawn symbol or one of the game's icons. Drawn at 4x, saved at 176px."""
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
KEYS = ROOT / 'game/Assets/Resources/Keys'
ICONS = ROOT / 'game/Assets/Resources/Icons'
S, SS = 176, 4
N = S * SS
FACE, LIP, INK, HOT = (255, 248, 232, 255), (196, 170, 128, 255), (58, 40, 30, 255), (232, 160, 40, 255)


def disc():
    im = Image.new('RGBA', (N, N))
    d = ImageDraw.Draw(im)
    m = 6 * SS
    d.ellipse([m, m + 10 * SS, N - m, N - m], fill=LIP)
    d.ellipse([m, m, N - m, N - m - 10 * SS], fill=FACE)
    return im, d


def P(x, y):
    """A point on a 0..1 grid over the disc's face."""
    return (x * N, y * (N - 10 * SS))


def icon(im, name, k=.7, dy=0.):
    ic = Image.open(ICONS / f'{name}.png').convert('RGBA')
    sz = int(N * k)
    ic = ic.resize((sz, sz), Image.LANCZOS)
    im.alpha_composite(ic, ((N - sz) // 2, int((N - 10 * SS - sz) / 2 + dy * N)))


def arrow(d, up, cx=.5, cy=.5, k=1., color=INK):
    s = 1 if up else -1
    head = [P(cx, cy - .24 * k * s), P(cx - .2 * k, cy - .02 * k * s), P(cx + .2 * k, cy - .02 * k * s)]
    d.polygon(head, fill=color)
    w = .065 * k
    a, b = P(cx - w, cy - .04 * k * s), P(cx + w, cy + .2 * k * s)
    d.rounded_rectangle([min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])], 4 * SS, fill=color)


def save(im, name):
    im.resize((S, S), Image.LANCZOS).save(KEYS / f't_{name}.png')


def main():
    # tap: a fingertip pressing, with ripples
    im, d = disc()
    for r, a in ((.13, 255), (.21, 140)):
        c = P(.5, .36)
        d.arc([c[0] - r * N, c[1] - r * N, c[0] + r * N, c[1] + r * N], 205, 335, fill=HOT[:3] + (a,), width=int(.035 * N))
    d.rounded_rectangle([*P(.445, .33), *P(.555, .7)], int(.055 * N), fill=INK)
    d.rounded_rectangle([*P(.38, .56), *P(.66, .82)], int(.09 * N), fill=INK)
    d.ellipse([*P(.465, .345), *P(.535, .4)], fill=FACE)   # the nail
    save(im, 'tap')

    for name, ic, k in (('grab', 'arms', .74), ('throw', 'up_throw', .74), ('run', 'up_sprint', .7), ('crouch', 'up_crouch', .7)):
        im, d = disc()
        icon(im, ic, k)
        save(im, name)

    # jump: an arrow over the ground
    im, d = disc()
    arrow(d, True, .5, .45)
    d.rounded_rectangle([*P(.27, .74), *P(.73, .8)], 3 * SS, fill=HOT)
    save(im, 'jump')

    # drop: an arrow down onto the floor
    im, d = disc()
    arrow(d, False, .5, .44)
    d.rounded_rectangle([*P(.27, .74), *P(.73, .8)], 3 * SS, fill=HOT)
    save(im, 'drop')

    # pause
    im, d = disc()
    for x in (.37, .56):
        d.rounded_rectangle([*P(x, .3), *P(x + .08, .7)], 4 * SS, fill=INK)
    save(im, 'pause')

    # upgrades: a coin with a green arrow
    im, d = disc()
    icon(im, 'hud_money', .58, -.02)
    d.ellipse([*P(.56, .54), *P(.86, .84)], fill=(72, 150, 64, 255), outline=FACE, width=3 * SS)
    arrow(d, True, .71, .7, .55, FACE)
    save(im, 'upgrade')

    # switch coo: a row of three slots, the middle one picked
    im, d = disc()
    for i, x in enumerate((.17, .395, .62)):
        d.rounded_rectangle([*P(x, .38), *P(x + .2, .62)], 5 * SS, fill=HOT if i == 1 else FACE, outline=INK, width=3 * SS)
    save(im, 'swap')


if __name__ == '__main__':
    main()
    names = sorted(p.name for p in KEYS.glob('t_*.png'))
    sheet = Image.new('RGBA', (S * len(names), S), (60, 90, 60, 255))
    for i, n in enumerate(names):
        sheet.alpha_composite(Image.open(KEYS / n), (i * S, 0))
    sheet.save('/tmp/touch_sheet.png' if len(__import__('sys').argv) < 2 else __import__('sys').argv[1])
    print(names)
