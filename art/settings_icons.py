"""Little chunky icons for the settings tabs: speaker, gamepad, sparkle gem, monitor.
Run: uv run --with pillow --with numpy art/settings_icons.py"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'game/Assets/Resources/Icons'
S = 8          # supersample
N = 96         # final size
INK = (58, 42, 34, 255)


def new():
    return Image.new('RGBA', (N * S, N * S), (0, 0, 0, 0))


def P(*v):
    return [x * S for x in v]


def finish(im, name):
    # chunky dark outline: dilate the alpha, colour it ink, put the art on top, then a soft drop shadow
    a = im.split()[3]
    o = a.filter(ImageFilter.MaxFilter(2 * S * 3 // 2 * 2 + 1))
    out = Image.new('RGBA', im.size, (0, 0, 0, 0))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    sh.putalpha(o.point(lambda v: v * 60 // 255))
    sh = sh.transform(sh.size, Image.AFFINE, (1, 0, 0, 0, 1, -3 * S)).filter(ImageFilter.GaussianBlur(3 * S))
    ol = Image.new('RGBA', im.size, INK)
    ol.putalpha(o)
    out = Image.alpha_composite(out, sh)
    out = Image.alpha_composite(out, ol)
    out = Image.alpha_composite(out, im)
    out.resize((N, N), Image.LANCZOS).save(OUT / f'{name}.png')


def shine(d, box):
    d.ellipse(P(*box), fill=(255, 255, 255, 150))


def speaker():
    im = new()
    d = ImageDraw.Draw(im)
    gold, dark = (246, 196, 70, 255), (214, 150, 30, 255)
    d.rounded_rectangle(P(14, 36, 34, 60), 4 * S, fill=dark)
    d.polygon(P(30, 36, 52, 18, 52, 78, 30, 60), fill=gold)
    shine(d, (36, 30, 42, 36))
    for r, w in ((14, 6), (26, 6)):
        d.arc(P(48 - r, 48 - r, 48 + r + 14, 48 + r), -50, 50, fill=(255, 248, 232, 255), width=w * S)
    finish(im, 'set_sound')


def gamepad():
    im = new()
    d = ImageDraw.Draw(im)
    body = (156, 100, 178, 255)
    d.rounded_rectangle(P(10, 30, 86, 66), 18 * S, fill=body)
    d.ellipse(P(10, 44, 38, 82), fill=body)
    d.ellipse(P(58, 44, 86, 82), fill=body)
    d.rectangle(P(22, 44, 34, 50), fill=(255, 248, 232, 255))
    d.rectangle(P(25, 41, 31, 53), fill=(255, 248, 232, 255))
    d.ellipse(P(60, 38, 68, 46), fill=(246, 196, 70, 255))
    d.ellipse(P(68, 46, 76, 54), fill=(108, 178, 72, 255))
    shine(d, (20, 32, 40, 38))
    finish(im, 'set_controls')


def sparkle():
    im = new()
    d = ImageDraw.Draw(im)
    teal, deep = (90, 196, 186, 255), (40, 140, 140, 255)
    d.polygon(P(48, 12, 74, 36, 48, 86, 22, 36), fill=teal)
    d.polygon(P(22, 36, 74, 36, 48, 86), fill=deep)
    d.polygon(P(48, 12, 60, 36, 36, 36), fill=(170, 236, 226, 255))
    for cx, cy, r in ((78, 18, 8), (16, 70, 6)):
        d.polygon(P(cx, cy - r, cx + r // 3, cy - r // 3, cx + r, cy, cx + r // 3, cy + r // 3, cx, cy + r, cx - r // 3, cy + r // 3, cx - r, cy, cx - r // 3, cy - r // 3),
                  fill=(246, 196, 70, 255))
    finish(im, 'set_graphics')


def monitor():
    im = new()
    d = ImageDraw.Draw(im)
    frame = (184, 42, 56, 255)
    d.rounded_rectangle(P(10, 16, 86, 66), 8 * S, fill=frame)
    d.rounded_rectangle(P(17, 23, 79, 59), 4 * S, fill=(120, 190, 220, 255))
    d.polygon(P(17, 59, 40, 38, 56, 52, 64, 46, 79, 59), fill=(108, 178, 72, 255))
    d.ellipse(P(62, 28, 72, 38), fill=(255, 236, 160, 255))
    d.rectangle(P(42, 66, 54, 76), fill=(140, 30, 42, 255))
    d.rounded_rectangle(P(28, 74, 68, 82), 4 * S, fill=frame)
    finish(im, 'set_display')


if __name__ == '__main__':
    speaker()
    gamepad()
    sparkle()
    monitor()
    print('settings icons written')
