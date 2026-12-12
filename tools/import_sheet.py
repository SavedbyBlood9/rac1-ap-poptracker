"""Cut item icons out of art/sheet/icons.png (32x32 tiles on a purple background) and rebuild
them as clean 128x128 icons in images/items/<code>.png: each symbol is traced into a smooth
shape and drawn on a fresh rounded tile in the original tile colour.

Usage: python3 -I tools/import_sheet.py
Also imports the standalone images in IMAGES (the gold bolt and the goal).
"""
import os

from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# (top, left) of each tile in the sheet -> item code
TILES = {
    # weapons (blue)
    (5, 5): "bomb_glove", (5, 42): "pyrocitor", (5, 79): "blaster", (5, 116): "glove_of_doom",
    (5, 153): "mine_glove", (42, 5): "taunter", (42, 42): "suck_cannon", (42, 79): "devastator",
    (42, 116): "walloper", (42, 153): "visibomb_gun", (79, 5): "decoy_glove",
    (79, 42): "drone_device", (79, 79): "tesla_claw", (79, 116): "morph_o_ray", (79, 153): "r_y_n_o",
    # gold weapons (orange)
    (116, 5): "gold_bomb_glove", (116, 42): "gold_pyrocitor", (116, 79): "gold_blaster",
    (116, 116): "gold_glove_of_doom", (116, 153): "gold_mine_glove", (153, 5): "gold_suck_cannon",
    (153, 42): "gold_devastator", (153, 79): "gold_decoy_glove", (153, 116): "gold_tesla_claw",
    (153, 153): "gold_morph_o_ray",
    # gadgets (green, yellow, orange, red)
    (205, 42): "trespasser", (205, 79): "hydrodisplacer", (205, 116): "swingshot",
    (242, 42): "metal_detector", (242, 79): "hologuise", (242, 116): "pda",
    (279, 42): "heli_pack", (279, 79): "thruster_pack", (279, 116): "hydro_pack",
    (316, 42): "pilot_s_helmet", (316, 79): "sonic_summoner", (316, 116): "o2_mask",
    (353, 61): "grindboots", (353, 98): "magneboots",
    # items (purple)
    (405, 42): "hoverboard", (405, 79): "persuader", (405, 116): "bolt_grabber",
    (442, 42): "premium_nanotech", (442, 79): "ultra_nanotech", (442, 116): "map_o_matic",
    (479, 42): "platinum_zoomerator", (479, 79): "raritanium", (479, 116): "codebot",
}

# Tiles whose corners are dark in the sheet itself
CLEAR_CORNERS = {"persuader", "hydrodisplacer"}

# Standalone images in art/sheet/ (transparent background) -> item code
IMAGES = {"gold_bolt.webp": "gold_bolt", "goal.png": "victory"}


def _lum(p):
    return 0.299 * p[0] + 0.587 * p[1] + 0.114 * p[2]


