# Ratchet & Clank (OpenRAC) Archipelago — PopTracker pack

A [PopTracker](https://github.com/black-sliver/PopTracker) pack for the Ratchet & Clank 1
Archipelago world from [OpenRAC/openrac-mods](https://github.com/OpenRAC/openrac-mods)
(`archipelago/apworld/rac1`, game name `Ratchet & Clank`). Built against apworld **2.6.0** (use pack 0.1.x for apworld 2.5.x).

![screenshot](docs/screenshot.png)

## Features

- **All 135 locations** on a galaxy map, one node per planet, in game order: gadgets, weapons,
  vendor slots, gold bolts, infobots, NPC coordinate rewards, skill points and gold weapon cases.
  Drek's fight is shown too, as a goal section on Veldin (return).
- **Logic that matches the apworld's `rules.py`:**
  - A planet opens with its coordinates. Veldin and the starting planet are always open.
  - A location needs its required gadgets, one of its "any of these" items, and the coordinates
    of any other planet it involves. Each gold bolt has its own requirements. As in the apworld,
    items that aren't progression (the Bomb Glove, the Taunter) are left out of the logic.
  - **Yellow (sequence break)** means the location is in logic only on Expert: you're missing a
    gadget the game's normal route uses there. On Expert logic, those locations show green.
  - Gold weapon cases need 40 gold bolts and Drek beaten (unless New Game+ is on).
  - A gold weapon counts as its base weapon.
- **Archipelago autotracking:**
  - Received items and checked locations update the tracker.
  - Beating Drek marks "Drek defeated" and the goal: the tracker reads the slot's goal status from
    the server, so this also works when you connect after the game ended.
  - The slot's settings come from slot data: logic level, every shuffle option, New Game+,
    random start and the starting planet.
  - Skill point and gold-case locations are hidden unless their option is on.
- **Manual play:** every item and setting can be clicked. "Logic" and "Starting planet" cycle
  through their values.

## Install

1. Download `dist/rac1-openrac-archipelago-poptracker.zip`, or zip this folder yourself.
2. Put the zip (or the folder) in PopTracker's `packs` folder: `Documents/PopTracker/packs` on
   Windows, `~/PopTracker/packs` on Linux and macOS.
3. In PopTracker, open the pack ("Ratchet & Clank (OpenRAC) Archipelago").
4. Click **AP** in the top bar and enter the server (e.g. `archipelago.gg:38281`), your slot
   name and the password, if there is one.

Requires PopTracker 0.25.6 or newer.

### Updates

From version 0.2.1 on, PopTracker checks for a newer version of the pack each time it loads it.
If one has been released on GitHub, it asks whether to download it, checks the download
against its SHA-256 and installs it (the old copy is moved to an `old` folder). Choosing "No"
asks again on the next start; "Skip version" stops asking for that version.

The check reads [`versions.json`](versions.json) from this repository (`versions_url` in
`manifest.json`). Version 0.2.0 and older don't have this, so update to 0.2.1 by hand once.

## Making a release

1. Set `package_version` in `manifest.json`, then rebuild the zip from the pack root:
   `zip -qrX dist/rac1-openrac-archipelago-poptracker.zip manifest.json items layouts locations maps scripts images README.md LICENSE`
2. Commit and push.
3. On GitHub, draft a release with the tag `v<package_version>` and attach
   `rac1-openrac-archipelago-poptracker.zip` (keep that name). A `## Changes` list in the
   release notes becomes the changelog.
4. Publish it. The **Update versions.json** workflow (`.github/workflows/versions.yml`) then
   downloads the attached zip, checks that its version matches the tag, and adds it to
   `versions.json` with its SHA-256. From then on PopTracker offers it to players. If the
   workflow fails (for example the tag and `package_version` differ), fix the release and run
   the workflow again from the Actions tab with the tag.

## Updating for a new apworld version

The items, locations, map, icons and `scripts/data.lua` are generated from the apworld's
`data.py`. The script parses `data.py` and never executes it:

```sh
pip install pillow lupa
python3 -I tools/generate.py path/to/openrac-mods/archipelago/apworld/rac1
python3 -I tools/test_logic.py path/to/openrac-mods/archipelago/apworld/rac1   # logic + autotracking tests
```

- `tools/test_logic.py` runs the pack's Lua against an independent Python port of `rules.py`
  over thousands of random inventories and settings. It also simulates the autotracking
  handlers.
- `tools/art.py`, `tools/render_art.js`, `tools/import_sheet.py` and `tools/import_planets.py` build the artwork (see Art below).
- `tools/fake_ap_server.py` is a minimal Archipelago server for testing a real PopTracker
  connection.
- If the apworld's `rules.py`, `gold_weapons.py`, `npc_infobots.py` or slot data change, update
  `tools/apdata.py`, `scripts/logic.lua` and `scripts/autotracking.lua` to match.

Hand-written files: `manifest.json`, `scripts/init.lua`, `scripts/logic.lua`,
`scripts/autotracking.lua`, and the `tools/` scripts. Everything else is generated.
The item, planet and map images come from `tools/art.py`.

## Art

- **Weapons, gold weapons, gadgets and items** use the icon sheet in `art/sheet/icons.png`.
  `tools/import_sheet.py` cuts out the 32x32 tiles and rebuilds each as a clean 128x128 icon:
  the dark symbol is traced into a smooth anti-aliased shape and drawn on a fresh rounded tile in
  the original tile colour, saved to `images/items/`. To change which tile goes with which item,
  edit `TILES` in that script and re-run `python3 -I tools/import_sheet.py`. Tiles with dark
  corners that aren't part of the symbol are listed in `CLEAR_CORNERS`. An SVG placed at
  `art/icons/<item>.svg` takes precedence over the sheet tile for that item.
- **Planets** (the map, the coordinates items, and the "Starting planet" setting) use the images
  in `art/sheet/planets.png`. `tools/import_planets.py`  adds a target marker to the coordinates icons,
  and pastes the planets onto the map. To change which image goes with which planet, edit `PLANETS` in that script.
- **Gold bolt and goal** use `art/sheet/gold_bolt.webp` and `art/sheet/goal.png` (also imported by
  `tools/import_sheet.py`; see `IMAGES` there).
- **The map background** (nebulae, stars, route, labels) is drawn art from
  `tools/art.py` (SVG sources in `art/`). The drawn versions of everything the sheets cover are
  kept in `art/drawn/` for reference.

```sh
python3 -I tools/art.py           # writes art/**/*.svg (skips items covered by the sheets)
node tools/render_art.js          # renders them to images/**/*.png (needs Playwright + Chromium)
python3 -I tools/import_sheet.py  # sheet icons, gold bolt and goal into images/items/
python3 -I tools/import_planets.py  # planet icons, coordinates icons, planets on the map
```

Run them in this order: `import_planets.py` pastes the planets onto the map background that
`render_art.js` renders.

To tweak one drawn icon, edit its SVG in `art/` and run only `render_art.js`. Running `art.py`
rewrites the SVGs from `tools/art.py`, which overwrites hand edits. `tools/generate.py` keeps
existing images; `--placeholders` overwrites them with plain text tiles. The settings icons are
still simple text tiles.

## License

The pack's code, scripts and data are released under the [MIT License](LICENSE), the same
license as ArchipelagoRAC2.

The license does not cover third-party artwork: the item icons and planet images in
`art/sheet/` (and the `images/` made from them) belong to their respective owners and are
included for use with this tracker only. The drawn art made by `tools/art.py` is covered by the
MIT License.
