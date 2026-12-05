# /// script
# requires-python = ">=3.10"
# dependencies = ["dmgbuild==1.6.7", "Pillow>=11,<13"]
# ///
"""Build the Mac disk image, with a Finder window that shows where to drag the game."""

import argparse
import plistlib
import tempfile
from pathlib import Path

import dmgbuild
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parents[1]
WINDOW = (680, 430)
GAME_ICON = (184, 268)
FOLDER_ICON = (496, 268)
SCALE = 2
LANCZOS = Image.Resampling.LANCZOS
CREAM, INK, TARTAN, DEEP = "#fffaf0", "#3a2418", "#b0342e", "#7a1f1a"


def s(*v):
    return tuple(x * SCALE for x in v)


def background(directory):
    canvas = ImageOps.fit(Image.open(ROOT / "site/media/hero.jpg").convert("RGBA"), s(*WINDOW), method=LANCZOS)
    canvas = Image.blend(canvas, Image.new("RGBA", canvas.size, (40, 22, 14, 255)), .35)
    logo = Image.open(ROOT / "site/img/logo.png").convert("RGBA")
    logo.thumbnail(s(320, 150), LANCZOS)
    canvas.alpha_composite(logo, ((canvas.width - logo.width) // 2, 10 * SCALE))

    card = Image.new("RGBA", canvas.size)
    d = ImageDraw.Draw(card)
    d.rounded_rectangle(s(24, 168, 656, 408), radius=26 * SCALE, fill=(0, 0, 0, 110))
    card = card.filter(ImageFilter.GaussianBlur(10 * SCALE))
    d = ImageDraw.Draw(card)
    d.rounded_rectangle(s(24, 160, 656, 400), radius=26 * SCALE, fill=CREAM, outline="#d8c7a5", width=3 * SCALE)
    canvas.alpha_composite(card)

    draw = ImageDraw.Draw(canvas)
    font = ImageFont.truetype(str(ROOT / "game/Assets/Fonts/Fredoka-SemiBold.ttf"), 22 * SCALE)
    draw.text(s(340, 190), "Drag the game into Applications", font=font, anchor="mm", fill=DEEP)
    # an arrow between the two icons, made of dots and a head
    y = GAME_ICON[1]
    for x, r in ((298, 4), (316, 5), (334, 6)):
        draw.ellipse(s(x - r, y - r, x + r, y + r), fill=TARTAN)
    draw.polygon([s(350, y - 22), s(386, y), s(350, y + 22)], fill=TARTAN)

    image = canvas.convert("RGB")
    base = directory / "shop.png"
    image.resize(WINDOW, LANCZOS).save(base, dpi=(72, 72))
    image.save(directory / "shop@2x.png", dpi=(144, 144))
    return base


def build(app, output):
    with (app / "Contents/Info.plist").open("rb") as file:
        icon = plistlib.load(file)["CFBundleIconFile"]
    if not icon.endswith(".icns"):
        icon += ".icns"
    with tempfile.TemporaryDirectory() as temporary:
        settings = {
            "format": "UDZO",
            "filesystem": "HFS+",
            "files": [str(app)],
            "symlinks": {"Applications": "/Applications"},
            "icon": str(app / "Contents/Resources" / icon),
            "icon_locations": {app.name: GAME_ICON, "Applications": FOLDER_ICON},
            "window_rect": ((180, 120), WINDOW),
            "background": str(background(Path(temporary))),
            "default_view": "icon-view",
            "icon_size": 96,
            "text_size": 14,
            "show_toolbar": False,
            "show_sidebar": False,
        }
        dmgbuild.build_dmg(str(output), "Sort Them Highlands", settings=settings)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("app", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--preview", type=Path, help="only draw the window background to this file")
    args = parser.parse_args()
    if args.preview:
        Image.open(background(args.preview.parent)).save(args.preview)
    else:
        build(args.app.resolve(), args.output.resolve())
