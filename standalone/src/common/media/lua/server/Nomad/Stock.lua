-- Native room-specific loot rolls. Each plan includes a dedicated supply crate.
if isClient() or isServer() then return end
require "Items/Distributions"
local stock = {
    courier={"Notebook","Pen","Paperclip","Twine"},
    touring={"TinOpener","Saucepan","Bowl","Magazine"},
    response={"Bandage","Tweezers","AlcoholWipes","FirstAidKit"},
    hiking={"WaterBottle","Matches","HandTorch","HandAxe"},
    florist={"Twine","Scissors","EmptyJar","GardenHoe"},
    patrol={"Battery","WalkieTalkie4","HandTorch","Bandage"},
    command={"Notebook","Torch","RadioBlack","RedPen"},
    freight={"Rope","Tarp","Twine","DuctTape"},
    hauler={"TirePump","Wrench","LugWrench","WaterBottle"},
    trades={"Hammer","NailsBox","Pliers","Saw"},
    medic={"Stethoscope","Pills","Disinfectant","Bandage"},
    rescue={"RippedSheets","Scalpel","SutureNeedle","SutureNeedleHolder"},
    city={"Newspaper","Magazine","Camera","Battery"},
    field={"Tarp","HandAxe","Rope","Shovel"},
    escort={"HandTorch","Pen","Notebook","Battery"},
    classroom={"Crayons","Pencil","Eraser","Glue"},
    angler={"FishingLine","BookFishing1","FishingRod","Twine"},
    marina={"FishingRod","Rope","Camera","WaterBottle"},
    express={"Newspaper","Tissue","Magazine","MugWhite"},
    homestead={"Bowl","KitchenKnife","BakingTray","Spatula"},
    explorer={"WaterBottle","Matches","Rope","FishingLine"},
    vacation={"Camera","Magazine","SewingKit","Soap2"},
    depot={"Wire","WeldingRods","Pliers","WeldingMask"},
    warehouse={"Crowbar","Hammer","NailsBox","Tarp"},
    camper={"Sheet","TinOpener","MugWhite","Matches"},
    mover={"Sheet","DuctTape","Garbagebag","Rope"},
    logistics={"Tarp","Screwdriver","Pliers","Pen"},
    service={"Wrench","ScrewsBox","Hammer","LightBulb"},
    tactical={"Torch","Bandage","WalkieTalkie4","Pills"},
    mechanic={"TirePump","LugWrench","Wrench","Screwdriver"},
    container={"ScrewsBox","Woodglue","Twine","Hammer"},
    delivery={"Pen","SheetPaper2","DuctTape","Notebook"},
    library={"Book","BookCarpentry1","BookFishing1","RedPen"},
    scout={"WaterBottle","Twine","Matches","Bandage"},
    sleeper={"MugWhite","Newspaper","Sheet","RadioBlack"},
}
local additions = {}
for key, list in pairs(stock) do
    local items = {}
    for _, name in ipairs(list) do
        table.insert(items, name)
        table.insert(items, 35)
    end
    additions["nomad_" .. key] = {crate={rolls=2,items=items}}
end
table.insert(Distributions,1,additions)
