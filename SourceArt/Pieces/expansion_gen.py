# 2026-12-16 expansion: windows, door leaves, roofs, furniture, lamps + all their hotbar icons,
# and icons for the new wall materials (the wall meshes themselves are duplicated in Unreal).
# Run: blender -b --factory-startup --python expansion_gen.py   ->  SourceArt/Expansion/*.fbx + T_Icon_*.png
# Units metres, origin bottom centre of the footprint (+Y = depth). Wall-mounted lamps sit on the X = 0 plane, facing +X.
import bpy, bmesh, math, os, sys
from mathutils import Vector

HERE = 'G:/Overbuild/Overbuilder/SourceArt/'
OUT = HERE + 'Expansion/'
os.makedirs(OUT, exist_ok=True)
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
P = {'__name__': 'pieces'}
exec(open(HERE + 'Pieces/pieces_gen.py', encoding='utf-8').read(), P)
P['OUT'] = OUT
mat, box, cyl, sphere, new_coll, finish, _slope_prism, seg_tube, _link = (P[k] for k in (
    'mat', 'box', 'cyl', 'sphere', 'new_coll', 'finish', 'slope_prism', 'seg_tube', '_link'))


def slope_prism(c, name, x0, x1, poly, m):
    o = _slope_prism(c, name, x0, x1, poly, m)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()
    return o
rng = __import__('random').Random(5)


def cboxc(c, name, cx, cy, z0, sx, sy, sz, m, bevel=0.0):
    """box from centre / size (furniture style)."""
    return box(c, name, cx - sx / 2, cx + sx / 2, cy - sy / 2, cy + sy / 2, z0, z0 + sz, m, bevel)


def rbox(c, name, center, size, rot_x, m):
    bpy.ops.mesh.primitive_cube_add(size=1, location=center)
    o = bpy.context.active_object
    o.name = name
    o.scale = size
    o.rotation_euler = (rot_x, 0, 0)
    bpy.ops.object.transform_apply(scale=True, rotation=True)
    o.data.materials.append(m)
    _link(c, o)
    return o


def boolean_cut(target, cutters):
    for ct in cutters:
        md = target.modifiers.new('cut', 'BOOLEAN')
        md.operation = 'DIFFERENCE'
        md.object = ct
        md.solver = 'EXACT'
        bpy.context.view_layer.objects.active = target
        bpy.ops.object.modifier_apply(modifier=md.name)
        bpy.data.objects.remove(ct, do_unlink=True)


def torus(c, name, x, y, z, R, r, m, axis='Y'):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=32, minor_segments=8, location=(x, y, z),
                                     rotation=(math.radians(90), 0, 0) if axis == 'Y' else (0, math.radians(90), 0) if axis == 'X' else (0, 0, 0))
    o = bpy.context.active_object
    o.name = name
    o.data.materials.append(m)
    bpy.ops.object.shade_smooth()
    _link(c, o)
    return o


# ------------------------------------------------------------------ shared materials
FRAME = mat('Piece_PaneFrame', '#2e2620', 0.55)
SILL = mat('Piece_FloorWood', '#a8763f', 0.6)
GLASS = mat('Piece_Glass', '#bfe3f2', 0.05, 0.0, 0.3)
PLASTER = mat('Piece_Plaster', '#e9e4da', 0.85)
TRIM = mat('Piece_WoodTrim', '#6b4a2b', 0.6)
BRASS = mat('Piece_Brass', '#c9a14a', 0.3, 0.9)
IRON = mat('Piece_Iron', '#2b2d31', 0.5, 0.7)
COPPER = mat('Piece_Copper', '#b8693a', 0.35, 0.9)
BULB = mat('Piece_SconceBulb', '#ffe2a8', 0.3)


# ------------------------------------------------------------------ windows (0.5 m deep like the wall blocks)
def pane_window(name, w, h, mull_x=(), mull_z=()):
    c = new_coll(name)
    f, d = 0.045, 0.05
    box(c, 'fT', -w / 2, w / 2, -d, d, h - f, h, FRAME, 0.004)
    box(c, 'fB', -w / 2, w / 2, -d, d, 0.04, 0.04 + f, FRAME, 0.004)
    box(c, 'fL', -w / 2, -w / 2 + f, -d, d, 0.04 + f, h - f, FRAME, 0.004)
    box(c, 'fR', w / 2 - f, w / 2, -d, d, 0.04 + f, h - f, FRAME, 0.004)
    for x in mull_x:
        box(c, 'mx', x - 0.02, x + 0.02, -d, d, 0.04 + f, h - f, FRAME, 0.003)
    for z in mull_z:
        box(c, 'mz', -w / 2 + f, w / 2 - f, -d, d, z - 0.02, z + 0.02, FRAME, 0.003)
    box(c, 'sill', -w / 2, w / 2, -0.25, 0.25, 0.0, 0.04, SILL, 0.004)
    box(c, 'glass', -w / 2 + f, w / 2 - f, -0.008, 0.008, 0.04 + f, h - f, GLASS)
    return finish(c, name)


def porthole_window():
    c = new_coll('Porthole')
    plate = box(c, 'plate', -0.5, 0.5, -0.215, 0.215, 0.0, 1.0, COPPER, 0.01)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.32, depth=1.2, vertices=48, location=(0, 0, 0.5), rotation=(math.radians(90), 0, 0))
    boolean_cut(plate, [bpy.context.active_object])
    for s in (-1, 1):
        torus(c, 'ring', 0, s * 0.215, 0.5, 0.34, 0.035, BRASS)
        for k in range(8):
            a = k * math.pi / 4
            sphere(c, 'bolt', 0.42 * math.cos(a), s * 0.222, 0.5 + 0.42 * math.sin(a), 0.018, BRASS)
    cyl(c, 'glass', 0, 0, 0.5, 0.32, 0.016, GLASS, verts=48, axis='Y')
    return finish(c, 'SM_WindowRound')


def arch_window():
    c = new_coll('Arch')
    wall = box(c, 'wall', -0.5, 0.5, -0.25, 0.25, 0.0, 2.0, PLASTER, 0.006)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0.85))
    rect = bpy.context.active_object
    rect.scale = (0.72, 1.2, 1.5)
    bpy.ops.object.transform_apply(scale=True)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.36, depth=1.2, vertices=48, location=(0, 0, 1.6), rotation=(math.radians(90), 0, 0))
    disc = bpy.context.active_object
    boolean_cut(wall, [rect, disc])
    # glass: same outline, thin (two overlapping parts; a boolean union of coplanar plates comes out empty)
    box(c, 'glassR', -0.36, 0.36, -0.008, 0.008, 0.1, 1.6, GLASS)
    cyl(c, 'glassA', 0, 0, 1.6, 0.36, 0.016, GLASS, verts=48, axis='Y')
    box(c, 'mull', -0.015, 0.015, -0.02, 0.02, 0.1, 1.96, FRAME)
    box(c, 'tran', -0.36, 0.36, -0.02, 0.02, 1.58, 1.62, FRAME)
    return finish(c, 'SM_WindowArch')


