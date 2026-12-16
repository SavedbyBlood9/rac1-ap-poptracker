"""Check the pack's Lua logic against a Python port of the apworld's rules.py, and exercise the
autotracking handlers with a mocked PopTracker API.

Usage: pip install lupa; python3 -I tools/test_logic.py <path to apworld/rac1> [trials]
"""
import json
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import apdata  # noqa: E402
from lupa import LuaRuntime  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NONE, SB, NORMAL = 0, 5, 6


# ---------- Python port of rules.py (the reference) ----------
class Ref:
    def __init__(self, data, opts, inv):
        self.d, self.o = data, opts
        self.planets = data["planets"]
        self.start = self.planets[opts["starting_planet"]]
        self.items = set()
        self.gold_bolts = inv.count("Gold Bolt")
        for name in inv:
            # World.collect_item: an (advancement) gold weapon is collected as its base weapon.
            self.items.add(data["gold_weapons"].get(name, name))
        events = {apdata.event_item(r) for r in data["events"]}
        self.item_names = {i.name for i in data["items"]}
        self.nonprog = {i.name for i in data["items"] if not i.progression}
        self.events = events
        # Events: Veldin's way to Novalis is always reachable; Victory needs the goal's rule.
        if opts["random_starting_planet"]:
            self.items.add(f"{self.start} Coordinates")
        else:
            self.items.add("Novalis Coordinates (NPC)")
        goal = next(r for r in data["events"] if r.goal)
        if self.loc_ok(goal):
            self.items.add("Victory")

    def coordinates(self, planet):
        names = [f"{planet} Coordinates", f"{planet} Coordinates (NPC)"]
        return [n for n in names if n in self.item_names or n in self.events]

    def region_ok(self, planet):
        i = self.planets.index(planet)
        ok = i == 0 or planet == self.start or any(n in self.items for n in self.coordinates(planet))
        return ok

    def loc_ok(self, row):
        expert = self.o["logic"] == 2
        if not self.region_ok(row.planet):
            return False
        prog = lambda names: [n for n in names if n not in self.nonprog]  # rules.py is_progression
        if not all(n in self.items for n in prog(row.hard)):
            return False
        if row.any and not any(n in self.items for n in prog(row.any)):
            return False
        for p in row.planets:
            if not any(n in self.items for n in self.coordinates(p)):
                return False
        extra = [n for n in prog(row.soft) if n not in row.hard]
        if extra and not (all(n in self.items for n in extra) or expert):
            return False
        relaxed = self.o["logic"] == 0
        if row.name == "Oltanis: the PDA's seller" and relaxed and "Heli-Pack" not in self.items:
            return False
        if row.name == "Rilgar: the bouncer, the coordinates of Umbris" and relaxed and "Hydrodisplacer" not in self.items:
            return False
        if row.kind == "gold_vendor":
            if self.gold_bolts < 40:
                return False
            if not self.o["start_in_new_game_plus"] and "Victory" not in self.items:
                return False
        return True


# ---------- mocked PopTracker ----------
LUA_PRELUDE = """
AccessibilityLevel = { None = 0, Partial = 1, Inspect = 3, SequenceBreak = 5, Normal = 6, Cleared = 7 }
OBJECTS = {}
local Obj = {}
Obj.__index = Obj
function mkobj(code, kind, extra)
  local o = setmetatable({ Type = kind, Active = false, AcquiredCount = 0, Increment = 1,
                           CurrentStage = 0, ChestCount = 1, AvailableChestCount = 1 }, Obj)
  if extra then for k, v in pairs(extra) do o[k] = v end end
  OBJECTS[code] = o
  return o
end
Tracker = {}
function Tracker:FindObjectForCode(code) return OBJECTS[code] end
function Tracker:ProviderCountForCode(code)
  local o = OBJECTS[code]
  if not o then return 0 end
  if o.Type == "consumable" then return o.AcquiredCount end
  if o.Type == "toggle" then return o.Active and 1 or 0 end
  return 0
end
HANDLERS = {}
Archipelago = {}
function Archipelago:AddClearHandler(n, f) HANDLERS.clear = f end
function Archipelago:AddItemHandler(n, f) HANDLERS.item = f end
function Archipelago:AddLocationHandler(n, f) HANDLERS.location = f end
function Archipelago:AddRetrievedHandler(n, f) HANDLERS.retrieved = f end
function Archipelago:AddSetReplyHandler(n, f) HANDLERS.setreply = f end
NOTIFY, GETS = {}, {}
function Archipelago:SetNotify(keys) for _, k in ipairs(keys) do NOTIFY[k] = true end end
function Archipelago:Get(keys) for _, k in ipairs(keys) do GETS[k] = true end end
Archipelago.TeamNumber, Archipelago.PlayerNumber = 0, 3
"""


