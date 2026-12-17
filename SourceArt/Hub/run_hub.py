# blender -b --factory-startup --python run_hub.py -- [--export] [--preview <prefix>]
import bpy, sys, math, json
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
ns = {'__name__': 'hub'}
exec(open('G:/Overbuild/Overbuilder/SourceArt/Sites/sitegen.py', encoding='utf-8').read(), ns)
exec(open('G:/Overbuild/Overbuilder/SourceArt/Hub/hubgen.py', encoding='utf-8').read(), ns)
k = ns['build_all']()
# glass goes to its own mesh so the rest can use Nanite (Nanite has no translucency)
kg = ns['Kit']('SM_Hub_Glass', 1)
kg.geo['Hub_Glass'] = k.geo.pop('Hub_Glass')
kg.specs['Hub_Glass'] = k.specs.pop('Hub_Glass')
ob = k.to_object()
obg = kg.to_object()
print('RESULT', ob.name, 'verts', len(ob.data.vertices), 'faces', len(ob.data.polygons), 'mats', len(ob.data.materials))
OUT = 'G:/Overbuild/Overbuilder/SourceArt/Hub/'
if '--export' in argv:
    for o in (ob, obg):
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.export_scene.fbx(filepath=OUT + o.name + '.fbx', use_selection=True, apply_unit_scale=True, apply_scale_options='FBX_SCALE_ALL',
                                 bake_space_transform=True, object_types={'MESH'}, use_mesh_modifiers=True, mesh_smooth_type='FACE', add_leaf_bones=False)
    json.dump(k.specs, open(OUT + ob.name + '_materials.json', 'w'), indent=1)
if '--preview' in argv:
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE'
    sc.render.resolution_x, sc.render.resolution_y = 1280, 720
    sc.view_settings.view_transform = 'AgX'
    w = bpy.data.worlds.new('W'); w.use_nodes = True
    next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND').inputs[0].default_value = (0.6, 0.65, 0.75, 1)
    sc.world = w
    ld = bpy.data.lights.new('Sun', 'SUN'); ld.energy = 3.5
    l = bpy.data.objects.new('Sun', ld); l.rotation_euler = (math.radians(55), 0, math.radians(35)); sc.collection.objects.link(l)
    fl = bpy.data.meshes.new('floor'); fl.from_pydata([(-9, -7, 0), (9, -7, 0), (9, 7, 0), (-9, 7, 0)], [], [(0, 1, 2, 3)])
    fo = bpy.data.objects.new('floor', fl); sc.collection.objects.link(fo)
    mb = bpy.data.meshes.new('board'); mb.from_pydata([(-4.18, -2.67, 0.95), (4.18, -2.67, 0.95), (4.18, 2.67, 0.95), (-4.18, 2.67, 0.95)], [], [(0, 1, 2, 3)])
    sc.collection.objects.link(bpy.data.objects.new('board', mb))
    for x in (-4.5, 0, 4.5):
        pl = bpy.data.lights.new('P', 'POINT'); pl.energy = 400; pl.color = (1, 0.8, 0.55)
        po = bpy.data.objects.new('P', pl); po.location = (x, 0, 5.5); sc.collection.objects.link(po)
    cd = bpy.data.cameras.new('Cam'); cam = bpy.data.objects.new('Cam', cd); sc.collection.objects.link(cam); sc.camera = cam
    from mathutils import Vector
    prefix = argv[argv.index('--preview') + 1]
    for name, loc, tgt, fov in (('in1', (8.2, -6.2, 1.7), (-3, 3, 2.2), 85), ('in2', (-8.0, -6.0, 1.7), (4, 4, 2.5), 85),
                                ('out', (24, -20, 9), (0, 0, 4), 50)):
        cam.location = loc; cd.angle = math.radians(fov)
        cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = prefix + '_' + name + '.png'
        bpy.ops.render.render(write_still=True)
