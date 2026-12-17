# blender -b --factory-startup --python run_sites.py -- <district> <variant> [--preview] [--export]
import bpy, sys, math, json
argv = sys.argv[sys.argv.index('--') + 1:]
district, variant = argv[0], int(argv[1])
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
ns = {'__name__': 'sites'}
exec(open('G:/Overbuild/Overbuilder/SourceArt/Sites/sitegen.py', encoding='utf-8').read(), ns)
exec(open('G:/Overbuild/Overbuilder/SourceArt/Sites/districts.py', encoding='utf-8').read(), ns)
exec(open('G:/Overbuild/Overbuilder/SourceArt/Sites/streets.py', encoding='utf-8').read(), ns)
k = ns['build'](district, variant)
ob = k.to_object()
print('RESULT', ob.name, 'verts', len(ob.data.vertices), 'faces', len(ob.data.polygons), 'mats', len(ob.data.materials))
OUT = ns['OUT']
if '--export' in argv:
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.export_scene.fbx(filepath=OUT + ob.name + '.fbx', use_selection=True, apply_unit_scale=True,
                             apply_scale_options='FBX_SCALE_ALL', bake_space_transform=True, object_types={'MESH'},
                             use_mesh_modifiers=True, mesh_smooth_type='FACE', add_leaf_bones=False)
    json.dump(k.specs, open(OUT + ob.name + '_materials.json', 'w'), indent=1)
if '--preview' in argv:
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE'
    sc.render.resolution_x, sc.render.resolution_y = 1280, 720
    sc.view_settings.view_transform = 'AgX'
    night = '--night' in argv
    w = bpy.data.worlds.new('W'); w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
    bg.inputs[0].default_value = (0.02, 0.02, 0.05, 1) if night else (0.55, 0.7, 0.95, 1)
    bg.inputs[1].default_value = 1.0
    sc.world = w
    ld = bpy.data.lights.new('Sun', 'SUN'); ld.energy = 0.3 if night else 4.0
    l = bpy.data.objects.new('Sun', ld); l.rotation_euler = (math.radians(50), 0, math.radians(30)); sc.collection.objects.link(l)
    plot = bpy.data.meshes.new('plot'); plot.from_pydata([(-20, -20, 0), (20, -20, 0), (20, 20, 0), (-20, 20, 0)], [], [(0, 1, 2, 3)])
    po = bpy.data.objects.new('plot', plot); sc.collection.objects.link(po)
    cd = bpy.data.cameras.new('Cam'); cam = bpy.data.objects.new('Cam', cd); sc.collection.objects.link(cam); sc.camera = cam
    shots = [('street', (6, 0, 1.7), (88, 0, -90), 85), ('streetair', (-30, -55, 40), (55, 0, -40), 60), ('eye0', (0, -12, 1.7), (90, 0, 0), 80), ('eye1', (-10, 0, 1.7), (92, 0, -60), 80),
             ('air', (0, -150, 110), (58, 0, 0), 60)]
    if '--streetonly' in argv:
        shots = shots[:2]
    for name, loc, rot, fov in shots:
        cam.location = loc
        cam.rotation_euler = tuple(math.radians(a) for a in rot)
        cd.angle = math.radians(fov)
        sc.render.filepath = argv[argv.index('--preview') + 1] + '_%s.png' % name
        bpy.ops.render.render(write_still=True)
