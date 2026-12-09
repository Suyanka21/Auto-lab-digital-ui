"""Mirror-matched Cycles review renders for R8-D: R8-C's review rig (cameras, targets, lights, exposure, clay) reflected in local X,
so an R8-D render is directly comparable with a horizontally flipped R8-C render. Usage: blender -b --python review.py -- VIEW OUT samples mat|clay [D|C]
(C renders the R8-C master with the original, unreflected rig.)"""
import sys,math
from pathlib import Path
import bpy
from mathutils import Vector
D=Path(__file__).resolve().parent
a=sys.argv[sys.argv.index("--")+1:];VIEW,OUT=a[0],a[1];SAMPLES=int(a[2]) if len(a)>2 else 96;CLAY=len(a)>3 and a[3]=="clay"
EXPOSURE=-1.3 # finish views only: brings the R8 clay rig to the irradiance of the R7 cockpit finish rig; clay views unchanged
MS={"C":D.parent/"R8-C/R8-C-rear-door.blend","D":D/"R8-D-rear-door.blend"};MP=a[4] if len(a)>4 else "D";bpy.ops.wm.open_mainfile(filepath=str(MS[MP]))
FX=-1 if MP=="D" else 1
S=.00120
def loc(px,py,d):return Vector((FX*(px-620)*S,-d,(632-py)*S))
def mx(v):return Vector((FX*v[0],v[1],v[2]))
sc=bpy.context.scene;sc.render.engine="CYCLES";sc.cycles.device="CPU";sc.cycles.samples=SAMPLES;sc.cycles.use_denoising=True
sc.cycles.use_auto_tile=True;sc.cycles.tile_size=256;sc.cycles.debug_use_compact_bvh=True
sc.view_settings.view_transform="AgX";sc.view_settings.look="AgX - Medium High Contrast"
if not CLAY:sc.view_settings.exposure=EXPOSURE
w=bpy.data.worlds.new("R8 review world");sc.world=w;w.use_nodes=True;w.node_tree.nodes["Background"].inputs[0].default_value=(.42,.43,.45,1);w.node_tree.nodes["Background"].inputs[1].default_value=.55
def light(name,p,e,size,aim):
    l=bpy.data.lights.new(name,"AREA");l.energy=e;l.size=size;o=bpy.data.objects.new(name,l);sc.collection.objects.link(o);o.location=p
    o.rotation_euler=(Vector(aim)-Vector(p)).to_track_quat("-Z","Y").to_euler()
c0=loc(600,335,0)
light("Key",c0+mx((-.9,-1.6,1.1)),260,1.4,c0);light("Fill",c0+mx((1.2,-1.8,.2)),110,1.8,c0);light("Top",c0+mx((0,-.6,1.6)),90,1.2,c0)
if CLAY:
    m=bpy.data.materials.new("R8 review clay");m.use_nodes=True;p=m.node_tree.nodes["Principled BSDF"];p.inputs["Base Color"].default_value=(.055,.055,.053,1);p.inputs["Roughness"].default_value=.55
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
 "insert":(None,(392,340,.05),(-.10,-.42,.07),60,(1400,900)),
 "bezel":(None,(590,180,.046),(-.06,-.30,.06),70,(1400,900)),
 "armrear":(None,(925,375,.07),(.30,-.44,.12),55,(1400,900)),
 "pocket":(None,(560,520,.05),(-.08,-.50,.34),45,(1400,900)),
 "handle":(None,(505,178,.046),(-.05,-.24,.07),70,(1400,900)),
 "speaker":(None,(420,500,.05),(-.10,-.42,.22),50,(1400,900)),
 "grain":(None,(520,262,.07),(-.04,-.17,.05),70,(1400,900)),
 "walnut":(None,(640,182,.046),(.03,-.20,.03),75,(1400,900)),
 "switch":(None,(580,336,.10),(-.06,-.22,.10),70,(1400,900)),
}
ortho,t,off,lens,res=VIEWS[VIEW];tgt=loc(*t);cam.location=tgt+mx(off)
cam.rotation_euler=(tgt-cam.location).to_track_quat("-Z","Y").to_euler()
if ortho:cam.data.type="ORTHO";cam.data.ortho_scale=ortho
else:cam.data.lens=lens
sc.render.resolution_x,sc.render.resolution_y=res;sc.render.resolution_percentage=100
sc.render.filepath=OUT;sc.render.image_settings.file_format="PNG";bpy.ops.render.render(write_still=True)
