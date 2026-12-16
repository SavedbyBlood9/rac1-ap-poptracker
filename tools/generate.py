"""Generate the pack's items, locations, map, icons and Lua data from the RAC1 apworld.

Usage: python3 -I tools/generate.py <path to apworld/rac1> [<pack root>] [--placeholders]

Existing images are kept; --placeholders overwrites them with generated text placeholders.

The apworld's data.py is parsed, never executed. Re-run this whenever the apworld changes.
"""
import json
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import apdata  # noqa: E402

from PIL import Image, ImageDraw, ImageFont  # noqa: E402

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

# Existing images are kept unless --placeholders is given (then text placeholders overwrite them).
KEEP_ART = "--placeholders" not in sys.argv
ARGS = [a for a in sys.argv[1:] if not a.startswith("--")]

GROUP_COLORS = {
    "Gadgets": (52, 120, 210),
    "Items": (40, 160, 110),
    "Weapons": (200, 70, 60),
    "Gold Weapons": (215, 170, 30),
    "Coordinates": (120, 80, 190),
    "Gold Bolts": (230, 185, 40),
    "Settings": (90, 90, 100),
}

# Short labels for the placeholder icons.
ABBREV = {
    "Heli-Pack": "HELI", "Thruster-Pack": "THR", "Hydro-Pack": "HYD", "Sonic Summoner": "SON",
    "O2 Mask": "O2", "Pilot's Helmet": "PILOT", "Suck Cannon": "SUCK", "Bomb Glove": "BOMB",
    "Devastator": "DEV", "Swingshot": "SWING", "Visibomb Gun": "VISI", "Taunter": "TAUNT",
    "Blaster": "BLAST", "Pyrocitor": "PYRO", "Mine Glove": "MINE", "Walloper": "WALL",
    "Tesla Claw": "TESLA", "Glove of Doom": "DOOM", "Morph-o-Ray": "MORPH",
    "Hydrodisplacer": "HYDRO\nDISP", "R.Y.N.O.": "RYNO", "Drone Device": "DRONE",
    "Decoy Glove": "DECOY", "Trespasser": "TRESP", "Metal Detector": "METAL",
    "Magneboots": "MAGNE", "Grindboots": "GRIND", "Hoverboard": "HOVER", "Hologuise": "HOLO",
    "PDA": "PDA", "Map-o-Matic": "MAP", "Bolt Grabber": "GRAB", "Persuader": "PERS",
    "Platinum Zoomerator": "ZOOM", "Raritanium": "RARI", "CodeBot": "CODE",
    "Premium Nanotech": "NANO\n+", "Ultra Nanotech": "NANO\n++", "Gold Bolt": "GOLD\nBOLT",
}
PLANET_ABBREV = {
    "Veldin": "VEL", "Novalis": "NOV", "Aridia": "ARI", "Kerwan": "KER", "Eudora": "EUD",
    "Rilgar": "RIL", "Blarg": "BLG", "Umbris": "UMB", "Batalia": "BAT", "Gaspar": "GAS",
    "Orxon": "ORX", "Pokitaru": "POK", "Hoven": "HOV", "Gemlik": "GEM", "Oltanis": "OLT",
    "Quartu": "QUA", "Kalebo III": "KAL", "Drek's Fleet": "DREK", "Veldin (return)": "VEL\nRET",
}

# Positions of the planets on the placeholder galaxy map (1600x1000), in game order.
MAP_W, MAP_H = 1600, 1000


def planet_positions(n):
    cols, xs, ys = 5, [170, 485, 800, 1115, 1430], [140, 380, 620, 860]
    pos = []
    for i in range(n):
        r, c = divmod(i, cols)
        if r % 2:
            c = cols - 1 - c
        pos.append((xs[c], ys[r]))
    return pos


def code_of(name):
    return re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")


def font(size):
    return ImageFont.truetype(FONT, size)


def fit_text(draw, text, box_w, box_h, start):
    size = start
    while size > 7:
        f = font(size)
        l, t, r, b = draw.multiline_textbbox((0, 0), text, font=f, align="center", spacing=1)
        if r - l <= box_w and b - t <= box_h:
            return f
        size -= 1
    return font(7)


def icon(path, text, color, circle=False, size=64):
    if KEEP_ART and os.path.exists(path):
        return  # keep existing artwork (images rendered by tools/render_art.js)
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    dark = tuple(max(0, c - 70) for c in color)
    if circle:
        d.ellipse((3, 3, size - 4, size - 4), fill=color, outline=dark, width=4)
    else:
        d.rounded_rectangle((2, 2, size - 3, size - 3), radius=12, fill=color, outline=dark, width=4)
    f = fit_text(d, text, size - 14, size - 16, 20)
    d.multiline_text((size / 2, size / 2), text, font=f, fill="white", anchor="mm", align="center",
                     spacing=1, stroke_width=2, stroke_fill=dark)
    img.save(path)