# ------------------------------------------------------------------ door leaves (hinge on X = 0, 0.84 x 0.06 x 2.18)
W, T, H = 0.84, 0.06, 2.18


def knobs(c, m=BRASS):
    for s in (-1, 1):
        cyl(c, 'knobStem', W - 0.08, s * (T / 2 + 0.03), 1.0, 0.012, 0.06, m, axis='Y')
        sphere(c, 'knob', W - 0.08, s * (T / 2 + 0.065), 1.0, 0.03, m)


def leaf_glass():
    c = new_coll('LeafGlass')
    wood = mat('Piece_DoorOak', '#9b6a3c', 0.5)
    box(c, 'stileL', 0, 0.12, -T / 2, T / 2, 0, H, wood, 0.005)
    box(c, 'stileR', W - 0.12, W, -T / 2, T / 2, 0, H, wood, 0.005)
    box(c, 'railB', 0.12, W - 0.12, -T / 2, T / 2, 0, 0.35, wood, 0.005)
    box(c, 'railT', 0.12, W - 0.12, -T / 2, T / 2, H - 0.12, H, wood, 0.005)
    box(c, 'railM', 0.12, W - 0.12, -T / 2, T / 2, 1.2, 1.26, wood, 0.004)
    box(c, 'glass', 0.12, W - 0.12, -0.008, 0.008, 0.35, H - 0.12, GLASS)
    knobs(c)
    return finish(c, 'SM_DoorLeafGlass', ucx_boxes=[(0, W, -T / 2, T / 2, 0, H)])


def leaf_steam():
    c = new_coll('LeafSteam')
    plate = box(c, 'leaf', 0, W, -T / 2, T / 2, 0, H, COPPER, 0.006)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.16, depth=0.3, vertices=32, location=(W / 2, 0, 1.55), rotation=(math.radians(90), 0, 0))
    boolean_cut(plate, [bpy.context.active_object])
    for s in (-1, 1):
        torus(c, 'port', W / 2, s * T / 2, 1.55, 0.17, 0.025, BRASS)
        for z in (0.08, H - 0.08):
            for k in range(7):
                sphere(c, 'rivet', 0.06 + k * (W - 0.12) / 6, s * T / 2, z, 0.012, BRASS)
        for x in (0.05, W - 0.05):
            for k in range(10):
                sphere(c, 'rivet', x, s * T / 2, 0.15 + k * (H - 0.3) / 9, 0.012, BRASS)
        torus(c, 'wheel', W - 0.2, s * (T / 2 + 0.05), 1.0, 0.1, 0.012, BRASS)
        cyl(c, 'hub', W - 0.2, s * (T / 2 + 0.025), 1.0, 0.02, 0.05, IRON, axis='Y')
    cyl(c, 'glass', W / 2, 0, 1.55, 0.16, 0.012, GLASS, verts=32, axis='Y')
    for z in (0.3, H - 0.3):
        box(c, 'hinge', -0.01, 0.12, -T / 2 - 0.01, T / 2 + 0.01, z - 0.05, z + 0.05, IRON)
    return finish(c, 'SM_DoorLeafSteam', ucx_boxes=[(0, W, -T / 2, T / 2, 0, H)])


def leaf_rustic():
    c = new_coll('LeafRustic')
    plank = mat('Piece_BarnWood', '#7a5a3a', 0.8)
    n = 6
    for i in range(n):
        x0 = i * W / n
        box(c, 'plank', x0 + 0.004, x0 + W / n - 0.004, -T / 2 + 0.01, T / 2 - 0.01, 0, H, plank, 0.006)
    for s in (-1, 1):
        for z in (0.3, H - 0.3):
            box(c, 'batten', 0.03, W - 0.03, s * T / 2 - 0.012, s * T / 2 + 0.012, z - 0.06, z + 0.06, plank, 0.004)
        bpy.ops.mesh.primitive_cube_add(size=1, location=(W / 2, s * T / 2, H / 2))
        br = bpy.context.active_object
        br.scale = (0.1, 0.024, math.hypot(W - 0.15, H - 0.6))
        br.rotation_euler = (0, math.atan2(W - 0.15, H - 0.6), 0)
        bpy.ops.object.transform_apply(scale=True, rotation=True)
        br.data.materials.append(plank)
        _link(c, br)
        for z in (0.3, H - 0.3):
            box(c, 'strap', -0.01, 0.45, s * T / 2 - 0.006 + s * 0.012, s * T / 2 + 0.006 + s * 0.012, z - 0.025, z + 0.025, IRON)
        torus(c, 'ring', W - 0.1, s * (T / 2 + 0.02), 1.0, 0.05, 0.008, IRON, axis='Z')
    return finish(c, 'SM_DoorLeafRustic', ucx_boxes=[(0, W, -T / 2, T / 2, 0, H)])


# ------------------------------------------------------------------ roofs (1 m long along X, span along Y)
def shingles(c, m, y0, z0, y1, z1, rows, rid):
    """Overlapping shingle strips on the slope from (y0, z0) up to (y1, z1)."""
    ang = math.atan2(z1 - z0, y1 - y0)
    L = math.hypot(y1 - y0, z1 - z0)
    step = L / rows
    nx, nz = -math.sin(ang), math.cos(ang)
    if y1 < y0:
        nx, nz = -nx, nz
    for i in range(rows):
        t = (i + 0.5) / rows
        y = y0 + (y1 - y0) * t
        z = z0 + (z1 - z0) * t
        n = Vector((0, -math.sin(ang), math.cos(ang)))
        if y1 < y0:
            n = Vector((0, math.sin(ang), math.cos(ang)))
        ctr = Vector((0, y, z)) + n * 0.03
        o = rbox(c, '%s_sh%d' % (rid, i), ctr, (1.0, step * 1.05, 0.035), ang, m)
        if y1 < y0:
            o.rotation_euler = (0, 0, 0)


def gable_caps(o):
    """End triangles of a roof prism get their own slot (Piece_RoofGable) so Unreal can paint them like the walls below."""
    gm = mat('Piece_RoofGable', '#e9e4da', 0.85)
    o.data.materials.append(gm)
    for poly in o.data.polygons:
        if abs(poly.normal.x) > 0.9:
            poly.material_index = len(o.data.materials) - 1
    return o


def gable(name, span, tile, ridge_m):
    c = new_coll(name)
    span = span + 0.5          # wall centre to wall centre + half a wall each side = flush with both outer faces
    rise = span / 2 * math.tan(math.radians(30))
    under = mat('Piece_RoofUnder', '#d9cbb2', 0.9)
    gable_caps(slope_prism(c, 'body', -0.5, 0.5, [(-span / 2, 0), (span / 2, 0), (0, rise)], under))
    rows = max(3, int(span * 2.2))
    for side in (-1, 1):
        a = math.atan2(rise, span / 2) * (-side)
        L = math.hypot(span / 2, rise)
        for i in range(rows):
            t = (i + 0.5) / rows
            y = side * span / 2 * (1 - t)
            z = rise * t
            n = Vector((0, side * math.sin(abs(a)), math.cos(a)))
            ctr = Vector((0, y, z)) + n * 0.035
            rbox(c, 'sh', ctr, (1.0, L / rows * 1.08, 0.04), a, tile)
    cyl(c, 'ridge', 0, 0, rise + 0.02, 0.07, 1.0, ridge_m, verts=12, axis='X')
    return finish(c, name)


