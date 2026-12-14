"""Diagnostic: which R4 / R8-E door parts touch which R5-D seat parts at the provisional context transforms (scene check, not fit).
Usage: blender -b --python probe_seat.py -- out.json"""
import sys,json,math
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent;ST=D.parent
SRC={"pair":(ST/"R5-D/R5-D-front-seat-pair.blend","R5_D_FRONT_SEAT_PAIR"),
 "R4":(ST/"workspace/working_models/R4-front-door-refined.blend","R4_FRONT_DOOR_MASTER"),
 "R8E":(D/"R8-E-front-door.blend","R8_E_FRONT_DOOR_MASTER")}
XF={"R4":((0,0,math.pi/2),(-.848,-.117,.190)),"R8E":((0,0,-math.pi/2),(.848,-.117,.190))}
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;G={}
for k,(p,n) in SRC.items():
    with bpy.data.libraries.load(str(p),link=False) as (s,d):d.collections=[n]
    c=d.collections[0];i=bpy.data.objects.new(k,None);i.instance_type="COLLECTION";i.instance_collection=c;sc.collection.objects.link(i)
    if k in XF:i.rotation_euler,i.location=XF[k]
    G[k]=(i,c)
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
def parts(k):
    i,c=G[k];r={}
    for o in c.all_objects:
        if o.type!="MESH":continue
        e=o.evaluated_get(dg);m=e.to_mesh();mw=i.matrix_world@o.matrix_world
        V=[mw@v.co for v in m.vertices];F=[tuple(p.vertices) for p in m.polygons];e.to_mesh_clear()
        r[o.name]=(BVHTree.FromPolygons(V,F),V)
    return r
P=parts("pair");out={}
for k in ("R4","R8E"):
    hits=[]
    for dn,(dt,dv) in parts(k).items():
        for sn,(st,sv) in P.items():
            ov=dt.overlap(st)
            if not ov:continue
            near=[v for v in dv if (st.find_nearest(v)[3])<0.003]
            hits.append({"door":dn,"seat":sn,"facePairs":len(ov),"doorVertsWithin3mm":len(near),
              "where":[round(sum(getattr(v,a) for v in near)/len(near),3) for a in "xyz"] if near else None})
    out[k]=hits
Path(sys.argv[-1]).write_text(json.dumps(out,indent=1));print(json.dumps(out))
