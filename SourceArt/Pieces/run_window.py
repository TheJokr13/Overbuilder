# blender -b --factory-startup --python run_window.py : rebuild only SM_Window (+ icon)
import bpy
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
ns = {'__name__': 'pieces'}
exec(open('G:/Overbuild/Overbuilder/SourceArt/Pieces/pieces_gen.py', encoding='utf-8').read(), ns)
sc = ns['setup_scene']()
w, wc = ns['build_window']()
ns['export_fbx'](w, wc)
for c in wc: c.hide_render = True
ns['render_icon'](w, sc, 'Window', view=(-0.4, -1.0, 0.25))
print('RESULT', w.name, tuple(round(v, 3) for v in w.dimensions))
