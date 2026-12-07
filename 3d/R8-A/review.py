"""Cycles review renders for R8-A. Usage: blender -b --python review.py -- VIEW OUT [samples] [clay]"""
import sys,math
from pathlib import Path
import bpy
from mathutils import Vector
D=Path(__file__).resolve().parent
a=sys.argv[sys.argv.index("--")+1:];VIEW,OUT=a[0],a[1];SAMPLES=int(a[2]) if len(a)>2 else 96;CLAY=len(a)>3 and a[3]=="clay"
bpy.ops.wm.open_mainfile(filepath=str(D/"R8-A-rear-door.blend"))
S=.00120
def loc(px,py,d):return Vector(((px-620)*S,-d,(632-py)*S))
sc=bpy.context.scene;sc.render.engine="CYCLES";sc.cycles.device="CPU";sc.cycles.samples=SAMPLES;sc.cycles.use_denoising=True
sc.cycles.use_auto_tile=True;sc.cycles.tile_size=256;sc.cycles.debug_use_compact_bvh=True
sc.view_settings.view_transform="AgX";sc.view_settings.look="AgX - Medium High Contrast"
w=bpy.data.worlds.new("R8A review world");sc.world=w;w.use_nodes=True;w.node_tree.nodes["Background"].inputs[0].default_value=(.42,.43,.45,1);w.node_tree.nodes["Background"].inputs[1].default_value=.55
def light(name,p,e,size,aim):
    l=bpy.data.lights.new(name,"AREA");l.energy=e;l.size=size;o=bpy.data.objects.new(name,l);sc.collection.objects.link(o);o.location=p
    o.rotation_euler=(Vector(aim)-Vector(p)).to_track_quat("-Z","Y").to_euler()
c0=loc(600,335,0)
light("Key",c0+Vector((-.9,-1.6,1.1)),260,1.4,c0);light("Fill",c0+Vector((1.2,-1.8,.2)),110,1.8,c0);light("Top",c0+Vector((0,-.6,1.6)),90,1.2,c0)
if CLAY:
    m=bpy.data.materials.new("R8A review clay");m.use_nodes=True;p=m.node_tree.nodes["Principled BSDF"];p.inputs["Base Color"].default_value=(.055,.055,.053,1);p.inputs["Roughness"].default_value=.55
    for o in bpy.data.objects:
        if o.type=="MESH":
            for s in o.material_slots:s.material=m
cam=bpy.data.objects.new("Cam",bpy.data.cameras.new("Cam"));sc.collection.objects.link(cam);sc.camera=cam
VIEWS={ # name: (ortho_scale or None, target px,py,depth, offset, lens, resolution)
 "front":(1200*S,(600,335,0),(0,-3,0),None,(1200,670)),
 "threequarter":(None,(620,360,.05),(-1.05,-1.55,.12),40,(1400,900)),
 "upper":(None,(640,170,.05),(-.18,-.62,.10),55,(1400,800)),
 "armrest":(None,(640,330,.08),(-.30,-.60,.22),55,(1400,900)),
 "lower":(None,(520,520,.06),(-.22,-.70,.12),50,(1400,900)),
 "edge":(None,(900,420,.03),(.85,-.55,.20),45,(1400,900)),
 "top":(None,(620,300,.06),(0,-.35,1.4),40,(1400,800)),
}
ortho,t,off,lens,res=VIEWS[VIEW];tgt=loc(*t);cam.location=tgt+Vector(off)
cam.rotation_euler=(tgt-cam.location).to_track_quat("-Z","Y").to_euler()
if ortho:cam.data.type="ORTHO";cam.data.ortho_scale=ortho
else:cam.data.lens=lens
sc.render.resolution_x,sc.render.resolution_y=res;sc.render.resolution_percentage=100
sc.render.filepath=OUT;sc.render.image_settings.file_format="PNG";bpy.ops.render.render(write_still=True)