def shed(name, span, tile):
    c = new_coll(name)
    span = span + 0.5
    rise = span * math.tan(math.radians(18))
    under = mat('Piece_RoofUnder', '#d9cbb2', 0.9)
    gable_caps(slope_prism(c, 'body', -0.5, 0.5, [(-span / 2, 0), (span / 2, 0), (span / 2, rise)], under))
    a = math.atan2(rise, span)
    L = math.hypot(span, rise)
    rows = max(3, int(span * 2.2))
    for i in range(rows):
        t = (i + 0.5) / rows
        y = -span / 2 + span * t
        z = rise * t
        n = Vector((0, -math.sin(a), math.cos(a)))
        rbox(c, 'sh', Vector((0, y, z)) + n * 0.035, (1.0, L / rows * 1.08, 0.04), a, tile)
    box(c, 'flash', -0.5, 0.5, span / 2 - 0.05, span / 2 + 0.02, rise - 0.02, rise + 0.08, IRON)
    return finish(c, name)


def gable_end(name, span):
    c = new_coll(name)
    span = span + 0.5
    rise = span / 2 * math.tan(math.radians(30))
    slope_prism(c, 'tri', -0.25, 0.25, [(-span / 2, 0), (span / 2, 0), (0, rise)], PLASTER)
    o, cols = finish(c, name)
    # a vent at the top so the end reads as a gable
    return o, cols


# ------------------------------------------------------------------ furniture (centre/size boxes, +Y length)
def wood(n='M_Wood', h='#8a5a36'):
    return mat(n, h, 0.6)


def build_desk():
    c = new_coll('Desk')
    w, dark, steel = wood(), mat('M_WoodDark', '#5a3a22', 0.55), mat('M_Steel', '#c9ccd1', 0.25, 1.0)
    cboxc(c, 'top', 0, 0.1, 0.72, 1.4, 0.7, 0.04, w, 0.008)
    for x in (-0.65, 0.65):
        for y in (-0.2, 0.4):
            cboxc(c, 'leg', x, y, 0, 0.05, 0.05, 0.72, dark)
    cboxc(c, 'drawers', 0.45, 0.1, 0.35, 0.42, 0.62, 0.37, w, 0.006)
    for z in (0.47, 0.6):
        cboxc(c, 'pull', 0.45, -0.22, z, 0.12, 0.02, 0.02, steel)
    cboxc(c, 'blotter', -0.1, 0.15, 0.76, 0.6, 0.4, 0.005, mat('M_Leather', '#3b5a3a', 0.7))
    cboxc(c, 'lampbase', -0.55, 0.3, 0.76, 0.12, 0.12, 0.02, BRASS)
    cyl(c, 'lamppole', -0.55, 0.3, 0.9, 0.012, 0.28, BRASS)
    cyl(c, 'lampshade', -0.55, 0.22, 1.04, 0.07, 0.12, mat('M_GreenGlass', '#2f7d4a', 0.2), axis='Y')
    # chair
    cboxc(c, 'seat', 0, -0.45, 0.44, 0.48, 0.45, 0.05, w, 0.01)
    for x in (-0.2, 0.2):
        for y in (-0.64, -0.27):
            cboxc(c, 'cleg', x, y, 0, 0.04, 0.04, 0.44, dark)
    cboxc(c, 'cback', 0, -0.66, 0.49, 0.48, 0.04, 0.45, w, 0.01)
    return finish(c, 'SM_Desk')


def build_bookshelf():
    c = new_coll('Bookshelf')
    w = wood('M_WoodDark', '#5a3a22')
    cboxc(c, 'sideL', -0.49, 0, 0, 0.03, 0.35, 2.0, w)
    cboxc(c, 'sideR', 0.49, 0, 0, 0.03, 0.35, 2.0, w)
    cboxc(c, 'back', 0, 0.16, 0, 1.0, 0.02, 2.0, w)
    cboxc(c, 'top', 0, 0, 1.97, 1.0, 0.36, 0.03, w)
    cols = ['#7a2e2e', '#2e4a7a', '#3c6b3c', '#b38a2e', '#5b3a6b', '#2f2f2f', '#a65f2a', '#c9c0a8']
    for k in range(5):
        z = 0.02 + k * 0.39
        cboxc(c, 'shelf', 0, 0, z, 0.95, 0.33, 0.025, w)
        x = -0.45
        while x < 0.42:
            bw = rng.uniform(0.03, 0.06)
            bh = rng.uniform(0.22, 0.32)
            cboxc(c, 'book', x + bw / 2, 0.02, z + 0.025, bw, 0.24, bh, mat('M_Book%d' % rng.randrange(8), cols[rng.randrange(8)], 0.7))
            x += bw + 0.004
            if rng.random() < 0.08:
                x += 0.08
    return finish(c, 'SM_Bookshelf')


def chair(c, x, y, face, w, dark):
    cboxc(c, 'seat', x, y, 0.44, 0.42, 0.42, 0.04, w, 0.01)
    for dx in (-0.17, 0.17):
        for dy in (-0.17, 0.17):
            cboxc(c, 'cleg', x + dx, y + dy, 0, 0.035, 0.035, 0.44, dark)
    cboxc(c, 'cback', x + face * 0.19, y, 0.48, 0.035, 0.42, 0.42, w, 0.01)   # back on the side away from the table


def build_dining():
    c = new_coll('Dining')
    w, dark = wood(), mat('M_WoodDark', '#5a3a22', 0.55)
    cboxc(c, 'top', 0, 0, 0.72, 0.9, 1.6, 0.05, w, 0.01)
    for x in (-0.38, 0.38):
        for y in (-0.72, 0.72):
            cboxc(c, 'leg', x, y, 0, 0.06, 0.06, 0.72, dark)
    for y in (-0.4, 0.4):
        chair(c, -0.62, y, -1, w, dark)
        chair(c, 0.62, y, 1, w, dark)
    plate = mat('M_Plate', '#f4f1ea', 0.3)
    for x in (-0.28, 0.28):
        for y in (-0.4, 0.4):
            cyl(c, 'plate', x, y, 0.775, 0.11, 0.01, plate, verts=24)
    cyl(c, 'vase', 0, 0, 0.82, 0.05, 0.16, mat('M_Vase', '#2f7d8a', 0.2), verts=16)
    sphere(c, 'flowers', 0, 0, 0.94, 0.09, mat('M_Flowers', '#e0566b', 0.8))
    return finish(c, 'SM_DiningTable')


