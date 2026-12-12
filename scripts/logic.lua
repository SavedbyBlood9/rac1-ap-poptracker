-- Access logic, mirroring the apworld's rules.py:
--  * a planet opens with its coordinates (Veldin and the starting planet are always open);
--    Drek's Fleet also needs the Hologuise;
--  * a location needs all of its "hard" items, one of its "any" items, and the coordinates of
--    any other planet it takes;
--  * its "soft" items (what the game's route uses) are needed in relaxed/standard logic but not
--    in expert. When only those are missing, the location shows as a sequence break (yellow);
--  * a gold weapon case needs 40 gold bolts, and Drek beaten unless New Game+ is on.

local function count(code)
    return Tracker:ProviderCountForCode(code)
end

local function stage(code)
    local obj = Tracker:FindObjectForCode(code)
    if obj then
        return obj.CurrentStage
    end
    return 0
end

function rac1_logic_level()      -- 0 relaxed, 1 standard, 2 expert
    return stage("setting_logic")
end

function rac1_starting_planet()  -- 1-based index into PLANETS
    return stage("setting_start") + 1
end

local resolving_goal = false

-- Has the player this item (by its apworld name)?
function rac1_has(name)
    if name == "Novalis Coordinates (NPC)" then
        -- The fixed first flight from Veldin; with a random start it gives the start planet instead.
        return count("opt_random_start") == 0
    end
    if name == "Victory" then
        if count("victory") > 0 then
            return true
        end
        if resolving_goal then
            return false
        end
        resolving_goal = true
        local level = rac1_location_level("goal")
        resolving_goal = false
        return level == AccessibilityLevel.Normal
    end
    local code = ITEM_CODES[name]
    if code and count(code) > 0 then
        return true
    end
    local gold = GOLD_OF[name]
    return gold ~= nil and count(gold) > 0
end

local function has_coordinates(planet)
    if count("opt_random_start") > 0 and PLANETS[rac1_starting_planet()] == planet then
        -- With a random start, the fixed Veldin event hands out the starting planet's coordinates.
        return true
    end
    return rac1_has(planet .. " Coordinates") or rac1_has(planet .. " Coordinates (NPC)")
end

local function planet_open(index)
    local name = PLANETS[index]
    local open = index == 1 or index == rac1_starting_planet() or has_coordinates(name)
    if name == "Drek's Fleet" then
        open = open and rac1_has("Hologuise")
    end
    return open
end

-- Location access rule: "^$rac1_planet|<index>"
function rac1_planet(index)
    if planet_open(tonumber(index)) then
        return AccessibilityLevel.Normal
    end
    return AccessibilityLevel.None
end

function rac1_location_level(key)
    local row = LOCATIONS[key]
    if not row then
        return AccessibilityLevel.None
    end
    if not planet_open(row.planet) then
        return AccessibilityLevel.None
    end
    for _, name in ipairs(row.hard) do
        if not rac1_has(name) then
            return AccessibilityLevel.None
        end
    end
    if #row.any > 0 then
        local ok = false
        for _, name in ipairs(row.any) do
            if rac1_has(name) then
                ok = true
                break
            end
        end
        if not ok then
            return AccessibilityLevel.None
        end
    end
    for _, planet in ipairs(row.planets) do
        if not has_coordinates(planet) then
            return AccessibilityLevel.None
        end
    end
    if row.kind == "gold_vendor" then
        if count("gold_bolt") < 40 then
            return AccessibilityLevel.None
        end
        if count("opt_ngplus") == 0 and not rac1_has("Victory") then
            return AccessibilityLevel.None
        end
    end

    local level = rac1_logic_level()
    local missing_soft = false
    for _, name in ipairs(row.soft) do
        if not rac1_has(name) then
            missing_soft = true
            break
        end
    end
    -- rules.py: these two need their gadget in relaxed logic only.
    if level == 0 then
        if row.name == "Oltanis: the PDA's seller" and not rac1_has("Heli-Pack") then
            missing_soft = true
        elseif row.name == "Rilgar: the bouncer, the coordinates of Umbris" and not rac1_has("Hydrodisplacer") then
            missing_soft = true
        end
    end
    if missing_soft and level ~= 2 then
        return AccessibilityLevel.SequenceBreak
    end
    return AccessibilityLevel.Normal
end

-- Section access rule: "^$rac1_loc|<location id or 'goal'>"
function rac1_loc(key)
    return rac1_location_level(key)
end
