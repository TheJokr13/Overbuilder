# Low-poly furniture generator for Overbuilder (run inside Blender).
# Each piece: origin at floor centre, metres, +Y = length axis.
import bpy, bmesh, math, os

OUT = 'G:/Overbuild/Overbuilder/SourceArt/Furniture/'


def lin(h):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c) + (1,)


def mat(name, hexc, rough=0.6, metal=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = lin(hexc)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    m.diffuse_color = lin(hexc)
    return m


def box(coll, name, cx, cy, z0, sx, sy, sz, m, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(cx, cy, z0 + sz / 2))
    o = bpy.context.active_object
    o.name = name
    o.scale = (sx, sy, sz)
    bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(m)
    if bevel > 0:
        md = o.modifiers.new('bev', 'BEVEL')
        md.width = bevel
        md.segments = 3
        md.limit_method = 'ANGLE'
        bpy.ops.object.modifier_apply(modifier=md.name)
    for c in o.users_collection:
        c.objects.unlink(o)
    coll.objects.link(o)
    return o


def cyl(coll, name, cx, cy, z0, r, h, m, verts=24, rot=None):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, vertices=verts, location=(cx, cy, z0 + h / 2))
    o = bpy.context.active_object
    o.name = name
    if rot:
        o.rotation_euler = rot
        bpy.ops.object.transform_apply(rotation=True)
    o.data.materials.append(m)
    bpy.ops.object.shade_smooth()
    for c in o.users_collection:
        c.objects.unlink(o)
    coll.objects.link(o)
    return o


def finish(coll, name):
    objs = list(coll.objects)
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    o = bpy.context.active_object
    o.name = name
    o.data.name = name
    bpy.context.scene.cursor.location = (0, 0, 0)
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
    return o


def new_coll(name):
    c = bpy.data.collections.get(name)
    if c:
        for o in list(c.objects):
            bpy.data.objects.remove(o, do_unlink=True)
    else:
        c = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(c)
    return c


def build_bed():
    c = new_coll('Bed')
    wood, sheet, blanket, pillow = mat('M_Wood', '#8a5a36'), mat('M_Sheet', '#f2efe8', 0.9), mat('M_Blanket', '#3f6fb5', 0.9), mat('M_Pillow', '#ffffff', 0.9)
    box(c, 'frame', 0, 0, 0.12, 1.0, 2.0, 0.18, wood, 0.01)
    for x in (-0.45, 0.45):
        for y in (-0.95, 0.95):
            box(c, 'leg', x, y, 0, 0.08, 0.08, 0.14, wood)
    box(c, 'headboard', 0, 0.97, 0.0, 1.0, 0.06, 0.95, wood, 0.015)
    box(c, 'footboard', 0, -0.97, 0.0, 1.0, 0.06, 0.55, wood, 0.015)
    box(c, 'mattress', 0, 0, 0.30, 0.94, 1.88, 0.18, sheet, 0.04)
    box(c, 'blanket', 0, -0.25, 0.47, 0.98, 1.36, 0.04, blanket, 0.015)
    box(c, 'fold', 0, 0.42, 0.47, 0.98, 0.1, 0.05, sheet, 0.02)
    box(c, 'pillow', 0, 0.72, 0.48, 0.7, 0.3, 0.12, pillow, 0.05)
    return finish(c, 'SM_Bed')


def build_stove():
    c = new_coll('Stove')
    body, top, glass, steel, knob = mat('M_StoveBody', '#e9e9e6', 0.4), mat('M_StoveTop', '#1d1d1f', 0.3), mat('M_OvenGlass', '#2a2f36', 0.1), mat('M_Steel', '#c9ccd1', 0.25, 1.0), mat('M_Knob', '#2b2b2b', 0.5)
    box(c, 'body', 0, 0, 0, 0.9, 0.7, 0.86, body, 0.01)
    box(c, 'top', 0, 0, 0.86, 0.9, 0.7, 0.03, top, 0.005)
    for x in (-0.2, 0.2):
        for y in (-0.15, 0.15):
            cyl(c, 'burner', x, y, 0.89, 0.11, 0.012, steel)
            cyl(c, 'cap', x, y, 0.9, 0.05, 0.015, top)
    box(c, 'backguard', 0, 0.33, 0.86, 0.9, 0.04, 0.18, body, 0.01)
    box(c, 'door', 0, -0.355, 0.12, 0.8, 0.02, 0.55, glass, 0.01)
    cyl(c, 'handle', 0, -0.395, 0.70 - 0.35, 0.015, 0.7, steel, 12, rot=(0, math.radians(90), 0))
    for x in (-0.33, 0.33):
        box(c, 'handleMount', x, -0.375, 0.685, 0.03, 0.03, 0.03, steel)
    for x in (-0.3, -0.1, 0.1, 0.3):
        cyl(c, 'knob', x, -0.36, 0.78, 0.03, 0.03, knob, 16, rot=(math.radians(90), 0, 0))
    return finish(c, 'SM_Stove')