def build_workbench():
    c = new_coll('Workbench')
    w, dark = wood('M_WoodWorn', '#8c6b45'), mat('M_WoodDark', '#5a3a22', 0.55)
    cboxc(c, 'top', 0, 0, 0.86, 1.6, 0.7, 0.06, w, 0.01)
    for x in (-0.74, 0.74):
        for y in (-0.28, 0.28):
            cboxc(c, 'leg', x, y, 0, 0.08, 0.08, 0.86, dark)
    cboxc(c, 'shelf', 0, 0, 0.18, 1.5, 0.6, 0.03, w)
    cboxc(c, 'peg', 0, 0.33, 0.92, 1.6, 0.04, 0.9, mat('M_Pegboard', '#b89a6a', 0.8))
    # vise
    cboxc(c, 'vise', -0.6, -0.3, 0.92, 0.18, 0.16, 0.12, IRON, 0.01)
    cyl(c, 'viseBar', -0.6, -0.42, 0.98, 0.01, 0.2, BRASS, axis='X')
    # gears + tools on the pegboard
    for x, z, r in ((-0.4, 1.4, 0.14), (-0.15, 1.2, 0.09), (0.5, 1.45, 0.11)):
        cyl(c, 'gear', x, 0.29, z, r, 0.03, BRASS, verts=12, axis='Y')
        cyl(c, 'hub', x, 0.27, z, r * 0.3, 0.04, IRON, verts=12, axis='Y')
    for x in (0.1, 0.2, 0.3):
        cboxc(c, 'tool', x, 0.3, 1.0, 0.03, 0.02, 0.3, IRON)
    cyl(c, 'oilcan', 0.55, -0.1, 0.89, 0.06, 0.14, COPPER, verts=16)
    seg_tube(c, (0.55, -0.1, 1.03), (0.55, -0.25, 1.12), 0.008, COPPER)
    return finish(c, 'SM_Workbench')


def build_toilet():
    c = new_coll('Toilet')
    por = mat('M_Enamel', '#f7f7f5', 0.15)
    cboxc(c, 'base', 0, 0.05, 0, 0.3, 0.4, 0.38, por, 0.04)
    cyl(c, 'bowl', 0, -0.05, 0.3, 0.2, 0.14, por, verts=24)
    cyl(c, 'seat', 0, -0.05, 0.4, 0.21, 0.03, mat('M_ToiletSeat', '#ffffff', 0.3), verts=24)
    cboxc(c, 'tank', 0, 0.25, 0.38, 0.42, 0.18, 0.38, por, 0.03)
    cboxc(c, 'flush', 0.12, 0.17, 0.66, 0.05, 0.02, 0.03, BRASS)
    return finish(c, 'SM_Toilet')


def build_sink():
    c = new_coll('Sink')
    w, por = wood('M_WoodWhite', '#ece7de'), mat('M_Enamel', '#f7f7f5', 0.15)
    steel = mat('M_Steel', '#c9ccd1', 0.25, 1.0)
    cboxc(c, 'cab', 0, 0.05, 0, 0.8, 0.45, 0.8, w, 0.01)
    cboxc(c, 'top', 0, 0.05, 0.8, 0.84, 0.5, 0.05, mat('M_Marble', '#d8d6d0', 0.2), 0.005)
    cyl(c, 'basin', 0, 0.02, 0.8, 0.2, 0.07, por, verts=24)
    seg_tube(c, (0, 0.22, 0.85), (0, 0.22, 0.98), 0.015, steel)
    seg_tube(c, (0, 0.22, 0.98), (0, 0.1, 0.98), 0.012, steel)
    cboxc(c, 'mirror', 0, 0.27, 1.05, 0.6, 0.02, 0.8, mat('M_Mirror', '#cfe3ea', 0.02, 1.0))
    cboxc(c, 'mframe', 0, 0.28, 1.02, 0.66, 0.02, 0.86, BRASS)
    for x in (-0.2, 0.2):
        cboxc(c, 'door', x, -0.18, 0.08, 0.36, 0.02, 0.66, w, 0.006)
        cboxc(c, 'pull', x + (0.12 if x < 0 else -0.12), -0.2, 0.55, 0.02, 0.02, 0.1, steel)
    return finish(c, 'SM_Sink')


def build_fridge():
    c = new_coll('Fridge')
    body = mat('M_Fridge', '#8fd1c4', 0.35)
    steel = mat('M_Steel', '#c9ccd1', 0.25, 1.0)
    cboxc(c, 'body', 0, 0, 0, 0.72, 0.7, 1.8, body, 0.05)
    cboxc(c, 'gap', 0, -0.352, 1.2, 0.68, 0.01, 0.015, IRON)
    for z0, z1 in ((0.6, 1.1), (1.3, 1.6)):
        cboxc(c, 'handle', 0.28, -0.37, z0, 0.03, 0.04, z1 - z0, steel)
    cboxc(c, 'badge', 0, -0.355, 1.68, 0.14, 0.01, 0.04, BRASS)
    return finish(c, 'SM_Fridge')


def build_counter():
    c = new_coll('Counter')
    w = mat('M_Cabinet', '#5f8f6e', 0.5)
    steel = mat('M_Steel', '#c9ccd1', 0.25, 1.0)
    cboxc(c, 'cab', 0, 0.02, 0.08, 1.2, 0.58, 0.8, w, 0.008)
    cboxc(c, 'plinth', 0, 0.06, 0, 1.18, 0.5, 0.08, IRON)
    cboxc(c, 'top', 0, 0, 0.88, 1.24, 0.64, 0.04, mat('M_Butcher', '#c08a52', 0.5), 0.004)
    sink = cboxc(c, 'sink', 0.25, 0.02, 0.84, 0.5, 0.4, 0.09, steel)
    seg_tube(c, (0.25, 0.27, 0.92), (0.25, 0.27, 1.12), 0.015, steel)
    seg_tube(c, (0.25, 0.27, 1.12), (0.25, 0.12, 1.12), 0.012, steel)
    for x in (-0.45, -0.15, 0.15, 0.45):
        cboxc(c, 'door', x, -0.28, 0.14, 0.28, 0.02, 0.68, w, 0.006)
        cboxc(c, 'knob', x + 0.09, -0.3, 0.7, 0.03, 0.02, 0.03, BRASS)
    for x in (-0.4, -0.25):
        cyl(c, 'jar', x, 0.15, 0.92, 0.045, 0.14, mat('M_Jar', '#e9d39b', 0.3), verts=12)
    return finish(c, 'SM_Counter')


def build_wardrobe():
    c = new_coll('Wardrobe')
    w = wood('M_WoodDark', '#5a3a22')
    cboxc(c, 'body', 0, 0, 0.08, 1.2, 0.6, 1.92, w, 0.01)
    for x in (-0.55, 0.55):
        for y in (-0.25, 0.25):
            cboxc(c, 'foot', x, y, 0, 0.06, 0.06, 0.08, w)
    cboxc(c, 'crown', 0, 0, 2.0, 1.26, 0.66, 0.06, w, 0.01)
    for x in (-0.3, 0.3):
        cboxc(c, 'door', x, -0.31, 0.16, 0.56, 0.02, 1.76, wood(), 0.006)
        cboxc(c, 'panel', x, -0.325, 0.3, 0.4, 0.01, 1.48, w, 0.004)
        cboxc(c, 'pull', x + (0.24 if x < 0 else -0.24), -0.335, 1.0, 0.02, 0.02, 0.12, BRASS)
    return finish(c, 'SM_Wardrobe')


