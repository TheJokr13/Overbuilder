# Brick / concrete wall blocks, 100 wide (X) x 50 thick (Y) x 100 tall (Z) cm, + their hotbar icons (run in Blender: blender -b --factory-startup --python wall_blocks.py)
# Origin at the bottom centre like the other build pieces. Unreal maps the textures world-aligned (50 cm tile),
# so the UVs only matter for the icons here.
import bpy, math, os
from mathutils import Vector

HERE = 'G:/Overbuild/Overbuilder/SourceArt/Materials/'
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)


def tex_mat(name, prefix):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    img = nt.nodes.new('ShaderNodeTexImage')
    img.image = bpy.data.images.load(HERE + prefix + '_BC.png')
    nt.links.new(img.outputs['Color'], b.inputs['Base Color'])
    nimg = nt.nodes.new('ShaderNodeTexImage')
    nimg.image = bpy.data.images.load(HERE + prefix + '_N.png')
    nimg.image.colorspace_settings.name = 'Non-Color'
    nm = nt.nodes.new('ShaderNodeNormalMap')
    nt.links.new(nimg.outputs['Color'], nm.inputs['Color'])
    nt.links.new(nm.outputs['Normal'], b.inputs['Normal'])
    b.inputs['Roughness'].default_value = 0.85
    return m


def block(name, mat, bevel, h=1.0):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, h / 2))
    o = bpy.context.active_object
    o.name = name
    o.data.name = name
    o.scale = (1.0, 0.5, h)
    bpy.ops.object.transform_apply(location=True, rotation=False, scale=True)
    md = o.modifiers.new('bev', 'BEVEL')
    md.width = bevel
    md.segments = 2
    bpy.ops.object.modifier_apply(modifier=md.name)
    o.data.materials.append(mat)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.cube_project(cube_size=0.5, correct_aspect=True, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode='OBJECT')
    bpy.context.scene.cursor.location = (0, 0, 0)
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
    return o


def export(o):
    bpy.ops.object.select_all(action='DESELECT')
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.export_scene.fbx(filepath=HERE + o.name + '.fbx', use_selection=True, apply_unit_scale=True,
                             apply_scale_options='FBX_SCALE_ALL', bake_space_transform=True, object_types={'MESH'},
                             mesh_smooth_type='FACE', add_leaf_bones=False)


sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE'
sc.render.film_transparent = True
sc.render.resolution_x = sc.render.resolution_y = 256
sc.view_settings.view_transform = 'Standard'
cd = bpy.data.cameras.new('Cam'); cam = bpy.data.objects.new('Cam', cd); sc.collection.objects.link(cam); sc.camera = cam
ld = bpy.data.lights.new('Key', 'SUN'); ld.energy = 3.2
l = bpy.data.objects.new('Key', ld); l.rotation_euler = (math.radians(50), 0, math.radians(-30)); sc.collection.objects.link(l)
w = bpy.data.worlds.new('W'); w.use_nodes = True
next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND').inputs[0].default_value = (0.85, 0.88, 0.95, 1)
sc.world = w

brick = block('SM_BrickBlock', tex_mat('Wall_Brick', 'T_Brick'), 0.006)
conc = block('SM_ConcreteBlock', tex_mat('Wall_Concrete', 'T_Concrete'), 0.01)
# 2026-12-08: full-storey walls (1 x 0.5 x 3 m) next to the 1 m blocks (kept for building around windows)
brick3 = block('SM_BrickWallTall', bpy.data.materials['Wall_Brick'], 0.006, 3.0)
conc3 = block('SM_ConcreteWallTall', bpy.data.materials['Wall_Concrete'], 0.01, 3.0)
for o in (brick, conc, brick3, conc3):
    export(o)
for o, icon in ((brick, 'BrickWall'), (conc, 'CementWall'), (brick3, 'BrickWallTall'), (conc3, 'CementWallTall')):
    for ob in sc.objects:
        if ob.type == 'MESH':
            ob.hide_render = ob != o
    cd.type = 'ORTHO'
    tall = o.dimensions.z > 2
    cd.ortho_scale = 3.3 if tall else 1.75
    target = Vector((0, 0, 1.5 if tall else 0.5))
    cam.location = target + Vector((-0.62, -0.62, 0.5)).normalized() * 4
    cam.rotation_euler = (target - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = HERE + 'T_Icon_' + icon + '.png'
    bpy.ops.render.render(write_still=True)

# 2026-12-08: width variants are separate shop items (same mesh, X scale in Unreal) -> one icon each
for o, icon, w in ((brick, 'BrickWall05', 0.5), (brick, 'BrickWall2', 2), (conc, 'CementWall05', 0.5), (conc, 'CementWall2', 2),
                   (brick3, 'BrickWallTall2', 2), (brick3, 'BrickWallTall4', 4), (conc3, 'CementWallTall2', 2), (conc3, 'CementWallTall4', 4),
                   (brick3, 'BrickPillar', 0.5), (conc3, 'CementPillar', 0.5)):
    for ob in sc.objects:
        if ob.type == 'MESH':
            ob.hide_render = ob != o
    o.scale.x = w
    bpy.context.view_layer.update()
    tall = o.dimensions.z > 2
    cd.ortho_scale = max(o.dimensions.x, o.dimensions.z) * 1.15 + 0.3
    target = Vector((0, 0, o.dimensions.z / 2))
    cam.location = target + Vector((-0.62, -0.62, 0.5)).normalized() * 8
    cam.rotation_euler = (target - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = HERE + 'T_Icon_' + icon + '.png'
    bpy.ops.render.render(write_still=True)
    o.scale.x = 1
print('RESULT ok')
