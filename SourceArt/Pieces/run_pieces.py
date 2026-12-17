import bpy
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
ns = {'__name__': 'pieces'}
exec(open('G:/Overbuild/Overbuilder/SourceArt/Pieces/pieces_gen.py', encoding='utf-8').read(), ns)
print('RESULT', ns['build_all']())
bpy.ops.wm.save_as_mainfile(filepath='G:/Overbuild/Overbuilder/SourceArt/Pieces/Pieces.blend')
