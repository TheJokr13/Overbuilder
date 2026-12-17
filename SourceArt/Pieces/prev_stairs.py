import bpy, math
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath='G:/Overbuild/Overbuilder/SourceArt/Pieces/Pieces.blend')
sc = bpy.context.scene
st = bpy.data.objects['SM_Stairs']
for o in sc.objects:
    if o.type == 'MESH':
        o.hide_render = o != st
sc.render.resolution_x, sc.render.resolution_y = 900, 600
sc.render.film_transparent = False
cam = sc.camera
cam.data.type = 'PERSP'; cam.data.angle = math.radians(50)
for name, loc in (('a', (5.5, -4.5, 3.0)), ('b', (6.5, 0.5, 1.8))):
    cam.location = loc
    cam.rotation_euler = (Vector((0, 0, 1.5)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = 'G:/Overbuild/Overbuilder/Saved/Previews/stairs_%s.png' % name
    bpy.ops.render.render(write_still=True)
