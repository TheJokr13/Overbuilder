# Level-select map generator for Overbuilder (run inside Blender).
import bpy, bmesh, math, random, json
import numpy as np
from mathutils import Vector

random.seed(7)
W, H = 8.36, 5.34
HX, HY = W / 2, H / 2
C = (0.15, 0.0)
LAKE_R = (0.80, 0.56)
RING = (1.42, 1.02)
FONT = 'C:/Windows/Fonts/georgiab.ttf'

RIVER_CP = {
    'R1': [C, (0.25, -0.75), (0.02, -1.35), (0.38, -2.0), (0.15, -2.6), (0.2, -4.2)],
    'R5': [C, (1.0, -0.3), (1.8, -0.18), (2.6, -0.55), (3.4, -0.38), (4.1, -0.6), (6.2, -0.6)],
    'R4': [C, (0.8, 0.55), (1.35, 1.15), (1.62, 1.85), (2.15, 2.5), (2.6, 4.2)],
    'R3': [C, (-0.5, 0.55), (-1.0, 1.25), (-1.05, 1.95), (-1.5, 2.55), (-1.9, 4.2)],
    'R2': [C, (-0.8, -0.15), (-1.6, 0.1), (-2.4, -0.25), (-3.2, 0.0), (-4.0, -0.2), (-6.2, -0.2)],
}
ORDER = ['R1', 'R5', 'R4', 'R3', 'R2']
DISTRICTS = {  # name: (river A, river B) CCW
    'resort': ('R1', 'R5'), 'cyber': ('R5', 'R4'), 'steam': ('R4', 'R3'),
    'forest': ('R3', 'R2'), 'city': ('R2', 'R1')}
SLOT = 0.58
SLOTS = {
    'city': [(-3.19, -1.13), (-0.95, -1.69)],
    'forest': [(-3.05, 1.55), (-1.85, 0.85)],
    'steam': [(-0.25, 1.85), (0.85, 1.6)],
    'cyber': [(2.05, 0.95), (3.55, 0.1)],
    'resort': [(1.25, -1.85), (3.15, -1.55)],
}
LABELS = {
    'city': ('The City', (-3.0, -0.55)),
    'forest': ('The Forest', (-2.6, 2.3)),
    'steam': ('The Foundry', (0.3, 2.33)),
    'cyber': ('Neon District', (3.0, 2.32)),
    'resort': ('Mirage City', (2.55, -2.3)),
}
ACCENT = {'city': '#4f6d8f', 'forest': '#3e7a3f', 'steam': '#b8722c', 'cyber': '#e0259a', 'resort': '#d4a017'}


# ---------------------------------------------------------------- colours
def lin(h):
    h = h.lstrip('#')
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return (out[0], out[1], out[2], 1.0)


def jitter(h, amt=0.08):
    r, g, b, a = lin(h)
    k = 1 + random.uniform(-amt, amt)
    return (r * k, g * k, b * k, 1.0)


# ---------------------------------------------------------------- scene
def setup_scene():
    sc = bpy.data.scenes.get('LevelSelectMap') or bpy.data.scenes.new('LevelSelectMap')
    try:
        bpy.context.window_manager.windows[0].scene = sc
    except Exception:
        pass
    for o in list(sc.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for coll in (bpy.data.meshes, bpy.data.curves, bpy.data.materials, bpy.data.lights, bpy.data.cameras):
        for d in list(coll):
            if d.users == 0:
                coll.remove(d)
    sc.render.engine = 'BLENDER_EEVEE'
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.look = 'None'
    sc.view_settings.exposure = 0
    sc.render.film_transparent = False
    cam_d = bpy.data.cameras.new('MapCam')
    cam_d.type = 'ORTHO'
    cam_d.ortho_scale = W
    cam_d.clip_end = 50
    cam = bpy.data.objects.new('MapCam', cam_d)
    cam.location = (0, 0, 10)
    sc.collection.objects.link(cam)
    sc.camera = cam
    sun_d = bpy.data.lights.new('Sun', 'SUN')
    sun_d.energy = 3.6
    sun_d.angle = math.radians(4)
    sun = bpy.data.objects.new('Sun', sun_d)
    sun.rotation_euler = (math.radians(-36), 0, math.radians(38))
    sc.collection.objects.link(sun)
    world = bpy.data.worlds.get('MapWorld') or bpy.data.worlds.new('MapWorld')
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == 'BACKGROUND')
    bg.inputs[0].default_value = (0.78, 0.84, 0.95, 1)
    bg.inputs[1].default_value = 0.85
    sc.world = world
    return sc


def set_res(sc, final):
    r = sc.render
    if final:
        r.resolution_x, r.resolution_y = 4096, 4096
        r.pixel_aspect_x, r.pixel_aspect_y = W / H, 1.0
    else:
        r.resolution_x, r.resolution_y = 1672, 1068
        r.pixel_aspect_x, r.pixel_aspect_y = 1.0, 1.0
    r.resolution_percentage = 100


# ---------------------------------------------------------------- materials
MATS = {}


def _bsdf(m):
    return next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')


def mat_obj(name='M_Obj', rough=0.85):
    if name in MATS:
        return MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = _bsdf(m)
    oi = nt.nodes.new('ShaderNodeObjectInfo')
    nt.links.new(oi.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough
    MATS[name] = m
    return m


def mat_noise(name, c1, c2, scale=6.0, rough=0.95):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = _bsdf(m)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = scale
    nz.inputs['Detail'].default_value = 4
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.35
    ramp.color_ramp.elements[1].position = 0.65
    ramp.color_ramp.elements[0].color = lin(c1)
    ramp.color_ramp.elements[1].color = lin(c2)
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    nt.links.new(nz.outputs['Fac'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough
    MATS[name] = m
    return m


def mat_stripes(name='M_Stripes', freq=60.0, dark=0.78, axis=0):
    """Object colour, darkened on stripes along local axis."""
    if name in MATS:
        return MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    b = _bsdf(m)
    tc = N.new('ShaderNodeTexCoord')
    sep = N.new('ShaderNodeSeparateXYZ')
    mul = N.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = freq
    fr = N.new('ShaderNodeMath'); fr.operation = 'FRACT'
    gt = N.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = 0.5
    oi = N.new('ShaderNodeObjectInfo')
    mix = N.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'
    L.new(tc.outputs['Object'], sep.inputs[0])
    L.new(sep.outputs[axis], mul.inputs[0])
    L.new(mul.outputs[0], fr.inputs[0])
    L.new(fr.outputs[0], gt.inputs[0])
    L.new(gt.outputs[0], mix.inputs['Factor'])
    L.new(oi.outputs['Color'], mix.inputs['A'])
    mix.inputs['B'].default_value = (dark, dark, dark, 1)
    L.new(mix.outputs['Result'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.95
    MATS[name] = m
    return m


def mat_hazard():
    if 'M_Hazard' in MATS:
        return MATS['M_Hazard']
    m = bpy.data.materials.new('M_Hazard')
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    b = _bsdf(m)
    tc = N.new('ShaderNodeTexCoord')
    sep = N.new('ShaderNodeSeparateXYZ')
    add = N.new('ShaderNodeMath'); add.operation = 'ADD'
    mul = N.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = 22.0
    fr = N.new('ShaderNodeMath'); fr.operation = 'FRACT'
    gt = N.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = 0.5
    mix = N.new('ShaderNodeMix'); mix.data_type = 'RGBA'
    mix.inputs['A'].default_value = lin('#f2c230')
    mix.inputs['B'].default_value = lin('#2b2b2b')
    L.new(tc.outputs['Object'], sep.inputs[0])
    L.new(sep.outputs[0], add.inputs[0]); L.new(sep.outputs[1], add.inputs[1])
    L.new(add.outputs[0], mul.inputs[0]); L.new(mul.outputs[0], fr.inputs[0])
    L.new(fr.outputs[0], gt.inputs[0]); L.new(gt.outputs[0], mix.inputs['Factor'])
    L.new(mix.outputs['Result'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.8
    MATS['M_Hazard'] = m
    return m


def mat_neon():
    """Object colour, self-lit (reads as neon in the baked texture)."""
    if 'M_Neon' in MATS:
        return MATS['M_Neon']
    m = bpy.data.materials.new('M_Neon')
    m.use_nodes = True
    nt = m.node_tree
    b = _bsdf(m)
    oi = nt.nodes.new('ShaderNodeObjectInfo')
    nt.links.new(oi.outputs['Color'], b.inputs['Base Color'])
    ec = b.inputs.get('Emission Color') or b.inputs.get('Emission')
    nt.links.new(oi.outputs['Color'], ec)
    b.inputs['Emission Strength'].default_value = 1.6
    MATS['M_Neon'] = m
    return m


# ---------------------------------------------------------------- geometry helpers
COLL = None


def new_obj(name, me, loc=(0, 0, 0), rot=0.0, scale=(1, 1, 1), color=None, mat=None):
    o = bpy.data.objects.new(name, me)
    o.location = loc
    o.rotation_euler = (0, 0, rot)
    o.scale = scale
    if color is not None:
        o.color = color if len(color) == 4 else (*color, 1)
    if mat is not None:
        if len(me.materials) == 0:
            me.materials.append(mat)
    COLL.objects.link(o)
    return o


def mesh_from(name, verts, faces, smooth=False, mat=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces])
    me.update()
    if smooth:
        me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    if mat is not None:
        me.materials.append(mat)
    return me


def ngon_mesh(name, poly, z=0.0, mat=None, height=0.0):
    bm = bmesh.new()
    vs = [bm.verts.new((p[0], p[1], z)) for p in poly]
    f = bm.faces.new(vs)
    if height > 0:
        res = bmesh.ops.extrude_face_region(bm, geom=[f])
        top_vs = [e for e in res['geom'] if isinstance(e, bmesh.types.BMVert)]
        bmesh.ops.translate(bm, verts=top_vs, vec=(0, 0, height))
    bmesh.ops.triangulate(bm, faces=[fc for fc in bm.faces if len(fc.verts) > 4], quad_method='BEAUTY', ngon_method='BEAUTY')
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if mat:
        me.materials.append(mat)
    return me


def ring_mesh(name, outer, inner, z0, z1, mat=None):
    """Rectangular/any ring between two polygons with same vert count, extruded z0..z1."""
    n = len(outer)
    verts, faces = [], []
    for p in outer:
        verts.append((p[0], p[1], z1))
    for p in inner:
        verts.append((p[0], p[1], z1))
    for p in outer:
        verts.append((p[0], p[1], z0))
    for p in inner:
        verts.append((p[0], p[1], z0))
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, j, n + j, n + i))            # top
        faces.append((2 * n + j, 2 * n + i, i, j))    # outer wall
        faces.append((n + i, n + j, 3 * n + j, 3 * n + i))  # inner wall
    return mesh_from(name, verts, faces, mat=mat)


def ellipse(cx, cy, rx, ry, n=96, a0=0.0):
    return [(cx + rx * math.cos(a0 + 2 * math.pi * i / n), cy + ry * math.sin(a0 + 2 * math.pi * i / n)) for i in range(n)]


def rect(cx, cy, w, h, rot=0.0):
    c, s = math.cos(rot), math.sin(rot)
    pts = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
    return [(cx + x * c - y * s, cy + x * s + y * c) for x, y in pts]


def catmull(cps, spacing=0.03):
    P = [np.array(p, float) for p in cps]
    P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
    dense = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        seg = np.linalg.norm(p2 - p1)
        n = max(2, int(seg / 0.01))
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            dense.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    dense.append(P[-2])
    dense = np.array(dense)
    # resample by arc length
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(dense, axis=0), axis=1))]
    s = np.arange(0, d[-1], spacing)
    x = np.interp(s, d, dense[:, 0])
    y = np.interp(s, d, dense[:, 1])
    out = np.stack([x, y], 1)
    if np.linalg.norm(out[-1] - dense[-1]) > 1e-4:
        out = np.vstack([out, dense[-1]])
    return out


def normals(pts, closed=False):
    t = np.zeros_like(pts)
    if closed:
        t = np.roll(pts, -1, 0) - np.roll(pts, 1, 0)
    else:
        t[1:-1] = pts[2:] - pts[:-2]
        t[0] = pts[1] - pts[0]
        t[-1] = pts[-1] - pts[-2]
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    return np.stack([-t[:, 1], t[:, 0]], 1), t


def ribbon_mesh(name, pts, hw, z, mat=None, closed=False):
    nrm, _ = normals(pts, closed)
    hw = np.broadcast_to(np.asarray(hw, float), (len(pts),))
    L = pts + nrm * hw[:, None]
    R = pts - nrm * hw[:, None]
    n = len(pts)
    verts = [(p[0], p[1], z) for p in L] + [(p[0], p[1], z) for p in R]
    faces = []
    rng = range(n) if closed else range(n - 1)
    for i in rng:
        j = (i + 1) % n
        faces.append((i, n + i, n + j, j))
    return mesh_from(name, verts, faces, mat=mat)


# ---------------------------------------------------------------- unit template meshes
TPL = {}


def tpl(kind):
    if kind in TPL:
        return TPL[kind]
    bm = bmesh.new()
    smooth = False
    if kind == 'cube':
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, 0.5))
    elif kind == 'cyl':
        bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=1, radius2=1, depth=1)
        bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, 0.5))
    elif kind == 'cone':
        bmesh.ops.create_cone(bm, cap_ends=True, segments=9, radius1=1, radius2=0, depth=1)
        bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, 0.5))
    elif kind == 'sphere':
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1)
    elif kind == 'sphere_s':
        bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=1)
        smooth = True
    elif kind == 'dome':
        bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=1)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -1e-4], context='VERTS')
        bm.faces.new([e for e in sorted([v for v in bm.verts if abs(v.co.z) < 1e-4], key=lambda v: math.atan2(v.co.y, v.co.x))])
        smooth = True
    elif kind == 'disc':
        bmesh.ops.create_circle(bm, cap_ends=True, segments=40, radius=1)
    elif kind == 'gable':
        vs = [bm.verts.new(v) for v in [(-.5, -.5, 0), (.5, -.5, 0), (.5, .5, 0), (-.5, .5, 0),
                                         (-.5, -.5, .55), (.5, -.5, .55), (.5, .5, .55), (-.5, .5, .55),
                                         (-.5, 0, 1), (.5, 0, 1)]]
        for f in [(0, 3, 2, 1), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 9, 5), (3, 0, 4, 8, 7), (4, 5, 9, 8), (6, 7, 8, 9)]:
            bm.faces.new([vs[i] for i in f])
    elif kind == 'hip':
        vs = [bm.verts.new(v) for v in [(-.5, -.5, 0), (.5, -.5, 0), (.5, .5, 0), (-.5, .5, 0),
                                         (-.5, -.5, .5), (.5, -.5, .5), (.5, .5, .5), (-.5, .5, .5),
                                         (-.28, 0, 1), (.28, 0, 1)]]
        for f in [(0, 3, 2, 1), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7),
                  (4, 5, 9, 8), (6, 7, 8, 9), (5, 6, 9), (7, 4, 8)]:
            bm.faces.new([vs[i] for i in f])
    elif kind == 'plane':
        bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new('TPL_' + kind)
    bm.to_mesh(me)
    bm.free()
    if smooth:
        me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    me.materials.append(mat_obj())
    TPL[kind] = me
    return me


