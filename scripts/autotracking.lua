-- Archipelago autotracking: items received, locations checked, and the slot's settings.

CUR_INDEX = -1
SLOT_DATA = nil

local function set_toggle(code, value)
    local obj = Tracker:FindObjectForCode(code)
    if obj then
        obj.Active = value
    end
end

local function set_stage(code, value)
    local obj = Tracker:FindObjectForCode(code)
    if obj then
        obj.CurrentStage = value
    end
end

local function bulk(value)
    -- Tracker.BulkUpdate exists in newer PopTracker versions; ignore it where it does not.
    pcall(function() Tracker.BulkUpdate = value end)
end

local SETTING_TOGGLES = {
    shuffle_gadgets = "opt_gadgets",
    shuffle_items = "opt_items",
    shuffle_weapons = "opt_weapons",
    shuffle_vendor = "opt_vendor",
    shuffle_gold_bolts = "opt_gold_bolts",
    shuffle_infobots = "opt_infobots",
    shuffle_skill_points = "opt_skill_points",
    shuffle_gold_weapons = "opt_gold_weapons",
    start_in_new_game_plus = "opt_ngplus",
    random_starting_planet = "opt_random_start",
}

local function truthy(v)
    return v == true or (type(v) == "number" and v ~= 0)
end

function onClear(slot_data)
    bulk(true)
    CUR_INDEX = -1
    SLOT_DATA = slot_data

    for _, path in pairs(LOCATION_MAPPING) do
        local obj = Tracker:FindObjectForCode(path)
        if obj then
            obj.AvailableChestCount = obj.ChestCount
        end
    end
    local goal = Tracker:FindObjectForCode(LOCATIONS["goal"].path)
    if goal then
        goal.AvailableChestCount = goal.ChestCount
    end

    for _, code in pairs(ITEM_MAPPING) do
        local obj = Tracker:FindObjectForCode(code)
        if obj then
            if obj.Type == "consumable" then
                obj.AcquiredCount = 0
            else
                obj.Active = false
            end
        end
    end
    set_toggle("victory", false)

    if slot_data then
        if slot_data["logic"] ~= nil then
            set_stage("setting_logic", tonumber(slot_data["logic"]))
        end
        if slot_data["starting_planet"] ~= nil then
            set_stage("setting_start", tonumber(slot_data["starting_planet"]))
        end
        for key, code in pairs(SETTING_TOGGLES) do
            if slot_data[key] ~= nil then
                set_toggle(code, truthy(slot_data[key]))
            end
        end
    end
    bulk(false)

    -- Beating Drek is the goal, not an item or a location: the game reports it to the server as
    -- its client status, which the server keeps in a read-only data storage key.
    STATUS_KEY = "_read_client_status_" .. tostring(Archipelago.TeamNumber) .. "_" .. tostring(Archipelago.PlayerNumber)
    Archipelago:SetNotify({STATUS_KEY})
    Archipelago:Get({STATUS_KEY})
end

local CLIENT_GOAL = 30

local function onClientStatus(key, value)
    if key ~= STATUS_KEY or tonumber(value) ~= CLIENT_GOAL then
        return
    end
    set_toggle("victory", true)
    local goal = Tracker:FindObjectForCode(LOCATIONS["goal"].path)
    if goal then
        goal.AvailableChestCount = 0
    end
end

function onRetrieved(key, value)
    onClientStatus(key, value)
end

function onSetReply(key, value, old)
    onClientStatus(key, value)
end

function onItem(index, item_id, item_name, player_number)
    if index <= CUR_INDEX then
        return
    end
    CUR_INDEX = index
    local code = ITEM_MAPPING[item_id]
    if not code then
        return
    end
    local obj = Tracker:FindObjectForCode(code)
    if not obj then
        return
    end
    if obj.Type == "consumable" then
        obj.AcquiredCount = obj.AcquiredCount + obj.Increment
    else
        obj.Active = true
    end
end

function onLocation(location_id, location_name)
    local path = LOCATION_MAPPING[location_id]
    if not path then
        return
    end
    local obj = Tracker:FindObjectForCode(path)
    if obj and obj.AvailableChestCount > 0 then
        obj.AvailableChestCount = obj.AvailableChestCount - 1
    end
end

Archipelago:AddClearHandler("rac1 clear", onClear)
Archipelago:AddItemHandler("rac1 item", onItem)
Archipelago:AddLocationHandler("rac1 location", onLocation)
Archipelago:AddRetrievedHandler("rac1 goal", onRetrieved)
Archipelago:AddSetReplyHandler("rac1 goal", onSetReply)
