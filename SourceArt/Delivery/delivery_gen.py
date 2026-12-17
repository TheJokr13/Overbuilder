# Airdrop parachute + delivery pad (run: blender -b --factory-startup --python delivery_gen.py)
# Uses the Kit class from SourceArt/Sites/sitegen.py. Units metres.
#   SM_Parachute: origin = where the ropes meet the crate's top (crate is 1 m x 0.5 m x 0.5 m below it)
#   SM_DeliveryPad: 6 x 6 m pad, origin at its centre on the ground, "street" side = +X
import bpy, math, json, os

OUT = 'G:/Overbuild/Overbuilder/SourceArt/Delivery/'
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
ns = {'__name__': 'deliv'}
exec(open('G:/Overbuild/Overbuilder/SourceArt/Sites/sitegen.py', encoding='utf-8').read(), ns)
Kit, TAU = ns['Kit'], ns['TAU']


def parachute():
    k = Kit('SM_Parachute', 7)
    red = k.mat('Chute_Red', '#e0392b', 0.7)
    yel = k.mat('Chute_Yellow', '#f4c430', 0.7)
    wht = k.mat('Chute_White', '#f6f1e7', 0.75)
    rope = k.mat('Chute_Rope', '#4a3b2a', 0.9)
    ink = k.mat('Chute_Ink', '#1d1a19', 0.6)
    R, H, n = 1.7, 3.0, 16
    cols = [red, yel, red, wht]
    # canopy: 16 gores, each a strip of quads from the rim to the top, slightly puffy
    rings = 7
    for g in range(n):
        a0, a1 = TAU * g / n, TAU * (g + 1) / n
        m = cols[g % len(cols)]
        for r in range(rings):
            t0, t1 = r / rings, (r + 1) / rings
            def pt(a, t):
                phi = (math.pi / 2) * t
                rr = R * math.cos(phi) * (1.0 + 0.06 * math.sin(a * n / 2 * 2) * (1 - t))
                return (rr * math.cos(a), rr * math.sin(a), H + 0.9 * math.sin(phi))
            k.quad(m, [pt(a0, t0), pt(a1, t0), pt(a1, t1), pt(a0, t1)][::-1])
            k.quad(m, [pt(a0, t0), pt(a1, t0), pt(a1, t1), pt(a0, t1)])
        # scalloped rim tab
        am = (a0 + a1) / 2
        k.add(m, [(R * math.cos(a0), R * math.sin(a0), H), (R * math.cos(a1), R * math.sin(a1), H),
                  (R * 0.97 * math.cos(am), R * 0.97 * math.sin(am), H - 0.22)], [(0, 1, 2), (2, 1, 0)])
        # rope from the rim to the crate corners
        cx = 0.45 if math.cos(am) > 0 else -0.45
        cy = 0.2 if math.sin(am) > 0 else -0.2
        if g % 2 == 0:
            k.tube(rope, (R * 0.98 * math.cos(a0), R * 0.98 * math.sin(a0), H - 0.02), (cx, cy, 0.0), 0.012, n=4)
    # goofy face on the -Y side (towards whoever looks up), and a pennant on top
    for sx in (-0.42, 0.42):
        k.sphere(wht, sx, -R * 0.83, H + 0.62, 0.26, nu=12, nv=8, sc=(1, 0.45, 1.15))
        k.sphere(ink, sx + 0.05, -R * 0.83 - 0.1, H + 0.58, 0.11, nu=10, nv=6, sc=(1, 0.5, 1))
    for i in range(9):
        a = math.pi * (0.15 + 0.7 * i / 8)
        k.sphere(ink, 0.5 * math.cos(a), -R * 0.9, H + 0.25 - 0.18 * math.sin(a), 0.045, nu=6, nv=4)
    k.cyl(rope, 0, 0, H + 0.88, 0.02, 0.7, n=6)
    k.add(yel, [(0, 0, H + 1.55), (0, 0, H + 1.3), (0.45, 0, H + 1.45)], [(0, 1, 2), (2, 1, 0)])
    return k


