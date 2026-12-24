-- One cell per family. Slots are permanent even if a vehicle later unloads.
local Rooms = {}
local scripts, cells, families = {}, {}, {}
for _, plan in ipairs(require "Nomad/Registry") do
    cells[plan.cx * 1000 + plan.cy] = plan
    families[plan.name] = plan
    for _, script in ipairs(plan.scripts) do scripts[script] = plan end
end

function Rooms.family(script) return scripts[script] end

function Rooms.locate(x, y, z)
    if z ~= -1 then return nil end
    local plan = cells[math.floor(x/256) * 1000 + math.floor(y/256)]
    if not plan then return nil end
    local dx, dy = x % 256 - 4, y % 256 - 1
    if dx < 0 or dy < 0 or dx >= 243 or dy >= 240 + plan.height
        or dx % 60 >= 3 or dy % 60 >= plan.height then return nil end
    return plan, 1 + math.floor(dx/60) + 5 * math.floor(dy/60)
end

function Rooms.address(plan, slot)
    return {x=plan.cx*256 + 4 + 60*((slot-1)%5) + plan.door + 0.5,
        y=plan.cy*256 + 1 + 60*math.floor((slot-1)/5) + 0.5, z=-1}
end

function Rooms.find(book, name, slot)
    if not families[name] or type(slot) ~= "number" or slot < 1 or slot > 25
        or slot ~= math.floor(slot) then return nil end
    return book[name] and book[name][slot]
end

-- The permanent ticket lives on the vehicle. Session IDs never authorize a claim.
function Rooms.ticket(book, plan, data)
    local ticket = data.nomadWheels
    if ticket == nil then return nil end
    if type(ticket) == "table" and ticket.family == plan.name then
        local row = Rooms.find(book, plan.name, ticket.slot)
        if row and row.serial and row.serial == ticket.serial then return ticket.slot end
    end
    return nil, "invalid_ticket"
end

function Rooms.claim(book, plan, data)
    local slot, err = Rooms.ticket(book, plan, data)
    if slot or err then return slot, err end
    local rows = book[plan.name] or {}
    for n=1,25 do
        if not rows[n] then
            local serial = (book.sequence or 0) + 1
            rows[n] = {serial=serial}
            book[plan.name], book.sequence = rows, serial
            data.nomadWheels = {family=plan.name, slot=n, serial=serial}
            return n
        end
    end
    return nil, "full"
end

return Rooms
