
# Correct smooth closed tire normals, including the shared geometry of the spare.
import bmesh
seen=set()
for o in bpy.data.objects:
    if o.type=='MESH' and 'tire carcass' in o.name and o.data.name not in seen:
        bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces)); bm.to_mesh(o.data); bm.free()
        seen.add(o.data.name)
# Seat mounting shoes against the actual curved roof shoulder.
for o in bpy.data.objects:
    if o.name.startswith('Roof mounting shoe'): o.location.z+=0.085
    if o.name.startswith('Rack shoe bolt'): o.location.z+=0.085
    if o.name.startswith('Roof rack short stanchion'):
        o.location.z=2.2725
        o.scale.z*=0.5
root=bpy.data.objects.new('65 Cortado Nightcap',None)
collection('Assembly').objects.link(root)
for c in bpy.data.collections:
    if c.name.startswith('Nightcap | ') and c.name not in ('Nightcap | Studio','Nightcap | Assembly'):
        for o in c.objects:
            if o!=root and o.parent is None: o.parent=root
S.camera=bpy.data.objects['Front review']
for a in bpy.context.screen.areas:
    if a.type=='VIEW_3D':
        a.spaces.active.show_region_ui=False
        a.spaces.active.shading.type='MATERIAL'
        available=[l.name for l in bpy.context.preferences.studio_lights if l.type=='WORLD']
        if 'studio.exr' in available: a.spaces.active.shading.studio_light='studio.exr'
        a.spaces.active.region_3d.view_perspective='CAMERA'
        a.spaces.active.region_3d.view_camera_zoom=10
checkpoint('07 normals, roof mounts and final assembly organization')

