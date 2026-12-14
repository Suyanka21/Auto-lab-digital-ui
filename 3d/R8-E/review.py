"""Matched Cycles review renders: R4 with its own saved review rig, R8-E with the same rig reflected by build.py.
Saved cameras (CAM_*) are used as-is; the extra close-ups ('switch', 'armrest') are aimed at component bounds with the
camera offset reflected for R8-E, so every R8-E render is directly comparable with the horizontally flipped R4 render.
Usage: blender -b --python review.py -- VIEW OUT.png [samples] [mat|clay] [E|R4]"""
import sys
from pathlib import Path
import bpy
from mathutils import Vector
D=Path(__file__).resolve().parent
a=sys.argv[sys.argv.index("--")+1:];VIEW,OUT=a[0],a[1];SAMPLES=int(a[2]) if len(a)>2 else 96;CLAY=len(a)>3 and a[3]=="clay";MP=a[4] if len(a)>4 else "E"
MS={"R4":D.parent/"workspace/working_models/R4-front-door-refined.blend","E":D/"R8-E-front-door.blend"}
bpy.ops.wm.open_mainfile(filepath=str(MS[MP]));FX=-1 if MP=="E" else 1
sc=bpy.context.scene;sc.render.engine="CYCLES";sc.cycles.device="CPU";sc.cycles.samples=SAMPLES;sc.cycles.use_denoising=True
sc.cycles.use_auto_tile=True;sc.cycles.tile_size=256;sc.cycles.debug_use_compact_bvh=True
sc.view_settings.view_transform="AgX";sc.view_settings.look="AgX - Medium High Contrast"
if CLAY:
    m=bpy.data.materials.new("R8 review clay");m.use_nodes=True;p=m.node_tree.nodes["Principled BSDF"];p.inputs["Base Color"].default_value=(.08,.08,.078,1);p.inputs["Roughness"].default_value=.55
    for o in bpy.data.objects:
        if o.type=="MESH" and o.name!="REVIEW_GROUND":
            for s in o.material_slots:s.material=m
def bounds(names):
    P=[o.matrix_world@Vector(c) for n in names for o in [bpy.data.objects[n]] for c in o.bound_box]
    return sum(P,Vector())/len(P)
EXTRA={ # name: (components, offset in R4 local frame, lens, resolution)
 "switch":(["Driver_switch_tray","Switch_deck"],(-.06,-.30,.22),55,(1400,900)),
 "armrest":(["Continuous_grip_and_armrest_upholstery","Switch_deck"],(-.25,-.55,.22),50,(1400,900)),
}
if VIEW in EXTRA:
    names,off,lens,res=EXTRA[VIEW];tgt=bounds(names)
    cam=bpy.data.objects.new("Cam",bpy.data.cameras.new("Cam"));sc.collection.objects.link(cam);cam.data.lens=lens
    cam.location=tgt+Vector((FX*off[0],off[1],off[2]));cam.rotation_euler=(tgt-cam.location).to_track_quat("-Z","Y").to_euler()
    sc.camera=cam;sc.render.resolution_x,sc.render.resolution_y=res
else:
    sc.camera=bpy.data.objects["CAM_"+VIEW]
sc.render.resolution_percentage=100
for o in bpy.data.objects:
    if o.type=="EMPTY" and o.empty_display_type=="IMAGE":o.hide_render=True
sc.render.filepath=OUT;sc.render.image_settings.file_format="PNG";bpy.ops.render.render(write_still=True)
