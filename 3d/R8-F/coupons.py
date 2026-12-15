"""Cognac consistency for R8-F (R8-C/R8-E coupons.py, unchanged pad, camera, lights and exposure; only the material changes).
Materials are appended from the frozen approved masters (hash-checked) and the R8-F master; r8f-variant is variant.py applied to R8-F's cognac.
Usage: blender -b --python coupons.py -- OUTDIR [K_R K_G K_B]  (optional scale overrides variant.K for calibration)
Usage: blender -b --python coupons.py -- OUTDIR"""
import sys,json
from hashlib import sha256
from pathlib import Path
import bpy
from mathutils import Vector
D=Path(__file__).resolve().parent;ST=D.parent
a=sys.argv[sys.argv.index("--")+1:];OUT=Path(a[0]);KO=tuple(float(x) for x in a[1:4]) if len(a)>3 else None
sys.path.insert(0,str(D));import variant
OUT.mkdir(parents=True,exist_ok=True)
SRC={"r8f-door":(D/"R8-F-passenger-front-door.blend",None,"R4_MASTER_Cognac_Padded_Leather"),
     "r8e-door":(ST/"R8-E/R8-E-front-door.blend","d51c73c89607c32a56052277c37d4832aab6d4563c9c3ff5de41d5b0bbb27631","R4_MASTER_Cognac_Padded_Leather"),
     "r4-door":(ST/"workspace/working_models/R4-front-door-refined.blend","15bb8cecfdc0fff9d011bb159792a2076d24bfa67318a4f9198f992b64ec85e2","R4_MASTER_Cognac_Padded_Leather"),
     "r8c-door":(ST/"R8-C/R8-C-rear-door.blend","13e524eccf0d95f13d1fc7af1823d93c13370b0f0a3dd25ffbed2e429d2c9a1d","Door / cognac hide"),
     "r8d-door":(ST/"R8-D/R8-D-rear-door.blend","76696abbd6251fdc64e2b0af6f0a4d83ba29f3b84d20da6b0a263c9b3cc41071","Door / cognac hide"),
     "r5c-surround":(ST/"R5-C-refined/R5-front-seat-refined.blend","c2674a427043db534e2408c447a7800dc3718a36aa40d33fff6ed7a3695c00f8","Cognac • surrounds"),
     "r5d-surround":(ST/"R5-D/R5-D-front-seat-pair.blend","821b2a5695caad7dc71e7e80124c8984f77ac5298f912d4c11c524dae2d1d619","Cognac • surrounds"),
     "r7c1-dashboard":(ST/"R7-C1/R7-C1-cockpit.blend","02a308194b0c52bbf49451dafd7a15defae87b0fabd2ade13d9566459d186250","Dashboard / cognac hide"),
     "r7c1-console":(ST/"R7-C1/R7-C1-cockpit.blend","02a308194b0c52bbf49451dafd7a15defae87b0fabd2ade13d9566459d186250","Console / cognac hide")}
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
mats={}
for k,(p,h,name) in SRC.items():
    if h:assert sha256(p.read_bytes()).hexdigest()==h,k
    with bpy.data.libraries.load(str(p),link=False) as (_,dst):dst.materials=[name]
    m=dst.materials[0];m.name=k;mats[k]=m
mats["r8f-variant"]=variant.make(mats["r8f-door"],KO or variant.K,"r8f-variant")
SRC["r8f-variant"]=(D/"variant.py",None,variant.NAME+" (K=%s)"%list(KO or variant.K))
sc.render.engine="CYCLES";sc.cycles.device="CPU";sc.cycles.samples=32;sc.cycles.use_denoising=True;sc.cycles.seed=17
sc.view_settings.view_transform="AgX";sc.view_settings.look="AgX - Medium High Contrast";sc.view_settings.exposure=-1.3
w=bpy.data.worlds.new("R8 review world");sc.world=w;w.use_nodes=True;w.node_tree.nodes["Background"].inputs[0].default_value=(.42,.43,.45,1);w.node_tree.nodes["Background"].inputs[1].default_value=.55
def light(name,p,e,size,aim):
    l=bpy.data.lights.new(name,"AREA");l.energy=e;l.size=size;o=bpy.data.objects.new(name,l);sc.collection.objects.link(o);o.location=p
    o.rotation_euler=(Vector(aim)-Vector(p)).to_track_quat("-Z","Y").to_euler()
c0=Vector((0,0,0))
light("Key",c0+Vector((-.9,-1.6,1.1)),260,1.4,c0);light("Fill",c0+Vector((1.2,-1.8,.2)),110,1.8,c0);light("Top",c0+Vector((0,-.6,1.6)),90,1.2,c0)
bpy.ops.mesh.primitive_cube_add(size=1);ob=bpy.context.object
for v in ob.data.vertices:v.co.x*=.096;v.co.y*=.015;v.co.z*=.055
b=ob.modifiers.new("Padded turn","BEVEL");b.width=.006;b.segments=8;ob.modifiers.new("Flat face","WEIGHTED_NORMAL")
cam=bpy.data.objects.new("Cam",bpy.data.cameras.new("Cam"));sc.collection.objects.link(cam);sc.camera=cam
cam.location=(.03,-.30,.08);cam.rotation_euler=(Vector((0,0,0))-cam.location).to_track_quat("-Z","Y").to_euler()
cam.data.type="ORTHO";cam.data.ortho_scale=.123;sc.render.resolution_x,sc.render.resolution_y=480,300;sc.render.resolution_percentage=100
ob.data.materials.append(mats["r8f-door"]);res={}
for k,m in mats.items():
    dest=OUT/(k+".png")
    if dest.exists():raise FileExistsError(dest)
    ob.data.materials[0]=m;sc.render.filepath=str(dest.resolve());bpy.ops.render.render(write_still=True)
    im=bpy.data.images.load(str(dest));px=list(im.pixels);W,H=im.size
    acc=[0,0,0];n=0
    for y in range(H//2-40,H//2+40):
        for x in range(W//2-80,W//2+80):
            i=(y*W+x)*4;acc=[acc[c]+px[i+c] for c in range(3)];n+=1
    res[k]={"centreMeanRGB8":[round(c/n*255,1) for c in acc],"material":SRC[k][2],"source":str(SRC[k][0].relative_to(ST))}
(OUT/"coupons.json").write_text(json.dumps(res,indent=1));print(json.dumps(res))