def clean_tile(tile, size=128, inset=12, clear_corners=False):
    """Rebuild a 32x32 tile as a smooth icon: the dark symbol is traced into an anti-aliased
    shape (upscale, blur, re-threshold) and drawn on a fresh rounded tile in the tile's colour."""
    tile = tile.convert("RGB")
    px = [tile.getpixel((x, y)) for y in range(32) for x in range(32)]
    light = sorted(px, key=_lum)[len(px) // 2:]           # background: the lighter half
    bg = tuple(sorted(c[i] for c in light)[len(light) // 2] for i in range(3))
    bl = _lum(bg)
    # symbol coverage 0..255: how much darker than the background each pixel is
    mask = Image.new("L", (32, 32))
    cov = [max(0, min(255, round((bl - _lum(p)) / max(1, bl - 25) * 255))) for p in px]
    if clear_corners:  # black corner wedges that are part of the tile, not the symbol
        for y in range(32):
            for x in range(32):
                if min(x, 31 - x) + min(y, 31 - y) < 11:
                    cov[y * 32 + x] = 0
    mask.putdata(cov)
    k = 8
    big = mask.resize((32 * k, 32 * k), Image.BICUBIC).filter(ImageFilter.GaussianBlur(k * .45))
    lut = []
    for v in range(256):
        t = min(1, max(0, (v / 255 - .38) / .24))           # smoothstep around the edge
        lut.append(round(255 * t * t * (3 - 2 * t)))
    big = big.point(lut)
    inner = size - 2 * inset
    glyph_mask = big.resize((inner, inner), Image.LANCZOS)

    def shade(c, f):
        return tuple(max(0, min(255, round(v * f))) for v in c)

    top, bottom = shade(bg, 1.25), shade(bg, .72)
    grad = Image.new("RGBA", (size, size))
    for y in range(size):
        t = y / (size - 1)
        grad.paste((*[round(a + (b - a) * t) for a, b in zip(top, bottom)], 255), (0, y, size, y + 1))
    k2 = 4  # supersampled rounded shapes
    shape = Image.new("L", (size * k2, size * k2))
    ImageDraw.Draw(shape).rounded_rectangle((2 * k2, 2 * k2, (size - 3) * k2, (size - 3) * k2), radius=22 * k2, fill=255)
    shape = shape.resize((size, size), Image.LANCZOS)
    icon = Image.new("RGBA", (size, size))
    icon.paste(grad, (0, 0), shape)
    # gloss on the upper part
    gloss = Image.new("L", (size * k2, size * k2))
    ImageDraw.Draw(gloss).rounded_rectangle((8 * k2, 7 * k2, (size - 9) * k2, 54 * k2), radius=16 * k2, fill=60)
    gloss = gloss.resize((size, size), Image.LANCZOS)
    icon.alpha_composite(Image.merge("RGBA", (*[Image.new("L", (size, size), 255)] * 3, gloss)))
    # border
    ring = Image.new("L", (size * k2, size * k2))
    ImageDraw.Draw(ring).rounded_rectangle((2 * k2, 2 * k2, (size - 3) * k2, (size - 3) * k2), radius=22 * k2, outline=255, width=4 * k2)
    ring = ring.resize((size, size), Image.LANCZOS)
    icon.alpha_composite(Image.merge("RGBA", (*[Image.new("L", (size, size), v) for v in shade(bg, .38)], ring)))
    # symbol, with a soft light edge below it so it reads on dark tiles too
    full = Image.new("L", (size, size))
    full.paste(glyph_mask, (inset, inset))
    lift = Image.new("L", (size, size))
    lift.paste(full.point(lambda v: v * 0.35), (0, 2))
    icon.alpha_composite(Image.merge("RGBA", (*[Image.new("L", (size, size), 255)] * 3, lift)))
    icon.alpha_composite(Image.merge("RGBA", (Image.new("L", (size, size), 22), Image.new("L", (size, size), 18),
                                              Image.new("L", (size, size), 34), full)))
    return icon


def main():
    sheet = Image.open(os.path.join(ROOT, "art", "sheet", "icons.png")).convert("RGBA")
    out = os.path.join(ROOT, "images", "items")
    for (top, left), code in TILES.items():
        if os.path.exists(os.path.join(ROOT, "art", "icons", f"{code}.svg")):
            continue  # an SVG in art/icons/ takes precedence over the sheet tile
        assert os.path.exists(os.path.join(out, f"{code}.png")), f"unknown item code {code}"
        tile = sheet.crop((left, top, left + 32, top + 32))
        clean_tile(tile, clear_corners=code in CLEAR_CORNERS).save(os.path.join(out, f"{code}.png"))
    for fname, code in IMAGES.items():
        im = Image.open(os.path.join(ROOT, "art", "sheet", fname)).convert("RGBA")
        im = im.crop(im.getbbox())
        s = 120 / max(im.size)
        im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
        canvas = Image.new("RGBA", (128, 128))
        canvas.alpha_composite(im, ((128 - im.width) // 2, (128 - im.height) // 2))
        canvas.save(os.path.join(out, f"{code}.png"))
    used = sum(not os.path.exists(os.path.join(ROOT, "art", "icons", f"{c}.svg")) for c in TILES.values())
    print(f"imported {used} sheet tiles and {len(IMAGES)} images")


if __name__ == "__main__":
    main()