def put(kind, x, y, z=0.0, sx=1.0, sy=None, sz=None, rot=0.0, color='#ffffff', name=None, neon=False):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    col = color if isinstance(color, tuple) else lin(color)
    me = tpl(kind)
    if neon:
        key = kind + '_neon'
        if key not in TPL:
            TPL[key] = me.copy()
            TPL[key].materials[0] = mat_neon()
        me = TPL[key]
    return new_obj(name or kind, me, (x, y, z), rot, (sx, sy, sz), col)


# ---------------------------------------------------------------- occupancy grid
RES = 0.02
GXv = np.arange(-HX, HX, RES) + RES / 2
GYv = np.arange(-HY, HY, RES) + RES / 2
GX, GY = np.meshgrid(GXv, GYv)
BLOCK = np.zeros(GX.shape, bool)
SECTOR = np.full(GX.shape, '', dtype=object)


def raster_poly(poly):
    poly = np.asarray(poly)
    inside = np.zeros(GX.shape, bool)
    xs, ys = poly[:, 0], poly[:, 1]
    j = len(poly) - 1
    for i in range(len(poly)):
        xi, yi, xj, yj = xs[i], ys[i], xs[j], ys[j]
        if yi != yj:
            cond = ((yi > GY) != (yj > GY)) & (GX < (xj - xi) * (GY - yi) / (yj - yi) + xi)
            inside ^= cond
        j = i
    return inside


def _win(x, y, r):
    i0 = max(0, int((x - r + HX) / RES)); i1 = min(GX.shape[1], int((x + r + HX) / RES) + 2)
    j0 = max(0, int((y - r + HY) / RES)); j1 = min(GX.shape[0], int((y + r + HY) / RES) + 2)
    return slice(j0, j1), slice(i0, i1)


def block_disc(x, y, r):
    sj, si = _win(x, y, r)
    BLOCK[sj, si] |= (GX[sj, si] - x) ** 2 + (GY[sj, si] - y) ** 2 <= r * r


def block_poly(poly, margin=0.0):
    poly = np.asarray(poly)
    if margin > 0:
        c = poly.mean(0)
        poly = c + (poly - c) * 1.0  # keep shape
    m = raster_poly(poly)
    if margin > 0:
        # dilate by margin using shifts
        k = int(math.ceil(margin / RES))
        mm = m.copy()
        for dj in range(-k, k + 1):
            for di in range(-k, k + 1):
                if di * di + dj * dj <= k * k:
                    mm |= np.roll(np.roll(m, dj, 0), di, 1)
        m = mm
    BLOCK[m] = True


def block_line(pts, r):
    for p in pts[::2]:
        block_disc(p[0], p[1], r)


def is_free(x, y, r=0.0, sector=None):
    if abs(x) > HX - 0.2 or abs(y) > HY - 0.2:
        return False
    sj, si = _win(x, y, r)
    m = (GX[sj, si] - x) ** 2 + (GY[sj, si] - y) ** 2 <= r * r
    if m.sum() == 0:
        return False
    if BLOCK[sj, si][m].any():
        return False
    if sector is not None:
        j = int((y + HY) / RES); i = int((x + HX) / RES)
        if SECTOR[j, i] != sector:
            return False
        sec = SECTOR[sj, si][m]
        if (sec != sector).any():
            return False
    return True


def is_free_rect(cx, cy, w, h, rot=0.0, sector=None, n=7):
    c, s = math.cos(rot), math.sin(rot)
    for i in range(n):
        for j in range(n):
            u = (i / (n - 1) - 0.5) * w
            v = (j / (n - 1) - 0.5) * h
            x, y = cx + u * c - v * s, cy + u * s + v * c
            if abs(x) > HX - 0.18 or abs(y) > HY - 0.18:
                return False
            jj = int((y + HY) / RES); ii = int((x + HX) / RES)
            if BLOCK[jj, ii]:
                return False
            if sector is not None and SECTOR[jj, ii] != sector:
                return False
    return True


def find_spot(x, y, r, sector=None, tries=60, spread=0.3):
    if is_free(x, y, r, sector):
        return (x, y)
    for k in range(tries):
        a = random.uniform(0, 2 * math.pi)
        d = spread * (k + 1) / tries
        px, py = x + d * math.cos(a), y + d * math.sin(a)
        if is_free(px, py, r, sector):
            return (px, py)
    return None


# ---------------------------------------------------------------- build steps
RIVERS = {}
STATE = {}


def river_hw(s):
    return 0.085 + 0.035 * min(1.0, s / 3.2)


