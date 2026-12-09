"""Context-only placement of the R8-C/R8-D rear-door pair beside the frozen seats, R4 door and R7-C1 cockpit (provisional transforms, not installed fit).
R8-D uses the reflection of R8-C's context transform in world X: yaw -90 deg at (+0.905, 1.056, 0.361) m.
Usage: blender -b --python context.py -- probe OUT.json KEY | render VIEW OUT.png [samples]
One probe process per neighbour (bench, pair, door, cockpit, rearC) keeps memory inside the 7.8 GiB VM; merge with probe_merge.py."""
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
 "rearD":(D/"R8-D-rear-door.blend","R8_D_REAR_DOOR_MASTER",None)}
XF={"door":((0,0,math.pi/2),(-.848,-.117,.190)),"rearC":((0,0,math.pi/2),(-.905,1.056,.361)),"rearD":((0,0,-math.pi/2),(.905,1.056,.361))}
a=sys.argv[sys.argv.index("--")+1:]
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
G={}
LOAD=["rearD",a[2]] if a[0]=="probe" else list(SOURCES)
for k,(p,n,h) in ((k,SOURCES[k]) for k in LOAD):
    if h:assert sha256(p.read_bytes()).hexdigest()==h,k
    with bpy.data.libraries.load(str(p),link=False) as (src,dst):dst.collections=[n]
    c=dst.collections[0];i=bpy.data.objects.new("Context only • "+k,None);i.instance_type="COLLECTION";i.instance_collection=c;sc.collection.objects.link(i)
    if k in XF:i.rotation_euler,i.location=XF[k]
    G[k]=(i,c)
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
def world(key):
    inst,c=G[key];V=[];Fc=[]
    for o in c.all_objects:
        if o.type!="MESH":continue
        e=o.evaluated_get(dg);m=e.to_mesh();mw=inst.matrix_world@o.matrix_world;n=len(V)
        V+=[mw@v.co for v in m.vertices];Fc+=[tuple(n+i for i in p.vertices) for p in m.polygons];e.to_mesh_clear()
    return BVHTree.FromPolygons(V,Fc),V
if a[0]=="probe":
    k=a[2];rt,rv=world("rearD");t,tv=world(k);step=max(1,len(rv)//60000)
    out={"neighbour":k,"placement":{"yawDegrees":round(math.degrees(XF["rearD"][0][2])),"location":list(XF["rearD"][1])},
         "intersectingFacePairs":len(rt.overlap(t)),"minVertexToSurfaceMm":round(min(t.find_nearest(p)[3] for p in rv[::step])*1000,1)}
    if k=="rearD" or k=="rearC":
        out["pairWorldMirrorMaxDeviationMm"]=round(max(t.find_nearest(Vector((-p.x,p.y,p.z)))[3] for p in rv[::step])*1000,4)
    if k=="bench":out["benchX"]=[min(v.x for v in tv),max(v.x for v in tv)]
    xs=[v.x for v in rv];ys=[v.y for v in rv];zs=[v.z for v in rv];out["rearDWorldBounds"]={"x":[min(xs),max(xs)],"y":[min(ys),max(ys)],"z":[min(zs),max(zs)]}
    Path(a[1]).write_text(json.dumps(out,indent=1));print(json.dumps(out))
else:
    VIEW,OUT=a[1],a[2];sm=int(a[3]) if len(a)>3 else 96
    sc.render.engine="CYCLES";sc.cycles.samples=sm;sc.cycles.use_denoising=True;sc.cycles.use_auto_tile=True;sc.cycles.tile_size=256;sc.cycles.debug_use_compact_bvh=True
    sc.view_settings.view_transform="AgX";sc.view_settings.look="AgX - Medium High Contrast";sc.view_settings.exposure=-1.3
    w=bpy.data.worlds.new("R8 context world");sc.world=w;w.use_nodes=True;w.node_tree.nodes["Background"].inputs[0].default_value=(.42,.43,.45,1);w.node_tree.nodes["Background"].inputs[1].default_value=.6
    # R8-C context rig; "_D" views reflect it in world X; symmetric views use both reflections at half energy.
    V={"side":((.55,1.05,1.15),(-.9,.55,.72),18,"C"),"door_pair":((.35,.55,.95),(-.9,.62,.70),16,"C"),"cabin":((.62,2.45,1.42),(-.42,-.25,.72),17,"C"),
       "side_D":((-.55,1.05,1.15),(.9,.55,.72),18,"D"),"door_pair_D":((-.35,.55,.95),(.9,.62,.70),16,"D"),"cabin_D":((-.62,2.45,1.42),(.42,-.25,.72),17,"D"),
       "rear_row":((0,.62,1.30),(0,1.32,.62),12,"S"),"rear_high":((0,2.05,2.25),(0,.45,.45),15,"S")}
    p,t,lens,rig=V[VIEW];sides={"C":[(1,1.)],"D":[(-1,1.)],"S":[(1,.5),(-1,.5)]}[rig]
    for sx,k in sides:
        for n,lp,e,s in [("Key",(1.2,.4,2.2),600,2.),("Fill",(1.4,2.6,1.2),300,2.)]:
            l=bpy.data.lights.new(n,"AREA");l.energy=e*k;l.size=s;o=bpy.data.objects.new(n,l);sc.collection.objects.link(o);o.location=(sx*lp[0],lp[1],lp[2])
            o.rotation_euler=(Vector((-.8*sx,.8,.7))-Vector(o.location)).to_track_quat("-Z","Y").to_euler()
    cam=bpy.data.objects.new("Cam",bpy.data.cameras.new("Cam"));sc.collection.objects.link(cam);sc.camera=cam
    cam.location=p;cam.rotation_euler=(Vector(t)-Vector(p)).to_track_quat("-Z","Y").to_euler();cam.data.lens=lens
    sc.render.resolution_x,sc.render.resolution_y=1600,1000;sc.render.filepath=OUT;bpy.ops.render.render(write_still=True)