def make_lua():
    lua = LuaRuntime(unpack_returned_tuples=True)
    lua.execute(LUA_PRELUDE)
    for f in ("data.lua", "logic.lua", "autotracking.lua"):
        lua.execute(open(os.path.join(ROOT, "scripts", f), encoding="utf-8").read())
    mk = lua.globals().mkobj
    for f in ("items.json", "settings.json"):
        for it in json.load(open(os.path.join(ROOT, "items", f), encoding="utf-8")):
            extra = lua.table()
            if it["type"] == "toggle":
                extra["Active"] = bool(it.get("initial_active_state", False))
            if it["type"] == "progressive":
                extra["CurrentStage"] = it.get("initial_stage_idx", 0)
            mk(it["codes"], it["type"], extra)
    for loc in json.load(open(os.path.join(ROOT, "locations", "locations.json"), encoding="utf-8")):
        for s in loc["sections"]:
            mk(f"@{loc['name']}/{s['name']}", "section", None)
    return lua


def apworld_cases(lua, data):
    """Cases from the apworld's own test/test_logic.py, run against the pack's Lua."""
    G, obj = lua.globals(), lua.globals().OBJECTS
    ids = {r.name: str(r.id) for r in data["locations"]}

    def level(location, inv):
        for i in data["items"]:
            o = obj[G.ITEM_MAPPING[i.id]]
            if o.Type == "consumable":
                o.AcquiredCount = inv.count(i.name)
            else:
                o.Active = i.name in inv
        obj.victory.Active = False
        obj.setting_logic.CurrentStage = 1
        obj.setting_start.CurrentStage = 0
        obj.opt_ngplus.Active = False
        obj.opt_random_start.Active = False
        return G.rac1_loc(ids[location])

    fails = []
    for location, coords, key in (("Kalebo III: gold bolt 1", "Kalebo III Coordinates", "Grindboots"),
                                  ("Aridia: gold bolt 1", "Aridia Coordinates", "Visibomb Gun")):
        if level(location, [coords]) == NORMAL:
            fails.append(f"{location} reachable without {key}")
        if level(location, [coords, key]) != NORMAL:
            fails.append(f"{location} not reachable with {key}")
    codebot = G.LOCATIONS[ids["Drek's Fleet: the CodeBot"]]
    if "Hologuise" in list(codebot.hard.values()):
        fails.append("Drek's Fleet: the CodeBot asks for the Hologuise")
    for f in fails:
        print("APWORLD CASE FAILED:", f)
    print(f"apworld cases: {'ok' if not fails else len(fails)}")
    return not fails