def build_armchair():
    c = new_coll('Armchair')
    fab, cush, w = mat('M_Velvet', '#8a2f3f', 0.9), mat('M_VelvetCush', '#a3394b', 0.9), wood()
    for x in (-0.35, 0.35):
        for y in (-0.32, 0.32):
            cboxc(c, 'foot', x, y, 0, 0.05, 0.05, 0.1, w)
    cboxc(c, 'base', 0, 0, 0.1, 0.85, 0.8, 0.3, fab, 0.04)
    cboxc(c, 'back', 0, 0.32, 0.4, 0.85, 0.18, 0.6, fab, 0.06)
    for x in (-0.36, 0.36):
        cboxc(c, 'arm', x, 0, 0.4, 0.14, 0.8, 0.25, fab, 0.05)
    cboxc(c, 'seat', 0, -0.06, 0.4, 0.58, 0.62, 0.12, cush, 0.05)
    return finish(c, 'SM_Armchair')


def build_tv():
    c = new_coll('TV')
    w = wood('M_WoodDark', '#5a3a22')
    cboxc(c, 'cab', 0, 0, 0.06, 1.4, 0.45, 0.46, w, 0.01)
    for x in (-0.65, 0.65):
        cboxc(c, 'foot', x, 0, 0, 0.06, 0.4, 0.06, IRON)
    cboxc(c, 'stand', 0, 0.05, 0.52, 0.3, 0.2, 0.04, IRON)
    cboxc(c, 'neck', 0, 0.1, 0.56, 0.05, 0.04, 0.1, IRON)
    cboxc(c, 'tv', 0, 0.1, 0.62, 1.2, 0.06, 0.7, IRON, 0.01)
    cboxc(c, 'screen', 0, 0.065, 0.65, 1.14, 0.01, 0.64, mat('M_Screen', '#1b2a3a', 0.1))
    for x in (-0.35, 0.35):
        cboxc(c, 'door', x, -0.23, 0.1, 0.62, 0.01, 0.38, wood(), 0.004)
    return finish(c, 'SM_TVStand')


def build_piano():
    c = new_coll('Piano')
    lac = mat('M_Lacquer', '#141414', 0.15)
    ivory, ebony = mat('M_Ivory', '#f3efe4', 0.3), mat('M_Ebony', '#101010', 0.3)
    cboxc(c, 'body', 0, 0.12, 0, 1.5, 0.36, 1.3, lac, 0.01)
    cboxc(c, 'keybed', 0, -0.13, 0.66, 1.4, 0.26, 0.1, lac, 0.01)
    cboxc(c, 'keys', 0, -0.17, 0.76, 1.24, 0.16, 0.02, ivory)
    for k in range(36):
        if k % 7 in (2, 6):
            continue
        cboxc(c, 'black', -0.6 + k * 0.0345, -0.14, 0.78, 0.016, 0.09, 0.015, ebony)
    for x in (-0.7, 0.7):
        cboxc(c, 'cheek', x, -0.13, 0, 0.06, 0.26, 0.8, lac)
    cboxc(c, 'music', 0, 0.0, 0.95, 0.5, 0.02, 0.22, BRASS)
    for x in (-0.15, 0.15):
        cyl(c, 'candle', x, 0.05, 1.3, 0.02, 0.12, mat('M_Candle', '#f3ead2', 0.6))
    return finish(c, 'SM_Piano')


def build_plant():
    c = new_coll('Plant')
    pot, leaf = mat('M_Terracotta', '#b8603e', 0.8), mat('M_Leaf', '#3f8a3a', 0.7)
    bpy.ops.mesh.primitive_cone_add(vertices=20, radius1=0.16, radius2=0.22, depth=0.38, location=(0, 0, 0.19))
    o = bpy.context.active_object; o.data.materials.append(pot); _link(c, o)
    cyl(c, 'soil', 0, 0, 0.386, 0.195, 0.008, mat('M_Soil', '#3b2a1e', 0.9), verts=20)
    torus(c, 'rim', 0, 0, 0.375, 0.215, 0.02, pot, axis='Z')
    for k in range(9):
        a = k * 2.399
        r = 0.08 + 0.04 * (k % 3)
        sphere(c, 'leaf', r * math.cos(a), r * math.sin(a), 0.55 + 0.1 * (k % 4), 0.16 - 0.01 * (k % 3), leaf)
    return finish(c, 'SM_Plant')


def build_rug():
    c = new_coll('Rug')
    a, b, f = mat('M_RugA', '#8a2f3f', 0.95), mat('M_RugB', '#d9b26a', 0.95), mat('M_RugC', '#2e4a7a', 0.95)
    cboxc(c, 'rug', 0, 0, 0, 1.4, 2.0, 0.012, a)
    cboxc(c, 'border', 0, 0, 0.012, 1.25, 1.85, 0.003, b)
    cboxc(c, 'inner', 0, 0, 0.015, 1.05, 1.65, 0.003, a)
    cboxc(c, 'medal', 0, 0, 0.018, 0.5, 0.8, 0.003, f)
    return finish(c, 'SM_Rug')



# ------------------------------------------------------------------ 2026-12-16 b: workshop props turned into real furniture
def build_drafting():
    c = new_coll('Drafting')
    w = wood('M_WoodLight', '#b88a52')
    for x in (-0.5, 0.5):
        cboxc(c, 'foot', x, 0, 0, 0.06, 0.7, 0.05, IRON)
        cboxc(c, 'leg', x, 0, 0.05, 0.05, 0.05, 0.85, IRON)
    cboxc(c, 'bar', 0, 0, 0.55, 1.0, 0.04, 0.04, IRON)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0.95))
    top = bpy.context.active_object; top.scale = (1.3, 0.9, 0.04); top.rotation_euler = (math.radians(-22), 0, 0)
    bpy.ops.object.transform_apply(scale=True, rotation=True); top.data.materials.append(w); _link(c, top)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0.01, 0.975))
    pa = bpy.context.active_object; pa.scale = (1.1, 0.72, 0.006); pa.rotation_euler = (math.radians(-22), 0, 0)
    bpy.ops.object.transform_apply(scale=True, rotation=True); pa.data.materials.append(mat('M_Paper', '#efe6cf', 0.9)); _link(c, pa)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0.1, 0.06, 0.982))
    bl = bpy.context.active_object; bl.scale = (0.6, 0.4, 0.004); bl.rotation_euler = (math.radians(-22), 0, 0)
    bpy.ops.object.transform_apply(scale=True, rotation=True); bl.data.materials.append(mat('M_Blueprint', '#3b6ea5', 0.8)); _link(c, bl)
    cboxc(c, 'ruler', 0, -0.42, 0.79, 1.3, 0.03, 0.05, BRASS)
    return finish(c, 'SM_DraftingTable')


def build_telescope():
    c = new_coll('Telescope')
    w = wood('M_WoodDark', '#5a3a22')
    for i in range(3):
        a = math.radians(120 * i)
        seg_tube(c, (0, 0, 1.25), (0.42 * math.cos(a), 0.42 * math.sin(a), 0), 0.025, w)
    cyl(c, 'hub', 0, 0, 1.25, 0.06, 0.08, BRASS)
    seg_tube(c, (-0.55, 0, 0.95), (0.55, 0, 1.55), 0.07, BRASS)
    seg_tube(c, (0.55, 0, 1.55), (0.75, 0, 1.66), 0.05, BRASS)
    sphere(c, 'lens', 0.76, 0, 1.665, 0.05, GLASS)
    return finish(c, 'SM_Telescope')