def galaxy_map(path, planets, pos):
    if KEEP_ART and os.path.exists(path):
        return
    img = Image.new("RGB", (MAP_W, MAP_H), (8, 10, 28))
    d = ImageDraw.Draw(img)
    # Deterministic starfield.
    seed = 12345
    for _ in range(900):
        seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
        x = seed % MAP_W
        seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
        y = seed % MAP_H
        b = 90 + seed % 140
        d.point((x, y), fill=(b, b, min(255, b + 30)))
    for a, b in zip(pos, pos[1:]):
        d.line((a, b), fill=(60, 70, 120), width=4)
    f = font(26)
    for i, (name, (x, y)) in enumerate(zip(planets, pos)):
        hue = i / len(planets) * 2 * math.pi
        col = (int(120 + 100 * math.sin(hue)), int(120 + 100 * math.sin(hue + 2.1)),
               int(120 + 100 * math.sin(hue + 4.2)))
        d.ellipse((x - 62, y - 62, x + 62, y + 62), fill=col, outline=(230, 230, 255), width=3)
        d.text((x, y + 92), name, font=f, fill="white", anchor="mm", stroke_width=3, stroke_fill="black")
    img.save(path)


def main():
    apworld = ARGS[0]
    root = ARGS[1] if len(ARGS) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data = apdata.load(os.path.join(apworld, "data.py"))
    meta = json.load(open(os.path.join(apworld, "archipelago.json"), encoding="utf-8"))
    planets = data["planets"]
    items = data["items"]
    gold_weapons = data["gold_weapons"]

    for sub in ("items", "locations", "maps", "layouts", "scripts", "images/items", "images/settings",
                "images/planets", "images/maps"):
        os.makedirs(os.path.join(root, sub), exist_ok=True)

    # ---------- items ----------
    codes = {}
    item_json = []

    def group_of(it):
        return "Gold Weapons" if it.name in gold_weapons else it.group

    for it in items:
        code = code_of(it.name)
        assert code not in codes.values(), code
        codes[it.name] = code
        grp = group_of(it)
        img = f"images/items/{code}.png"
        if grp == "Coordinates":
            p = it.name.removesuffix(" Coordinates")
            icon(os.path.join(root, img), PLANET_ABBREV[p], GROUP_COLORS[grp], circle=True)
        else:
            label = ABBREV.get(it.name) or ABBREV[gold_weapons[it.name]]
            icon(os.path.join(root, img), label, GROUP_COLORS[grp])
        entry = {"name": it.name, "type": "toggle", "img": img, "codes": code}
        if it.name == "Gold Bolt":
            entry = {"name": it.name, "type": "consumable", "img": img, "codes": code,
                     "max_quantity": 99, "min_quantity": 0, "increment": 1, "decrement": 1}
        item_json.append(entry)

    # Drek, the goal (not an Archipelago item; cleared by hand or by the goal section).
    icon(os.path.join(root, "images/items/victory.png"), "GOAL", (150, 30, 30))
    item_json.append({"name": "Drek defeated", "type": "toggle", "img": "images/items/victory.png",
                      "codes": "victory"})
    with open(os.path.join(root, "items/items.json"), "w", encoding="utf-8") as fh:
        json.dump(item_json, fh, indent=2, ensure_ascii=False)

    # ---------- settings (filled from slot_data, or clicked by hand) ----------
    sd = os.path.join(root, "images/settings")
    on, off = GROUP_COLORS["Settings"], (50, 50, 55)
    settings = []

    def toggle_setting(code, name, label, default):
        icon(os.path.join(sd, f"{code}.png"), label, (40, 140, 200))
        settings.append({"name": name, "type": "toggle", "img": f"images/settings/{code}.png",
                         "codes": code, "initial_active_state": default})

    stages = []
    for idx, (nm, lab, col) in enumerate((("Relaxed", "LOGIC\nRELAX", (60, 150, 80)),
                                          ("Standard", "LOGIC\nSTD", (60, 110, 190)),
                                          ("Expert", "LOGIC\nEXP", (190, 60, 60)))):
        icon(os.path.join(sd, f"logic_{idx}.png"), lab, col)
        stages.append({"name": f"Logic: {nm}", "img": f"images/settings/logic_{idx}.png",
                       "codes": f"logic_{nm.lower()}", "inherit_codes": False})
    settings.append({"name": "Logic", "type": "progressive", "allow_disabled": False, "loop": True,
                     "initial_stage_idx": 1, "codes": "setting_logic", "stages": stages})
    for code, name, label, default in (
            ("opt_gadgets", "Shuffle gadgets", "SHUF\nGADG", True),
            ("opt_items", "Shuffle items", "SHUF\nITEM", False),
            ("opt_weapons", "Shuffle weapons", "SHUF\nWEAP", True),
            ("opt_vendor", "Shuffle vendor", "SHUF\nVEND", True),
            ("opt_gold_bolts", "Shuffle gold bolts", "SHUF\nGBOLT", True),
            ("opt_infobots", "Shuffle infobots", "SHUF\nINFO", True),
            ("opt_skill_points", "Shuffle skill points", "SKILL\nPTS", False),
            ("opt_gold_weapons", "Shuffle gold weapons", "GOLD\nCASES", False),
            ("opt_ngplus", "Start in New Game+", "NG+", False),
            ("opt_random_start", "Random starting planet", "RAND\nSTART", False)):
        toggle_setting(code, name, label, default)
    pstages = []
    for i, p in enumerate(planets):
        img = f"images/planets/{code_of(p)}.png"
        icon(os.path.join(root, img), PLANET_ABBREV[p], (40, 140, 200), circle=True)
        pstages.append({"name": f"Starting planet: {p}", "img": img, "codes": f"start_{i}",
                        "inherit_codes": False})
    settings.append({"name": "Starting planet", "type": "progressive", "allow_disabled": False,
                     "loop": True, "codes": "setting_start", "stages": pstages})
    with open(os.path.join(root, "items/settings.json"), "w", encoding="utf-8") as fh:
        json.dump(settings, fh, indent=2, ensure_ascii=False)

    # ---------- map ----------
    pos = planet_positions(len(planets))
    galaxy_map(os.path.join(root, "images/maps/galaxy.png"), planets, pos)
    with open(os.path.join(root, "maps/maps.json"), "w", encoding="utf-8") as fh:
        json.dump([{"name": "galaxy", "img": "images/maps/galaxy.png", "location_size": 56,
                    "location_border_thickness": 6}], fh, indent=2)

    # ---------- locations ----------
    visibility = {"skill": ["opt_skill_points"], "gold_vendor": ["opt_gold_weapons"]}
    by_planet = {p: [] for p in planets}
    lua_rows = []
    for row in data["locations"]:
        section = row.name.removeprefix(row.planet + ": ")
        by_planet[row.planet].append((section, row))
    planet_nodes = []
    for i, p in enumerate(planets):
        sections, seen = [], set()
        for section, row in by_planet[p]:
            assert section not in seen and "/" not in section, section
            seen.add(section)
            s = {"name": section, "item_count": 1, "access_rules": [f"^$rac1_loc|{row.id}"]}
            if row.kind in visibility:
                s["visibility_rules"] = visibility[row.kind]
            sections.append(s)
            lua_rows.append((str(row.id), f"@{p}/{section}", i + 1, row))
        if p == "Veldin (return)":
            goal = next(r for r in data["events"] if r.goal)
            gname = goal.name.removeprefix(p + ": ") + " (goal)"
            sections.append({"name": gname, "item_count": 1, "access_rules": ["^$rac1_loc|goal"]})
            lua_rows.append(("goal", f"@{p}/{gname}", i + 1, goal))
        x, y = pos[i]
        planet_nodes.append({"name": p, "access_rules": [f"^$rac1_planet|{i + 1}"],
                             "map_locations": [{"map": "galaxy", "x": x, "y": y}],
                             "sections": sections})
    with open(os.path.join(root, "locations/locations.json"), "w", encoding="utf-8") as fh:
        json.dump(planet_nodes, fh, indent=2, ensure_ascii=False)

    # ---------- layouts ----------
    def grid(names, cols):
        cs = [codes[n] for n in names]
        return [cs[i:i + cols] for i in range(0, len(cs), cols)]

    gadgets = [i.name for i in items if i.group == "Gadgets"]
    weapons = [i.name for i in items if i.group == "Weapons" and i.name not in gold_weapons]
    golds = [i.name for i in items if i.name in gold_weapons]
    specials = [i.name for i in items if i.group == "Items"]
    coords = sorted((i.name for i in items if i.group == "Coordinates"),
                    key=lambda n: planets.index(n.removesuffix(" Coordinates")))
    cols = 9
    item_groups = [
        ("Gadgets", grid(gadgets, cols)),
        ("Items", grid(specials, cols)),
        ("Weapons", grid(weapons, cols)),
        ("Gold Weapons", grid(golds, cols)),
        ("Coordinates", grid(coords, cols)),
        ("Gold Bolts & Goal", [["gold_bolt", "victory"]]),
    ]
    settings_rows = [["setting_logic", "setting_start", "opt_ngplus", "opt_random_start"],
                     ["opt_gadgets", "opt_items", "opt_weapons", "opt_vendor"],
                     ["opt_gold_bolts", "opt_infobots", "opt_skill_points", "opt_gold_weapons"]]

    def item_panel(size):
        content = [{"type": "group", "header": h, "content": {
            "type": "itemgrid", "item_margin": "2,2", "item_size": size, "h_alignment": "center",
            "rows": rows}} for h, rows in item_groups]
        return {"type": "array", "orientation": "vertical", "margin": "0,0", "content": content}

    layouts = {
        "rac1_items": item_panel(40),
        "rac1_settings": {"type": "group", "header": "Settings (from the server on connect)",
                          "content": {"type": "itemgrid", "item_margin": "2,2", "item_size": 40,
                                      "h_alignment": "center", "rows": settings_rows}},
        "rac1_side": {"type": "array", "orientation": "vertical", "margin": "0,0", "content": [
            {"type": "layout", "key": "rac1_items"}, {"type": "layout", "key": "rac1_settings"}]},
        # Wide windows: items and settings on the left, the map on the right.
        "tracker_horizontal": {
            "type": "container", "background": "#00000000",
            "content": {"type": "dock", "dropshadow": True, "content": [
                {"type": "dock", "dock": "left", "content": [{"type": "layout", "key": "rac1_side"}]},
                {"type": "map", "maps": ["galaxy"]}]}},
        # Tall windows: items and settings on top, the map below.
        "tracker_vertical": {
            "type": "container", "background": "#00000000",
            "content": {"type": "dock", "dropshadow": True, "content": [
                {"type": "dock", "dock": "top", "content": [{"type": "layout", "key": "rac1_side"}]},
                {"type": "map", "maps": ["galaxy"]}]}},
        "tracker_default": {"type": "layout", "key": "tracker_horizontal"},
        "tracker_broadcast": {"type": "array", "orientation": "vertical",
                              "content": [{"type": "layout", "key": "rac1_items"}]},
    }
    with open(os.path.join(root, "layouts/tracker.json"), "w", encoding="utf-8") as fh:
        json.dump(layouts, fh, indent=2, ensure_ascii=False)

    # ---------- Lua data ----------
    def lua_str(s):
        return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'

    def lua_list(xs):
        return "{" + ", ".join(lua_str(x) for x in xs) + "}"

    out = ["-- Generated by tools/generate.py from the RAC1 apworld "
           f"{meta.get('world_version', '?')}. Do not edit by hand.", ""]
    out.append("PLANETS = " + lua_list(planets))
    out.append("")
    out.append("-- item name -> tracker code")
    out.append("ITEM_CODES = {")
    out += [f"  [{lua_str(n)}] = {lua_str(c)}," for n, c in codes.items()]
    out.append("}")
    out.append("")
    out.append("-- Archipelago item id -> tracker code")
    out.append("ITEM_MAPPING = {")
    out += [f"  [{it.id}] = {lua_str(codes[it.name])}, -- {it.name}" for it in items]
    out.append("}")
    out.append("")
    out.append("-- a gold weapon counts as its base weapon for logic")
    out.append("GOLD_OF = {")
    out += [f"  [{lua_str(b)}] = {lua_str(codes[g])}," for g, b in gold_weapons.items()]
    out.append("}")
    out.append("")
    out.append("-- key -> {path, planet index, kind, hard, soft, any, planets}")
    out.append("LOCATIONS = {")
    # rules.py leaves items that are not progression (the Bomb Glove, the Taunter) out of a rule
    nonprog = {i.name for i in items if not i.progression}
    def prog(names):
        return tuple(n for n in names if n not in nonprog)
    lua_rows = [(k, p, i, r._replace(hard=prog(r.hard), soft=prog(r.soft), any=prog(r.any)))
                for k, p, i, r in lua_rows]
    for key, path, pidx, row in lua_rows:
        out.append(f"  [{lua_str(key)}] = {{ path = {lua_str(path)}, planet = {pidx}, kind = {lua_str(row.kind)}, "
                   f"name = {lua_str(row.name)}, hard = {lua_list(row.hard)}, soft = {lua_list(row.soft)}, "
                   f"any = {lua_list(row.any)}, planets = {lua_list(row.planets)} }},")
    out.append("}")
    out.append("")
    out.append("-- Archipelago location id -> section path")
    out.append("LOCATION_MAPPING = {")
    out += [f"  [{key}] = {lua_str(path)}," for key, path, _, _ in lua_rows if key != "goal"]
    out.append("}")
    with open(os.path.join(root, "scripts/data.lua"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(out) + "\n")

    print(f"apworld {meta.get('world_version')}: {len(items)} items, {len(lua_rows) - 1} locations, "
          f"{len(planets)} planets")


if __name__ == "__main__":
    main()
