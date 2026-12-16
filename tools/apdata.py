"""Read the RAC1 apworld's data.py without executing it, and rebuild the derived tables
(gold weapons, NPC infobots, events) the same way the apworld does."""
import ast, sys
from collections import namedtuple

ItemData = namedtuple("ItemData", "id name group progression")
LocationData = namedtuple("LocationData",
    "name id kind planet pool vanilla hard soft any planets costly pricey goal no_progression",
    defaults=(False,))

def _call(node):
    args = [ast.literal_eval(a) for a in node.args]
    kw = {k.arg: ast.literal_eval(k.value) for k in node.keywords}
    return args, kw

def load(data_py):
    tree = ast.parse(open(data_py, encoding="utf-8").read())
    out = {}
    for st in tree.body:
        if isinstance(st, ast.Assign) and isinstance(st.targets[0], ast.Name):
            name = st.targets[0].id
            if name in ("GAME", "PLANETS"):
                out[name] = ast.literal_eval(st.value)
            elif name == "ITEMS":
                out[name] = tuple(ItemData(*_call(e)[0]) for e in st.value.elts)
            elif name == "LOCATIONS":
                rows = []
                for e in st.value.elts:
                    a, kw = _call(e)
                    rows.append(LocationData(*a, **kw))
                out[name] = tuple(rows)
    P, ITEMS, LOCS = out["PLANETS"], out["ITEMS"], out["LOCATIONS"]
    # gold_weapons.py
    gold_ids = (0x0A, 0x10, 0x0F, 0x14, 0x11, 0x0B, 0x19, 0x13, 0x09, 0x15)
    base = {i.id & 0xFF: i for i in ITEMS if i.group == "Weapons"}
    gold_weapons = {"Gold " + base[i].name: base[i].name for i in gold_ids}
    gold_items = tuple(ItemData(0x52430300 + i, "Gold " + base[i].name, "Weapons", base[i].progression) for i in gold_ids)
    gold_rows = [LocationData("Gold weapon case: " + base[i].name, 0x52550000 + i, "gold_vendor", "Novalis",
                 "shuffle_gold_weapons", "Gold " + base[i].name, (), (), (), (), True, True, False) for i in gold_ids]
    # npc_infobots.py
    npc_src = [r for r in LOCS if r.id is None and r.vanilla and r.vanilla.endswith(" Coordinates") and r.planet != "Veldin"]
    npc_rows = [r._replace(id=0x52440000 + (0x12 << 16) + (P.index(r.planet) << 8) + P.index(r.vanilla.removesuffix(" Coordinates")),
                           kind="npc_infobot", pool="shuffle_infobots") for r in npc_src]
    existing = {i.name for i in ITEMS}
    npc_items = tuple(ItemData(0x52430100 + P.index(n.removesuffix(" Coordinates")), n, "Coordinates", True)
                      for n in sorted(({r.vanilla for r in npc_src} | {"Novalis Coordinates"}) - existing))
    # locations.py / items.py
    all_items = ITEMS + gold_items + npc_items
    loc_rows = [r for r in LOCS if r.id is not None] + gold_rows + npc_rows
    events = [r for r in LOCS if r.id is None and r not in npc_src]
    return dict(game=out["GAME"], planets=P, items=all_items, locations=loc_rows, events=events,
                gold_weapons=gold_weapons)

def event_item(row):
    return "Victory" if row.goal else f"{row.vanilla} (NPC)"