def build_globe():
    c = new_coll('Globe')
    w = wood('M_WoodDark', '#5a3a22')
    cyl(c, 'base', 0, 0, 0.03, 0.3, 0.06, w, verts=24)
    cyl(c, 'pole', 0, 0, 0.5, 0.035, 0.9, BRASS)
    sphere(c, 'globe', 0, 0, 1.25, 0.32, mat('M_GlobeSea', '#3f8f9a', 0.4))
    for k in range(5):
        a = k * 1.3
        sphere(c, 'land', 0.25 * math.cos(a), 0.25 * math.sin(a), 1.25 + 0.12 * math.sin(k * 2.1), 0.12, mat('M_GlobeLand', '#c9b27a', 0.7))
    torus(c, 'ring', 0, 0, 1.25, 0.36, 0.015, BRASS, axis='X')
    return finish(c, 'SM_Globe')


def build_stool():
    c = new_coll('Stool')
    cyl(c, 'base', 0, 0, 0.015, 0.2, 0.03, BRASS, verts=20)
    cyl(c, 'pole', 0, 0, 0.3, 0.03, 0.55, IRON)
    cyl(c, 'seat', 0, 0, 0.62, 0.19, 0.08, mat('M_Leather', '#6a2f1f', 0.55), verts=20)
    return finish(c, 'SM_Stool')


def build_coatrack():
    """Standing coat rack: tripod feet, pole, 6 hooks, a coat on one hook, an umbrella on another, a bowler hat on the finial."""
    c = new_coll('CoatRack')
    w = wood('M_WoodDark', '#5a3a22')
    for i in range(3):
        a = math.radians(120 * i + 30)
        seg_tube(c, (0, 0, 0.32), (0.3 * math.cos(a), 0.3 * math.sin(a), 0.02), 0.022, w)
        sphere(c, 'foot', 0.3 * math.cos(a), 0.3 * math.sin(a), 0.02, 0.03, BRASS)
    cyl(c, 'pole', 0, 0, 0.9, 0.028, 1.75, w)
    sphere(c, 'finial', 0, 0, 1.79, 0.045, BRASS)
    for i in range(6):
        a = math.radians(60 * i)
        z = 1.62 if i % 2 == 0 else 1.5
        seg_tube(c, (0.02 * math.cos(a), 0.02 * math.sin(a), z - 0.06), (0.16 * math.cos(a), 0.16 * math.sin(a), z + 0.04), 0.011, BRASS)
        sphere(c, 'hookTip', 0.16 * math.cos(a), 0.16 * math.sin(a), z + 0.04, 0.016, BRASS)
    # long coat hanging from the hook at 0 degrees (tip at x 0.16, z 1.66)
    coat = mat('M_Coat', '#3a4a5e', 0.85)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0.2, 0, 1.2))
    co = bpy.context.active_object; co.scale = (0.14, 0.42, 0.9)
    bpy.ops.object.transform_apply(scale=True)
    for v in co.data.vertices:                       # narrow shoulders, wider hem
        if v.co.z > 1.4:
            v.co.y *= 0.62
    co.data.materials.append(coat); _link(c, co)
    cboxc(c, 'collar', 0.2, 0, 1.6, 0.1, 0.2, 0.06, coat, 0.02)
    # umbrella hanging by its crook from the hook at 180 degrees
    um = mat('M_Umbrella', '#7a2030', 0.7)
    torus(c, 'crook', -0.16, 0, 1.58, 0.05, 0.012, w, axis='Y')
    cyl(c, 'shaft', -0.21, 0, 1.18, 0.012, 0.8, IRON)
    bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=0.07, radius2=0.015, depth=0.6, location=(-0.21, 0, 1.08), rotation=(math.radians(180), 0, 0))
    uo = bpy.context.active_object; uo.data.materials.append(um); _link(c, uo)
    # bowler hat on the finial
    hat = mat('M_Bowler', '#2b2a2f', 0.6)
    cyl(c, 'brim', 0, 0, 1.83, 0.16, 0.012, hat, verts=24)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.11, segments=20, ring_count=10, location=(0, 0, 1.835))
    ho = bpy.context.active_object; ho.scale = (1, 1, 0.85)
    bpy.ops.object.transform_apply(scale=True)
    bm = bmesh.new(); bm.from_mesh(ho.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.005], context='VERTS')
    bm.to_mesh(ho.data); bm.free()
    ho.data.materials.append(hat); bpy.ops.object.shade_smooth(); _link(c, ho)
    cyl(c, 'band', 0, 0, 1.855, 0.112, 0.025, mat('M_HatBand', '#7a2030', 0.6), verts=24)
    return finish(c, 'SM_CoatRack')


def build_crates():
    c = new_coll('Crates')
    cr, w = mat('M_Crate', '#b88a52', 0.8), wood('M_WoodDark', '#5a3a22')
    for (x, y, z, sz) in ((-0.2, 0, 0, 0.8), (0.55, 0.05, 0, 0.6), (-0.15, 0.02, 0.8, 0.55)):
        cboxc(c, 'crate', x, y, z, sz, sz, sz, cr, 0.01)
        for f in (-1, 1):
            cboxc(c, 'slat', x, y + f * (sz / 2 + 0.005), z, sz, 0.02, 0.08, w)
            cboxc(c, 'slat', x, y + f * (sz / 2 + 0.005), z + sz - 0.08, sz, 0.02, 0.08, w)
            cboxc(c, 'slat', x + f * (sz / 2 + 0.005), y, z + sz / 2 - 0.04, 0.02, sz, 0.08, w)
    return finish(c, 'SM_Crates')


def build_barrel():
    c = new_coll('Barrel')
    w = wood('M_WoodBarrel', '#8c5a32')
    bpy.ops.mesh.primitive_cylinder_add(radius=0.3, depth=0.9, vertices=20, location=(0, 0, 0.45))
    o = bpy.context.active_object
    for v in o.data.vertices:
        v.co.x *= 1.0
    md = o.modifiers.new('sh', 'SIMPLE_DEFORM'); md.deform_method = 'BEND'; md.angle = 0
    bpy.ops.object.modifier_apply(modifier=md.name)
    o.data.materials.append(w); bpy.ops.object.shade_smooth(); _link(c, o)
    for z in (0.12, 0.45, 0.78):
        cyl(c, 'hoop', 0, 0, z, 0.315, 0.05, IRON, verts=20)
    cyl(c, 'lid', 0, 0, 0.9, 0.27, 0.01, w, verts=20)
    return finish(c, 'SM_Barrel')


