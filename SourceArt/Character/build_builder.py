# blender -b --factory-startup --python build_builder.py [-- preview]
# The player character "the builder": a stylized steampunk construction worker made of rigid parts.
# Each part is modelled in the Manny mesh's component space (UE cm, read from manny_bones.json) and exported
# as SM_Char_<bone>.fbx. In Unreal every part is a StaticMeshComponent attached to that bone of the (hidden)
# Manny skeletal mesh, with relative transform = inverse(bone ref transform), so all Manny animations drive it.
# Blender (x, y, z) m  <->  Unreal (100x, -100y, 100z) cm (the FBX export mirrors Y).
import bpy, bmesh, json, math, sys, os
from mathutils import Vector, Matrix

HERE = 'G:/Overbuild/Overbuilder/SourceArt/Character/'
SP = 'G:/Overbuild/Overbuilder/Saved/Previews/'
B = json.load(open(HERE + 'manny_bones.json'))
PREVIEW = 'preview' in sys.argv

for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)


def V(p):
    return Vector((p[0] / 100.0, -p[1] / 100.0, p[2] / 100.0))


def bp(name):
    return B[name]['p']


def lin(h):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c) + (1,)


MATS = {}


def mat(name, hexc, rough=0.7, metal=0.0, emit=None):
    if name in MATS:
        return MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = lin(hexc)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if emit:
        b.inputs['Emission Color'].default_value = lin(emit)
        b.inputs['Emission Strength'].default_value = 1.5
    m.diffuse_color = lin(hexc)
    MATS[name] = m
    return m


SKIN = mat('Char_Skin', '#f0c39a', 0.6)
SHIRT = mat('Char_Shirt', '#efe8d8', 0.8)
SHIRT2 = mat('Char_ShirtFold', '#d9cfb8', 0.85)
OVER = mat('Char_Overalls', '#3d6f7c', 0.8)
LEATHER = mat('Char_Leather', '#6b4226', 0.6)
GLOVE = mat('Char_Glove', '#8a5a2b', 0.65)
BOOT = mat('Char_Boot', '#4a2f1e', 0.55)
SOLE = mat('Char_Sole', '#2a1d14', 0.8)
BRASS = mat('Char_Brass', '#c9a14a', 0.3, 0.9)
HAIR = mat('Char_Hair', '#3b2618', 0.8)
CAP = mat('Char_Cap', '#5a4632', 0.85)
LENS = mat('Char_Lens', '#7fd6e0', 0.15, 0.2, emit='#3aa8b8')
DARK = mat('Char_Eye', '#1c1612', 0.4)

GROUPS = {}


def put(bone, o, m):
    o.data.materials.clear()
    o.data.materials.append(m)
    for p in o.data.polygons:
        p.use_smooth = True
    GROUPS.setdefault(bone, []).append(o)
    return o


def ellipsoid(bone, c, r, m, seg=20, ring=12, rot=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=ring, radius=1.0, location=V(c))
    o = bpy.context.active_object
    o.scale = (r[0] / 100, r[1] / 100, r[2] / 100)
    if rot is not None:
        o.rotation_mode = 'QUATERNION'
        o.rotation_quaternion = rot
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    return put(bone, o, m)


def frame(a, b):
    """quaternion that maps +Z to the direction a->b (Blender space)"""
    d = (b - a)
    return d.to_track_quat('Z', 'Y'), d.length


def limb(bone, a, b, ra, rb, m, seg=14, caps=True):
    A, Bv = V(a), V(b)
    q, L = frame(A, Bv)
    bpy.ops.mesh.primitive_cone_add(vertices=seg, radius1=ra / 100, radius2=rb / 100, depth=L, location=(A + Bv) / 2)
    o = bpy.context.active_object
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = q
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    put(bone, o, m)
    if caps:
        for p, r in ((a, ra), (b, rb)):
            ellipsoid(bone, p, (r * 0.98, r * 0.98, r * 0.98), m, seg=seg, ring=8)
    return o


def lerp(a, b, t):
    return [a[i] + (b[i] - a[i]) * t for i in range(3)]


def ring(bone, c, axis_a, axis_b, rx, ry, h, m, seg=24):
    """flat elliptical band centred on c (UE cm) around the axis a->b"""
    A, Bv = V(axis_a), V(axis_b)
    q, _ = frame(A, Bv)
    bpy.ops.mesh.primitive_cylinder_add(vertices=seg, radius=1.0, depth=h / 100, location=V(c))
    o = bpy.context.active_object
    o.scale = (rx / 100, ry / 100, 1)
    bpy.ops.object.transform_apply(scale=True)
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = q
    bpy.ops.object.transform_apply(location=False, rotation=True)
    return put(bone, o, m)


