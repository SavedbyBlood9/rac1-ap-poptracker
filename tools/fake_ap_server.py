"""Minimal fake Archipelago server for testing the pack's autotracking in PopTracker.
usage: python3 -I tools/fake_ap_server.py tools <apworld/rac1 dir> [log file]
then: poptracker --ap-host ws://127.0.0.1:38281 --ap-slot Tester <pack dir>
FAKE_GOAL=now: the slot has already reached its goal (client status 30) when the tracker connects;
FAKE_GOAL=later: it reaches it a few seconds after connecting (sent as a SetReply)."""
import asyncio
import json
import os
import sys

sys.path.insert(0, sys.argv[1])
import apdata  # noqa: E402
import websockets  # noqa: E402

d = apdata.load(sys.argv[2] + "/data.py")
GAME = d["game"]
items = {i.name: i.id for i in d["items"]}
locs = {r.name: r.id for r in d["locations"]}
VERSION = {"major": 0, "minor": 6, "build": 7, "class": "Version"}

RECEIVED = ["Heli-Pack", "Swingshot", "Kerwan Coordinates", "Aridia Coordinates",
            "Gold Bolt", "Gold Bolt", "Gold Bolt", "Gold Blaster"]
CHECKED = ["Novalis: the vendor's Pyrocitor", "Veldin: the starting Bomb Glove"]
SLOT_DATA = {"npc_infobot_checks": 1, "starting_planet": 0, "logic": 2, "shuffle_gadgets": 1,
             "shuffle_weapons": 1, "shuffle_vendor": 1, "shuffle_gold_bolts": 1,
             "shuffle_infobots": 1, "shuffle_skill_points": 1, "starting_weapons": 0,
             "shuffle_gold_weapons": 1, "shuffle_items": 0, "start_in_new_game_plus": 0,
             "random_starting_planet": 0}
GOAL = os.environ.get("FAKE_GOAL", "")
STATUS_KEY = "_read_client_status_0_1"
log = open(sys.argv[3], "w") if len(sys.argv) > 3 else sys.stdout


async def handler(ws):
    await ws.send(json.dumps([{
        "cmd": "RoomInfo", "version": VERSION, "generator_version": VERSION, "tags": [],
        "password": False, "permissions": {"release": 2, "collect": 2, "remaining": 2},
        "hint_cost": 10, "location_check_points": 1, "games": [GAME],
        "datapackage_checksums": {GAME: "test"}, "seed_name": "test", "time": 0}]))
    async for raw in ws:
        for msg in json.loads(raw):
            print("<-", msg.get("cmd"), {k: v for k, v in msg.items() if k != "cmd"}, file=log, flush=True)
            cmd = msg.get("cmd")
            if cmd == "GetDataPackage":
                await ws.send(json.dumps([{"cmd": "DataPackage", "data": {"games": {GAME: {
                    "item_name_to_id": items, "location_name_to_id": locs, "checksum": "test"}}}}]))
            elif cmd == "Connect":
                checked = [locs[n] for n in CHECKED]
                await ws.send(json.dumps([{
                    "cmd": "Connected", "team": 0, "slot": 1,
                    "players": [{"team": 0, "slot": 1, "alias": "Tester", "name": "Tester", "class": "NetworkPlayer"}],
                    "missing_locations": [i for i in locs.values() if i not in checked],
                    "checked_locations": checked, "slot_data": SLOT_DATA,
                    "slot_info": {"1": {"name": "Tester", "game": GAME, "type": 1, "group_members": [], "class": "NetworkSlot"}},
                    "hint_points": 0}]))
                await ws.send(json.dumps([{"cmd": "ReceivedItems", "index": 0, "items": [
                    {"item": items[n], "location": -1, "player": 1, "flags": 0, "class": "NetworkItem"}
                    for n in RECEIVED]}]))
            elif cmd == "Sync":
                pass
            elif cmd == "Get":
                status = 30 if GOAL == "now" else 20
                await ws.send(json.dumps([{"cmd": "Retrieved", "keys": {
                    k: (status if k == STATUS_KEY else None) for k in msg.get("keys", [])}}]))
            elif cmd == "SetNotify" and GOAL == "later" and STATUS_KEY in msg.get("keys", []):
                async def reach_goal():
                    await asyncio.sleep(4)
                    await ws.send(json.dumps([{"cmd": "SetReply", "key": STATUS_KEY, "value": 30,
                                               "original_value": 20, "slot": 1}]))
                asyncio.ensure_future(reach_goal())


async def main():
    async with websockets.serve(handler, "127.0.0.1", 38281):
        await asyncio.sleep(25)

asyncio.run(main())
