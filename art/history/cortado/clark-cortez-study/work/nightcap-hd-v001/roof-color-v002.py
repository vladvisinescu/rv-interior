
# A new saved version preserves the complete previous review before recoloring.
OUT='/Users/visinescu/Documents/Codex/2026-10-25/clark-cortez-study/outputs/nightcap-hd-v002-dark-roof/'
bpy.ops.wm.save_as_mainfile(filepath=OUT+'Cortado_Nightcap_HD.blend')
charcoal=mat('Roof equipment charcoal',(0.040,0.045,0.052),0.08,0.58)
lidgray=mat('Roof equipment slate lids',(0.064,0.069,0.078),0.10,0.52)
def assign_material(obj,material):
    obj.data.materials.clear()
    obj.data.materials.append(material)
changed=[]
for o in bpy.data.objects:
    if o.type!='MESH': continue
    name=o.name
    is_case=name.startswith(('Front utility case','Right rear case','Stowed rear generator case'))
    if is_case and ('molded body' in name or ' lid' in name):
        assign_material(o,lidgray if ' lid' in name else charcoal); changed.append(name)
    if name=='Vintage A/C shroud':
        assign_material(o,charcoal); changed.append(name)
    if 'solar panel aluminum frame' in name:
        assign_material(o,charcoal); changed.append(name)
# Powder-coated rack rails and stanchions contrast with bright fasteners.
for o in collection('Roof rack').objects:
    if o.type in ('MESH','CURVE') and o.name.startswith(('Roof rack','Roof mounting shoe','Roof mounting tray')):
        assign_material(o,charcoal); changed.append(o.name)
dish=bpy.data.objects.get('Satellite reflector dish')
if dish:
    dish.data.materials.append(charcoal)
    for m in dish.modifiers:
        if m.type=='SOLIDIFY': m.material_offset=1; m.material_offset_rim=1
    changed.append(dish.name+' backside')
S.camera=bpy.data.objects['Front review']
S['roof_contrast_revision']='Dark grey HVAC, case bodies/lids, solar frames and rack; lavender roof, blue cells and beige canvas retained.'
S['previous_review']='nightcap-hd-v001'
checkpoint('09 dark grey roof equipment contrast')
print({'recolored_items':len(changed),'groups':'cases, HVAC, solar frames, rack, dish backside'})