def build_water_and_land():
    # rivers
    for k, cps in RIVER_CP.items():
        pts = catmull(cps)
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
        hw = np.array([river_hw(v) for v in s])
        RIVERS[k] = (pts, hw)
    # district polygons
    big = [(6.5, 4.5), (-6.5, 4.5), (-6.5, -4.5), (6.5, -4.5)]
    for dname, (ra, rb) in DISTRICTS.items():
        A = RIVERS[ra][0]
        B = RIVERS[rb][0]
        aa = math.atan2(A[-1][1], A[-1][0]) % (2 * math.pi)
        ab = math.atan2(B[-1][1], B[-1][0]) % (2 * math.pi)
        if ab < aa:
            ab += 2 * math.pi
        corners = []
        for cx, cy in big:
            ac = math.atan2(cy, cx) % (2 * math.pi)
            if ac < aa:
                ac += 2 * math.pi
            if aa < ac < ab:
                corners.append((ac, (cx, cy)))
        corners = [p for _, p in sorted(corners)]
        poly = [tuple(p) for p in A] + corners + [tuple(p) for p in B[::-1][:-1]]
        STATE.setdefault('polys', {})[dname] = poly
        SECTOR[raster_poly(poly)] = dname
    gm = {
        'city': mat_noise('M_G_City', '#85878c', '#8f9196', 14),
        'resort': mat_noise('M_G_Resort', '#43365a', '#4b3d63', 14),
        'forest': mat_noise('M_G_Forest', '#4d773b', '#5a8644', 6),
        'steam': mat_noise('M_G_Steam', '#7d6c5b', '#8a7865', 12),
        'cyber': mat_noise('M_G_Cyber', '#16181f', '#1b1e26', 16),
    }
    for d, poly in STATE['polys'].items():
        new_obj('Ground_' + d, ngon_mesh('Ground_' + d, poly, 0.0, gm[d]))
    # water layers
    bank = mat_obj('M_Bank')
    sh = mat_noise('M_WaterShallow', '#69c3cf', '#77cbd6', 9, 0.35)
    dp = mat_noise('M_WaterDeep', '#3597b0', '#3ea2b9', 7, 0.3)
    for k, (pts, hw) in RIVERS.items():
        new_obj('Bank_' + k, ribbon_mesh('Bank_' + k, pts, hw + 0.035, 0.004), color=lin('#e6cf97'), mat=bank)
        new_obj('River_' + k, ribbon_mesh('River_' + k, pts, hw, 0.010, sh))
        new_obj('RiverDeep_' + k, ribbon_mesh('RiverDeep_' + k, pts, hw * 0.5, 0.012, dp))
        block_line(pts, 0.0)
        for p, w in zip(pts[::2], hw[::2]):
            block_disc(p[0], p[1], w + 0.06)
    rx, ry = LAKE_R
    new_obj('LakeBank', ngon_mesh('LakeBank', ellipse(*C, rx + 0.045, ry + 0.045), 0.004), color=lin('#e6cf97'), mat=bank)
    new_obj('Lake', ngon_mesh('Lake', ellipse(*C, rx, ry), 0.010, sh))
    new_obj('LakeDeep', ngon_mesh('LakeDeep', ellipse(C[0] + 0.03, C[1] - 0.02, rx - 0.17, ry - 0.14), 0.012, dp))
    block_poly(ellipse(*C, rx + 0.1, ry + 0.1, 64))
    # base under everything
    new_obj('Base', ngon_mesh('Base', rect(0, 0, W + 1, H + 1), -0.01), color=lin('#e6cf97'), mat=bank)


def build_border():
    m = mat_obj('M_Obj')
    o = rect(0, 0, W + 0.4, H + 0.4)
    i = rect(0, 0, W - 0.26, H - 0.26)
    new_obj('FrameWood', ring_mesh('FrameWood', o, i, 0.0, 0.07, m), color=lin('#5b3a24'))
    i2 = rect(0, 0, W - 0.30, H - 0.30)
    new_obj('FrameGold', ring_mesh('FrameGold', i, i2, 0.0, 0.035, m), color=lin('#d4a940'))
    # corner studs
    for sx in (-1, 1):
        for sy in (-1, 1):
            put('disc', sx * (HX - 0.065), sy * (HY - 0.065), 0.072, 0.035, color='#d4a940')
    BLOCK[(np.abs(GX) > HX - 0.2) | (np.abs(GY) > HY - 0.2)] = True


def build_roads():
    m = mat_obj('M_Obj')
    road_c, edge_c = lin('#d8b47a'), lin('#b88f58')
    roads = []
    ring = np.array(ellipse(*C, RING[0], RING[1], 220))
    STATE['ring'] = ring
    new_obj('RingEdge', ribbon_mesh('RingEdge', ring, 0.058, 0.002, closed=True), color=edge_c, mat=m)
    new_obj('Ring', ribbon_mesh('Ring', ring, 0.045, 0.003, closed=True), color=road_c, mat=m)
    block_line(ring, 0.0)
    for p in ring[::2]:
        block_disc(p[0], p[1], 0.075)

    def ring_pt(deg):
        a = math.radians(deg)
        return (C[0] + RING[0] * math.cos(a), C[1] + RING[1] * math.sin(a))

    paths = [
        # forest
        [ring_pt(162), (-1.45, 0.55), (-1.55, 0.85)],
        [(-2.14, 0.9), (-2.45, 1.15), (-2.76, 1.5)],
        [(-2.45, 1.15), (-2.45, 1.6), (-2.1, 2.0)],
        [(-2.45, 1.15), (-3.0, 0.95), (-3.45, 0.85)],
        # steam (soot cobbles)
        ([ring_pt(88), (0.22, 1.3), (0.04, 1.6)], 'steam'),
        ([(0.22, 1.3), (0.4, 1.45), (0.56, 1.55)], 'steam'),
        # cyber (asphalt + neon centre line)
        ([ring_pt(6), (2.0, 0.22), (2.45, 0.22), (3.26, 0.14)], 'cyber'),
        ([(2.45, 0.22), (2.45, 0.7), (2.45, 1.27), (2.75, 1.3)], 'cyber'),
        ([(2.34, 0.95), (2.45, 0.95)], 'cyber'),
        # resort (pale paving boulevards)
        ([ring_pt(-42), (1.6, -0.95), (1.97, -1.03)], 'resort'),
        ([(1.6, -0.95), (1.4, -1.25), (1.32, -1.56)], 'resort'),
        ([(2.3, -1.26), (2.45, -1.45), (2.84, -1.47)], 'resort'),
    ]
    styles = {'steam': ('#9a8e80', '#5a4f45'), 'cyber': ('#3b3e4a', '#17181e'), 'resort': ('#a796bd', '#5d4b78')}
    paths = [p if isinstance(p, tuple) else (p, None) for p in paths]
    for k, (cps, st) in enumerate(paths):
        pts = catmull(cps, 0.015)
        rc, ec = (lin(c) for c in styles.get(st, ('#d8b47a', '#b88f58')))
        new_obj('PathEdge%d' % k, ribbon_mesh('PathEdge%d' % k, pts, 0.044, 0.0022), color=ec, mat=m)
        new_obj('Path%d' % k, ribbon_mesh('Path%d' % k, pts, 0.033, 0.0032), color=rc, mat=m)
        if st == 'cyber':
            new_obj('PathNeon%d' % k, ribbon_mesh('PathNeon%d' % k, pts, 0.004, 0.0036), color=lin('#29e0ff'), mat=mat_neon())
        for p in pts[::2]:
            block_disc(p[0], p[1], 0.06)
        roads.append(pts)
    STATE['roads'] = roads
    # bridges where the ring crosses each river
    for idx, (k, (pts, hw)) in enumerate(RIVERS.items()):
        f = ((pts[:, 0] - C[0]) / RING[0]) ** 2 + ((pts[:, 1] - C[1]) / RING[1]) ** 2
        i = int(np.argmax(f > 1.0))
        x, y = pts[i]
        a = math.atan2(y - C[1], x - C[0])
        tang = math.atan2(RING[1] * math.cos(a), -RING[0] * math.sin(a))
        _, t = normals(pts)
        rv = math.atan2(t[i][1], t[i][0])
        L = (hw[i] * 2 + 0.17)
        stone = k in ('R2', 'R5')
        iron = k == 'R4'
        deck_c = '#4a4f57' if iron else ('#b9b2a5' if stone else '#8a5a34')
        rail_c = '#b87333' if iron else ('#8f877a' if stone else '#5e3b22')
        # deck runs along the road
        put('cube', x, y, 0.0, L, 0.10, 0.045, rot=tang, color=deck_c, name='Bridge_' + k)
        for side in (-1, 1):
            ox, oy = -math.sin(tang) * 0.055 * side, math.cos(tang) * 0.055 * side
            put('cube', x + ox, y + oy, 0.0, L, 0.018, 0.075, rot=tang, color=rail_c, name='Rail')
            if iron:  # riveted truss uprights
                for q in range(-3, 4):
                    d = q * L / 7.0
                    put('cube', x + ox + math.cos(tang) * d, y + oy + math.sin(tang) * d, 0.075, 0.012, 0.024, 0.02, rot=tang, color='#8a5426', name='Truss')
        if not stone and not iron:
            for q in range(-3, 4):
                d = q * L / 7.5
                put('cube', x + math.cos(tang) * d, y + math.sin(tang) * d, 0.045, 0.006, 0.09, 0.002, rot=tang, color='#6e4528', name='Plank')
        block_disc(x, y, 0.2)


def text_obj(body, x, y, z, size, color, name='Text', extrude=0.004):
    cu = bpy.data.curves.new(name, 'FONT')
    cu.body = body
    cu.font = bpy.data.fonts.load(FONT, check_existing=True)
    cu.align_x = 'CENTER'
    cu.align_y = 'CENTER'
    cu.size = size
    cu.extrude = extrude
    cu.materials.append(mat_obj())
    o = bpy.data.objects.new(name, cu)
    o.location = (x, y, z)
    o.color = lin(color)
    COLL.objects.link(o)
    return o


LABEL_LIFT = 1.2   # district labels float above every building, tree and smoke puff (top-down camera)


def no_shadow(o):
    for attr in ('visible_shadow', 'cast_shadow'):
        if hasattr(o, attr):
            setattr(o, attr, False)
    return o


def plaque(x, y, w, h, z=0.03, face='#f6ecd2', edge='#6b4a2b', lift=0.0):
    m = mat_obj()
    for nm, ww, hh, zz, col in (('PlaqueEdge', w + 0.035, h + 0.035, z, edge), ('PlaqueFace', w, h, z + 0.006, face)):
        me = ngon_mesh(nm, rounded_rect(ww, hh, min(ww, hh) * 0.3), 0.0, m, height=zz)
        o = new_obj(nm, me, (x, y, lift), color=lin(col))
        if lift:
            no_shadow(o)


def rounded_rect(w, h, r, seg=6):
    pts = []
    for cx, cy, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for k in range(seg + 1):
            a = math.radians(a0 + 90 * k / seg)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def build_labels():
    for d, (txt, (x, y)) in LABELS.items():
        size = 0.15
        w = 0.085 * len(txt) + 0.18
        plaque(x, y, w, 0.24, lift=LABEL_LIFT)
        no_shadow(text_obj(txt, x, y - 0.005, LABEL_LIFT + 0.045, size, '#4a3220', 'Label_' + d))
        block_poly(rect(x, y, w + 0.08, 0.32))


