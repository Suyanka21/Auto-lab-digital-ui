"""Separate 5 mm thick shader samples over a two-tone witness."""
from pathlib import Path
import sys
import bpy
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from finish import inputs, palette, material, SOURCE
from studio import lighting


def tile(x,y,z,m,w=.081,h=.073):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z))
    o = bpy.context.object
    o.scale = (w,h,.005)
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    mod = o.modifiers.new("Soft edge","BEVEL")
    mod.width,mod.segments = .0018,5
    o.active_material = m


inputs()
out = Path(sys.argv[-1])
assert out.is_absolute() and not out.exists()
bpy.ops.wm.open_mainfile(filepath=str(SOURCE))
sc = bpy.context.scene
bpy.data.collections["R9_A_HEADLINER_MASTER"].hide_render = True
lighting(sc)
mats = palette()
for j,row in enumerate([("Nap","Visor","Grip","Hinge"),("Seal","Glass","Lens","Satin")]):
    for i,key in enumerate(row):
        tile(.086*(i-1.5),.57+.078*j,1.55,mats[key])
for i,c in enumerate((.065,.78)):
    tile(-.043+.04*(i-.5),.648,1.562,material("Witness "+str(i),(c,c,c),.7),.04)
sc.camera.location = (0,.419,1.169)
sc.camera.rotation_euler = (Vector((0,.607,1.55))-sc.camera.location).to_track_quat("-Z","Y").to_euler()
sc.camera.data.lens = 39
sc.render.resolution_x,sc.render.resolution_y = 1300,640
sc.cycles.samples = 24
sc.render.filepath = str(out)
bpy.ops.render.render(write_still=True)