def main():
    data = apdata.load(os.path.join(sys.argv[1], "data.py"))
    trials = int(sys.argv[2]) if len(sys.argv) > 2 else 3000
    lua = make_lua()
    G = lua.globals()
    obj = G.OBJECTS
    rng = random.Random(1)
    names = [i.name for i in data["items"] if i.name != "Gold Bolt"]
    rows = list(data["locations"]) + [r for r in data["events"] if r.goal]

    # Every section path in locations.json is mapped, and vice versa.
    paths = {f"@{l['name']}/{s['name']}" for l in json.load(open(os.path.join(ROOT, "locations/locations.json")))
             for s in l["sections"]}
    mapped = {G.LOCATIONS[k].path for k in G.LOCATIONS}
    assert paths == mapped, (paths ^ mapped)
    assert len(list(G.LOCATION_MAPPING)) == len(data["locations"])
    for r in data["locations"]:
        assert G.LOCATION_MAPPING[r.id] is not None, r.name
    for i in data["items"]:
        assert G.ITEM_MAPPING[i.id] is not None, i.name

    mismatches = 0
    checked = 0
    for t in range(trials):
        opts = {"logic": rng.randrange(3), "start_in_new_game_plus": rng.random() < 0.3,
                "random_starting_planet": rng.random() < 0.4}
        opts["starting_planet"] = rng.randrange(1, len(data["planets"]) - 2) if opts["random_starting_planet"] else 0
        density = rng.random()
        inv = [n for n in names if rng.random() < density]
        inv += ["Gold Bolt"] * rng.choice([0, 10, 39, 40, 55])
        # Set tracker state.
        for i in data["items"]:
            o = obj[G.ITEM_MAPPING[i.id]]
            if o.Type == "consumable":
                o.AcquiredCount = inv.count(i.name)
            else:
                o.Active = i.name in inv
        obj.victory.Active = False
        obj.setting_logic.CurrentStage = opts["logic"]
        obj.setting_start.CurrentStage = opts["starting_planet"]
        obj.opt_ngplus.Active = opts["start_in_new_game_plus"]
        obj.opt_random_start.Active = opts["random_starting_planet"]

        ref = Ref(data, opts, inv)
        expert_ref = Ref(data, dict(opts, logic=2), inv)
        for r in rows:
            key = "goal" if r.goal else str(r.id)
            got = G.rac1_loc(key)
            want = NORMAL if ref.loc_ok(r) else NONE
            checked += 1
            if (got == NORMAL) != (want == NORMAL):
                mismatches += 1
                if mismatches < 10:
                    print("MISMATCH", r.name, opts, "lua", got, "ref", want)
            # Sequence break (yellow) only where expert logic would allow it.
            if got == SB and not expert_ref.loc_ok(r):
                mismatches += 1
                if mismatches < 10:
                    print("BAD SEQUENCE BREAK", r.name, opts)
            if got == NONE and expert_ref.loc_ok(r) and r.kind != "gold_vendor":
                mismatches += 1
                if mismatches < 10:
                    print("MISSED SEQUENCE BREAK", r.name, opts)
        # Planet-level rule matches the region rule.
        for idx, p in enumerate(data["planets"]):
            if (G.rac1_planet(str(idx + 1)) == NORMAL) != ref.region_ok(p):
                mismatches += 1
                print("PLANET MISMATCH", p, opts)
    print(f"logic: {trials} random states, {checked} location checks, {mismatches} mismatches")
    apworld_cases(lua, data)

    # ---------- autotracking ----------
    H = G.HANDLERS
    sd = lua.table_from({"logic": 2, "starting_planet": 5, "shuffle_skill_points": 1,
                         "shuffle_gold_weapons": True, "random_starting_planet": 1,
                         "start_in_new_game_plus": 0, "shuffle_gadgets": 0, "npc_infobot_checks": 1})
    H.clear(sd)
    assert obj.setting_logic.CurrentStage == 2 and obj.setting_start.CurrentStage == 5
    assert obj.opt_skill_points.Active and obj.opt_gold_weapons.Active and obj.opt_random_start.Active
    assert not obj.opt_gadgets.Active and not obj.opt_ngplus.Active
    assert obj.heli_pack.Active is False and obj.gold_bolt.AcquiredCount == 0
    by_name = {i.name: i.id for i in data["items"]}
    H.item(0, by_name["Heli-Pack"], "Heli-Pack", 1)
    H.item(1, by_name["Gold Bolt"], "Gold Bolt", 1)
    H.item(2, by_name["Gold Bolt"], "Gold Bolt", 1)
    H.item(2, by_name["Gold Bolt"], "Gold Bolt", 1)  # repeated index: ignored
    H.item(3, 0x12345678, "Other game's item", 2)     # unknown id: ignored
    assert obj.heli_pack.Active and obj.gold_bolt.AcquiredCount == 2
    first = data["locations"][0]
    path = G.LOCATION_MAPPING[first.id]
    H.location(first.id, first.name)
    assert obj[path].AvailableChestCount == 0
    H.location(first.id, first.name)
    assert obj[path].AvailableChestCount == 0
    H.clear(lua.table())
    assert obj[path].AvailableChestCount == 1 and not obj.heli_pack.Active
    # Beating Drek: the goal arrives as the slot's client status (30 = goal), not as an item.
    key = "_read_client_status_0_3"
    goal = G.LOCATIONS["goal"].path
    assert G.NOTIFY[key] and G.GETS[key], "client status key not watched"
    H.retrieved(key, 20)                       # playing: nothing changes
    assert not obj.victory.Active and obj[goal].AvailableChestCount == 1
    H.retrieved("_read_client_status_0_4", 30)  # another slot's goal: ignored
    assert not obj.victory.Active
    H.setreply(key, 30, 20)                     # goal reached while connected
    assert obj.victory.Active and obj[goal].AvailableChestCount == 0
    H.clear(lua.table())
    assert not obj.victory.Active and obj[goal].AvailableChestCount == 1
    H.retrieved(key, 30)                        # goal already reached when connecting
    assert obj.victory.Active and obj[goal].AvailableChestCount == 0
    print("autotracking: ok")
    return 1 if mismatches else 0


if __name__ == "__main__":
    sys.exit(main())