def build_slots():
    hz = mat_hazard()
    m = mat_obj()
    out = []
    for d, lst in SLOTS.items():
        for n, (x, y) in enumerate(lst, 1):
            s = SLOT
            new_obj('SlotPad_%s_%d' % (d, n), ngon_mesh('SlotPad', rect(0, 0, s - 0.03, s - 0.03), 0, m, 0.014), (x, y, 0), color=lin('#e9dbb2'))
            # subtle survey grid on the pad
            for g in (-1, 0, 1):
                put('cube', x + g * s / 4, y, 0.014, 0.004, s - 0.08, 0.001, color='#d7c595')
                put('cube', x, y + g * s / 4, 0.014, s - 0.08, 0.004, 0.001, color='#d7c595')
            new_obj('SlotFrame_%s_%d' % (d, n), ring_mesh('SlotFrame', rect(0, 0, s, s), rect(0, 0, s - 0.06, s - 0.06), 0, 0.022, hz), (x, y, 0))
            # number badge (top-left) and small crane (bottom-right corner)
            bx, by = x - s / 2 + 0.085, y + s / 2 - 0.085
            put('disc', bx, by, 0.03, 0.068, color='#ffffff')
            put('cyl', bx, by, 0.0, 0.058, sz=0.034, color=ACCENT[d])
            text_obj(str(n), bx, by - 0.003, 0.036, 0.085, '#ffffff', 'SlotNum')
            crane(x + s / 2 - 0.08, y - s / 2 + 0.08, rot=math.radians(135 + random.uniform(-20, 20)))
            # cones
            for cx, cy in ((x - s / 2 + 0.07, y - s / 2 + 0.06), (x + s / 2 - 0.06, y + s / 2 - 0.07)):
                put('cone', cx, cy, 0.0, 0.018, sz=0.04, color='#f07a1a')
            block_poly(rect(x, y, s + 0.1, s + 0.1))
            out.append({'district': d, 'index': n, 'x': x, 'y': y,
                        's': (x + HX) / W, 't': (HY - y) / H, 'size_s': s / W, 'size_t': s / H})
    STATE['slots'] = out


def crane(x, y, rot):
    put('cube', x, y, 0.0, 0.035, 0.035, 0.22, color='#e8a317', name='CraneMast')
    L = 0.34
    put('cube', x + math.cos(rot) * L * 0.35, y + math.sin(rot) * L * 0.35, 0.22, L, 0.022, 0.018, rot=rot, color='#f0b323', name='CraneJib')
    put('cube', x - math.cos(rot) * 0.07, y - math.sin(rot) * 0.07, 0.21, 0.06, 0.04, 0.03, rot=rot, color='#6d6d6d', name='CraneWeight')
    hx, hy = x + math.cos(rot) * L * 0.62, y + math.sin(rot) * L * 0.62
    put('cube', hx, hy, 0.02, 0.003, 0.003, 0.2, color='#333333', name='CraneCable')
    put('cube', hx, hy, 0.015, 0.05, 0.05, 0.02, rot=rot, color='#a0703f', name='CraneLoad')


# ---------------------------------------------------------------- districts
def tree_round(x, y, r, color, z=0.0):
    put('sphere', x, y, z + r * 0.9, r, sz=r * 0.85, rot=random.uniform(0, 6.3), color=jitter(color), name='TreeR')


def tree_pine(x, y, r, color):
    rot = random.uniform(0, 6.3)
    c = jitter(color)
    put('cone', x, y, 0.0, r, sz=r * 2.4, rot=rot, color=c, name='TreeP')
    put('cone', x, y, r * 1.1, r * 0.72, sz=r * 1.9, rot=rot + 0.3, color=tuple(v * 1.12 for v in c[:3]) + (1,), name='TreeP2')


def scatter(sector, n, rmin, rmax, fn, tries=None, spacing=1.0):
    placed = 0
    tries = tries or n * 25
    for _ in range(tries):
        if placed >= n:
            break
        x, y = random.uniform(-HX, HX), random.uniform(-HY, HY)
        r = random.uniform(rmin, rmax)
        if is_free(x, y, r * spacing, sector):
            fn(x, y, r)
            block_disc(x, y, r * spacing)
            placed += 1
    return placed


def build_city():
    rc = ['#c96a4b', '#7d8a96', '#b9b1a3', '#4f7f86', '#e2d6bb', '#9b4f3e', '#6c7a5c', '#d49a5a']
    step, cell = 0.38, 0.3
    xs = [-3.94 + 0.03 + cell / 2 + step * k for k in range(11)]
    ys = [-2.44 + 0.03 + cell / 2 + step * k for k in range(7)]
    parks = {(4, 2), (8, 1), (1, 4)}
    for ix, cx in enumerate(xs):
        for iy, cy in enumerate(ys):
            if not is_free_rect(cx, cy, cell + 0.05, cell + 0.05, 0, 'city'):
                for ox in (-1, 1):
                    for oy in (-1, 1):
                        sx, sy = cx + ox * step / 4, cy + oy * step / 4
                        if is_free_rect(sx, sy, cell / 2 + 0.03, cell / 2 + 0.03, 0, 'city'):
                            put('cube', sx, sy, 0.0, cell / 2, cell / 2, 0.012, color='#d6d0c4', name='Sidewalk')
                            if random.random() < 0.45:
                                tree_round(sx, sy, 0.04, '#4f9a3e', 0.012)
                            else:
                                hgt = random.uniform(0.05, 0.12)
                                col = jitter(random.choice(rc), 0.06)
                                put('cube', sx, sy, 0.012, cell / 2 - 0.03, cell / 2 - 0.03, hgt, color=col, name='Bldg')
                                put('cube', sx, sy, 0.012 + hgt, cell / 2 - 0.05, cell / 2 - 0.05, 0.005, color=tuple(c * 0.82 for c in col[:3]) + (1,), name='Roof')
                            block_poly(rect(sx, sy, cell / 2 + 0.02, cell / 2 + 0.02))
                continue
            put('cube', cx, cy, 0.0, cell, cell, 0.012, color='#d6d0c4', name='Sidewalk')
            BLOCK_rect = rect(cx, cy, cell + 0.02, cell + 0.02)
            if (ix, iy) in parks:
                put('cube', cx, cy, 0.012, cell - 0.05, cell - 0.05, 0.004, color='#6aa84f', name='Park')
                put('disc', cx, cy, 0.017, 0.05, color='#cfc8b8')
                put('disc', cx, cy, 0.02, 0.036, color='#5bbad0')
                for a in range(8):
                    an = a * math.pi / 4 + 0.39
                    tree_round(cx + math.cos(an) * 0.1, cy + math.sin(an) * 0.1, 0.032, '#4f9a3e', 0.012)
                block_poly(BLOCK_rect)
                continue
            mode = random.choice(['one', 'two', 'two', 'four', 'four', 'three'])
            lots = []
            inner = cell - 0.05
            if mode == 'one':
                lots = [(cx, cy, inner, inner)]
            elif mode == 'two':
                if random.random() < 0.5:
                    lots = [(cx - inner / 4, cy, inner / 2 - 0.02, inner), (cx + inner / 4, cy, inner / 2 - 0.02, inner)]
                else:
                    lots = [(cx, cy - inner / 4, inner, inner / 2 - 0.02), (cx, cy + inner / 4, inner, inner / 2 - 0.02)]
            elif mode == 'three':
                lots = [(cx - inner / 4, cy, inner / 2 - 0.02, inner),
                        (cx + inner / 4, cy - inner / 4, inner / 2 - 0.02, inner / 2 - 0.02),
                        (cx + inner / 4, cy + inner / 4, inner / 2 - 0.02, inner / 2 - 0.02)]
            else:
                for ox in (-1, 1):
                    for oy in (-1, 1):
                        lots.append((cx + ox * inner / 4, cy + oy * inner / 4, inner / 2 - 0.02, inner / 2 - 0.02))
            centre = math.hypot(cx + 1.9, cy + 1.3)
            for lx, ly, lw, lh in lots:
                hgt = random.uniform(0.06, 0.16) + max(0, 0.22 - centre * 0.12) * random.random()
                col = jitter(random.choice(rc), 0.06)
                put('cube', lx, ly, 0.012, lw, lh, hgt, color=col, name='Bldg')
                # parapet / roof detail
                put('cube', lx, ly, 0.012 + hgt, lw - 0.03, lh - 0.03, 0.006, color=tuple(c * 0.82 for c in col[:3]) + (1,), name='Roof')
                if random.random() < 0.6:
                    put('cube', lx + random.uniform(-lw, lw) * 0.2, ly + random.uniform(-lh, lh) * 0.2, 0.018 + hgt,
                        0.035, 0.03, 0.02, color='#c9c9c9', name='AC')
            block_poly(BLOCK_rect)
    # street lane markings
    for cy in ys[:-1]:
        y = cy + step / 2
        for k in range(80):
            x = -3.95 + k * 0.1
            if is_free(x, y, 0.03, 'city'):
                put('cube', x, y, 0.0, 0.045, 0.006, 0.0015, color='#e8e3d6', name='Lane')
    for cx in xs[:-1]:
        x = cx + step / 2
        for k in range(50):
            y = -2.45 + k * 0.1
            if is_free(x, y, 0.03, 'city'):
                put('cube', x, y, 0.0, 0.006, 0.045, 0.0015, color='#e8e3d6', name='Lane')
    # trees along the river bank
    scatter('city', 14, 0.035, 0.045, lambda x, y, r: tree_round(x, y, r, '#4f9a3e'), tries=3000)


# ---------------------------------------------------------------- shared district helpers
def place(sector, x, y, r, fn, spread=0.3):
    p = find_spot(x, y, r, sector, spread=spread)
    if p is None:
        return None
    fn(p[0], p[1])
    block_disc(p[0], p[1], r)
    return p


def shade(col, k):
    c = col if isinstance(col, tuple) else lin(col)
    return (c[0] * k, c[1] * k, c[2] * k, 1.0)


# ---------------------------------------------------------------- Mirage City (carnival boulevard city, neon extravaganza)
RESORT = (2.3, -1.03)
FACADES = ['#2f8f83', '#e58fb0', '#f2e3c6', '#4f7fbf', '#c94f6d', '#8fd1c2', '#f0c75e', '#9b6fc4']
MANSARD = ['#3fa79a', '#d0608a', '#8a62c4', '#d9a441', '#c8443a', '#4f86c9', '#e88a4a']
GOLD = '#e0b43a'
NEONS = ['#ff4fb8', '#29e0ff', '#ffe14d', '#b06bff', '#4dff9a', '#ff7a3d']
BULB = '#ffd35a'


