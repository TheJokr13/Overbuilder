# Build pieces for doors, windows, floors and stairs (run inside Blender, headless is fine).
# Units: metres, origin at the bottom centre of each piece's footprint, +Y = depth / climb axis.
# Sizes fit the 1 m wall blocks: a storey is 3 wall blocks (3 m) + a 0.2 m floor slab = 3.2 m.
# Collision: UCX_<mesh>_NN convex boxes exported with each piece (Unreal picks them up on import).
# Run: blender -b --factory-startup --python run_pieces.py
import bpy, bmesh, math, os

OUT = 'G:/Overbuild/Overbuilder/SourceArt/Pieces/'
STOREY = 3.2


def lin(h):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c) + (1,)


def mat(name, hexc, rough=0.6, metal=0.0, alpha=1.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = lin(hexc)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    b.inputs['Alpha'].default_value = alpha
    m.diffuse_color = lin(hexc)
    return m


def new_coll(name):
    c = bpy.data.collections.get(name)
    if c:
        for o in list(c.objects):
            bpy.data.objects.remove(o, do_unlink=True)
    else:
        c = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(c)
    return c


def _link(coll, o):
    for c in o.users_collection:
        c.objects.unlink(o)
    coll.objects.link(o)


def box(coll, name, x0, x1, y0, y1, z0, z1, m=None, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    o = bpy.context.active_object
    o.name = name
    o.scale = (x1 - x0, y1 - y0, z1 - z0)
    bpy.ops.object.transform_apply(scale=True)
    if m:
        o.data.materials.append(m)
    if bevel > 0:
        md = o.modifiers.new('bev', 'BEVEL')
        md.width = bevel
        md.segments = 2
        md.limit_method = 'ANGLE'
        bpy.ops.object.modifier_apply(modifier=md.name)
    _link(coll, o)
    return o


def cyl(coll, name, x, y, z, r, h, m, verts=16, axis='Z'):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, vertices=verts, location=(x, y, z))
    o = bpy.context.active_object
    o.name = name
    if axis in ('Y', 'X'):
        o.rotation_euler = (math.radians(90), 0, 0) if axis == 'Y' else (0, math.radians(90), 0)
        bpy.ops.object.transform_apply(rotation=True)
    o.data.materials.append(m)
    bpy.ops.object.shade_smooth()
    _link(coll, o)
    return o


def sphere(coll, name, x, y, z, r, m):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=16, ring_count=8, location=(x, y, z))
    o = bpy.context.active_object
    o.name = name
    o.data.materials.append(m)
    bpy.ops.object.shade_smooth()
    _link(coll, o)
    return o


