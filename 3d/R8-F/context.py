"""R8-F four-door assembly in the provisional cabin frame (context transforms only; not an installed fit). No approved master moves.
R8-F (passenger front, -X) takes R4's context transform unchanged; R8-E (+X), R8-C (-X) and R8-D (+X) keep theirs.
Usage: blender -b --python context.py -- probe OUT.json A B          (A vs B: intersecting face pairs, min vertex-to-surface)
       blender -b --python context.py -- contacts OUT.json           (front-door / seat part contacts, coordinates, penetration estimate)
       blender -b --python context.py -- datums OUT.json             (integration datums: 322 mm, mounts, door joints, glass line)
       blender -b --python context.py -- render VIEW OUT.png [samples] [--clay] [--variant] [--realize]
Views loading more than five masters always realize render-level meshes (R8-E context.py, memory); --variant applies variant.py to both front doors."""
import sys,json,math,os
from hashlib import sha256
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent;ST=D.parent;sys.path.insert(0,str(D));import variant
SOURCES={
 "pair":(ST/"R5-D/R5-D-front-seat-pair.blend","R5_D_FRONT_SEAT_PAIR","821b2a5695caad7dc71e7e80124c8984f77ac5298f912d4c11c524dae2d1d619"),
 "bench":(ST/"R6-B-refined/R6-B-refined-rear-bench.blend","R6_REAR_BENCH_MASTER","ba624e0c43720c2d842ad62b7432686eaca6d233fe487ac115b5b5fdf0b10434"),
 "door":(ST/"workspace/working_models/R4-front-door-refined.blend","R4_FRONT_DOOR_MASTER","15bb8cecfdc0fff9d011bb159792a2076d24bfa67318a4f9198f992b64ec85e2"),
 "cockpit":(ST/"R7-C1/R7-C1-cockpit.blend","R7_C1_COCKPIT_MASTER","02a308194b0c52bbf49451dafd7a15defae87b0fabd2ade13d9566459d186250"),
 "rearC":(ST/"R8-C/R8-C-rear-door.blend","R8_C_REAR_DOOR_MASTER","13e524eccf0d95f13d1fc7af1823d93c13370b0f0a3dd25ffbed2e429d2c9a1d"),
 "rearD":(ST/"R8-D/R8-D-rear-door.blend","R8_D_REAR_DOOR_MASTER","76696abbd6251fdc64e2b0af6f0a4d83ba29f3b84d20da6b0a263c9b3cc41071"),
 "frontE":(ST/"R8-E/R8-E-front-door.blend","R8_E_FRONT_DOOR_MASTER","d51c73c89607c32a56052277c37d4832aab6d4563c9c3ff5de41d5b0bbb27631"),
 "frontF":(D/"R8-F-passenger-front-door.blend","R8_F_PASSENGER_FRONT_DOOR_MASTER",None)}
XF={"door":((0,0,math.pi/2),(-.848,-.117,.190)),"frontF":((0,0,math.pi/2),(-.848,-.117,.190)),"frontE":((0,0,-math.pi/2),(.848,-.117,.190)),
    "rearC":((0,0,math.pi/2),(-.905,1.056,.361)),"rearD":((0,0,-math.pi/2),(.905,1.056,.361))}
