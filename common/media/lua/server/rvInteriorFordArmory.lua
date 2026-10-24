-- Optional Guns of Marz inventories, matching the user's local ZomBoy presets
-- on 2026-10-24. Data is deliberately independent of ZomBoy at runtime.
local M = {}
local kits = {
    {side='armoryA', weapon='AK74', magazine='545x39Magazine100_Drum', boxes='545x39_Box', count=10,
        parts={'AK_Mount','LRX12X_Scope','AK_Muzzle_Mount_Device','PBS-1_Suppressor'}},
    {side='armoryA', weapon='GLOCK17', magazines={'9x19Magazine17_GLOCK','9x19Magazine17_GLOCK17'}, boxes='9x19_Box', count=8,
        parts={'Beretta_Mount','PS1_Sight','TR-1_Laser','Pistol_Muzzle_Mount_Device','Shh9_Suppressor'}},
    {side='armoryA', weapon='BENELLI_M4', boxes='12Gauge_Box_Buckshot', count=8, loose='12Gauge_Shell_Buckshot', looseCount=24,
        parts={'Picatinny_Rail_Up','ReflexS2_Sight','M9_Bayonet_Attachment'}},
    {side='armoryB', weapon='CAR15', magazine='556x45Magazine150_STANAG', boxes='556x45_Box', count=10,
        parts={'Picatinny_Rail_Up','Picatinny_Rail_Right','Picatinny_Rail_Left','ReflexS2_Sight','LRX-7_Laser',
            'SR7_Light','MK2_Foregrip','AR_Muzzle_Mount_Device','NDR_Suppressor'}, extra='40mm_Box_HE', extraCount=2},
    {side='armoryB', weapon='M24', boxes='762x51_Box', count=8, loose='762x51_Bullet', looseCount=30,
        parts={'Picatinny_Rail_Up','LRX12X_Scope'}},
    {side='armoryB', weapon='M1903', boxes='3006_Box', count=8, loose='3006_Bullet', looseCount=30,
        parts={'Sniper_Mount','LRX12X_Scope','M9_Bayonet_Attachment'}},
}
local function exists(name) return getScriptManager():FindItem('MarzGuns.' .. name) ~= nil end
local function create(name) return instanceItem('MarzGuns.' .. name) end
local function magazineType(kit)
    if kit.magazine then return exists(kit.magazine) and kit.magazine or nil end
    for _, name in ipairs(kit.magazines or {}) do if exists(name) then return name end end
end
local function ammoList(item, count)
    local key = item:getAmmoType():getItemKey()
    local list = {}
    for i = 1, count do list[i] = key end
    item:getModData().AmmoList = list
end
local function loadedMagazine(name)
    local item = create(name)
    item:setCurrentAmmoCount(item:getMaxAmmo())
    ammoList(item, item:getMaxAmmo())
    return item
end
function M.stock(side, add)
    local available = {}
    for _, kit in ipairs(kits) do
        local mag = magazineType(kit)
        local ready = exists(kit.weapon) and exists(kit.boxes)
            and (not (kit.magazine or kit.magazines) or mag ~= nil)
            and (not kit.loose or exists(kit.loose)) and (not kit.extra or exists(kit.extra))
        for _, part in ipairs(kit.parts) do ready = ready and exists(part) end
        if ready then
            available[#available + 1] = {kit=kit, magazine=mag}
            if kit.side == side then
                local weapon = create(kit.weapon)
                for _, part in ipairs(kit.parts) do weapon:attachWeaponPart(create(part), true) end
                if mag then
                    local inserted = loadedMagazine(mag)
                    weapon:attachWeaponPart(inserted, true)
                    weapon:setMaxAmmo(inserted:getMaxAmmo())
                    weapon:setMagazineType('MarzGuns.' .. mag)
                    weapon:getModData().MagazineType = 'MarzGuns.' .. mag
                    weapon:setContainsClip(true)
                end
                weapon:setCurrentAmmoCount(weapon:getMaxAmmo())
                weapon:setRoundChambered(true)
                ammoList(weapon, weapon:getMaxAmmo() + 1)
                local complete = add(weapon)
                if mag then for i = 1, 3 do complete = add(loadedMagazine(mag)) and complete end end
                for i = 1, kit.looseCount or 0 do complete = add(create(kit.loose)) and complete end
                for i = 1, kit.count do complete = add(create(kit.boxes)) and complete end
                for i = 1, kit.extraCount or 0 do complete = add(create(kit.extra)) and complete end
                if not complete then print('[RVInteriorRepair] Ford armory capacity prevented complete ' .. kit.weapon .. ' kit') end
            end
        elseif kit.side == side and exists(kit.weapon) then
            print('[RVInteriorRepair] Ford armory missing required preset parts for ' .. kit.weapon)
        end
    end
    -- Reserve a box for every caliber before the bulkier extra magazines so
    -- the later rifle calibers cannot lose their share to earlier entries.
    for _, row in ipairs(available) do
        add(create(row.kit.boxes))
        if row.kit.extra then add(create(row.kit.extra)) end
    end
    -- Prioritize extra loaded CAR-15 magazines, then distribute more ammo.
    -- Both lockers retain their native limits.
    local car = '556x45Magazine150_STANAG'
    if exists('CAR15') and exists(car) then for i = 1, 6 do if not add(loadedMagazine(car)) then break end end end
    for round = 1, 120 do
        local added = false
        for _, row in ipairs(available) do
            local kit = row.kit
            if row.magazine and round == 1 then added = add(loadedMagazine(row.magazine)) or added end
            added = add(create(kit.boxes)) or added
            if kit.extra then added = add(create(kit.extra)) or added end
        end
        if not added then break end
    end
end
return M