def bulb_line(p0, p1, z0, z1, n, col=BULB, r=0.0068, sag=0.0):
    for k in range(n + 1):
        t = k / n
        c = col if isinstance(col, str) else col[k % len(col)]
        put('sphere', p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t, z0 + (z1 - z0) * t - sag * 4 * t * (1 - t), r,
            color=c, name='Bulb', neon=True)


def neon_sign(x, y, z, w, d, rot, col=None):
    col = col or random.choice(NEONS)
    put('cube', x, y, z, w, d, 0.004, rot=rot, color='#1b1424', name='SignBack')
    fr = ring_mesh('SignFrame', rect(0, 0, w - 0.005, d - 0.005), rect(0, 0, w - 0.011, d - 0.011), 0, 0.002, mat_neon())
    new_obj('SignFrame', fr, (x, y, z + 0.004), rot, color=lin(col))
    put('cube', x, y, z + 0.004, (w - 0.02) * 0.75, max(0.004, (d - 0.02) * 0.45), 0.002, rot=rot, color=random.choice(NEONS), name='SignText', neon=True)


def lamp(x, y):
    put('cyl', x, y, 0.0, 0.0025, sz=0.032, color='#2b2b2e', name='LampPost')
    put('sphere', x, y, 0.034, 0.0085, color=BULB, name='LampGlow', neon=True)


def palace(x, y, w, d, h, rot=0.0, landmark=False, small=False):
    col = jitter(random.choice(FACADES), 0.04)
    roof = random.choice(MANSARD)
    c, s = math.cos(rot), math.sin(rot)
    put('cube', x, y, 0.0, w, d, h, rot=rot, color=col, name='Palace')
    put('cube', x, y, h - 0.004, w + 0.006, d + 0.006, 0.006, rot=rot, color=shade(col, 0.75), name='Cornice')
    rh = 0.05 if small else 0.07
    put('hip', x, y, h, w - 0.004, d - 0.004, rh, rot=rot, color=roof, name='Mansard')
    put('cube', x, y, h + rh - 0.003, (w - 0.004) * 0.56, 0.004, 0.004, rot=rot, color=GOLD, name='RoofCrest')
    fx, fy = -s * (d / 2), c * (d / 2)   # front edge offset (local +y)
    if not small:
        for side in (-1, 1):   # corner turrets with copper-green caps
            tx, ty = x + c * (w / 2) * side - fx, y + s * (w / 2) * side - fy
            put('cyl', tx, ty, 0.0, 0.017, sz=h + 0.025, color=shade(col, 0.9), name='Turret')
            put('cone', tx, ty, h + 0.025, 0.021, sz=0.05, color=random.choice(['#4f9e8a', GOLD]), name='TurretCap')
    # marquee bulbs along the front cornice + a neon sign on the front roof slope
    if not small or random.random() < 0.5:
        n = max(3, int(w / 0.014))
        bulb_line((x + fx - c * w * 0.45, y + fy - s * w * 0.45), (x + fx + c * w * 0.45, y + fy + s * w * 0.45), h + 0.003, h + 0.003, n,
                  col=random.choice([BULB, [BULB, '#ff4fb8'], [BULB, '#29e0ff']]), r=0.0058)
    if not small or random.random() < 0.45:
        sw = w * random.uniform(0.5, 0.75)
        neon_sign(x + fx * 0.55, y + fy * 0.55, h + 0.03, sw, 0.036 if not small else 0.026, rot)
    if landmark:   # grand theatre-casino: copper dome, gold lantern, ring of lights
        put('cyl', x, y, h + rh * 0.4, w * 0.24, sz=0.04, color='#f2e3c6', name='DomeDrum')
        put('dome', x, y, h + rh * 0.4 + 0.04, w * 0.24, sz=w * 0.26, color='#4f9e8a', name='CopperDome')
        for k in range(8):
            a = k * math.pi / 4
            put('cube', x, y, h + rh * 0.4 + 0.04, w * 0.5, 0.004, w * 0.24, rot=a, color=GOLD, name='DomeRib')
        top = h + rh * 0.4 + 0.04 + w * 0.26
        put('cyl', x, y, top - 0.004, 0.012, sz=0.03, color=GOLD, name='Lantern')
        put('cone', x, y, top + 0.026, 0.012, sz=0.06, color=GOLD, name='Spire')
        for k in range(24):
            a = k * 2 * math.pi / 24
            put('sphere', x + math.cos(a) * w * 0.26, y + math.sin(a) * w * 0.26, h + rh * 0.4 + 0.042, 0.0045,
                color=[BULB, '#ff4fb8'][k % 2], name='Bulb', neon=True)


def fan_mesh(name, apex_h, base_z, r, i0, n, step):
    verts, faces = [(0, 0, apex_h)], []
    for i in range(i0, n, step):
        a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        verts += [(r * math.cos(a0), r * math.sin(a0), base_z), (r * math.cos(a1), r * math.sin(a1), base_z)]
        faces.append((0, len(verts) - 2, len(verts) - 1))
    return mesh_from(name, verts, faces, mat=mat_obj())


def big_top(x, y, r, h, cols=('#2f8f83', '#f6efe0', '#d8342c'), n=18, lights=0):
    wall = h * 0.35
    put('cyl', x, y, 0.0, r, sz=wall, color='#f6efe0', name='TentWall')
    for i0, col in enumerate(cols):
        new_obj('TentRoof', fan_mesh('TentRoof', h, wall, r * 1.05, i0, n, len(cols)), (x, y, 0), color=lin(col))
    put('cone', x, y, h - 0.01, 0.02, sz=0.04, color=GOLD, name='TentCrown')
    put('cube', x + 0.015, y, h + 0.03, 0.03, 0.003, 0.015, color='#ff4fb8', name='Pennant')
    for k in range(lights):   # light strings fanning out from the peak
        a = k * 2 * math.pi / lights + 0.13
        end = (x + math.cos(a) * r * 2.1, y + math.sin(a) * r * 2.1)
        bulb_line((x, y), end, h + 0.01, 0.03, 14, col=[BULB, '#ff4fb8', '#29e0ff'], r=0.0062, sag=0.015)
        lamp(*end)


def ferris_wheel(x, y, R):
    put('cube', x, y, 0.0, 0.1, 0.04, 0.004, color='#5d4b78', name='WheelPad')
    for side in (-1, 1):
        put('cube', x + side * 0.03, y, 0.0, 0.012, 0.012, 0.13, color='#9aa0aa', name='WheelLeg')
    z = 0.13
    new_obj('WheelRim', ring_mesh('WheelRim', ellipse(0, 0, R, R, 48), ellipse(0, 0, R - 0.008, R - 0.008, 48), 0, 0.006, mat_neon()), (x, y, z), color=lin('#ff4fb8'))
    new_obj('WheelRim2', ring_mesh('WheelRim2', ellipse(0, 0, R * 0.55, R * 0.55, 40), ellipse(0, 0, R * 0.55 - 0.005, R * 0.55 - 0.005, 40), 0, 0.005, mat_neon()), (x, y, z), color=lin('#29e0ff'))
    for k in range(6):
        put('cube', x, y, z + 0.002, R * 2, 0.004, 0.003, rot=k * math.pi / 6, color='#ffe14d', name='WheelSpoke', neon=True)
    for k in range(12):
        a = k * math.pi / 6
        put('cube', x + math.cos(a) * R, y + math.sin(a) * R, z - 0.008, 0.026, 0.026, 0.02, rot=a,
            color=['#d8342c', '#2f8f83', '#9b6fc4', GOLD][k % 4], name='Gondola')
    put('cyl', x, y, z, 0.014, sz=0.01, color=GOLD, name='WheelHub')
    block_disc(x, y, R + 0.05)


def firework(x, y, z, r, col):
    put('sphere', x, y, z, 0.01, color='#ffffff', name='Spark', neon=True)
    for k in range(18):
        a = k * 2 * math.pi / 18
        for q in range(1, 5):
            put('sphere', x + math.cos(a) * r * q / 4, y + math.sin(a) * r * q / 4, z - 0.012 * q * q, 0.0075 * (1.25 - q * 0.18),
                color=col if q < 4 else '#ffffff', name='Spark', neon=True)


def entrance_arch(pts, i):
    nrm, t = normals(pts)
    x, y = pts[i]
    ta = math.atan2(t[i][1], t[i][0])
    na = ta + math.pi / 2
    for side in (-1, 1):
        px, py = x + nrm[i][0] * 0.07 * side, y + nrm[i][1] * 0.07 * side
        put('cyl', px, py, 0.0, 0.018, sz=0.13, color='#2f8f83', name='ArchPillar')
        put('cyl', px, py, 0.05, 0.021, sz=0.008, color=GOLD, name='ArchBand')
        put('sphere_s', px, py, 0.14, 0.02, color=GOLD, name='ArchOrb')
    put('cube', x, y, 0.115, 0.17, 0.03, 0.02, rot=na, color='#7a2f4f', name='ArchBeam')
    neon_sign(x, y, 0.135, 0.15, 0.022, na, col='#ff4fb8')
    for side in (-1, 1):
        ox, oy = t[i][0] * 0.017 * side, t[i][1] * 0.017 * side
        bulb_line((x - nrm[i][0] * 0.085 + ox, y - nrm[i][1] * 0.085 + oy), (x + nrm[i][0] * 0.085 + ox, y + nrm[i][1] * 0.085 + oy),
                  0.136, 0.136, 12, col=[BULB, '#29e0ff'], r=0.0045)