ASM=["pair","bench","cockpit","frontF","frontE","rearC","rearD"];FRONT=["pair","frontF","frontE","cockpit"]
# camera (location, target, lens or -ortho scale), light aim ("F" front, "R" rear), rig side ("P" lights from +X onto the -X side, "E" mirror, "S" both), masters
V={"front_row":((0,.80,1.28),(0,-.55,.72),13,"F","S",FRONT),
   "front_pair_F":((.30,.62,1.02),(-.90,-.30,.64),15,"F","P",FRONT),
   "front_pair_R4":((.30,.62,1.02),(-.90,-.30,.64),15,"F","P",["pair","door","frontE","cockpit"]),
   "front_pair_E":((-.30,.62,1.02),(.90,-.30,.64),15,"F","E",FRONT),
   "rear_row":((0,.62,1.30),(0,1.32,.62),12,"R","S",["bench","rearC","rearD","pair"]),
   "driver_eye":((.37,.28,1.20),(-.55,-.75,.80),14,"F","S",FRONT),
   "passenger_eye":((-.37,.28,1.20),(.55,-.75,.80),14,"F","S",FRONT),
   "rear_eye":((.38,1.20,1.18),(-.35,-.55,.75),13,"R","S",ASM),
   "cabin":((.62,2.45,1.42),(-.42,-.25,.72),17,"R","P",ASM),
   "cabin_E":((-.62,2.45,1.42),(.42,-.25,.72),17,"R","E",ASM),
   "overview":((.55,2.55,2.35),(0,.25,.55),24,"R","S",ASM),
   "contact_F":((-.52,-.24,.52),(-.705,.035,.353),45,"F","P",["pair","frontF"]),
   "contact_E":((.52,-.24,.52),(.705,.035,.353),45,"F","E",["pair","frontE"]),
   "gap_F":((-.30,-.15,1.45),(-.78,-.80,.86),18,"F","P",["cockpit","frontF","pair"]),
   "gap_E":((.30,-.15,1.45),(.78,-.80,.86),18,"F","E",["cockpit","frontE","pair"]),
   "plan":((0,.35,4.5),(0,.35,0),-3.2,"R","S",ASM,(1100,1600)),
   "elevation":((3.2,.40,.70),(0,.40,.70),-3.0,"R","S",["pair","bench","cockpit"])}
# contact views isolate the two touching parts (contacts.json) and ring the contact point; every other part is hidden from render only
ISO={"contact_F":(-.7046,.0351,.3526),"contact_E":(.7046,.0351,.3526)}
a=sys.argv[sys.argv.index("--")+1:];MODE=a[0]
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;G={}
LOAD={"probe":a[2:4],"contacts":["pair","frontF","frontE"],"datums":ASM}.get(MODE) or V[a[1]][5]
def realize(c):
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
REALIZE=MODE=="datums" or (MODE=="render" and ("--realize" in a or len(LOAD)>5))
for k in LOAD:
    p,n,h=SOURCES[k]
    if h:assert sha256(p.read_bytes()).hexdigest()==h,k
    with bpy.data.libraries.load(str(p),link=False) as (src,dst):dst.collections=[n]
    c=dst.collections[0];i=bpy.data.objects.new("Context only • "+k,None);i.instance_type="COLLECTION";i.instance_collection=c;sc.collection.objects.link(i)
    if k in XF:i.rotation_euler,i.location=XF[k]
    G[k]=(i,c)
    if REALIZE:realize(c)
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
def meshes(key):
    inst,c=G[key]
    for o in c.all_objects:
        if o.type!="MESH":continue
        e=o.evaluated_get(dg);m=e.to_mesh();mw=inst.matrix_world@o.matrix_world
        yield o,[mw@v.co for v in m.vertices],[tuple(p.vertices) for p in m.polygons];e.to_mesh_clear()
def world(key):
    Vv=[];Fc=[]
    for o,vs,fs in meshes(key):n=len(Vv);Vv+=vs;Fc+=[tuple(n+i for i in f) for f in fs]
    return BVHTree.FromPolygons(Vv,Fc),Vv
