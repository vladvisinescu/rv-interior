"""Original geometry-derived contact shading; background authoring only.

The original material atlas remains UV0. UV1 holds independent charts for broad
receiving assemblies. Small fittings remain occluders but use (-1,-1) as an
explicit unbaked sentinel, keeping the native 16-bit split-vertex budget.
"""
import array
import math

import bpy
import bmesh


def bake_contact_surface(scene, obj, receiving_faces, output):
    assert bpy.app.background, 'Surface authoring must not control a live scene'
    original = obj
    source_data = obj.data
    original_uv = [tuple(v.uv) for v in source_data.uv_layers[0].data]
    # UV operators may rotate polygon loops during edit-mesh conversion. Work
    # on a disposable copy, then transfer the bake UV by face/vertex identity.
    obj = original.copy()
    obj.data = source_data.copy()
    scene.collection.objects.link(obj)
    original.hide_render = True
    previous_scene = bpy.context.window.scene
    bpy.context.window.scene = scene
    scene.view_layers[0].objects.active = obj
    obj.select_set(True)
    bpy.context.view_layer.update()
    print('CONTACT_BAKE_BEGIN', obj.name, flush=True)
    data = obj.data
    assert len(receiving_faces) == len(data.polygons)
    layer = data.uv_layers.new(name='ContactSurface')
    data.uv_layers.active_index = 1
    layer.active_render = True
    for v in layer.data:
        v.uv = (-1, -1)
    data.update()
    print('CONTACT_BAKE_LAYER_READY', flush=True)
    with bpy.context.temp_override(scene=scene, view_layer=scene.view_layers[0],
            selected_objects=[obj], selected_editable_objects=[obj], active_object=obj,
            object=obj):
        bpy.ops.object.mode_set(mode='EDIT')
        print('CONTACT_BAKE_EDIT', flush=True)
        bpy.ops.mesh.select_all(action='DESELECT')
        bm = bmesh.from_edit_mesh(data)
        bm.faces.ensure_lookup_table()
        for face, receive in zip(bm.faces, receiving_faces):
            face.select_set(receive)
        bmesh.update_edit_mesh(data)
        print('CONTACT_BAKE_SELECTED', flush=True)
        bpy.ops.uv.smart_project(angle_limit=math.radians(85), island_margin=.004,
            area_weight=.1, correct_aspect=True, scale_to_bounds=True)
        bpy.ops.object.mode_set(mode='OBJECT')
        print('CONTACT_BAKE_UNWRAPPED', flush=True)

        # Model coordinates use ten native mesh units per source metre. Contact
        # distance is 45 cm; there is no baked sun or world/terrain shadow.
        width, height = 2048, 1024
        image = bpy.data.images.new(obj.name + ' contact target', width=width,
            height=height, alpha=True, is_data=True)
        image.generated_color = (1, 1, 1, 0)
        material = bpy.data.materials.new(obj.name + ' contact bake')
        material.use_nodes = True
        nodes = material.node_tree.nodes
        nodes.clear()
        ao = nodes.new('ShaderNodeAmbientOcclusion')
        ao.inputs['Color'].default_value = (1, 1, 1, 1)
        ao.inputs['Distance'].default_value = 4.5
        ao.samples = 32
        emission = nodes.new('ShaderNodeEmission')
        output_node = nodes.new('ShaderNodeOutputMaterial')
        target = nodes.new('ShaderNodeTexImage')
        target.image = image
        nodes.active = target
        material.node_tree.links.new(ao.outputs['Color'], emission.inputs['Color'])
        material.node_tree.links.new(emission.outputs[0], output_node.inputs['Surface'])
        data.materials.append(material)
        for face in data.polygons:
            face.material_index = 0
        scene.render.engine = 'CYCLES'
        scene.cycles.device = 'CPU'
        scene.cycles.samples = 32
        scene.render.threads_mode = 'FIXED'
        scene.render.threads = 8
        bpy.ops.object.bake(type='EMIT', margin=8, use_clear=True)
        data.materials.clear()

    # PZ flips imported V. Store a mirrored upper half so both conventions
    # sample identical data, as the existing color/material atlas already does.
    # Actual chart sampling density is 2048x1024; no extra runtime sampler.
    pixels = array.array('f', [0]) * (width * height * 4)
    image.pixels.foreach_get(pixels)
    rows = [pixels[y * width * 4:(y + 1) * width * 4] for y in range(height)]
    doubled = array.array('f')
    for row in rows:
        doubled.extend(row)
    for row in reversed(rows):
        doubled.extend(row)
    final = bpy.data.images.new(obj.name + ' contact surface', width=width,
        height=height * 2, alpha=True, is_data=True)
    final.pixels.foreach_set(doubled)
    final.filepath_raw = str(output)
    final.file_format = 'PNG'
    final.save()
    assert [tuple(v.co) for v in source_data.vertices] == [tuple(v.co) for v in data.vertices]
    charts = {tuple(sorted(p.vertices)): {data.loops[i].vertex_index:
        tuple(data.uv_layers[1].data[i].uv) for i in p.loop_indices} for p in data.polygons}
    assert len(charts) == len(source_data.polygons), 'Bake copy changed face identity'
    target_layer = source_data.uv_layers.new(name='ContactSurface')
    for face in source_data.polygons:
        chart = charts[tuple(sorted(face.vertices))]
        for i in face.loop_indices:
            u, v = chart[source_data.loops[i].vertex_index]
            target_layer.data[i].uv = (u, v * .5 if u >= 0 else v)
    source_data.uv_layers.active_index = 0
    source_data.uv_layers[0].active_render = True
    assert original_uv == [tuple(v.uv) for v in source_data.uv_layers[0].data], 'Primary UV changed during bake'
    original.hide_render = False
    bpy.data.objects.remove(obj, do_unlink=True)
    bpy.context.window.scene = previous_scene
    return dict(texture_size=[width, height * 2], chart_resolution=[width, height],
        distance_m=.45, samples=32, receiving_faces=sum(receiving_faces),
        excluded_faces=len(receiving_faces) - sum(receiving_faces),
        mirrored_v=True, small_fitting_uv=[-1, -1], lighting='ambient only; no baked sun')
