
# Final close-view shading cleanup: rounded shrouds and molded lids should not
# show flat bevel facets in the high-resolution roof render.
targets=[]
for o in bpy.data.objects:
    if o.type!='MESH': continue
    if o.name in ('Crowned roof and rounded shoulders','Vintage A/C shroud') or (o.name.startswith(('Front utility case','Right rear case','Stowed rear generator case')) and ('molded body' in o.name or ' lid' in o.name)):
        for p in o.data.polygons: p.use_smooth=True
        for m in o.modifiers:
            if m.type=='BEVEL':
                m.segments=8
                m.harden_normals=True
        wn=o.modifiers.new('Weighted surface normals','WEIGHTED_NORMAL')
        wn.keep_sharp=True
        wn.weight=50
        targets.append(o.name)
for name,color in [('Roof equipment charcoal',(0.015,0.018,0.023)),('Roof equipment slate lids',(0.027,0.032,0.039))]:
    material=bpy.data.materials['Nightcap | '+name]
    material.diffuse_color=(*color,1)
    node=next(n for n in material.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    node.inputs['Base Color'].default_value=(*color,1)
S.camera=bpy.data.objects['Front review']
S['stage']='Dark grey roof contrast and close-view smoothing complete'
bpy.ops.wm.save_as_mainfile(filepath=OUT+'Cortado_Nightcap_HD.blend')
print({'smoothed_components':len(targets),'file':bpy.data.filepath})