def build_resort():
    hx, hy = RESORT
    m = mat_obj()
    # grand plaza: lavender paving rings + golden fountain with glowing water
    rx, ry = 0.34, 0.22
    for k, f in enumerate((1.0, 0.84, 0.68, 0.5)):
        col = '#cbb9da' if k % 2 == 0 else '#a58ab8'
        new_obj('Plaza%d' % k, ngon_mesh('Plaza', ellipse(0, 0, rx * f, ry * f, 96), 0.001 + k * 0.0006, m), (hx, hy, 0), color=lin(col))
    put('cyl', hx, hy, 0.0, 0.085, sz=0.018, color='#e6d2ae', name='FountainBasin')
    put('disc', hx, hy, 0.019, 0.075, color='#29e0ff', name='FountainWater', neon=True)
    put('cyl', hx, hy, 0.0, 0.035, sz=0.045, color=GOLD, name='FountainTier')
    put('disc', hx, hy, 0.046, 0.03, color='#ff4fb8', name='FountainWater2', neon=True)
    put('cyl', hx, hy, 0.0, 0.012, sz=0.08, color=GOLD, name='FountainTier')
    put('sphere_s', hx, hy, 0.085, 0.014, color=GOLD, name='FountainOrb')
    for k in range(36):   # ring of bulbs on the plaza edge
        a = k * 2 * math.pi / 36
        put('sphere', hx + math.cos(a) * rx * 0.97, hy + math.sin(a) * ry * 0.97, 0.004, 0.007, color=[BULB, '#ff4fb8', '#29e0ff'][k % 3], name='Bulb', neon=True)
    for k in range(8):   # lamp posts with light strings to the fountain orb
        a = k * math.pi / 4 + math.pi / 8
        ex, ey = hx + math.cos(a) * rx * 0.86, hy + math.sin(a) * ry * 0.86
        lamp(ex, ey)
        bulb_line((hx, hy), (ex, ey), 0.085, 0.034, 9, col=[BULB, '#ff4fb8'], r=0.006, sag=0.01)
    block_poly(ellipse(hx, hy, rx + 0.02, ry + 0.02, 64))
    # entrance arch where the grand boulevard leaves the ring road
    blvd = STATE['roads'][-3]
    entrance_arch(blvd, int(len(blvd) * 0.3))
    # Belle-Epoque palaces packed around the plaza (biggest first, landmark theatre nearest)
    cands = [(1.25 + i * 0.07, -2.4 + j * 0.07) for i in range(40) for j in range(27)]
    cands.sort(key=lambda q: math.hypot((q[0] - hx) / 1.3, q[1] - hy))
    placed = 0
    for w, d in ((0.24, 0.17), (0.17, 0.13), (0.12, 0.1)):
        for cx, cy in cands:
            dist = math.hypot((cx - hx) / 1.3, cy - hy)
            if dist > 0.78 or placed >= 18:
                break
            if is_free_rect(cx, cy, w + 0.04, d + 0.04, 0, 'resort'):
                palace(cx, cy, w, d, max(0.08, 0.2 - dist * 0.12) + random.uniform(0, 0.04), rot=0.0 if cy > hy else math.pi, landmark=placed == 0)
                block_poly(rect(cx, cy, w + 0.05, d + 0.05))
                placed += 1
    # carnival ground: striped big top with light strings, smaller tents around
    bt = find_spot(3.4, -0.92, 0.22, 'resort', spread=0.25)
    if bt:
        put('disc', bt[0], bt[1], 0.001, 0.25, color='#5d4b78')
        block_disc(bt[0], bt[1], 0.26)
        for k, (ox, oy) in enumerate(((-0.27, -0.13), (0.28, -0.11), (0.3, 0.1))):
            p = find_spot(bt[0] + ox, bt[1] + oy, 0.06, 'resort', spread=0.1)
            if p:
                big_top(p[0], p[1], 0.05, 0.07, cols=(['#9b6fc4', '#2f8f83', '#e58fb0'][k], '#f6efe0'), n=10)
                block_disc(p[0], p[1], 0.065)
        big_top(bt[0], bt[1], 0.16, 0.2, lights=14)
    p = find_spot(3.7, -2.0, 0.2, 'resort', spread=0.3)
    if p:
        ferris_wheel(p[0], p[1], 0.15)
    # townhouse quarters around little lamp-lit squares
    for cx0, cy0 in ((0.72, -2.15), (2.2, -1.85), (3.72, -1.42), (1.85, -2.25), (0.85, -1.45), (1.2, -0.95)):
        c0 = find_spot(cx0, cy0, 0.05, 'resort', spread=0.2)
        if not c0:
            continue
        put('disc', c0[0], c0[1], 0.001, 0.045, color='#a58ab8')
        lamp(*c0)
        block_disc(c0[0], c0[1], 0.05)
        for _ in range(45):
            a, dd = random.uniform(0, 6.3), random.uniform(0.08, 0.21)
            px, py = c0[0] + math.cos(a) * dd, c0[1] + math.sin(a) * dd
            if is_free(px, py, 0.055, 'resort'):
                palace(px, py, random.uniform(0.075, 0.1), random.uniform(0.06, 0.075), random.uniform(0.05, 0.09), rot=a - math.pi / 2, small=True)
                block_disc(px, py, 0.056)
    # street lamps along the boulevards
    for pts in STATE['roads'][-3:]:
        nrm, _ = normals(pts)
        for i in range(3, len(pts) - 2, 4):
            for side in (-1, 1):
                px, py = pts[i] + nrm[i] * 0.045 * side
                if is_free(px, py, 0.008, 'resort'):
                    lamp(px, py)
    scatter('resort', 22, 0.028, 0.038, lambda x, y, r: tree_round(x, y, r, random.choice(['#3f8a6a', '#2f7a5a', '#4a9a74'])), tries=3000, spacing=1.3)
    scatter('resort', 60, 0.005, 0.007, lambda x, y, r: lamp(x, y), tries=3000, spacing=6.0)
    # fireworks over the edges of town
    for (fx, fy), col in (((3.85, -0.78), '#ff4fb8'), ((0.62, -1.05), '#29e0ff'), ((1.8, -2.22), '#ffe14d')):
        firework(fx, fy, 0.75, 0.11, col)


# ---------------------------------------------------------------- The Foundry (steampunk industrial)
BRICK = ['#93503a', '#8a4632', '#9c5b3f', '#7f4430']
SMOKE = ['#6f6b66', '#85817b', '#9c9891', '#b3afa8', '#c9c5bd', '#dad6cf']


def smokestack(x, y, h, r=0.022, col='#7a3b2a', z=0.0):
    put('cyl', x, y, z, r, sz=h, color=col, name='Stack')
    for q in range(int(h / 0.06)):
        put('cyl', x, y, z + 0.03 + q * 0.06, r * 1.08, sz=0.006, color=shade(col, 0.75), name='StackBand')
    put('cyl', x, y, z + h, r * 1.3, sz=0.012, color='#3a302a', name='StackCap')
    for k in range(4):   # smoke drifting with the wind
        s = r * (0.9 + k * 0.32)
        put('sphere_s', x + 0.015 + k * 0.035, y + 0.01 * k, z + h + 0.02 + k * 0.015, s, sz=s * 0.6, color=SMOKE[k], name='Smoke')


def factory(x, y, w, d, rot, h=0.08):
    col = jitter(random.choice(BRICK), 0.05)
    put('cube', x, y, 0.0, w, d, h, rot=rot, color=col, name='Factory')
    c, s = math.cos(rot), math.sin(rot)
    n = max(2, int(w / 0.07))
    for i in range(n):   # saw-tooth roof with glazed strips
        u = (i + 0.5) / n * w - w / 2
        put('gable', x + c * u, y + s * u, h, d * 0.96, w / n, 0.045, rot=rot + math.pi / 2, color='#4a4440', name='SawRoof')
        put('cube', x + c * (u + w / n * 0.22), y + s * (u + w / n * 0.22), h + 0.012, 0.006, d * 0.9, 0.02, rot=rot, color='#a9cbd3', name='Skylight')
    smokestack(x - c * w * 0.38 + s * d * 0.55, y - s * w * 0.38 - c * d * 0.55, random.uniform(0.22, 0.3))


def gasometer(x, y, r):
    for k in range(6):
        a = k * math.pi / 3
        put('cube', x + math.cos(a) * (r + 0.008), y + math.sin(a) * (r + 0.008), 0.0, 0.01, 0.01, 0.15, color='#3d3a36', name='GasFrame')
    put('cyl', x, y, 0.0, r, sz=0.11, color='#b87333', name='Gasometer')
    for zz in (0.035, 0.075):
        put('cyl', x, y, zz, r * 1.03, sz=0.008, color='#7e4a22', name='GasBand')
    put('dome', x, y, 0.11, r, sz=r * 0.35, color='#c98a4a', name='GasDome')
    put('cyl', x, y, 0.11 + r * 0.35, 0.008, sz=0.012, color='#3d3a36')


def gear(x, y, r, z=0.0, col='#c9a54a'):
    put('cyl', x, y, z, r, sz=0.012, color=col, name='Gear')
    n = max(8, int(2 * math.pi * r / 0.03))
    for i in range(n):
        a = i * 2 * math.pi / n
        put('cube', x + math.cos(a) * (r + 0.007), y + math.sin(a) * (r + 0.007), z, 0.016, 0.014, 0.012, rot=a, color=col, name='Tooth')
    put('cyl', x, y, z + 0.0005, r * 0.66, sz=0.0125, color=shade(col, 0.55), name='GearRecess')
    for k in range(3):
        put('cube', x, y, z, r * 1.3, 0.012, 0.0135, rot=k * math.pi / 3, color=col, name='Spoke')
    put('cyl', x, y, z, r * 0.2, sz=0.016, color=shade(col, 0.8), name='Hub')


def airship(x, y, z, rot):
    c, s = math.cos(rot), math.sin(rot)
    put('sphere_s', x, y, z, 0.26, sy=0.085, sz=0.075, rot=rot, color='#d8c7a0', name='Airship')
    for u in (-0.12, 0.0, 0.12):   # hull straps
        put('cube', x + c * u, y + s * u, z - 0.08, 0.006, 0.17 * (1 - abs(u) * 2.2), 0.155, rot=rot, color='#8a6a45', name='Strap')
    tx, ty = x - c * 0.23, y - s * 0.23
    put('cube', tx, ty, z - 0.003, 0.07, 0.2, 0.006, rot=rot, color='#8f3b2a', name='Fin')
    put('cube', tx, ty, z - 0.05, 0.07, 0.006, 0.12, rot=rot, color='#8f3b2a', name='Fin')
    put('cube', x, y, z - 0.11, 0.11, 0.035, 0.03, rot=rot, color='#6b4a2b', name='Gondola')
    put('cube', x - c * 0.3, y - s * 0.3, z - 0.02, 0.006, 0.06, 0.006, rot=rot, color='#3d3a36', name='Prop')


def rail_line(cps):
    pts = catmull(cps, 0.01)
    m = mat_obj()
    new_obj('RailBed', ribbon_mesh('RailBed', pts, 0.022, 0.002), color=lin('#6e655a'), mat=m)
    nrm, t = normals(pts)
    for k in range(0, len(pts), 3):
        put('cube', pts[k][0], pts[k][1], 0.002, 0.007, 0.04, 0.003, rot=math.atan2(t[k][1], t[k][0]), color='#5a3d28', name='Sleeper')
    for side in (-1, 1):
        rp = pts + nrm * 0.011 * side
        new_obj('Rail', ribbon_mesh('Rail', rp, 0.0025, 0.0055), color=lin('#2f2f33'), mat=m)
    for p in pts[::2]:
        block_disc(p[0], p[1], 0.035)
    return pts, t