def pad():
    k = Kit('SM_DeliveryPad', 8)
    base = k.mat('Pad_Concrete', '#7d7a74', 0.9)
    yel = k.mat('Pad_Yellow', '#f2b705', 0.6)
    blk = k.mat('Pad_Black', '#1c1c1e', 0.7)
    wht = k.mat('Pad_White', '#efece6', 0.7)
    iron = k.mat('Pad_Iron', '#2c2e33', 0.5, 0.7)
    lamp = k.mat('Pad_Lamp', '#ffcf6a', 0.4, 0.0, '#ffb340', 10.0)
    S = 3.0
    k.box(base, 0, 0, 0, 2 * S, 2 * S, 0.02)
    # hazard border: diagonal-ish stripes as alternating blocks
    w = 0.35
    for side in range(4):
        with k.at(rz=90 * side):
            n = 12
            # 2026-12-16: sides 1 and 3 stop short of the corners (the strips used to overlap there and flicker)
            u0 = -S if side % 2 == 0 else -S + w
            L = 2 * S if side % 2 == 0 else 2 * S - 2 * w
            for i in range(n):
                u = u0 + (i + 0.5) * L / n
                k.box(yel if i % 2 == 0 else blk, u, -S + w / 2, 0.02, L / n, w, 0.005)
    # landing target: ring + cross
    for i in range(40):
        a0, a1 = TAU * i / 40, TAU * (i + 1) / 40
        r0, r1 = 1.6, 1.85
        k.quad(wht, [(r0 * math.cos(a0), r0 * math.sin(a0), 0.026), (r1 * math.cos(a0), r1 * math.sin(a0), 0.026),
                     (r1 * math.cos(a1), r1 * math.sin(a1), 0.026), (r0 * math.cos(a1), r0 * math.sin(a1), 0.026)])
    k.box(wht, 0, 0, 0.022, 2.4, 0.22, 0.006)
    k.box(wht, 0, 0, 0.022, 0.22, 2.4, 0.006)
    # arrow pointing to the street (+X)
    k.add(yel, [(2.25, 0, 0.027), (1.95, 0.3, 0.027), (1.95, -0.3, 0.027)], [(0, 1, 2)])
    # corner bollards with little lamps
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * (S - 0.15), sy * (S - 0.15)
            k.cyl(iron, x, y, 0, 0.09, 0.8, n=10)
            k.cyl(yel, x, y, 0.55, 0.095, 0.1, n=10)
            k.sphere(lamp, x, y, 0.86, 0.09, nu=10, nv=6)
    return k


def export(k):
    ob = k.to_object()
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.export_scene.fbx(filepath=OUT + ob.name + '.fbx', use_selection=True, apply_unit_scale=True, apply_scale_options='FBX_SCALE_ALL',
                             bake_space_transform=True, object_types={'MESH'}, mesh_smooth_type='FACE', add_leaf_bones=False)
    json.dump(k.specs, open(OUT + ob.name + '_materials.json', 'w'), indent=1)
    return ob


os.makedirs(OUT, exist_ok=True)
objs = [export(parachute()), export(pad())]
# preview render
sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x, sc.render.resolution_y = 900, 600
sc.view_settings.view_transform = 'AgX'
w = bpy.data.worlds.new('W'); w.use_nodes = True
next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND').inputs[0].default_value = (0.6, 0.68, 0.8, 1)
sc.world = w
ld = bpy.data.lights.new('S', 'SUN'); ld.energy = 3.5
l = bpy.data.objects.new('S', ld); l.rotation_euler = (math.radians(50), 0, math.radians(30)); sc.collection.objects.link(l)
cd = bpy.data.cameras.new('C'); cam = bpy.data.objects.new('C', cd); sc.collection.objects.link(cam); sc.camera = cam
from mathutils import Vector
objs[1].location = (0, 0, -0.6)
for name, loc, tgt in (('chute', (3.5, -6.5, 2.2), (0, 0, 2.2)), ('pad', (6, -7, 6), (0, 0, 0))):
    for o in objs:
        o.hide_render = (name == 'chute' and o.name == 'SM_DeliveryPad') or (name == 'pad' and o.name == 'SM_Parachute')
    cam.location = loc
    cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = 'G:/Overbuild/Overbuilder/Saved/Previews/deliv_%s.png' % name
    bpy.ops.render.render(write_still=True)
print('RESULT', [(o.name, tuple(round(v, 2) for v in o.dimensions)) for o in objs])