def obox(bone, c, ax, ay, sx, sy, sz, m, bevel=0.4):
    """box centred at c (UE cm) with local X along ax and local Y along ay (UE vectors)"""
    X = V(ax).normalized()
    Y = V(ay)
    Y = (Y - X * Y.dot(X)).normalized()
    Z = X.cross(Y)
    rot = Matrix((X, Y, Z)).transposed().to_quaternion()
    bpy.ops.mesh.primitive_cube_add(size=1, location=V(c))
    o = bpy.context.active_object
    o.scale = (sx / 100, sy / 100, sz / 100)
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = rot
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    if bevel > 0:
        md = o.modifiers.new('bev', 'BEVEL')
        md.width = bevel / 100
        md.segments = 2
        bpy.ops.object.modifier_apply(modifier=md.name)
    return put(bone, o, m)


def sub(a, b):
    return [a[i] - b[i] for i in range(3)]


# ------------------------------------------------------------------ head
H = 'head'
ellipsoid(H, (0, 2.5, 171), (9.6, 10.6, 11.6), SKIN, seg=28, ring=16)
ellipsoid(H, (0, -1.2, 172.6), (10.0, 10.2, 11.2), HAIR, seg=28, ring=16)       # back of the head
ellipsoid(H, (0, 13.2, 169.6), (2.0, 2.4, 2.4), SKIN)                           # nose
for s in (-1, 1):
    ellipsoid(H, (3.7 * s, 11.6, 173.2), (1.1, 0.8, 1.3), DARK, seg=10, ring=6)  # eyes
    ellipsoid(H, (3.8 * s, 12.0, 175.9), (2.2, 0.6, 0.5), HAIR, seg=10, ring=6)  # brows
    ellipsoid(H, (2.6 * s, 12.6, 166.6), (3.1, 1.3, 1.2), HAIR, seg=12, ring=6)  # moustache
    ellipsoid(H, (10.0 * s, 2.0, 171.0), (1.4, 2.4, 3.2), SKIN, seg=12, ring=8)  # ears
# newsboy cap + goggles
ellipsoid(H, (0, 1.2, 180.0), (11.8, 12.8, 5.6), CAP, seg=28, ring=12)
ellipsoid(H, (0, 12.5, 178.4), (8.0, 5.4, 0.9), CAP, seg=20, ring=8)          # brim
ellipsoid(H, (0, 1.2, 185.3), (1.3, 1.3, 0.8), CAP, seg=10, ring=6)          # button
ring(H, (0, 1.6, 178.6), (0, 1.6, 170), (0, 1.6, 190), 11.9, 12.6, 2.2, LEATHER, seg=32)
for s in (-1, 1):
    limb(H, (4.3 * s, 11.6, 180.6), (4.3 * s, 14.2, 180.6), 3.1, 3.1, BRASS, seg=16, caps=False)
    limb(H, (4.3 * s, 13.6, 180.6), (4.3 * s, 14.4, 180.6), 2.4, 2.4, LENS, seg=16, caps=False)
# ------------------------------------------------------------------ neck + torso
limb('neck_01', bp('neck_01'), (0, 1.8, 163), 6.2, 5.8, SKIN)
C = 'spine_05'
ellipsoid(C, (0, 1.5, 135), (17.2, 11.8, 17.0), SHIRT, seg=28, ring=16)
ring(C, (0, 0.8, 152.0), (0, 0.8, 140), (0, 0.8, 160), 7.8, 7.8, 5.0, SHIRT2)   # collar
obox(C, (0, 11.6, 128.5), (1, 0, 0), (0, 0, 1), 17, 17, 2.2, OVER)          # bib
obox(C, (0, 12.9, 131.0), (1, 0, 0), (0, 0, 1), 6, 4.5, 0.8, OVER, bevel=0.2)  # bib pocket
for s in (-1, 1):
    limb(C, (6.8 * s, 11.6, 136.5), (8.0 * s, 4.0, 150.5), 1.4, 1.4, OVER, seg=8)   # straps over the shoulders
    limb(C, (8.0 * s, 4.0, 150.5), (7.0 * s, -9.6, 128), 1.4, 1.4, OVER, seg=8)
    limb(C, (6.8 * s, 12.5, 136.5), (6.8 * s, 13.3, 136.5), 1.5, 1.5, BRASS, seg=10, caps=False)  # buttons
ellipsoid('spine_02', (0, 2.8, 115), (15.8, 11.6, 14.0), OVER, seg=24, ring=12)
P = 'pelvis'
ellipsoid(P, (0, 2.6, 97), (16.6, 12.2, 12.5), OVER, seg=24, ring=12)
ring(P, (0, 2.6, 102.5), (0, 2.6, 90), (0, 2.6, 110), 16.9, 11.4, 4.0, LEATHER, seg=32)
obox(P, (0, 14.2, 102.5), (1, 0, 0), (0, 0, 1), 5, 1.4, 4.4, BRASS, bevel=0.3)
for s in (-1, 1):
    obox(P, (15.5 * s, 4.0, 96.5), (0, 1, 0), (0, 0, 1), 7.5, 5.0, 8.5, LEATHER)       # tool pouches
    obox(P, (17.9 * s, 4.0, 99.5), (0, 1, 0), (0, 0, 1), 7.8, 0.8, 3.0, LEATHER, bevel=0.2)