def build_bathtub():
    c = new_coll('Bathtub')
    enamel, steel, water = mat('M_Enamel', '#f7f7f5', 0.15), mat('M_Steel', '#c9ccd1', 0.25, 1.0), mat('M_BathWater', '#7cc4de', 0.05)
    outer = box(c, 'tub', 0, 0, 0, 0.9, 1.8, 0.6, enamel, 0.0)
    # hollow it: inset the top face and push it down
    bm = bmesh.new()
    bm.from_mesh(outer.data)
    topf = max(bm.faces, key=lambda f: f.calc_center_median().z)
    r = bmesh.ops.inset_region(bm, faces=[topf], thickness=0.07, depth=0)
    bmesh.ops.translate(bm, verts=topf.verts, vec=(0, 0, -0.45))
    bm.to_mesh(outer.data)
    bm.free()
    md = outer.modifiers.new('bev', 'BEVEL'); md.width = 0.03; md.segments = 3; md.limit_method = 'ANGLE'
    bpy.context.view_layer.objects.active = outer
    bpy.ops.object.modifier_apply(modifier=md.name)
    bpy.ops.object.shade_smooth()
    box(c, 'water', 0, 0, 0.38, 0.74, 1.64, 0.01, water)
    cyl(c, 'spout', 0, 0.82, 0.6, 0.025, 0.18, steel, 16)
    cyl(c, 'spoutArm', 0, 0.76, 0.76, 0.02, 0.14, steel, 16, rot=(math.radians(90), 0, 0))
    for x in (-0.12, 0.12):
        cyl(c, 'tap', x, 0.84, 0.6, 0.03, 0.06, steel, 16)
    return finish(c, 'SM_Bathtub')


def build_sofa():
    c = new_coll('Sofa')
    fabric, cushion, wood = mat('M_Fabric', '#2f8f88', 0.95), mat('M_Cushion', '#3aa59c', 0.95), mat('M_Wood', '#8a5a36')
    for x in (-0.4, 0.4):
        for y in (-0.9, 0.9):
            box(c, 'foot', x, y, 0, 0.06, 0.06, 0.08, wood)
    box(c, 'base', 0, 0, 0.08, 0.95, 2.0, 0.3, fabric, 0.03)
    box(c, 'back', 0.36, 0, 0.38, 0.22, 2.0, 0.45, fabric, 0.05)
    for y in (-0.92, 0.92):
        box(c, 'arm', 0, y, 0.38, 0.95, 0.16, 0.24, fabric, 0.05)
    for y in (-0.42, 0.42):
        box(c, 'seat', -0.08, y, 0.38, 0.72, 0.82, 0.14, cushion, 0.05)
        box(c, 'backcush', 0.2, y, 0.52, 0.16, 0.8, 0.36, cushion, 0.05)
    return finish(c, 'SM_Sofa')


def export_fbx(o):
    bpy.ops.object.select_all(action='DESELECT')
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.export_scene.fbx(filepath=OUT + o.name + '.fbx', use_selection=True, apply_unit_scale=True,
                             apply_scale_options='FBX_SCALE_ALL', bake_space_transform=True,
                             object_types={'MESH'}, use_mesh_modifiers=True, mesh_smooth_type='FACE', add_leaf_bones=False)


def render_icon(o, scene):
    for ob in scene.objects:
        if ob.type == 'MESH':
            ob.hide_render = ob != o
    dims = o.dimensions
    size = max(dims.x, dims.y, dims.z)
    cam = scene.camera
    cam.data.type = 'ORTHO'
    cam.data.ortho_scale = size * 1.35
    d = 6.0
    cam.location = (-d * 0.62, -d * 0.62, d * 0.55 + dims.z / 2)
    cam.rotation_euler = (math.radians(62), 0, math.radians(-45))
    # aim at the centre of the object
    from mathutils import Vector
    target = Vector((0, 0, dims.z / 2))
    direction = target - cam.location
    cam.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    scene.render.filepath = OUT + 'T_Icon_' + o.name[3:] + '.png'
    bpy.ops.render.render(write_still=True, scene=scene.name)


def setup_scene():
    sc = bpy.data.scenes.get('Furniture') or bpy.data.scenes.new('Furniture')
    try:
        bpy.context.window_manager.windows[0].scene = sc
    except Exception:
        pass
    sc.render.engine = 'BLENDER_EEVEE'
    sc.render.film_transparent = True
    sc.render.resolution_x = sc.render.resolution_y = 256
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGBA'
    sc.view_settings.view_transform = 'Standard'
    if not sc.camera:
        cd = bpy.data.cameras.new('IconCam')
        cam = bpy.data.objects.new('IconCam', cd)
        sc.collection.objects.link(cam)
        sc.camera = cam
    if not any(o.type == 'LIGHT' for o in sc.objects):
        ld = bpy.data.lights.new('Key', 'SUN'); ld.energy = 3.5; ld.angle = math.radians(8)
        l = bpy.data.objects.new('Key', ld); l.rotation_euler = (math.radians(50), 0, math.radians(-30))
        sc.collection.objects.link(l)
    w = bpy.data.worlds.get('IconWorld') or bpy.data.worlds.new('IconWorld')
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
    bg.inputs[0].default_value = (0.85, 0.88, 0.95, 1)
    bg.inputs[1].default_value = 1.0
    sc.world = w
    return sc


def build_all():
    os.makedirs(OUT, exist_ok=True)
    sc = setup_scene()
    for o in list(sc.objects):
        if o.type == 'MESH':
            bpy.data.objects.remove(o, do_unlink=True)
    pieces = [build_bed(), build_stove(), build_bathtub(), build_sofa()]
    for i, o in enumerate(pieces):
        export_fbx(o)
    for o in pieces:
        render_icon(o, sc)
    # lay them out side by side for viewing
    for i, o in enumerate(pieces):
        o.location.x = i * 1.6
        o.hide_render = False
    return [(o.name, tuple(round(v, 3) for v in o.dimensions)) for o in pieces]