def hull(coll, name, pts):
    """Convex collision hull from points."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    for p in pts:
        bm.verts.new(p)
    bmesh.ops.convex_hull(bm, input=bm.verts)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    coll.objects.link(o)
    return o


def finish(coll, name, ucx_boxes=(), ucx_hulls=()):
    """Join the visual parts into <name>; add UCX_<name>_NN collision objects."""
    objs = [o for o in coll.objects if not o.name.startswith('UCX_')]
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
    cols = []
    for i, b in enumerate(ucx_boxes):
        cols.append(box(coll, 'UCX_%s_%02d' % (name, i), *b))
    for j, pts in enumerate(ucx_hulls):
        cols.append(hull(coll, 'UCX_%s_%02d' % (name, len(ucx_boxes) + j), pts))
    return o, cols


# ------------------------------------------------------------------ pieces
def build_door():
    c = new_coll('Door')
    plaster = mat('Piece_Plaster', '#e9e4da', 0.85)
    trim = mat('Piece_WoodTrim', '#6b4a2b', 0.6)
    # frame 1 m wide (X) x 0.5 m deep (Y, one wall block thick) x 3 m tall, opening 0.84 x 2.2 m
    box(c, 'jambL', -0.5, -0.42, -0.22, 0.22, 0.0, 2.2, plaster)
    box(c, 'jambR', 0.42, 0.5, -0.22, 0.22, 0.0, 2.2, plaster)
    box(c, 'lintel', -0.5, 0.5, -0.22, 0.22, 2.2, 3.0, plaster)
    for y0, y1 in ((-0.25, -0.22), (0.22, 0.25)):
        box(c, 'casL', -0.5, -0.38, y0, y1, 0.0, 2.3, trim)
        box(c, 'casR', 0.38, 0.5, y0, y1, 0.0, 2.3, trim)
        box(c, 'casT', -0.38, 0.38, y0, y1, 2.2, 2.3, trim)
        box(c, 'wallT', -0.5, 0.5, y0, y1, 2.3, 3.0, plaster)
    box(c, 'threshold', -0.42, 0.42, -0.25, 0.25, 0.0, 0.02, trim)
    return finish(c, 'SM_Door')


def build_door_leaf():
    c = new_coll('DoorLeaf')
    paint = mat('Piece_DoorPaint', '#2f6f8f', 0.5)
    trim = mat('Piece_WoodTrim', '#6b4a2b', 0.6)
    brass = mat('Piece_Brass', '#c9a14a', 0.3, 0.9)
    # hinge on the X = 0 edge, leaf spans X 0..0.84, 6 cm thick, 2.18 m tall
    w, t, h = 0.84, 0.06, 2.18
    box(c, 'leaf', 0.0, w, -t / 2, t / 2, 0.0, h, paint, bevel=0.006)
    for z0, z1 in ((0.15, 0.95), (1.15, 2.0)):
        for s in (-1, 1):
            box(c, 'panel', 0.12, w - 0.12, s * t / 2 - 0.01, s * t / 2 + 0.01, z0, z1, trim, bevel=0.004)
    for s in (-1, 1):
        cyl(c, 'knobStem', w - 0.08, s * (t / 2 + 0.03), 1.0, 0.012, 0.06, brass, axis='Y')
        sphere(c, 'knob', w - 0.08, s * (t / 2 + 0.065), 1.0, 0.03, brass)
    return finish(c, 'SM_DoorLeaf', ucx_boxes=[(0.0, w, -t / 2, t / 2, 0.0, h)])


def build_window():
    """Glass pane (2026-12-08 redesign, Minecraft-like): one big clear panel in a slim dark frame,
    no plaster border. 1 m wide x 0.5 m deep x 1 m tall; walls above / below / beside form the reveal.
    Collision is a full 1 x 0.5 x 1 box (set in Unreal) so rooms and stacking see a solid block."""
    c = new_coll('Window')
    frame = mat('Piece_PaneFrame', '#2e2620', 0.55)
    ledge = mat('Piece_FloorWood', '#a8763f', 0.6)
    glass = mat('Piece_Glass', '#bfe3f2', 0.05, 0.0, 0.3)
    f, d = 0.045, 0.05                               # frame width, frame half-depth
    box(c, 'fT', -0.5, 0.5, -d, d, 1.0 - f, 1.0, frame, bevel=0.004)
    box(c, 'fB', -0.5, 0.5, -d, d, 0.04, 0.04 + f, frame, bevel=0.004)
    box(c, 'fL', -0.5, -0.5 + f, -d, d, 0.04 + f, 1.0 - f, frame, bevel=0.004)
    box(c, 'fR', 0.5 - f, 0.5, -d, d, 0.04 + f, 1.0 - f, frame, bevel=0.004)
    box(c, 'sill', -0.5, 0.5, -0.25, 0.25, 0.0, 0.04, ledge, bevel=0.004)
    box(c, 'glass', -0.5 + f, 0.5 - f, -0.008, 0.008, 0.04 + f, 1.0 - f, glass)
    return finish(c, 'SM_Window')


def build_floor():
    c = new_coll('Floor')
    conc = mat('Piece_Concrete', '#9a978f', 0.9)
    wood = mat('Piece_FloorWood', '#a8763f', 0.6)
    wood2 = mat('Piece_FloorWood2', '#946634', 0.6)
    box(c, 'slab', -0.5, 0.5, -0.5, 0.5, 0.0, 0.17, conc)
    for i in range(5):
        y0 = -0.5 + i * 0.2
        box(c, 'plank', -0.5, 0.5, y0 + 0.002, y0 + 0.198, 0.17, 0.2, wood if i % 2 == 0 else wood2)
    return finish(c, 'SM_FloorSlab', ucx_boxes=[(-0.5, 0.5, -0.5, 0.5, 0.0, 0.2)])


def slope_prism(coll, name, x0, x1, poly, m):
    """Prism along X from a convex polygon given in (y, z)."""
    n = len(poly)
    verts = [(x0, y, z) for y, z in poly] + [(x1, y, z) for y, z in poly]
    faces = [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, j, n + j, n + i))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.validate()
    o = bpy.data.objects.new(name, me)
    o.data.materials.append(m)
    coll.objects.link(o)
    return o


def build_stairs():
    c = new_coll('Stairs')
    wood = mat('Piece_FloorWood', '#a8763f', 0.6)
    riser = mat('Piece_Riser', '#efe8da', 0.8)
    dark = mat('Piece_WoodTrim', '#6b4a2b', 0.6)
    brass = mat('Piece_Brass', '#c9a14a', 0.3, 0.9)
    n, run, L = 16, 0.25, 4.0
    rise = STOREY / n
    k = rise / run                                   # slope 0.8 (38.7 deg)
    W = 0.46                                         # inner half-width between the stringers
    for i in range(n):
        y0 = -L / 2 + i * run
        top = (i + 1) * rise
        box(c, 'tread', -W, W, max(-L / 2, y0 - 0.03), y0 + run, top - 0.04, top, wood, bevel=0.006)
        box(c, 'riser', -W, W, y0, y0 + 0.02, top - rise, top - 0.04, riser)
    # stringers: slim sloped beams on both sides, clipped to the 1 x 4 x 3.2 m footprint
    def band(lo, hi):
        yb0 = -L / 2 + max(0.0, -lo) / k             # where the lower edge leaves the ground
        yt1 = -L / 2 + (STOREY - hi) / k             # where the upper edge reaches the top
        return [(-L / 2, 0.0), (yb0, 0.0), (L / 2, STOREY + lo), (L / 2, STOREY), (yt1, STOREY), (-L / 2, hi)]
    for x0, x1 in ((-0.5, -W), (W, 0.5)):
        slope_prism(c, 'stringer', x0, x1, band(-0.32, 0.1), dark)
    # newel post + banister on +X, ending where it would leave the storey height
    box(c, 'newel', 0.42, 0.5, -L / 2 + 0.02, -L / 2 + 0.1, 0.0, 1.05, dark, bevel=0.01)
    sphere(c, 'newelCap', 0.455, -L / 2 + 0.06, 1.09, 0.045, brass)
    h = 0.9                                          # rail height above the tread line
    y_end = (STOREY - 0.06 - h) / k - L / 2
    rail = [(-L / 2 + 0.1, h + k * 0.1), (y_end, h + k * (y_end + L / 2)),
            (y_end, h + k * (y_end + L / 2) + 0.06), (-L / 2 + 0.1, h + k * 0.1 + 0.06)]
    slope_prism(c, 'rail', 0.44, 0.5, rail, dark)
    box(c, 'endPost', 0.44, 0.5, y_end - 0.06, y_end, k * (y_end + L / 2), STOREY - 0.01, dark)
    for i in range(1, n):
        y = -L / 2 + i * run + run / 2
        if y > y_end - 0.1:
            break
        z0 = (i + 1) * rise
        box(c, 'baluster', 0.455, 0.485, y - 0.015, y + 0.015, z0, h + k * (y + L / 2), riser)
    return finish(c, 'SM_Stairs')



def build_sconce():
    """Wall sconce: back plate on the X = 0 plane (the wall), projecting towards +X."""
    c = new_coll('Sconce')
    brass = mat('Piece_Brass', '#c9a14a', 0.3, 0.9)
    iron = mat('Piece_Iron', '#2b2d31', 0.5, 0.7)
    bulb = mat('Piece_SconceBulb', '#ffe2a8', 0.3)
    shade = mat('Piece_Glass', '#bfe3f2', 0.05, 0.0, 0.3)
    cyl(c, 'plate', 0.012, 0, 0.2, 0.075, 0.024, brass, verts=24, axis='X')
    cyl(c, 'plateRim', 0.026, 0, 0.2, 0.05, 0.01, iron, verts=24, axis='X')
    pts = [(0.03, 0, 0.2), (0.1, 0, 0.17), (0.17, 0, 0.19), (0.2, 0, 0.24)]
    for a, b in zip(pts, pts[1:]):
        seg_tube(c, a, b, 0.012, brass)
    cyl(c, 'socket', 0.2, 0, 0.255, 0.026, 0.05, brass, verts=16)
    sphere(c, 'bulb', 0.2, 0, 0.32, 0.04, bulb)
    bpy.context.active_object.scale = (1, 1, 1.45)
    bpy.ops.object.transform_apply(scale=True)
    bpy.ops.mesh.primitive_cone_add(vertices=20, radius1=0.045, radius2=0.085, depth=0.15, location=(0.2, 0, 0.33), end_fill_type='NOTHING')
    o = bpy.context.active_object
    o.name = 'shade'
    o.data.materials.append(shade)
    bpy.ops.object.shade_smooth()
    _link(c, o)
    return finish(c, 'SM_Sconce')


def build_switch():
    """Light switch: brass plate on the X = 0 plane, toggle + colour knob towards +X."""
    c = new_coll('Switch')
    brass = mat('Piece_Brass', '#c9a14a', 0.3, 0.9)
    iron = mat('Piece_Iron', '#2b2d31', 0.5, 0.7)
    wood = mat('Piece_WoodTrim', '#6b4a2b', 0.6)
    glow = mat('Piece_SwitchGlow', '#9fe8ff', 0.4)
    box(c, 'back', 0.0, 0.015, -0.06, 0.06, 0.0, 0.17, wood, bevel=0.004)
    box(c, 'plate', 0.015, 0.03, -0.05, 0.05, 0.01, 0.16, brass, bevel=0.003)
    for z in (0.025, 0.145):
        sphere(c, 'screw', 0.032, 0, z, 0.006, iron)
    cyl(c, 'pivot', 0.03, 0, 0.11, 0.014, 0.02, iron, verts=12, axis='X')
    seg_tube(c, (0.045, 0, 0.11), (0.075, 0, 0.135), 0.007, iron)
    sphere(c, 'leverTip', 0.075, 0, 0.135, 0.011, brass)
    cyl(c, 'ring', 0.03, 0, 0.055, 0.027, 0.012, glow, verts=20, axis='X')
    cyl(c, 'knob', 0.042, 0, 0.055, 0.02, 0.03, iron, verts=16, axis='X')
    return finish(c, 'SM_LightSwitch')


def seg_tube(coll, a, b, r, m):
    from mathutils import Vector
    a, b = Vector(a), Vector(b)
    d = b - a
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d.length, vertices=10, location=(a + b) / 2)
    o = bpy.context.active_object
    o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    bpy.ops.object.transform_apply(rotation=True)
    o.data.materials.append(m)
    bpy.ops.object.shade_smooth()
    _link(coll, o)
    return o


def export_fbx(o, cols):
    bpy.ops.object.select_all(action='DESELECT')
    o.select_set(True)
    for cobj in cols:
        cobj.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.export_scene.fbx(filepath=OUT + o.name + '.fbx', use_selection=True, apply_unit_scale=True,
                             apply_scale_options='FBX_SCALE_ALL', bake_space_transform=True,
                             object_types={'MESH'}, use_mesh_modifiers=True, mesh_smooth_type='FACE', add_leaf_bones=False)


def render_icon(o, scene, icon_name, extra=(), view=(-0.62, -0.62, 0.48)):
    for ob in scene.objects:
        if ob.type == 'MESH':
            ob.hide_render = not (ob == o or ob in extra)
    dims = o.dimensions
    size = max(dims.x, dims.y, dims.z)
    cam = scene.camera
    cam.data.type = 'ORTHO'
    cam.data.ortho_scale = size * 1.3
    from mathutils import Vector
    bb = [o.matrix_world @ Vector(v) for v in o.bound_box]
    target = sum(bb, Vector()) / 8
    cam.location = target + Vector(view).normalized() * 12
    cam.rotation_euler = (target - cam.location).to_track_quat('-Z', 'Y').to_euler()
    scene.render.filepath = OUT + 'T_Icon_' + icon_name + '.png'
    bpy.ops.render.render(write_still=True, scene=scene.name)


def setup_scene():
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE'
    sc.render.film_transparent = True
    sc.render.resolution_x = sc.render.resolution_y = 256
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGBA'
    sc.view_settings.view_transform = 'Standard'
    cd = bpy.data.cameras.new('IconCam')
    cam = bpy.data.objects.new('IconCam', cd)
    sc.collection.objects.link(cam)
    sc.camera = cam
    ld = bpy.data.lights.new('Key', 'SUN')
    ld.energy = 3.5
    l = bpy.data.objects.new('Key', ld)
    l.rotation_euler = (math.radians(50), 0, math.radians(-30))
    sc.collection.objects.link(l)
    w = bpy.data.worlds.new('IconWorld')
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
    bg.inputs[0].default_value = (0.85, 0.88, 0.95, 1)
    sc.world = w
    return sc


def build_all():
    os.makedirs(OUT, exist_ok=True)
    sc = setup_scene()
    door, door_c = build_door()
    leaf, leaf_c = build_door_leaf()
    window, window_c = build_window()
    floor, floor_c = build_floor()
    stairs, stairs_c = build_stairs()
    sconce, sconce_c = build_sconce()
    switch, switch_c = build_switch()
    for o, cols in ((door, door_c), (leaf, leaf_c), (window, window_c), (floor, floor_c), (stairs, stairs_c),
                    (sconce, sconce_c), (switch, switch_c)):
        export_fbx(o, cols)
    for cobj in door_c + leaf_c + window_c + floor_c + stairs_c + sconce_c + switch_c:
        cobj.hide_render = True
    # door icon shows the frame with its leaf in place (leaf is moved there just for the render)
    leaf.location = (-0.42, 0, 0.01)
    render_icon(door, sc, 'Door', extra=(leaf,), view=(-0.4, -1.0, 0.25))
    leaf.location = (0, 0, 0)
    render_icon(window, sc, 'Window', view=(-0.4, -1.0, 0.25))
    render_icon(floor, sc, 'Floor')
    render_icon(stairs, sc, 'Stairs')
    render_icon(sconce, sc, 'Sconce', view=(1.0, -0.8, 0.35))
    render_icon(switch, sc, 'Switch', view=(1.0, -0.6, 0.25))
    return [(o.name, tuple(round(v, 3) for v in o.dimensions)) for o in (door, leaf, window, floor, stairs, sconce, switch)]