limb(P, (-17.2, 7.5, 101), (-17.6, 7.5, 88), 0.8, 0.8, BRASS, seg=8)              # a wrench in the pouch
ellipsoid(P, (-17.6, 7.5, 87.5), (1.6, 1.0, 1.6), BRASS, seg=10, ring=6)
# ------------------------------------------------------------------ arms (both sides)
for s in ('l', 'r'):
    sg = 1 if s == 'l' else -1
    ua, la, ha = bp('upperarm_' + s), bp('lowerarm_' + s), bp('hand_' + s)
    ellipsoid('clavicle_' + s, lerp(ua, bp('clavicle_' + s), 0.15), (7.4, 7.4, 7.4), SHIRT)
    limb('upperarm_' + s, ua, la, 6.2, 5.2, SHIRT)
    ring('upperarm_' + s, lerp(ua, la, 0.86), ua, la, 6.0, 6.0, 3.2, SHIRT2)         # rolled sleeve
    limb('lowerarm_' + s, la, ha, 4.6, 3.9, SKIN)
    limb('lowerarm_' + s, lerp(la, ha, 0.72), ha, 4.9, 4.4, GLOVE, caps=False)       # glove cuff
    # glove: palm, fingers block and thumb, oriented by the finger bones
    m1, m3 = bp('middle_01_' + s), bp('middle_03_' + s)
    i1, p1 = bp('index_01_' + s), bp('pinky_01_' + s)
    fwd = sub(m1, ha)
    side = sub(i1, p1)
    obox('hand_' + s, lerp(ha, m1, 0.5), fwd, side, 9.5, 8.6, 3.8, GLOVE, bevel=1.4)
    tip = lerp(m1, m3, 1.25)
    obox('hand_' + s, lerp(m1, tip, 0.5), sub(tip, m1), side, 8.4, 8.2, 3.0, GLOVE, bevel=1.2)
    limb('hand_' + s, bp('thumb_01_' + s), lerp(bp('thumb_01_' + s), bp('thumb_03_' + s), 1.15), 1.7, 1.4, GLOVE, seg=10)
# ------------------------------------------------------------------ legs
for s in ('l', 'r'):
    th, ca, ft, ba = bp('thigh_' + s), bp('calf_' + s), bp('foot_' + s), bp('ball_' + s)
    limb('thigh_' + s, th, ca, 8.8, 7.0, OVER)
    limb('calf_' + s, ca, lerp(ca, ft, 0.55), 6.9, 6.1, OVER)
    limb('calf_' + s, lerp(ca, ft, 0.5), ft, 6.5, 5.9, BOOT, caps=False)
    ring('calf_' + s, lerp(ca, ft, 0.52), ca, ft, 6.8, 6.8, 1.6, LEATHER)
    x = ft[0]
    ellipsoid('foot_' + s, (x, 4.5, 6.2), (5.9, 13.2, 6.0), BOOT, seg=20, ring=10)
    ellipsoid('foot_' + s, (x, 0.2, 9.0), (5.7, 6.0, 5.0), BOOT, seg=16, ring=8)
    obox('foot_' + s, (x, 4.0, 1.2), (1, 0, 0), (0, 1, 0), 10.8, 24.5, 2.4, SOLE, bevel=0.9)

# ------------------------------------------------------------------ join per bone + export
made = []
for bone, objs in GROUPS.items():
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    o = bpy.context.active_object
    o.name = o.data.name = 'SM_Char_' + bone
    bpy.context.scene.cursor.location = (0, 0, 0)
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
    made.append(o)
if not PREVIEW:
    os.makedirs(HERE, exist_ok=True)
    for o in made:
        bpy.ops.object.select_all(action='DESELECT')
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        bpy.ops.export_scene.fbx(filepath=HERE + o.name + '.fbx', use_selection=True, apply_unit_scale=True,
                                 apply_scale_options='FBX_SCALE_ALL', bake_space_transform=True,
                                 object_types={'MESH'}, use_mesh_modifiers=True, mesh_smooth_type='FACE', add_leaf_bones=False)
# preview renders
sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x, sc.render.resolution_y = 640, 900
sc.render.film_transparent = False
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.55, 0.6, 0.66, 1)
bpy.ops.object.light_add(type='SUN', rotation=(math.radians(50), 0, math.radians(30)))
bpy.context.active_object.data.energy = 3.5
cam_data = bpy.data.cameras.new('cam'); cam_data.type = 'ORTHO'; cam_data.ortho_scale = 2.05
cam = bpy.data.objects.new('cam', cam_data); sc.collection.objects.link(cam); sc.camera = cam
tgt = Vector((0, 0, 0.93))
for name, d in (('front', (0.55, -1, 0.12)), ('side', (1, 0.15, 0.1)), ('back', (-0.5, 1, 0.2))):
    cam.location = tgt + Vector(d).normalized() * 6
    cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = SP + 'builder_%s.png' % name
    bpy.ops.render.render(write_still=True)
cam_data.ortho_scale = 0.55
tgt = Vector((0, 0, 1.74))
cam.location = tgt + Vector((0.5, -1, 0.05)).normalized() * 4
cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
sc.render.filepath = SP + 'builder_face.png'
bpy.ops.render.render(write_still=True)
print('RESULT', len(made), sorted(o.name for o in made))
