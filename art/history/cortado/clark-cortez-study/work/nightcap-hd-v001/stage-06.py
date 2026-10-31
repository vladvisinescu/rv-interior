
# Trim sill plates and traction ribs to the same wheel envelope as the doors.
for o in list(bpy.data.objects):
    if 'metal sill' in o.name or 'sill groove' in o.name:
        for m in list(o.modifiers): apply(o,m)
        cut(o,cyl('Sill wheel clearance',(0,AXLES[0],0.365),0.454,W+0.8,None,'X'))
        if len(o.data.vertices)==0:
            mesh=o.data; bpy.data.objects.remove(o,do_unlink=True)
            if mesh.users==0: bpy.data.meshes.remove(mesh)
# Automotive paint is a dielectric coating, rather than colored bare metal.
for key in ('Faded plum paint','Charcoal plum window band','Lavender roof','Lavender side ribbon','Dark plum armor'):
    material=bpy.data.materials['Nightcap | '+key]
    node=next(n for n in material.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    node.inputs['Metallic'].default_value=0.03
    node.inputs['Roughness'].default_value=0.46 if key!='Lavender roof' else 0.53
    if node.inputs.get('Coat Weight'): node.inputs['Coat Weight'].default_value=0.12
metal=bpy.data.materials['Nightcap | Satin dark steel']
node=next(n for n in metal.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
node.inputs['Base Color'].default_value=(0.065,0.068,0.075,1)
metal.diffuse_color=(0.065,0.068,0.075,1)
# Additional close-view cameras without disturbing the review views.
for name,loc,target,lens in [('Front close detail',(3.0,-5.6,2.5),(0,F+0.15,1.0),65),('Roof close detail',(4.1,0.8,5.8),(0,0,2.4),50),('Rear entry detail',(-3.1,5.2,2.4),(-0.2,R,1.3),55)]:
    data=bpy.data.cameras.new(name); data.lens=lens
    o=bpy.data.objects.new(name,data); collection('Studio').objects.link(o); o.location=loc; o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
S.camera=bpy.data.objects['Front review']
S.camera.data.type='PERSP'; S.camera.data.lens=55
S.cycles.samples=96
S.render.resolution_x=1920; S.render.resolution_y=1440
S['stage']='Detailed dark variant first Blender review; render and geometry inspection'
checkpoint('06 corrected sills, physically painted finishes and detail cameras')

