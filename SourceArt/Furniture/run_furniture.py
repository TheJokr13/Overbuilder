import bpy, sys
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
ns = {'__name__': 'furn'}
exec(open('G:/Overbuild/Overbuilder/SourceArt/Furniture/furniture_gen.py', encoding='utf-8').read(), ns)
sc = ns['setup_scene']()
bpy.context.window_manager.windows and None
print('RESULT', ns['build_all']())
bpy.ops.wm.save_as_mainfile(filepath='G:/Overbuild/Overbuilder/SourceArt/Furniture/Furniture.blend')
