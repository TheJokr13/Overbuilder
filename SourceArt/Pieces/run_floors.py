# blender -b --factory-startup --python run_floors.py : big floor slabs SM_FloorSlab2 (2 x 2 m) and SM_FloorSlab4 (4 x 4 m) + icons
# Same look as SM_FloorSlab (concrete base, 20 cm planks on top, 20 cm thick), real plank count so nothing stretches.
import bpy
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
ns = {'__name__': 'pieces'}
exec(open('G:/Overbuild/Overbuilder/SourceArt/Pieces/pieces_gen.py', encoding='utf-8').read(), ns)
sc = ns['setup_scene']()


def build_floor_n(n):
    c = ns['new_coll']('Floor%d' % n)
    conc = ns['mat']('Piece_Concrete', '#9a978f', 0.9)
    wood = ns['mat']('Piece_FloorWood', '#a8763f', 0.6)
    wood2 = ns['mat']('Piece_FloorWood2', '#946634', 0.6)
    h = n / 2.0
    ns['box'](c, 'slab', -h, h, -h, h, 0.0, 0.17, conc)
    for i in range(n * 5):
        y0 = -h + i * 0.2
        ns['box'](c, 'plank', -h, h, y0 + 0.002, y0 + 0.198, 0.17, 0.2, wood if i % 2 == 0 else wood2)
    return ns['finish'](c, 'SM_FloorSlab%d' % n, ucx_boxes=[(-h, h, -h, h, 0.0, 0.2)])


made = []
for n in (2, 4):
    o, cols = build_floor_n(n)
    ns['export_fbx'](o, cols)
    for cobj in cols:
        cobj.hide_render = True
    made.append(o)
for o in made:
    for other in made:
        other.hide_render = other != o
    ns['render_icon'](o, sc, 'Floor%d' % int(round(o.dimensions.x)))
    sc.camera.data.ortho_scale = o.dimensions.x * 1.5  # flat slab seen diagonally is wider than its side
    bpy.ops.render.render(write_still=True, scene=sc.name)
print('RESULT', [(o.name, tuple(round(v, 3) for v in o.dimensions)) for o in made])
