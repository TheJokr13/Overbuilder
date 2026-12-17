# blender -b --factory-startup --python run_new_pieces.py [-- preview]
# 2026-12-17 user feedback pass:
#  - SM_Stairs: 3.0 m tall (fits a 3 m wall storey when placed on a floor slab), closed panelled sides,
#    red runner with brass stair rods, handrail with newels and balusters. Footprint stays 1 x 4 m,
#    climbing towards +Y here (Unreal mirrors Y, so it climbs towards -Y there, like before).
#  - SM_FloorSlabHalf (0.5 x 1 m) and SM_FloorSlabQuarter (0.5 x 0.5 m), same look as SM_FloorSlab.
#  - SM_Plant: centred, fits a 0.44 x 0.44 m footprint (it used to spill over its 50 cm grid cell).
import bpy, math, sys
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
ns = {'__name__': 'pieces'}
exec(open('G:/Overbuild/Overbuilder/SourceArt/Pieces/pieces_gen.py', encoding='utf-8').read(), ns)
sc = ns['setup_scene']()
box, mat, new_coll, finish, slope_prism, sphere, cyl = (ns[k] for k in ('box', 'mat', 'new_coll', 'finish', 'slope_prism', 'sphere', 'cyl'))
PREVIEW = 'preview' in sys.argv
SP = 'G:/Overbuild/Overbuilder/Saved/Previews/'


def build_stairs3():
    c = new_coll('Stairs')
    wood = mat('Piece_FloorWood', '#a8763f', 0.6)
    riser = mat('Piece_Riser', '#efe8da', 0.8)
    dark = mat('Piece_WoodTrim', '#6b4a2b', 0.6)
    brass = mat('Piece_Brass', '#c9a14a', 0.3, 0.9)
    carpet = mat('Piece_Carpet', '#8a2630', 0.95)
    panel = mat('Piece_StairPanel', '#87603a', 0.65)
    H, L, n = 3.0, 4.0, 15
    run, rise = L / n, H / n
    k = rise / run
    W = 0.44                                          # inner half-width between the side panels
    for i in range(n):
        y0 = -L / 2 + i * run
        top = (i + 1) * rise
        box(c, 'tread', -W, W, max(-L / 2, y0 - 0.025), y0 + run, top - 0.045, top, wood, bevel=0.008)
        box(c, 'riser', -W, W, y0, y0 + 0.02, top - rise, top - 0.045, riser)
        # runner: over the tread and down the riser, brass rod in the corner
        if i < n - 1:
            box(c, 'runT', -0.27, 0.27, max(-L / 2, y0 - 0.02), y0 + run, top, top + 0.008, carpet)
        box(c, 'runR', -0.27, 0.27, y0 - 0.028, y0 - 0.02, top - rise, top, carpet) if i > 0 else None
        if i > 0:
            ns['cyl'](c, 'rod', 0, y0 - 0.03, top - rise + 0.012, 0.009, 0.62, brass, verts=10, axis='X')
    # closed sides: solid wedge panels from the floor up to just above the tread line
    wedge = [(-L / 2, 0.0), (L / 2, 0.0), (L / 2, H), (-L / 2 + 0.001, 0.12)]
    for x0, x1 in ((-0.488, -W), (W, 0.488)):
        slope_prism(c, 'side', x0, x1, wedge, dark)
        # three raised panels on the outer face of the tall end
        xo = x0 - 0.012 if x0 < 0 else x1
        for j, (ya, yb) in enumerate(((0.25, 0.95), (1.05, 1.75))):
            zt = k * (ya + L / 2) - 0.18
            if zt > 0.5:
                box(c, 'panel', xo, xo + 0.012, ya, yb, 0.15, zt, panel, bevel=0.004)
        box(c, 'skirtTop', xo, xo + 0.012, -L / 2, L / 2, 0.0, 0.06, panel)
    # handrail on +X: newel at the foot, sloped rail, balusters, end post where the rail would pass the storey height
    box(c, 'newel', 0.4, 0.5, -L / 2 + 0.02, -L / 2 + 0.12, 0.0, 1.05, dark, bevel=0.012)
    sphere(c, 'newelCap', 0.45, -L / 2 + 0.07, 1.1, 0.05, brass)
    h = 0.9
    y_end = (H - 0.08 - h) / k - L / 2
    rail = [(-L / 2 + 0.12, h + k * 0.12), (y_end, h + k * (y_end + L / 2)),
            (y_end, h + k * (y_end + L / 2) + 0.07), (-L / 2 + 0.12, h + k * 0.12 + 0.07)]
    slope_prism(c, 'rail', 0.42, 0.5, rail, dark)
    box(c, 'endPost', 0.42, 0.5, y_end - 0.08, y_end, k * (y_end + L / 2) - 0.1, H - 0.01, dark, bevel=0.01)
    sphere(c, 'endCap', 0.46, y_end - 0.04, H - 0.05, 0.04, brass) if False else None
    for i in range(1, n):
        y = -L / 2 + i * run + run / 2
        if y > y_end - 0.12:
            break
        z0 = (i + 1) * rise
        box(c, 'baluster', 0.442, 0.478, y - 0.015, y + 0.015, z0, h + k * (y + L / 2), riser)
    return finish(c, 'SM_Stairs')


