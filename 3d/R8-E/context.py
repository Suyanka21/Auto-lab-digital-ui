"""Context-only placement of the R4/R8-E front-door pair with the R8-C/R8-D rear doors, R5-D seats, R6-B-refined bench and
R7-C1 cockpit (provisional transforms, not installed fit). R8-E uses the reflection of R4's context transform in world X:
yaw -90 deg at (+0.848, -0.117, 0.190) m. No approved master is moved.
Usage: blender -b --python context.py -- probe OUT.json KEY | render VIEW OUT.png [samples]
One probe process per neighbour (pair, bench, door, cockpit, rearC, rearD) keeps memory inside the 7.8 GiB VM; merge with probe_merge.py."""
import sys,json,math
from hashlib import sha256
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent;ST=D.parent
SOURCES={
 "pair":(ST/"R5-D/R5-D-front-seat-pair.blend","R5_D_FRONT_SEAT_PAIR","821b2a5695caad7dc71e7e80124c8984f77ac5298f912d4c11c524dae2d1d619"),
 "bench":(ST/"R6-B-refined/R6-B-refined-rear-bench.blend","R6_REAR_BENCH_MASTER","ba624e0c43720c2d842ad62b7432686eaca6d233fe487ac115b5b5fdf0b10434"),
 "door":(ST/"workspace/working_models/R4-front-door-refined.blend","R4_FRONT_DOOR_MASTER","15bb8cecfdc0fff9d011bb159792a2076d24bfa67318a4f9198f992b64ec85e2"),
 "cockpit":(ST/"R7-C1/R7-C1-cockpit.blend","R7_C1_COCKPIT_MASTER","02a308194b0c52bbf49451dafd7a15defae87b0fabd2ade13d9566459d186250"),
 "rearC":(ST/"R8-C/R8-C-rear-door.blend","R8_C_REAR_DOOR_MASTER","13e524eccf0d95f13d1fc7af1823d93c13370b0f0a3dd25ffbed2e429d2c9a1d"),
 "rearD":(ST/"R8-D/R8-D-rear-door.blend","R8_D_REAR_DOOR_MASTER","76696abbd6251fdc64e2b0af6f0a4d83ba29f3b84d20da6b0a263c9b3cc41071"),
 "frontE":(D/"R8-E-front-door.blend","R8_E_FRONT_DOOR_MASTER",None)}
XF={"door":((0,0,math.pi/2),(-.848,-.117,.190)),"frontE":((0,0,-math.pi/2),(.848,-.117,.190)),
    "rearC":((0,0,math.pi/2),(-.905,1.056,.361)),"rearD":((0,0,-math.pi/2),(.905,1.056,.361))}
ALL=list(SOURCES);FRONT=["pair","door","frontE","cockpit"]
# camera (location, target, lens), light aim ("F" front doors, "R" rear doors), side rig (+1, -1 or symmetric), loaded masters
V={"front_row":((0,.80,1.28),(0,-.55,.72),13,"F","S",FRONT),
   "front_pair_E":((-.30,.62,1.02),(.90,-.30,.64),15,"F","E",FRONT),
   "front_pair_R4":((.30,.62,1.02),(-.90,-.30,.64),15,"F","R4",FRONT),
   "rear_row":((0,.62,1.30),(0,1.32,.62),12,"R","S",["bench","rearC","rearD","pair"]),
   "cabin":((.62,2.45,1.42),(-.42,-.25,.72),17,"R","R4",ALL),
   "cabin_E":((-.62,2.45,1.42),(.42,-.25,.72),17,"R","E",ALL),
   "overview":((.55,2.55,2.35),(0,.25,.55),24,"R","S",ALL)}
a=sys.argv[sys.argv.index("--")+1:]
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
G={}
LOAD=["frontE",a[2]] if a[0]=="probe" else V[a[1]][5]
def realize(c):
    # Render-only memory measure for the nine-master views: each mesh is replaced by its evaluated render-level geometry
    # (modifier render settings, all data layers kept) so Blender holds one copy instead of original + evaluated. Masters are not saved.
    obs=[o for o in c.all_objects if o.type=="MESH"]
    for o in obs:
        for m in o.modifiers:
            m.show_viewport=m.show_render
            if m.type=="SUBSURF":m.levels=m.render_levels
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
    for o in obs:
        if not o.modifiers:continue
        old=o.data;o.data=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg);o.modifiers.clear()
        if old.users==0:bpy.data.meshes.remove(old)
