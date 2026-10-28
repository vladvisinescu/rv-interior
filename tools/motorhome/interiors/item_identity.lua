-- Development snapshot identity only. Never changes a native item or save.
-- B42 Moveable.load renames non-custom moveables to module.worldSprite.
-- Verified native Run58 ID1905325514 and installed Moveable.load bytecode.
return function(kind, sprite, isMoveable, customItem)
 if isMoveable and customItem==nil and type(sprite)=='string' and sprite:find('%S') then
  local module=assert(kind:match('^([^.]+)%.'),'Missing native item module')
  return module..'.'..sprite,true
 end
 return kind,false
end
