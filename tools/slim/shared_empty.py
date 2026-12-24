"""Shared-empty planning and exact package-only runtime integration."""
from collections import defaultdict
from copy import deepcopy
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def plan(selection, capacity=25):
    assert capacity == 25
    policy = deepcopy(selection)
    groups = defaultdict(list)
    for pool in policy['pools']:
        if not pool.get('fixed'):
            theme = next(iter(set(pool['slots']) & policy['empty_library'].keys()))
            slots = [i + 1 for i, value in enumerate(pool['slots']) if value == theme]
            groups[theme].append((pool, slots))
    shared, sources, retired, regions, removed = {}, {}, {}, [], []
    for theme, members in sorted(groups.items()):
        if len(members) == 1:
            continue
        assert sum(len(slots) for _, slots in members) >= capacity
        # Reuse the fullest existing empty banks first. Never move a native room.
        ordered = sorted(members, key=lambda item: (-len(item[1]), item[0]['vehicle']))
        rooms = [dict(vehicleName=pool['vehicle'], interiorInstance=slot)
                 for pool, slots in ordered for slot in slots][:capacity]
        keep = {(r['vehicleName'], r['interiorInstance']) for r in rooms}
        group = dict(theme=theme, capacity=capacity, rooms=rooms,
                     source_pools=sorted(pool['vehicle'] for pool, _ in members))
        shared[theme] = group
        for pool, slots in members:
            sources[pool['vehicle']] = group
            for slot in slots:
                if (pool['vehicle'], slot) in keep:
                    continue
                retired.setdefault(pool['vehicle'], {})[slot] = True
                pool['blocked'].append(slot)
                cells = pool['templates'][theme]
                # Include external east/south wall tiles and roof, at every Z.
                minx = min(c['x'] for c in cells)
                miny = min(c['y'] for c in cells)
                width = max(c['x'] for c in cells) - minx + 2
                height = max(c['y'] for c in cells) - miny + 2
                ox = pool['origin'][0] + (slot - 1) % 5 * 60 - pool['entry'][0] + minx
                oy = pool['origin'][1] + (slot - 1) // 5 * 60 - pool['entry'][1] + miny
                regions.append((ox, oy, width, height))
                removed.append(dict(vehicleName=pool['vehicle'], interiorInstance=slot,
                                    theme=theme, region=[ox, oy, width, height]))
            pool['blocked'].sort()
    return policy, dict(version=1, capacity_per_shared_footprint=capacity,
                        groups=shared, sources=sources, retired=retired, removed=removed), regions


def lua(value):
    if isinstance(value, bool):
        return 'true' if value else 'false'
    if isinstance(value, str):
        return json.dumps(value)
    if isinstance(value, int):
        return str(value)
    if isinstance(value, list):
        return '{' + ','.join(lua(v) for v in value) + '}'
    if isinstance(value, dict):
        return '{' + ','.join('[' + lua(k) + ']=' + lua(v) for k, v in value.items()) + '}'
    raise TypeError(type(value))


def replace(text, old, new, expected=1):
    assert text.count(old) == expected, ('Runtime integration anchor changed', old[:100], text.count(old))
    return text.replace(old, new)


