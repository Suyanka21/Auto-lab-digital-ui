"""Context-only R8-B or R8-C placement (same provisional transform as R8-A) beside frozen masters; static clearance probe and Cycles context views.
Usage: blender -b --python context.py -- probe OUT.json [B|C] | render VIEW OUT.png [samples] [B|C]"""
import sys,json,math
from hashlib import sha256
from pathlib import Path
import bpy
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent;ST=D.parent
SOURCES={
 "pair":(ST/"R5-D/R5-D-front-seat-pair.blend","R5_D_FRONT_SEAT_PAIR","821b2a5695caad7dc71e7e80124c8984f77ac5298f912d4c11c524dae2d1d619"),
 "bench":(ST/"R6-B-refined/R6-B-refined-rear-bench.blend","R6_REAR_BENCH_MASTER","ba624e0c43720c2d842ad62b7432686eaca6d233fe487ac115b5b5fdf0b10434"),
 "door":(ST/"workspace/working_models/R4-front-door-refined.blend","R4_FRONT_DOOR_MASTER","15bb8cecfdc0fff9d011bb159792a2076d24bfa67318a4f9198f992b64ec85e2"),
 "cockpit":(ST/"R7-C1/R7-C1-cockpit.blend","R7_C1_COCKPIT_MASTER","02a308194b0c52bbf49451dafd7a15defae87b0fabd2ade13d9566459d186250")}
XF={"door":((0,0,math.pi/2),(-.848,-.117,.190)),"rear":((0,0,math.pi/2),(-.905,1.056,.361))}
a=sys.argv[sys.argv.index("--")+1:]
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
def place(path,name,key):
    with bpy.data.libraries.load(str(path),link=False) as (src,dst):dst.collections=[name]
    c=dst.collections[0];i=bpy.data.objects.new("Context only • "+key,None);i.instance_type="COLLECTION";i.instance_collection=c
    sc.collection.objects.link(i)
    if key in XF:i.rotation_euler,i.location=XF[key]
    return i,c
G={}
for k,(p,n,h) in SOURCES.items():
    assert sha256(p.read_bytes()).hexdigest()==h,k;G[k]=place(p,n,k)
MODELS={"B":(ST/"R8-B/R8-B-rear-door.blend","R8_B_REAR_DOOR_MASTER"),"C":(D/"R8-C-rear-door.blend","R8_C_REAR_DOOR_MASTER")}
MP=a[-1] if a[-1] in MODELS else "C"
G["rear"]=place(*MODELS[MP],"rear")
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
def world_tree(key):
    inst,c=G[key];V=[];F=[];mw0=inst.matrix_world
    for o in c.all_objects:
        if o.type!="MESH":continue
        e=o.evaluated_get(dg);m=e.to_mesh();mw=mw0@o.matrix_world;n=len(V)
        V+=[mw@v.co for v in m.vertices];F+=[tuple(n+i for i in p.vertices) for p in m.polygons];e.to_mesh_clear()
    return BVHTree.FromPolygons(V,F),V
if a[0]=="probe":
    rt,rv=world_tree("rear");out={"placement":{"yawDegrees":90,"location":list(XF["rear"][1])},"status":"provisional context placement; not an installed fit"}
    xs=[v.x for v in rv];ys=[v.y for v in rv];zs=[v.z for v in rv]
    out["worldBounds"]={"x":[min(xs),max(xs)],"y":[min(ys),max(ys)],"z":[min(zs),max(zs)]}
    for k in ("bench","pair","door","cockpit"):
        t,v=world_tree(k);step=max(1,len(rv)//60000)
        d=min((t.find_nearest(p)[3] for p in rv[::step]),default=None)
        out[k]={"intersectingFacePairs":len(rt.overlap(t)),"minVertexToSurfaceMm":round(d*1000,1)}
    b=world_tree("bench")[1];out["benchInnerX"]=min(v.x for v in b)
    Path(a[1]).write_text(json.dumps(out,indent=1));print(json.dumps(out))
else:
    VIEW,OUT=a[1],a[2];sm=int(a[3]) if len(a)>3 and a[3].isdigit() else 96
    sc.render.engine="CYCLES";sc.cycles.samples=sm;sc.cycles.use_denoising=True;sc.cycles.use_auto_tile=True;sc.cycles.tile_size=256;sc.cycles.debug_use_compact_bvh=True
    sc.view_settings.view_transform="AgX";sc.view_settings.look="AgX - Medium High Contrast";sc.view_settings.exposure=-1.3
    w=bpy.data.worlds.new("R8 context world");sc.world=w;w.use_nodes=True;w.node_tree.nodes["Background"].inputs[0].default_value=(.42,.43,.45,1);w.node_tree.nodes["Background"].inputs[1].default_value=.6
    for n,p,e,s in [("Key",(1.2,.4,2.2),600,2.),("Fill",(1.4,2.6,1.2),300,2.)]:
        l=bpy.data.lights.new(n,"AREA");l.energy=e;l.size=s;o=bpy.data.objects.new(n,l);sc.collection.objects.link(o);o.location=p
        o.rotation_euler=(Vector((-.8,.8,.7))-Vector(p)).to_track_quat("-Z","Y").to_euler()
    V={"side":((.55,1.05,1.15),(-.9,.55,.72),18),"rear3q":((.75,2.55,1.55),(-.75,.7,.65),22),"door_pair":((.35,.55,.95),(-.9,.62,.70),16),"cabin":((.62,2.45,1.42),(-.42,-.25,.72),17)}
    p,t,lens=V[VIEW];cam=bpy.data.objects.new("Cam",bpy.data.cameras.new("Cam"));sc.collection.objects.link(cam);sc.camera=cam
    cam.location=p;cam.rotation_euler=(Vector(t)-Vector(p)).to_track_quat("-Z","Y").to_euler();cam.data.lens=lens
    sc.render.resolution_x,sc.render.resolution_y=1600,1000;sc.render.filepath=OUT;bpy.ops.render.render(write_still=True)