# ------------------------------------------------------------------ lamps
def build_pendant():
    c = new_coll('Pendant')
    shade = mat('Piece_PendantShade', '#2f4f46', 0.4, 0.6)
    cyl(c, 'canopy', 0, 0, 0.685, 0.07, 0.03, BRASS, verts=20)
    cyl(c, 'cord', 0, 0, 0.45, 0.006, 0.45, IRON, verts=8)
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.2, radius2=0.05, depth=0.18, location=(0, 0, 0.2), end_fill_type='NOTHING')
    o = bpy.context.active_object; o.name = 'shade'; o.data.materials.append(shade); bpy.ops.object.shade_smooth(); _link(c, o)
    sphere(c, 'bulb', 0, 0, 0.14, 0.05, BULB)
    return finish(c, 'SM_PendantLamp')


def build_floorlamp():
    c = new_coll('FloorLamp')
    shade = mat('Piece_LampShade', '#efe0bf', 0.8)
    cyl(c, 'base', 0, 0, 0.02, 0.16, 0.04, IRON, verts=24)
    cyl(c, 'pole', 0, 0, 0.75, 0.015, 1.42, BRASS)
    sphere(c, 'bulb', 0, 0, 1.47, 0.045, BULB)
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.24, radius2=0.15, depth=0.3, location=(0, 0, 1.5), end_fill_type='NOTHING')
    o = bpy.context.active_object; o.name = 'shade'; o.data.materials.append(shade); bpy.ops.object.shade_smooth(); _link(c, o)
    return finish(c, 'SM_FloorLamp')


def build_neon():
    c = new_coll('Neon')
    box(c, 'rail', 0, 0.02, -0.45, 0.45, 0.06, 0.12, IRON, 0.003)
    for y in (-0.35, 0, 0.35):
        box(c, 'clip', 0.0, 0.06, y - 0.01, y + 0.01, 0.07, 0.11, IRON)
    cyl(c, 'tube', 0.06, 0, 0.09, 0.022, 0.86, BULB, verts=16, axis='Y')
    for y in (-0.44, 0.44):
        sphere(c, 'cap', 0.06, y, 0.09, 0.024, IRON)
    return finish(c, 'SM_NeonTube')


def build_lantern():
    c = new_coll('Lantern')
    box(c, 'plate', 0, 0.02, -0.06, 0.06, 0.2, 0.42, BRASS, 0.004)
    seg_tube(c, (0.02, 0, 0.36), (0.2, 0, 0.36), 0.012, IRON)
    box(c, 'cap', 0.11, 0.31, -0.1, 0.1, 0.34, 0.37, COPPER, 0.01)
    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=0.15, radius2=0.02, depth=0.08, location=(0.21, 0, 0.41), rotation=(0, 0, math.radians(45)))
    o = bpy.context.active_object; o.data.materials.append(COPPER); _link(c, o)
    box(c, 'bottom', 0.12, 0.3, -0.09, 0.09, 0.1, 0.12, COPPER, 0.008)
    for x in (0.12, 0.3):
        for y in (-0.09, 0.09):
            box(c, 'post', x - 0.008, x + 0.008, y - 0.008, y + 0.008, 0.12, 0.34, IRON)
    box(c, 'glass', 0.125, 0.295, -0.085, 0.085, 0.12, 0.34, GLASS)
    sphere(c, 'bulb', 0.21, 0, 0.21, 0.04, BULB)
    cyl(c, 'finial', 0.21, 0, 0.12, 0.02, 0.06, BRASS)
    return finish(c, 'SM_Lantern')


# ------------------------------------------------------------------ wall material icons
def tex_mat(name, prefix):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    img = nt.nodes.new('ShaderNodeTexImage')
    img.image = bpy.data.images.load(HERE + 'Materials/' + prefix + '_BC.png')
    nt.links.new(img.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.8
    return m


def wall_icons(sc):
    """Icons only: block 1x1 + walls 1/2/4 x 3 m for each new material."""
    res = []
    for key, prefix in (('Timber', 'T_Timber'), ('Stone', 'T_Stone'), ('Plaster', 'T_Plaster'), ('Copper', 'T_Copper'), ('Tiles', 'T_Tiles')):
        m = tex_mat('Wall_' + key, prefix)
        for suffix, w, h in (('Block', 1, 1), ('Wall', 1, 3), ('Wall2', 2, 3), ('Wall4', 4, 3)):
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, h / 2))
            o = bpy.context.active_object
            o.scale = (w, 0.5, h)
            bpy.ops.object.transform_apply(scale=True)
            o.data.materials.append(m)
            bpy.ops.object.mode_set(mode='EDIT')
            bpy.ops.mesh.select_all(action='SELECT')
            bpy.ops.uv.cube_project(cube_size=0.5, correct_aspect=True, scale_to_bounds=False)
            bpy.ops.object.mode_set(mode='OBJECT')
            for ob in sc.objects:
                if ob.type == 'MESH':
                    ob.hide_render = ob != o
            cam = sc.camera
            cam.data.type = 'ORTHO'
            cam.data.ortho_scale = max(w, h) * 1.15 + 0.3
            target = Vector((0, 0, h / 2))
            cam.location = target + Vector((-0.62, -0.62, 0.5)).normalized() * 9
            cam.rotation_euler = (target - cam.location).to_track_quat('-Z', 'Y').to_euler()
            sc.render.filepath = OUT + 'T_Icon_%s%s.png' % (key, suffix)
            bpy.ops.render.render(write_still=True)
            res.append(key + suffix)
            bpy.data.objects.remove(o, do_unlink=True)
    return res