def locomotive(pts, t, i):
    x, y = pts[i]
    a = math.atan2(t[i][1], t[i][0])
    c, s = math.cos(a), math.sin(a)
    put('sphere_s', x, y, 0.03, 0.05, sy=0.02, sz=0.02, rot=a, color='#2b2b2e', name='Boiler')
    put('cube', x - c * 0.045, y - s * 0.045, 0.006, 0.035, 0.036, 0.05, rot=a, color='#7e2f24', name='Cab')
    put('cyl', x + c * 0.03, y + s * 0.03, 0.04, 0.008, sz=0.03, color='#b87333', name='LocoStack')
    for k in range(6):
        sm = 0.012 + k * 0.006
        put('sphere_s', x + c * 0.03 + 0.012 * k, y + s * 0.03 + 0.03 * k, 0.08 + k * 0.012, sm, sz=sm * 0.6, color=SMOKE[k], name='Smoke')
    for q in (1, 2):
        j = max(0, i - q * 9)
        bx, by = pts[j]
        ba = math.atan2(t[j][1], t[j][0])
        put('cube', bx, by, 0.006, 0.07, 0.034, 0.03, rot=ba, color='#4a3a2c', name='Wagon')
        put('cube', bx, by, 0.036, 0.06, 0.026, 0.008, rot=ba, color='#1f1f22', name='Coal')


def build_steam():
    # rail siding up the western strip with a little steam train
    pts, t = rail_line([(0.05, 1.2), (-0.35, 1.22), (-0.66, 1.42), (-0.74, 1.85), (-0.7, 2.42)])
    locomotive(pts, t, int(len(pts) * 0.55))
    # gas holders in the band between the lake and the ring road
    for gx, gy in ((-0.2, 0.8), (0.12, 0.79), (0.44, 0.78)):
        place('steam', gx, gy, 0.1, lambda x, y: gasometer(x, y, 0.07), spread=0.15)
    # factory halls: biggest that fits near each anchor
    for fx, fy in ((1.3, 2.25), (0.95, 2.3), (-0.6, 2.35), (-0.95, 2.35), (0.3, 1.95), (0.3, 1.72)):
        for fw, fd in ((0.46, 0.2), (0.34, 0.16), (0.24, 0.14), (0.16, 0.12)):
            p = None
            for _ in range(30):
                px, py = fx + random.uniform(-0.08, 0.08), fy + random.uniform(-0.08, 0.08)
                if is_free_rect(px, py, fw + 0.04, fd + 0.04, 0, 'steam'):
                    p = (px, py)
                    break
            if p:
                factory(p[0], p[1], fw, fd, 0.0, h=random.uniform(0.06, 0.09))
                block_poly(rect(p[0], p[1], fw + 0.05, fd + 0.05))
                break
    # cog sculptures + yard clutter
    scatter('steam', 6, 0.04, 0.07, lambda x, y, r: gear(x, y, r, col=random.choice(['#c9a54a', '#b87333'])), tries=3000, spacing=1.35)
    scatter('steam', 4, 0.02, 0.026, lambda x, y, r: smokestack(x, y, random.uniform(0.14, 0.2), r, '#6e3426'), tries=3000, spacing=2.2)

    def barrels(x, y, r):
        for k in range(random.randint(3, 6)):
            put('cyl', x + random.uniform(-r, r) * 0.6, y + random.uniform(-r, r) * 0.6, 0.0, 0.011, sz=0.02,
                color=random.choice(['#5a3d28', '#3f5f7a', '#7e2f24']), name='Barrel')
    scatter('steam', 18, 0.035, 0.045, barrels, tries=3000, spacing=1.1)
    crate = lambda x, y, r: put('cube', x, y, 0.0, r, r, r * 0.8, rot=random.uniform(0, 1.5), color=jitter('#a0703f', 0.1), name='Crate')
    scatter('steam', 40, 0.018, 0.028, crate, tries=4000, spacing=1.3)
    scatter('steam', 8, 0.03, 0.04, lambda x, y, r: tree_round(x, y, r, '#5d6b3f'), tries=2000)
    # copper pipe run along the outside of the ring road
    for k in range(40):
        a = math.radians(60 + k * 1.5)
        x, y = C[0] + (RING[0] + 0.1) * math.cos(a), C[1] + (RING[1] + 0.1) * math.sin(a)
        if is_free(x, y, 0.012, 'steam'):
            put('cube', x, y, 0.012, 0.03, 0.009, 0.009, rot=a + math.pi / 2, color='#b87333', name='Pipe')
            if k % 5 == 0:
                put('cube', x, y, 0.0, 0.01, 0.01, 0.018, color='#3d3a36', name='PipeStand')
    # airship over the river between the Foundry and the Neon District
    airship(1.5, 1.55, 0.55, 0.95)


# ---------------------------------------------------------------- Neon District (cyberpunk)
TOWER_COLS = ['#4a5068', '#5a4f78', '#3d5a78', '#665a80', '#2f4a66', '#565c70', '#47406a']
NEON = ['#29e0ff', '#ff2fa8', '#ffe14d', '#7b5cff', '#39ff88', '#ff2fa8', '#29e0ff']


def cyber_tower(x, y, w, d, h, rot=0.0):
    col = jitter(random.choice(TOWER_COLS), 0.06)
    put('cube', x, y, 0.012, w, d, h, rot=rot, color=col, name='Tower')
    top = 0.012 + h
    put('cube', x, y, top, w - 0.012, d - 0.012, 0.006, rot=rot, color=shade(col, 0.7), name='TowerRoof')
    neon = random.choice(NEON)
    c, s = math.cos(rot), math.sin(rot)
    r = random.random()
    if r < 0.35:   # glowing rooftop billboard
        put('cube', x, y, top + 0.006, (w - 0.03) * random.uniform(0.5, 0.9), (d - 0.03) * random.uniform(0.3, 0.6), 0.002,
            rot=rot, color=neon, name='RoofSign', neon=True)
    elif r < 0.55:   # helipad
        hr = min(w, d)
        put('disc', x, y, top + 0.007, hr * 0.32, color='#2a2a30')
        new_obj('Helipad', ring_mesh('Helipad', ellipse(0, 0, hr * 0.3, hr * 0.3, 32), ellipse(0, 0, hr * 0.26, hr * 0.26, 32), 0, 0.002, mat_neon()),
                (x, y, top + 0.007), color=lin('#ffe14d'))
    elif r < 0.75:   # antenna mast with a red beacon
        put('cyl', x + c * w * 0.2, y + s * w * 0.2, top, 0.004, sz=0.08, color='#9aa0aa', name='Antenna')
        put('sphere_s', x + c * w * 0.2, y + s * w * 0.2, top + 0.08, 0.008, color='#ff3344', name='Beacon', neon=True)
    else:          # rooftop AC units
        for k in range(random.randint(2, 4)):
            put('cube', x + random.uniform(-w, w) * 0.25, y + random.uniform(-d, d) * 0.25, top + 0.006, 0.025, 0.02, 0.014, color='#6c7280', name='AC')
    # neon trim along one or two roof edges
    for side in random.sample([(1, 0), (-1, 0), (0, 1), (0, -1)], random.randint(1, 2)):
        ox, oy = side[0] * (w / 2 - 0.003), side[1] * (d / 2 - 0.003)
        L = d if side[0] else w
        put('cube', x + c * ox - s * oy, y + s * ox + c * oy, top - 0.004, 0.005 if side[0] else L, L if side[0] else 0.005, 0.01,
            rot=rot, color=neon, name='NeonTrim', neon=True)


def mega_tower(x, y):
    put('cube', x, y, 0.0, 0.3, 0.3, 0.012, color='#3a3e4b', name='MegaPlaza')
    tiers = [(0.22, 0.2), (0.17, 0.16), (0.12, 0.13), (0.07, 0.09)]
    z = 0.012
    for k, (s, h) in enumerate(tiers):
        put('cube', x, y, z, s, s, h, rot=k * 0.2, color='#262a3a', name='MegaTier')
        put('cube', x, y, z + h - 0.006, s + 0.004, s + 0.004, 0.005, rot=k * 0.2, color=NEON[k % 2], name='MegaRing', neon=True)
        z += h
    put('cyl', x, y, z, 0.006, sz=0.12, color='#b9c2d0', name='MegaSpire')
    put('sphere_s', x, y, z + 0.12, 0.012, color='#ff2fa8', name='MegaBeacon', neon=True)
    block_poly(rect(x, y, 0.34, 0.34))