def integrate(package, data):
    """Fail closed on source drift; never patch the canonical full repair."""
    base = package / 'common/media/lua'
    paths = [base / 'shared/rvInteriorShared.lua', base / 'server/rvInteriorServer.lua',
             base / 'client/rvInteriorClient.lua', base / 'shared/NomadWheels_API.lua',
             base / 'shared/rvInteriorRoomRepairs.lua', base / 'client/rvInteriorGeneratorVisuals.lua']
    changes = {}
    for path in paths:
        text = path.read_text()
        if path.name in ('rvInteriorShared.lua', 'rvInteriorServer.lua'):
            text = text.replace('RVInterior.getVehicleName(vehicle:getScript():getFullName())',
                                'RVInterior.getVehicleRoomPool(vehicle)')
        if path.name == 'rvInteriorShared.lua':
            text = replace(text, 'local vehicleName = RVInterior.getVehicleRoomPool(vehicle)\n        interiorParams',
                           'local vehicleName = RVInterior.getVehicleRoomPool(vehicle)\n        if not vehicleName then return nil end\n        interiorParams')
            # A bad persisted room must not crash the advisory safehouse check.
            text = replace(text, 'local vehicleName = RVInterior.getVehicleRoomPool(vehicle)\n        local vehicleModData',
                           'local vehicleName = RVInterior.getVehicleRoomPool(vehicle)\n        if not vehicleName then return true end\n        local vehicleModData')
            text += '\nrequire("rvInteriorSharedEmptyPools")(RVInterior)\n'
        elif path.name == 'rvInteriorServer.lua':
            text = replace(text, 'local name = RVInterior.getVehicleRoomPool(vehicle)\n    local data',
                           'local name = RVInterior.getVehicleRoomPool(vehicle)\n    if not name then return end\n    local data')
            start = text.index('    local vehicleName = RVInterior.getVehicleRoomPool(vehicle)\n    checkModData(vehicleName)')
            end = text.index('    if type(vehicleModData) ~= "table" then return end', start)
            text = text[:start] + '''    local vehicleName = RVInterior.getVehicleRoomPool(vehicle)
    if not vehicleName then return end
    local interiorParams = RVInterior.getInteriorParameters(vehicleName)
    local vehicleModData = RVInterior.getVehicleModData(vehicle, interiorParams)
    if not vehicleModData then
        local free = {}
        for _, room in ipairs(RVInterior.getRoomAllocationCandidates(vehicle:getScript():getFullName())) do
            local pool = getInteriorModData(room.vehicleName)
            local legacy = pool.legacyInteriorCount
            if (not legacy or countInteriorRecords(room.vehicleName) >= legacy)
                    and not getInteriorModData(room.vehicleName, room.interiorInstance) then
                free[#free + 1] = room
            end
        end
        if #free == 0 then
            sendServerCommandTo(player, "RVInterior", "serverNoFreeInteriors")
            return
        end
        local chosen = free[ZombRand(#free) + 1]
        vehicleName = chosen.vehicleName
        interiorParams = RVInterior.getInteriorParameters(vehicleName)
        vehicleModData = {interiorInstance = chosen.interiorInstance, interiorPool = vehicleName}
        vehicle:getModData().rvInterior = vehicleModData
    end
''' + text[end:]
            text = replace(text, 'if not validInstance(interiorInstance) then return end\n    -- Increment the interior count',
                           'if not validInstance(interiorInstance) or not RVInterior.isVehicleRoomCompatible(vehicle, vehicleName, interiorInstance) then return end\n    -- Increment the interior count')
            # Debug renumbering cannot claim a shared room already owned elsewhere.
            anchor = '    local vehicleModData = RVInterior.getVehicleModData(vehicle)\n    if vehicleModData then\n        vehicleModData.interiorInstance = arguments.interiorInstance;'
            text = replace(text, anchor, '''    local vehicleModData = RVInterior.getVehicleModData(vehicle)
    local pool = RVInterior.getVehicleRoomPool(vehicle)
    if not pool or not RVInterior.isVehicleRoomCompatible(vehicle, pool, arguments.interiorInstance) then return end
    local claimed = getInteriorModData(pool, arguments.interiorInstance)
    if claimed and (not vehicleModData or vehicleModData.interiorInstance ~= arguments.interiorInstance) then return end
    if vehicleModData then
        vehicleModData.interiorInstance = arguments.interiorInstance;''')
        elif path.name == 'rvInteriorClient.lua':
            text = replace(text, 'pending.vehicleName ~= arguments.vehicleName',
                           'not RVInterior.isVehicleRoomCompatible(vehicle, arguments.vehicleName, instance)')
            text = replace(text, 'if assigned and assigned.interiorInstance ~= instance then',
                           'if assigned and (assigned.interiorInstance ~= instance or\n            (assigned.interiorPool and assigned.interiorPool ~= arguments.vehicleName)) then')
            text = replace(text, 'RVInterior.getVehicleName(vehicle:getScript():getFullName(), true)',
                           'RVInterior.getVehicleRoomPool(vehicle)')
        elif path.name == 'NomadWheels_API.lua':
            text = replace(text, 'RVInterior.getVehicleName(name, true)', 'RVInterior.getVehicleRoomPool(vehicle)')
            text = replace(text, 'return { vehicleName = name, interiorInstance = 1 + column + row * RVInterior.interiorSquare,',
                           'local slot = 1 + column + row * RVInterior.interiorSquare\n                if not RVInterior.isRetiredRoom(name, slot) then\n                return { vehicleName = name, interiorInstance = slot,')
            text = replace(text, 'kind = "interior_service" }', 'kind = "interior_service" }\n                end')
        elif path.name == 'rvInteriorRoomRepairs.lua':
            text = replace(text, 'local def = meta:getRoomAt(x + 1, y, 0)',
                           'local retired = RVInterior.isRetiredRoom("Base.Trailersemi", 1 + column + row * 5)\n            local def = not retired and meta:getRoomAt(x + 1, y, 0)')
        elif path.name == 'rvInteriorGeneratorVisuals.lua':
            text = replace(text, 'local coords = RVInterior.getGeneratorCoordinates(name, instance)',
                           'if not RVInterior.isRetiredRoom(name, instance) then\n                local coords = RVInterior.getGeneratorCoordinates(name, instance)')
            text = replace(text, 'row[coords.z] = true', 'row[coords.z] = true\n                end')
        changes[str(path.relative_to(package))] = text
    for name, text in changes.items():
        (package / name).write_text(text)
    (base / 'shared/rvInteriorSharedEmptyPools.lua').write_text((HERE / 'runtime/shared-empty-pools.lua').read_text())
    # Serialize source membership using group names to avoid repeated room arrays.
    compact = dict(groups=data['groups'], sources={name: group['theme'] for name, group in data['sources'].items()},
                   retired=data['retired'])
    body = 'local data = ' + lua(compact) + '\n'
    body += 'for source, theme in pairs(data.sources) do data.sources[source] = data.groups[theme] end\nreturn data\n'
    (base / 'shared/rvInteriorSharedEmptyData.lua').write_text(body)
    return list(changes) + ['common/media/lua/shared/rvInteriorSharedEmptyPools.lua',
                            'common/media/lua/shared/rvInteriorSharedEmptyData.lua']