def build_all():
    sc = P['setup_scene']()
    render_icon, export_fbx = P['render_icon'], P['export_fbx']
    out = {}
    made = []
    # windows
    made += [(pane_window('SM_WindowTall', 1.0, 2.0, mull_z=(1.4,)), 'WindowTall', (-0.4, -1.0, 0.25)),
             (pane_window('SM_WindowWide', 2.0, 1.0, mull_x=(0.0,)), 'WindowWide', (-0.4, -1.0, 0.25)),
             (porthole_window(), 'WindowRound', (-0.4, -1.0, 0.25)),
             (arch_window(), 'WindowArch', (-0.4, -1.0, 0.25))]
    # roofs
    terra = mat('Piece_RoofTerracotta', '#b5523b', 0.75)
    slate = mat('Piece_RoofSlate', '#4a5563', 0.6)
    verd = mat('Piece_RoofCopper', '#4f9c87', 0.45, 0.6)
    for s in (2, 4, 6):
        made.append((gable('SM_RoofGable%d' % s, s, terra, terra), 'RoofGable%d' % s, (-0.9, -0.62, 0.55)))
        made.append((gable('SM_RoofSlate%d' % s, s, slate, IRON), 'RoofSlate%d' % s, (-0.9, -0.62, 0.55)))
        made.append((gable_end('SM_GableEnd%d' % s, s), 'GableEnd%d' % s, (-0.9, -0.62, 0.45)))
    for s in (2, 4):
        made.append((shed('SM_RoofShed%d' % s, s, verd), 'RoofShed%d' % s, (-0.9, -0.62, 0.55)))
    # furniture
    for f, icon in ((build_desk, 'Desk'), (build_bookshelf, 'Bookshelf'), (build_dining, 'DiningTable'), (build_workbench, 'Workbench'),
                    (build_toilet, 'Toilet'), (build_sink, 'Sink'), (build_fridge, 'Fridge'), (build_counter, 'Counter'),
                    (build_wardrobe, 'Wardrobe'), (build_armchair, 'Armchair'), (build_tv, 'TVStand'), (build_piano, 'Piano'),
                    (build_plant, 'Plant'), (build_rug, 'Rug')):
        made.append((f(), icon, (-0.62, -0.62, 0.48)))
    # lamps
    made += [(build_pendant(), 'PendantLamp', (-0.62, -0.62, 0.3)), (build_floorlamp(), 'FloorLamp', (-0.62, -0.62, 0.3)),
             (build_neon(), 'NeonTube', (1.0, -0.8, 0.35)), (build_lantern(), 'Lantern', (1.0, -0.8, 0.35))]
    # door leaves (icons show them inside the standard frame)
    leaves = [(leaf_glass(), 'DoorGlass'), (leaf_steam(), 'DoorSteam'), (leaf_rustic(), 'DoorRustic')]
    door_c = new_coll('DoorFrame')
    door, door_cols = P['build_door']()
    for (o, cols), icon, view in made:
        export_fbx(o, cols)
        for cobj in cols:
            cobj.hide_render = True
    for (o, cols), icon in leaves:
        export_fbx(o, cols)
        for cobj in cols:
            cobj.hide_render = True
    for cobj in door_cols:
        cobj.hide_render = True
    for (o, cols), icon, view in made:
        render_icon(o, sc, icon, view=view)
        out[o.name] = tuple(round(v, 3) for v in o.dimensions)
    for (o, cols), icon in leaves:
        o.location = (-0.42, 0, 0.01)
        render_icon(door, sc, icon, extra=(o,), view=(-0.4, -1.0, 0.25))
        o.location = (0, 0, 0)
        out[o.name] = tuple(round(v, 3) for v in o.dimensions)
    out['walls'] = wall_icons(sc)
    return out


if os.environ.get('EXP_ONLY') == 'dining':
    sc = P['setup_scene']()
    o, cols = build_dining(); P['export_fbx'](o, cols); P['render_icon'](o, sc, 'DiningTable', view=(-0.62, -0.62, 0.48))
    print('RESULT', o.name, tuple(round(v, 3) for v in o.dimensions))
elif os.environ.get('EXP_ONLY') == 'fix1':
    sc = P['setup_scene']()
    made = [(build_plant(), 'Plant', (-0.62, -0.62, 0.48)), (build_coatrack(), 'CoatRack', (-0.62, -0.62, 0.3)),
            (porthole_window(), 'WindowRound', (-0.4, -1.0, 0.25)), (arch_window(), 'WindowArch', (-0.4, -1.0, 0.25))]
    for (o, cols), icon, view in made:
        P['export_fbx'](o, cols)
    for (o, cols), icon, view in made:
        P['render_icon'](o, sc, icon, view=view)
        print('RESULT', o.name, tuple(round(v, 3) for v in o.dimensions))
elif os.environ.get('EXP_ONLY') == 'hubfurn':
    sc = P['setup_scene']()
    made = [(f(), icon) for f, icon in ((build_drafting, 'DraftingTable'), (build_telescope, 'Telescope'), (build_globe, 'Globe'), (build_stool, 'Stool'),
                                        (build_coatrack, 'CoatRack'), (build_crates, 'Crates'), (build_barrel, 'Barrel'))]
    for (o, cols), icon in made:
        P['export_fbx'](o, cols)
    for (o, cols), icon in made:
        P['render_icon'](o, sc, icon, view=(-0.62, -0.62, 0.48))
        print('RESULT', o.name, tuple(round(v, 3) for v in o.dimensions))
elif os.environ.get('EXP_ONLY') == 'wallvar':
    sc = P['setup_scene']()
    for key, prefix in (('Timber', 'T_Timber'), ('Stone', 'T_Stone'), ('Plaster', 'T_Plaster'), ('Copper', 'T_Copper'), ('Tiles', 'T_Tiles')):
        m = tex_mat('Wall_' + key, prefix)
        for suffix, w, h in (('Pillar05', 0.5, 1), ('Pillar3', 0.5, 3), ('Block2', 2, 1)):
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, h / 2))
            o = bpy.context.active_object
            o.scale = (w, 0.5, h)
            bpy.ops.object.transform_apply(scale=True)
            o.data.materials.append(m)
            bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
            bpy.ops.uv.cube_project(cube_size=0.5, correct_aspect=True, scale_to_bounds=False)
            bpy.ops.object.mode_set(mode='OBJECT')
            for ob in sc.objects:
                if ob.type == 'MESH':
                    ob.hide_render = ob != o
            cam = sc.camera; cam.data.type = 'ORTHO'; cam.data.ortho_scale = max(w, h) * 1.15 + 0.3
            target = Vector((0, 0, h / 2))
            cam.location = target + Vector((-0.62, -0.62, 0.5)).normalized() * 9
            cam.rotation_euler = (target - cam.location).to_track_quat('-Z', 'Y').to_euler()
            sc.render.filepath = OUT + 'T_Icon_%s%s.png' % (key, suffix)
            bpy.ops.render.render(write_still=True)
            print('RESULT', key + suffix)
            bpy.data.objects.remove(o, do_unlink=True)
elif os.environ.get('EXP_ONLY') == 'roofs':
    sc = P['setup_scene']()
    terra = mat('Piece_RoofTerracotta', '#b5523b', 0.75); slate = mat('Piece_RoofSlate', '#4a5563', 0.6); verd = mat('Piece_RoofCopper', '#4f9c87', 0.45, 0.6)
    made = []
    for s_ in (2, 4, 6):
        made += [(gable('SM_RoofGable%d' % s_, s_, terra, terra), 'RoofGable%d' % s_, (-0.9, -0.62, 0.55)),
                 (gable('SM_RoofSlate%d' % s_, s_, slate, IRON), 'RoofSlate%d' % s_, (-0.9, -0.62, 0.55)),
                 (gable_end('SM_GableEnd%d' % s_, s_), 'GableEnd%d' % s_, (-1.0, -0.15, 0.35))]
    for s_ in (2, 4):
        made.append((shed('SM_RoofShed%d' % s_, s_, verd), 'RoofShed%d' % s_, (-0.9, -0.62, 0.55)))
    for (o, cols), icon, view in made:
        P['export_fbx'](o, cols)
    for (o, cols), icon, view in made:
        P['render_icon'](o, sc, icon, view=view)
        print('RESULT', o.name, tuple(round(v, 3) for v in o.dimensions))
elif os.environ.get('EXP_ONLY') == 'arch':
    sc = P['setup_scene']()
    o, cols = arch_window()
    P['export_fbx'](o, cols)
    P['render_icon'](o, sc, 'WindowArch', view=(-0.4, -1.0, 0.25))
    print('RESULT', o.name, [m.name for m in o.data.materials])
elif __name__ == '__main__' or True:
    r = build_all()
    for k, v in r.items():
        print('RESULT', k, v)
    bpy.ops.wm.save_as_mainfile(filepath=OUT + 'Expansion.blend')