def build_slab(name, sx, sy):
    c = new_coll(name)
    conc = mat('Piece_Concrete', '#9a978f', 0.9)
    wood = mat('Piece_FloorWood', '#a8763f', 0.6)
    wood2 = mat('Piece_FloorWood2', '#946634', 0.6)
    hx, hy = sx / 2, sy / 2
    box(c, 'slab', -hx, hx, -hy, hy, 0.0, 0.17, conc)
    for i in range(int(round(sy / 0.2))):
        y0 = -hy + i * 0.2
        box(c, 'plank', -hx, hx, y0 + 0.002, y0 + 0.198, 0.17, 0.2, wood if i % 2 == 0 else wood2)
    return finish(c, name, ucx_boxes=[(-hx, hx, -hy, hy, 0.0, 0.2)])


def build_plant2():
    c = new_coll('Plant')
    pot, leaf = mat('M_Terracotta', '#b8603e', 0.8), mat('M_Leaf', '#3f8a3a', 0.7)
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.15, radius2=0.2, depth=0.36, location=(0, 0, 0.18))
    o = bpy.context.active_object
    o.data.materials.append(pot)
    ns['_link'](c, o)
    cyl(c, 'soil', 0, 0, 0.36, 0.18, 0.01, mat('M_Soil', '#3b2a1e', 0.9), verts=24)
    cyl(c, 'rim', 0, 0, 0.33, 0.215, 0.05, pot, verts=24)
    sphere(c, 'leaf', 0, 0, 0.62, 0.15, leaf)
    for j in range(6):
        a = j * math.tau / 6
        sphere(c, 'leaf', 0.09 * math.cos(a), 0.09 * math.sin(a), 0.5 + 0.09 * (j % 2), 0.12, leaf)
    return finish(c, 'SM_Plant')


made = []
for fn_ in (build_stairs3, lambda: build_slab('SM_FloorSlabHalf', 0.5, 1.0), lambda: build_slab('SM_FloorSlabQuarter', 0.5, 0.5), build_plant2):
    o, cols = fn_()
    made.append((o, cols))
for o, cols in made:
    if not PREVIEW:
        out = 'G:/Overbuild/Overbuilder/SourceArt/Expansion/' if o.name == 'SM_Plant' else None
        if out:
            ns['OUT'] = out
        ns['export_fbx'](o, cols)
        ns['OUT'] = 'G:/Overbuild/Overbuilder/SourceArt/Pieces/'
    for cobj in cols:
        cobj.hide_render = True
for o, cols in made:
    for other, _ in made:
        other.hide_render = other != o
    icon = {'SM_Stairs': 'Stairs', 'SM_FloorSlabHalf': 'FloorHalf', 'SM_FloorSlabQuarter': 'FloorQuarter', 'SM_Plant': 'Plant'}[o.name]
    if PREVIEW:
        ns['render_icon'](o, sc, icon)
        sc.render.filepath = SP + 'np_%s.png' % icon
        sc.render.resolution_x = sc.render.resolution_y = 512
        bpy.ops.render.render(write_still=True, scene=sc.name)
    elif o.name.startswith('SM_FloorSlab'):
        ns['render_icon'](o, sc, icon)
        sc.camera.data.ortho_scale = max(o.dimensions.x, o.dimensions.y) * 1.5
        bpy.ops.render.render(write_still=True, scene=sc.name)
    elif o.name == 'SM_Stairs':
        ns['render_icon'](o, sc, icon)
        bpy.ops.render.render(write_still=True, scene=sc.name)
print('RESULT', [(o.name, tuple(round(v, 3) for v in o.dimensions)) for o, _ in made])