def bnd(vs):return {x:[round(min(getattr(v,x) for v in vs),4),round(max(getattr(v,x) for v in vs),4)] for x in "xyz"}
R=lambda v:[round(c,4) for c in v]
if MODE=="probe":
    A,B=a[2],a[3];at,av=world(A);bt,bv=world(B);step=max(1,len(av)//60000)
    out={"a":A,"b":B,"intersectingFacePairs":len(at.overlap(bt)),"minVertexToSurfaceMm":round(min(bt.find_nearest(p)[3] for p in av[::step])*1000,1),"aWorldBounds":bnd(av),"bWorldBounds":bnd(bv)}
    Path(a[1]).write_text(json.dumps(out,indent=1));print(json.dumps(out))
elif MODE=="contacts":
    seat={o.name:(BVHTree.FromPolygons(vs,fs),vs,o) for o,vs,fs in meshes("pair")};out={}
    for k in ("frontF","frontE"):
        inst=G[k][0];hits=[]
        for o,dv,fs in meshes(k):
            dt=BVHTree.FromPolygons(dv,fs)
            for sn,(st,sv,so) in seat.items():
                ov=dt.overlap(st)
                if not ov:continue
                near=[v for v in dv if st.find_nearest(v)[3]<.003]
                def pen(vs,tree):  # deepest vertex behind the other part's surface (estimate; both parts are closed after Solidify)
                    d=0
                    for v in vs:
                        h,nrm,_,dist=tree.find_nearest(v)
                        if h is not None and (v-h).dot(nrm)<0:d=max(d,dist)
                    return round(d*1000,2)
                c=sum(near,Vector())/len(near) if near else None
                hits.append({"door":o.name,"seat":sn,"facePairs":len(ov),"doorVertsWithin3mm":len(near),"world":R(c) if c else None,
                  "doorLocal":R(inst.matrix_world.inverted()@c) if c else None,"seatLocal":R(c) if c else None,
                  "doorVertsBehindSeatMm":pen(dv,st),"seatVertsBehindDoorMm":pen(sv,dt),"doorPartBounds":bnd(dv),"seatPartBounds":bnd(sv)})
        out[k]=hits
    Path(a[1]).write_text(json.dumps(out,indent=1));print(json.dumps(out))
elif MODE=="datums":
    parts={k:{o.name:bnd(vs) for o,vs,fs in meshes(k)} for k in LOAD}
    whole={k:{x:[min(b[x][0] for b in parts[k].values()),max(b[x][1] for b in parts[k].values())] for x in "xyz"} for k in LOAD}
    blades={n:b for n,b in parts["cockpit"].items() if "trim blade" in n}
    gap={}
    for door in ("frontF","frontE"):
        w=next(b for n,b in parts[door].items() if n.startswith("Walnut_decorative_insert"));side=1 if whole[door]["x"][0]>0 else -1
        # R7-B measured walnut-to-blade on the passenger side; the driver side has no trim blade, so both sides also report the
        # rearmost outboard fascia part (reaching within 0.15 m of the door, so the steering wheel is excluded) at walnut height.
        same=lambda b:(b["x"][0]+b["x"][1])*side>0 and b["z"][1]>w["z"][0] and b["z"][0]<w["z"][1] and max(abs(b["x"][0]),abs(b["x"][1]))>=.65
        n,b=max(((n,b) for n,b in parts["cockpit"].items() if same(b)),key=lambda nb:nb[1]["y"][1])
        bl={k:v for k,v in blades.items() if (v["x"][0]+v["x"][1])*side>0}
        gap[door]={"doorWalnut":w,"rearmostOutboardFasciaAtWalnutHeight":n,"partBounds":b,"foreAftGapToThatPartMm":round((w["y"][0]-b["y"][1])*1000,1),
                   "trimBlade":{k:{"bounds":v,"foreAftGapMm":round((w["y"][0]-v["y"][1])*1000,1)} for k,v in bl.items()} or None}
    joint={s:{"front":f,"rear":r,"foreAftGapMm":round((whole[r]["y"][0]-whole[f]["y"][1])*1000,1),
              "topZ":{"front":whole[f]["z"][1],"rear":whole[r]["z"][1]},"bottomZ":{"front":whole[f]["z"][0],"rear":whole[r]["z"][0]},
              "outboardX":{"front":whole[f]["x"][1] if s=="+X" else whole[f]["x"][0],"rear":whole[r]["x"][1] if s=="+X" else whole[r]["x"][0]}}
           for s,f,r in (("-X","frontF","rearC"),("+X","frontE","rearD"))}
    out={"status":"provisional context placement; not an installed fit","masterWorldBounds":whole,"dashToDoorTrim":gap,"doorJoints":joint,
         "lowestPoints":{k:whole[k]["z"][0] for k in LOAD},"cockpitTrimBlades":blades}
    Path(a[1]).write_text(json.dumps(out,indent=1));print(json.dumps({k:out[k] for k in ("dashToDoorTrim","doorJoints","lowestPoints")}))
else:
    VIEW,OUT=a[1],a[2];sm=int(a[3]) if len(a)>3 and a[3].isdigit() else 96
    if "--variant" in a:
        var=variant.make(next(m for m in bpy.data.materials if m.name.startswith("R4_MASTER_Cognac_Padded_Leather")))
        print("variant slots",{k:variant.apply(G[k][1],var) for k in ("frontF","frontE","door") if k in G})
    if "--clay" in a:
        m=bpy.data.materials.new("R8 review clay");m.use_nodes=True;p=m.node_tree.nodes["Principled BSDF"];p.inputs["Base Color"].default_value=(.08,.08,.078,1);p.inputs["Roughness"].default_value=.55
        for o in bpy.data.objects:
            if o.type=="MESH":
                for s in o.material_slots:s.material=m
    sc.render.engine="CYCLES";sc.cycles.samples=sm;sc.cycles.use_denoising=True;sc.cycles.use_auto_tile=True;sc.cycles.tile_size=256;sc.cycles.debug_use_compact_bvh=True
    sc.view_settings.view_transform="AgX";sc.view_settings.look="AgX - Medium High Contrast";sc.view_settings.exposure=-1.3
    w=bpy.data.worlds.new("R8 context world");sc.world=w;w.use_nodes=True;w.node_tree.nodes["Background"].inputs[0].default_value=(.42,.43,.45,1);w.node_tree.nodes["Background"].inputs[1].default_value=.6
    p,t,lens,aim,rig,_,*res=V[VIEW];sides={"P":[(1,1.)],"E":[(-1,1.)],"S":[(1,.5),(-1,.5)]}[rig]
    dy=0 if aim=="R" else -1.173  # R8-C/R8-D context rig; front views shift it forward by the rear-to-front door spacing (R8-E)
    for sx,k in sides:
        for n,lp,e,s in [("Key",(1.2,.4,2.2),600,2.),("Fill",(1.4,2.6,1.2),300,2.)]:
            l=bpy.data.lights.new(n,"AREA");l.energy=e*k;l.size=s;o=bpy.data.objects.new(n,l);sc.collection.objects.link(o);o.location=(sx*lp[0],lp[1]+dy,lp[2])
            o.rotation_euler=(Vector((-.8*sx,.8+dy,.7))-Vector(o.location)).to_track_quat("-Z","Y").to_euler()
    if VIEW in ISO:
        for o in bpy.data.objects:
            if o.type=="MESH":o.hide_render=not("Recline paddle" in o.name or o.name.startswith("Pocket_open_mouth_lip"))
        rm=bpy.data.materials.new("Annotation • contact ring");rm.use_nodes=True;nt=rm.node_tree;nt.nodes.remove(nt.nodes["Principled BSDF"])
        em=nt.nodes.new("ShaderNodeEmission");em.inputs[0].default_value=(1,.05,.02,1);em.inputs[1].default_value=4;nt.links.new(em.outputs[0],nt.nodes["Material Output"].inputs[0])
        bpy.ops.mesh.primitive_torus_add(major_radius=.014,minor_radius=.0008,location=ISO[VIEW]);ring=bpy.context.object;ring.data.materials.append(rm)
        ring.rotation_euler=(Vector(p)-Vector(ISO[VIEW])).to_track_quat("Z","Y").to_euler()
    cam=bpy.data.objects.new("Cam",bpy.data.cameras.new("Cam"));sc.collection.objects.link(cam);sc.camera=cam
    cam.location=p;cam.rotation_euler=(Vector(t)-Vector(p)).to_track_quat("-Z","Y").to_euler()
    if lens<0:cam.data.type="ORTHO";cam.data.ortho_scale=-lens
    else:cam.data.lens=lens
    sc.render.resolution_x,sc.render.resolution_y=res[0] if res else (1600,1000);sc.render.resolution_percentage=int(os.environ.get("R8F_PCT","100"));sc.render.filepath=OUT;bpy.ops.render.render(write_still=True)
