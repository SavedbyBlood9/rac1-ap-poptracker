"""Use the planet images in art/sheet/planets.png (6x3 grid on a purple background) for:
  * images/planets/<planet>.png         the "Starting planet" setting icons
  * images/items/<planet>_coordinates.png  the coordinates items (planet + a target marker)
  * images/maps/galaxy.png               pasted onto the rendered map background

Run after tools/render_art.js (which renders the map background and labels):
    python3 -I tools/import_planets.py
"""
import os
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from generate import code_of, planet_positions  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BG = (192, 0, 255)
COLS = [(7, 132), (139, 264), (273, 397), (405, 530), (539, 663), (671, 796)]
ROWS = [(5, 131), (139, 264), (272, 397)]

# Sheet index (left to right, top to bottom) for each planet, in the apworld's planet order.
PLANETS = {
    "Veldin": 17, "Novalis": 0, "Aridia": 2, "Kerwan": 1, "Eudora": 3, "Rilgar": 5, "Blarg": 4,
    "Umbris": 7, "Batalia": 6, "Gaspar": 9, "Orxon": 8, "Pokitaru": 15, "Hoven": 11, "Gemlik": 12,
    "Oltanis": 13, "Quartu": 14, "Kalebo III": 10, "Drek's Fleet": 16, "Veldin (return)": 17,
}


def key_out(tile):
    """Purple background -> transparency, unmixing the purple from anti-aliased edges."""
    rgba = Image.new("RGBA", tile.size)
    src, dst = tile.load(), rgba.load()
    for y in range(tile.height):
        for x in range(tile.width):
            r, g, b = src[x, y]
            d = ((r - BG[0]) ** 2 + (g - BG[1]) ** 2 + (b - BG[2]) ** 2) ** .5
            a = min(1.0, max(0.0, (d - 60) / 110))
            if a == 0:
                dst[x, y] = (0, 0, 0, 0)
                continue
            un = [min(255, max(0, round((c - (1 - a) * k) / a))) for c, k in zip((r, g, b), BG)]
            dst[x, y] = (*un, round(a * 255))
    return rgba.crop(rgba.getbbox())


def fit(img, box, size):
    """Scale img to fit a box x box square, centred on a size x size canvas."""
    s = box / max(img.size)
    im = img.resize((max(1, round(img.width * s)), max(1, round(img.height * s))), Image.LANCZOS)
    canvas = Image.new("RGBA", (size, size))
    canvas.alpha_composite(im, ((size - im.width) // 2, (size - im.height) // 2))
    return canvas


def reticle(size=128, cx=102, cy=102):
    k = 4
    im = Image.new("RGBA", (size * k, size * k))
    d = ImageDraw.Draw(im)
    X, Y = cx * k, cy * k
    d.ellipse((X - 17 * k, Y - 17 * k, X + 17 * k, Y + 17 * k), fill=(21, 18, 43, 220))
    d.ellipse((X - 12 * k, Y - 12 * k, X + 12 * k, Y + 12 * k), outline=(255, 224, 102, 255), width=int(3.5 * k))
    for (x1, y1, x2, y2) in ((0, -17, 0, -7), (0, 7, 0, 17), (-17, 0, -7, 0), (7, 0, 17, 0)):
        d.line((X + x1 * k, Y + y1 * k, X + x2 * k, Y + y2 * k), fill=(255, 224, 102, 255), width=int(3.5 * k))
    d.ellipse((X - 3 * k, Y - 3 * k, X + 3 * k, Y + 3 * k), fill=(255, 90, 58, 255))
    return im.resize((size, size), Image.LANCZOS)


def main():
    sheet = Image.open(os.path.join(ROOT, "art", "sheet", "planets.png")).convert("RGB")
    sprites = []
    for (y0, y1) in ROWS:
        for (x0, x1) in COLS:
            sprites.append(key_out(sheet.crop((x0, y0, x1 + 1, y1 + 1))))
    names = list(PLANETS)
    mark = reticle()
    for name, idx in PLANETS.items():
        sp = sprites[idx]
        fit(sp, 124, 128).save(os.path.join(ROOT, "images", "planets", f"{code_of(name)}.png"))
        if name != "Veldin":  # no coordinates item for the starting planet
            icon = fit(sp, 112, 128)
            icon.alpha_composite(mark)
            icon.save(os.path.join(ROOT, "images", "items", f"{code_of(name + ' Coordinates')}.png"))
    path = os.path.join(ROOT, "images", "maps", "galaxy.png")
    galaxy = Image.open(path).convert("RGBA")
    for name, (x, y) in zip(names, planet_positions(len(names))):
        im = fit(sprites[PLANETS[name]], 150, 160)
        galaxy.alpha_composite(im, (x - 80, y - 80))
    galaxy.convert("RGB").save(path)
    print(f"placed {len(PLANETS)} planets")


if __name__ == "__main__":
    main()