REALIZE=a[0]=="render" and "--realize" in a
for k,(p,n,h) in ((k,SOURCES[k]) for k in LOAD):
    if h:assert sha256(p.read_bytes()).hexdigest()==h,k
    with bpy.data.libraries.load(str(p),link=False) as (src,dst):dst.collections=[n]
    c=dst.collections[0];i=bpy.data.objects.new("Context only • "+k,None);i.instance_type="COLLECTION";i.instance_collection=c;sc.collection.objects.link(i)
    if k in XF:i.rotation_euler,i.location=XF[k]
    G[k]=(i,c)
    if REALIZE:realize(c)
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
def world(key):
    inst,c=G[key];Vv=[];Fc=[]
    for o in c.all_objects:
        if o.type!="MESH":continue
        e=o.evaluated_get(dg);m=e.to_mesh();mw=inst.matrix_world@o.matrix_world;n=len(Vv)
        Vv+=[mw@v.co for v in m.vertices];Fc+=[tuple(n+i for i in p.vertices) for p in m.polygons];e.to_mesh_clear()
    return BVHTree.FromPolygons(Vv,Fc),Vv
if a[0]=="probe":
    k=a[2];et,ev=world("frontE");t,tv=world(k);step=max(1,len(ev)//60000)
    out={"neighbour":k,"placement":{"yawDegrees":round(math.degrees(XF["frontE"][0][2])),"location":list(XF["frontE"][1])},
         "intersectingFacePairs":len(et.overlap(t)),"minVertexToSurfaceMm":round(min(t.find_nearest(p)[3] for p in ev[::step])*1000,1)}
    if k=="door":out["pairWorldMirrorMaxDeviationMm"]=round(max(t.find_nearest(Vector((-p.x,p.y,p.z)))[3] for p in ev[::step])*1000,4)
    if k in ("rearD","door","pair","cockpit"):out[k+"WorldBounds"]={x:[min(getattr(v,x) for v in tv),max(getattr(v,x) for v in tv)] for x in "xyz"}
    out["frontEWorldBounds"]={x:[min(getattr(v,x) for v in ev),max(getattr(v,x) for v in ev)] for x in "xyz"}
    Path(a[1]).write_text(json.dumps(out,indent=1));print(json.dumps(out))
else:
    VIEW,OUT=a[1],a[2];sm=int(a[3]) if len(a)>3 else 96
    sc.render.engine="CYCLES";sc.cycles.samples=sm;sc.cycles.use_denoising=True;sc.cycles.use_auto_tile=True;sc.cycles.tile_size=256;sc.cycles.debug_use_compact_bvh=True
    sc.view_settings.view_transform="AgX";sc.view_settings.look="AgX - Medium High Contrast";sc.view_settings.exposure=-1.3
    w=bpy.data.worlds.new("R8 context world");sc.world=w;w.use_nodes=True;w.node_tree.nodes["Background"].inputs[0].default_value=(.42,.43,.45,1);w.node_tree.nodes["Background"].inputs[1].default_value=.6
    p,t,lens,aim,rig,_=V[VIEW];sides={"R4":[(1,1.)],"E":[(-1,1.)],"S":[(1,.5),(-1,.5)]}[rig]
    # The R8-C/R8-D context rig, reused unchanged for rear views; front views shift the same rig forward by 1.17 m (rear-to-front door spacing).
    dy=0 if aim=="R" else -1.173
    for sx,k in sides:
        for n,lp,e,s in [("Key",(1.2,.4,2.2),600,2.),("Fill",(1.4,2.6,1.2),300,2.)]:
            l=bpy.data.lights.new(n,"AREA");l.energy=e*k;l.size=s;o=bpy.data.objects.new(n,l);sc.collection.objects.link(o);o.location=(sx*lp[0],lp[1]+dy,lp[2])
            o.rotation_euler=(Vector((-.8*sx,.8+dy,.7))-Vector(o.location)).to_track_quat("-Z","Y").to_euler()
    cam=bpy.data.objects.new("Cam",bpy.data.cameras.new("Cam"));sc.collection.objects.link(cam);sc.camera=cam
    cam.location=p;cam.rotation_euler=(Vector(t)-Vector(p)).to_track_quat("-Z","Y").to_euler();cam.data.lens=lens
    sc.render.resolution_x,sc.render.resolution_y=1600,1000;sc.render.filepath=OUT;bpy.ops.render.render(write_still=True)