def build_cyber():
    p = find_spot(3.05, 1.3, 0.2, 'cyber', spread=0.3)
    if p:
        mega_tower(*p)
    step, cell = 0.3, 0.24
    xs = [1.0 + step * k for k in range(11)]
    ys = [-0.55 + step * k for k in range(11)]
    for cx in xs:
        for cy in ys:
            if is_free_rect(cx, cy, cell + 0.04, cell + 0.04, 0, 'cyber'):
                put('cube', cx, cy, 0.0, cell, cell, 0.012, color='#2c2f3b', name='Sidewalk')
                block_poly(rect(cx, cy, cell + 0.02, cell + 0.02))
                mode = random.choice(['one', 'two', 'four', 'four'])
                inner = cell - 0.04
                if mode == 'one':
                    lots = [(cx, cy, inner, inner)]
                elif mode == 'two':
                    lots = [(cx - inner / 4, cy, inner / 2 - 0.015, inner), (cx + inner / 4, cy, inner / 2 - 0.015, inner)]
                else:
                    lots = [(cx + ox * inner / 4, cy + oy * inner / 4, inner / 2 - 0.015, inner / 2 - 0.015) for ox in (-1, 1) for oy in (-1, 1)]
            else:
                lots = []
                for ox in (-1, 1):
                    for oy in (-1, 1):
                        sx, sy = cx + ox * step / 4, cy + oy * step / 4
                        if is_free_rect(sx, sy, cell / 2 + 0.03, cell / 2 + 0.03, 0, 'cyber'):
                            put('cube', sx, sy, 0.0, cell / 2, cell / 2, 0.012, color='#2c2f3b', name='Sidewalk')
                            lots.append((sx, sy, cell / 2 - 0.025, cell / 2 - 0.025))
                            block_poly(rect(sx, sy, cell / 2 + 0.02, cell / 2 + 0.02))
            for lx, ly, lw, lh in lots:
                dc = math.hypot(lx - 3.05, ly - 1.3)
                h = random.uniform(0.07, 0.2) + max(0.0, 0.22 - dc * 0.15) * random.random()
                cyber_tower(lx, ly, lw, lh, h)
    # neon lane markings in the streets
    for cy in ys[:-1]:
        y = cy + step / 2
        for k in range(40):
            x = 1.0 + k * 0.08
            if is_free(x, y, 0.025, 'cyber'):
                put('cube', x, y, 0.0, 0.035, 0.004, 0.0015, color=random.choice(['#29e0ff', '#ff2fa8']), name='Lane', neon=True)
    for cx in xs[:-1]:
        x = cx + step / 2
        for k in range(40):
            y = -0.55 + k * 0.08
            if is_free(x, y, 0.025, 'cyber'):
                put('cube', x, y, 0.0, 0.004, 0.035, 0.0015, color=random.choice(['#29e0ff', '#ff2fa8']), name='Lane', neon=True)
    # elevated monorail across the top of the district
    pts = catmull([(1.75, 1.62), (2.4, 1.72), (3.2, 1.88), (3.9, 1.78)], 0.01)
    m = mat_obj()
    z = 0.3
    new_obj('Monorail', ribbon_mesh('Monorail', pts, 0.013, z), color=lin('#2b2e38'), mat=m)
    new_obj('MonorailNeon', ribbon_mesh('MonorailNeon', pts, 0.003, z + 0.001), color=lin('#29e0ff'), mat=mat_neon())
    for k in range(0, len(pts), 18):
        put('cube', pts[k][0], pts[k][1], 0.0, 0.014, 0.014, z, color='#454a58', name='Pylon')
    _, t = normals(pts)
    i = len(pts) // 3
    ta = math.atan2(t[i][1], t[i][0])
    put('sphere_s', pts[i][0], pts[i][1], z + 0.012, 0.11, sy=0.017, sz=0.014, rot=ta, color='#e8f3ff', name='Train')
    put('cube', pts[i][0], pts[i][1], z + 0.02, 0.17, 0.006, 0.004, rot=ta, color='#ff2fa8', name='TrainStripe', neon=True)
    # flying cars
    for _ in range(12):
        x, y = random.uniform(1.3, 3.9), random.uniform(-0.3, 2.2)
        if SECTOR[int((y + HY) / RES), int((x + HX) / RES)] != 'cyber':
            continue
        a = random.uniform(0, 6.3)
        z = random.uniform(0.4, 0.6)
        put('sphere_s', x, y, z, 0.022, sy=0.01, sz=0.008, rot=a, color='#d9dde6', name='FlyCar')
        put('sphere_s', x - math.cos(a) * 0.024, y - math.sin(a) * 0.024, z, 0.006, color=random.choice(NEON), name='Thruster', neon=True)
    scatter('cyber', 14, 0.03, 0.04, lambda x, y, r: tree_round(x, y, r, '#2f7f6a'), tries=2000)


def cabin(x, y, rot):
    put('gable', x, y, 0.0, 0.2, 0.14, 0.13, rot=rot, color=jitter('#7a5233', 0.08), name='Cabin')
    c, s = math.cos(rot), math.sin(rot)
    put('cube', x + c * 0.06 - s * 0.03, y + s * 0.06 + c * 0.03, 0.08, 0.025, 0.025, 0.08, rot=rot, color='#8a8580', name='Chimney')
    put('cube', x - s * 0.1, y + c * 0.1, 0.0, 0.08, 0.04, 0.012, rot=rot, color='#a7784c', name='Porch')
    # woodpile
    for k in range(3):
        put('cube', x + c * (0.13 + k * 0.012), y + s * (0.13 + k * 0.012), 0.0, 0.01, 0.06, 0.025, rot=rot, color='#8b5a2b', name='Logs')


def build_forest():
    cabins = [(-3.45, 0.68, 0.2), (-2.75, 1.0, -0.3), (-2.1, 2.05, 0.5), (-3.5, 2.1, -0.1), (-1.6, 1.62, 1.2), (-2.6, 1.95, 0.1)]
    for x, y, a in cabins:
        p = find_spot(x, y, 0.16, 'forest', spread=0.25)
        if not p:
            continue
        put('disc', p[0], p[1], 0.001, 0.2, color='#78a35a')
        cabin(p[0], p[1], a)
        block_disc(p[0], p[1], 0.2)
    # campfire
    cf = find_spot(-2.95, 1.25, 0.08, 'forest')
    if cf:
        put('disc', cf[0], cf[1], 0.001, 0.07, color='#a08a6a')
        put('cone', cf[0], cf[1], 0.0, 0.025, sz=0.04, color='#ff8c1a')
        for a in range(6):
            an = a * math.pi / 3
            put('sphere', cf[0] + math.cos(an) * 0.04, cf[1] + math.sin(an) * 0.04, 0.005, 0.012, color='#8a8580')
        block_disc(cf[0], cf[1], 0.1)
    scatter('forest', 900, 0.045, 0.075, lambda x, y, r: tree_pine(x, y, r, random.choice(['#2f6b3e', '#356f3a', '#285c37'])), spacing=0.85)
    scatter('forest', 250, 0.04, 0.065, lambda x, y, r: tree_round(x, y, r, random.choice(['#3f7a38', '#4b8a3d'])), spacing=0.9)


def build_lake_decor():
    m = mat_obj()
    for k in range(14):
        a = random.uniform(0, 2 * math.pi)
        rr = random.uniform(0.62, 0.85)
        x, y = C[0] + math.cos(a) * LAKE_R[0] * rr, C[1] + math.sin(a) * LAKE_R[1] * rr
        put('disc', x, y, 0.016, random.uniform(0.02, 0.035), color='#4f9e4a', name='LilyPad')
        if random.random() < 0.3:
            put('sphere', x, y, 0.018, 0.008, color='#ffb3d1', name='Lotus')
    # rowing boat
    bx, by = C[0] + 0.25, C[1] + 0.12
    put('sphere_s', bx, by, 0.006, 0.07, sy=0.025, sz=0.02, rot=0.5, color='#9a6334', name='Boat')
    put('cube', bx, by, 0.015, 0.01, 0.04, 0.006, rot=0.5, color='#6e4528', name='Seat')
    # small island with a signpost (hub)
    put('dome', C[0] - 0.12, C[1] - 0.05, 0.0, 0.14, sy=0.1, sz=0.03, color='#e6cf97', name='Island')
    put('dome', C[0] - 0.12, C[1] - 0.05, 0.02, 0.11, sy=0.075, sz=0.02, color='#7cbf58', name='IslandGrass')
    put('cyl', C[0] - 0.12, C[1] - 0.05, 0.0, 0.008, sz=0.12, color='#6e4528', name='SignPost')
    for k in range(5):
        a = k * 2 * math.pi / 5 + 0.3
        put('cube', C[0] - 0.12 + math.cos(a) * 0.035, C[1] - 0.05 + math.sin(a) * 0.035, 0.1 - k * 0.006, 0.06, 0.018, 0.012,
            rot=a, color=ACCENT[['resort', 'cyber', 'steam', 'forest', 'city'][k]], name='SignArm')
    # water sparkles along rivers and lake
    for k, (pts, hw) in RIVERS.items():
        nrm, t = normals(pts)
        for _ in range(9):
            i = random.randint(5, len(pts) - 2)
            x, y = pts[i]
            if abs(x) > HX - 0.2 or abs(y) > HY - 0.2:
                continue
            off = random.uniform(-0.5, 0.5) * hw[i]
            put('sphere_s', x + nrm[i][0] * off, y + nrm[i][1] * off, 0.012, 0.035, sy=0.006, sz=0.002,
                rot=math.atan2(t[i][1], t[i][0]), color='#e9fbff', name='Sparkle')
    for _ in range(10):
        a = random.uniform(0, 2 * math.pi); rr = random.uniform(0.2, 0.75)
        put('sphere_s', C[0] + math.cos(a) * LAKE_R[0] * rr, C[1] + math.sin(a) * LAKE_R[1] * rr, 0.013, 0.04, sy=0.006, sz=0.002,
            rot=random.uniform(-0.3, 0.3), color='#e9fbff', name='Sparkle')


def build_compass():
    x, y = -3.62, -2.08
    m = mat_obj()
    put('disc', x, y, 0.003, 0.25, color='#f3e7c8', name='CompassBg')
    new_obj('CompassRing', ring_mesh('CompassRing', ellipse(0, 0, 0.25, 0.25, 64), ellipse(0, 0, 0.235, 0.235, 64), 0, 0.012, m), (x, y, 0), color=lin('#6b4a2b'))
    for k in range(8):
        a = k * math.pi / 4 + math.pi / 2
        L = 0.21 if k % 2 == 0 else 0.12
        w = 0.045 if k % 2 == 0 else 0.03
        tip = (math.cos(a) * L, math.sin(a) * L, 0.02)
        lft = (math.cos(a + math.pi / 2) * w, math.sin(a + math.pi / 2) * w, 0.012)
        rgt = (math.cos(a - math.pi / 2) * w, math.sin(a - math.pi / 2) * w, 0.012)
        ctr = (0, 0, 0.026)
        for nm, tri, col in (('CL', [ctr, lft, tip], '#6b4a2b' if k % 2 == 0 else '#b08a5a'),
                             ('CR', [ctr, tip, rgt], '#d4a940' if k % 2 == 0 else '#e8d3a0')):
            me = mesh_from('Compass' + nm, tri, [(0, 1, 2)], mat=m)
            new_obj('Compass' + nm, me, (x, y, 0.0), color=lin(col))
    put('disc', x, y, 0.028, 0.018, color='#6b4a2b')
    text_obj('N', x, y + 0.29, 0.02, 0.09, '#6b4a2b', 'CompassN')
    block_disc(x, y, 0.36)


def build_all():
    global COLL
    sc = setup_scene()
    COLL = bpy.data.collections.get('MapGen')
    if COLL is None:
        COLL = bpy.data.collections.new('MapGen')
    if COLL.name not in sc.collection.children:
        sc.collection.children.link(COLL)
    MATS.clear(); TPL.clear(); RIVERS.clear(); STATE.clear()
    BLOCK[:] = False
    SECTOR[:] = ''
    build_water_and_land()
    build_border()
    build_roads()
    build_slots()
    build_labels()
    build_compass()
    build_city()
    build_resort()
    build_cyber()
    build_steam()
    build_lake_decor()
    build_forest()
    return sc
