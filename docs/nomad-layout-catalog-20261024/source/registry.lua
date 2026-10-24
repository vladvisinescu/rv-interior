local root=arg[1]
Events=setmetatable({}, {__index=function() return {Add=function() end} end})
dofile(root..'/common/media/lua/shared/rvInteriorShared.lua')
local function quote(v) return '"'..v:gsub('\\','\\\\'):gsub('"','\\"')..'"' end
for _,method in ipairs({'addInterior','shareInterior'}) do
 local fn=RVInterior[method]
 RVInterior[method]=function(name,data,offset)
  local loc=debug.getinfo(2,'Sl')
  local row='{"kind":'..quote(method)..',"vehicle":'..quote(name)..',"source":'..quote(loc.source:sub(2))..',"line":'..loc.currentline
  if type(data)=='table' then row=row..',"entry":['..table.concat(data,',')..']'
  else row=row..',"pool":'..quote(data) end
  print(row..'}')
  return fn(name,data,offset)
 end
end
for i=2,#arg do dofile(root..'/'..arg[i]) end
