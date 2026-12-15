"""R8-F audit against the approved R4 refined master. Fresh-open (default) or --rebuild (unsaved build.py run, also compared with the saved master).
Unaffected components must equal R4 exactly (transform, base and evaluated geometry, face corners/UVs, materials, modifiers, properties).
Only the listed switchgear may be removed, rebuilt or renamed; renamed buttons keep R4's geometry; rebuilt parts face the cabin, carry
R4's finishes and sit where the PRIMARY places them; their contacts with other door parts must be a subset of the R4 originals' contacts.
Usage: blender -b --python validate.py -- OUT.json [--rebuild]"""
import sys,json
from hashlib import sha256
from pathlib import Path
sys.dont_write_bytecode=True
import bpy,numpy as np
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent;ST=D.parent
a=sys.argv[sys.argv.index("--")+1:];OUT=Path(a[0]);REBUILD="--rebuild" in a
FROZEN={"R4":("workspace/working_models/R4-front-door-refined.blend","15bb8cecfdc0fff9d011bb159792a2076d24bfa67318a4f9198f992b64ec85e2"),
 "R5-C-refined":("R5-C-refined/R5-front-seat-refined.blend","c2674a427043db534e2408c447a7800dc3718a36aa40d33fff6ed7a3695c00f8"),
 "R5-D":("R5-D/R5-D-front-seat-pair.blend","821b2a5695caad7dc71e7e80124c8984f77ac5298f912d4c11c524dae2d1d619"),
 "R6-B-refined":("R6-B-refined/R6-B-refined-rear-bench.blend","ba624e0c43720c2d842ad62b7432686eaca6d233fe487ac115b5b5fdf0b10434"),
 "R7-C1":("R7-C1/R7-C1-cockpit.blend","02a308194b0c52bbf49451dafd7a15defae87b0fabd2ade13d9566459d186250"),
 "R8-A":("R8-A/R8-A-rear-door.blend","09291cee4cebe546cd478b2678b02456596bce0fda2bfb41c95cc94f198d05a7"),
 "R8-B":("R8-B/R8-B-rear-door.blend","634fc8fce9636522d716fb013f0ab244ef8ce791ccc8f44536d2ab806f872a06"),
 "R8-C":("R8-C/R8-C-rear-door.blend","13e524eccf0d95f13d1fc7af1823d93c13370b0f0a3dd25ffbed2e429d2c9a1d"),
 "R8-D":("R8-D/R8-D-rear-door.blend","76696abbd6251fdc64e2b0af6f0a4d83ba29f3b84d20da6b0a263c9b3cc41071"),
 "R8-E":("R8-E/R8-E-front-door.blend","d51c73c89607c32a56052277c37d4832aab6d4563c9c3ff5de41d5b0bbb27631")}
REMOVED={"Driver_switch_tray","Window_switch_1","Window_switch_2","Window_switch_3","Window_switch_4","Window_switch_mark_1","Window_switch_mark_2","Window_switch_mark_3","Window_switch_mark_4","Memory_control_recess","Memory_button_1"}
REBUILT={"Passenger_switch_tray":"Driver_switch_tray","Passenger_window_switch":"Window_switch_1","Passenger_window_switch_mark":"Window_switch_mark_1","Lock_control_recess":"Memory_control_recess"}
RENAMED={"Lock_button":"Memory_button_2","Unlock_button":"Memory_button_3"}
ORIG={**REBUILT,**RENAMED}
def arr(items,name,n,dt=float):
    x=np.empty(len(items)*n,dtype=dt);items.foreach_get(name,x);return x.reshape(-1,n) if n>1 else x
def snap(rootname):
    root=bpy.data.collections[rootname];dg=bpy.context.evaluated_depsgraph_get();S={}
    for o in sorted(root.all_objects,key=lambda o:o.name):
        r={"type":o.type,"matrix":np.array(o.matrix_world),"props":{k:str(o[k]) for k in o.keys() if not k.startswith("R8F_")}}
        if o.type=="MESH":
            m=o.data;lv=arr(m.loops,"vertex_index",1,np.int64);uvs={l.name:arr(l.uv,"vector",2) for l in m.uv_layers}
            e=o.evaluated_get(dg);em=e.to_mesh();em.calc_loop_triangles()
            eco=arr(em.vertices,"co",3);mw=np.array(o.matrix_world)
            r.update(base=arr(m.vertices,"co",3),loops=lv,uv={k:v for k,v in uvs.items()},mat=arr(m.polygons,"material_index",1,np.int64),eco=eco,
                     weco=(eco@mw[:3,:3].T)+mw[:3,3],efn=arr(em.polygons,"normal",3),efa=arr(em.polygons,"area",1),tris=len(em.loop_triangles),
                     faces=[tuple(t.vertices) for t in em.loop_triangles],materials=[s.material.name for s in o.material_slots],
                     mods=[(md.type,md.name)+tuple(round(getattr(md,p),6) for p in ("thickness","offset","width","levels","render_levels","segments","weight") if hasattr(md,p)) for md in o.modifiers],
                     smooth=bool(arr(m.polygons,"use_smooth",1,bool).all()),finite=bool(np.isfinite(eco).all()))
            e.to_mesh_clear()
        S[o.name]=r
    return S,root
def rig():return {o.name:(o.type,np.array(o.matrix_world).round(9).tolist(),getattr(o.data,"lens",None),getattr(o.data,"ortho_scale",None),getattr(o.data,"energy",None)) for o in bpy.data.objects if o.type in ("CAMERA","LIGHT") or o.name=="REVIEW_GROUND"}
def graphs():return {m.name:[(n.bl_idname,[(i.name,str(i.default_value[:]) if hasattr(i.default_value,"__len__") else str(i.default_value)) for i in n.inputs if hasattr(i,"default_value")],
    [str(e.color[:]) for e in n.color_ramp.elements] if n.bl_idname=="ShaderNodeValToRGB" else None) for n in m.node_tree.nodes] for m in bpy.data.materials if m.node_tree}
def same(c,d):
    return (np.allclose(c["matrix"],d["matrix"],atol=1e-9) and c["base"].shape==d["base"].shape and np.array_equal(c["base"],d["base"]) and np.array_equal(c["loops"],d["loops"])
            and c["uv"].keys()==d["uv"].keys() and all(np.array_equal(c["uv"][k],d["uv"][k]) for k in c["uv"]) and np.array_equal(c["mat"],d["mat"]) and c["eco"].shape==d["eco"].shape
            and np.allclose(c["eco"],d["eco"],atol=1e-9) and c["materials"]==d["materials"] and c["mods"]==d["mods"] and c["smooth"]==d["smooth"] and c["props"]==d["props"])
def contacts(S,names):
    T={n:BVHTree.FromPolygons(S[n]["weco"].tolist(),S[n]["faces"]) for n in S if S[n]["type"]=="MESH"};out={}
    for n in names:out[n]=sorted(m for m in T if m!=n and T[n].overlap(T[m]))
    return out
fail=[];frozen={}
for k,(p,h) in FROZEN.items():
    s=sha256((ST/p).read_bytes()).hexdigest();frozen[k]=s==h
    if s!=h:fail.append(f"{k} master changed")
bpy.ops.wm.open_mainfile(filepath=str(ST/FROZEN["R4"][0]));C,_=snap("R4_FRONT_DOOR_MASTER");CR=rig();CG=graphs()
CC=contacts(C,set(ORIG.values())|{"Switch_deck"})
def load_candidate(saved):
    if saved:bpy.ops.wm.open_mainfile(filepath=str(D/"R8-F-passenger-front-door.blend"))
    else:sys.argv=[sys.argv[0]];exec(compile((D/"build.py").read_text(),str(D/"build.py"),"exec"),{"__name__":"r8f_rebuild","__file__":str(D/"build.py")})
    S,root=snap("R8_F_PASSENGER_FRONT_DOOR_MASTER");return S,root,rig(),graphs()
F_,root,FR,FG=load_candidate(not REBUILD)
FC=contacts(F_,set(ORIG)|{"Switch_deck"});rootprops={k:root[k] for k in root.keys() if isinstance(root[k],(str,int,float))};rootname=root.name
removed=set(C)-set(F_);added=set(F_)-set(C);kept=set(C)&set(F_)
if removed!=REMOVED|set(RENAMED.values()):fail.append(f"removed set {sorted(removed)}")
if added!=set(ORIG):fail.append(f"added set {sorted(added)}")
unchanged=[n for n in sorted(kept) if C[n]["type"]!="MESH" or same(C[n],F_[n])]
changed=sorted(set(kept)-set(unchanged))
if changed:fail.append(f"unaffected components changed: {changed}")
for n,o in RENAMED.items():
    if not same(C[o],F_[n]):fail.append(f"{n} geometry differs from R4 {o}")
new={}
for n,o in REBUILT.items():
    d,c=F_[n],C[o];facing=float((d["efn"][:,1]*d["efa"]).sum()/max(d["efa"].sum(),1e-12))
    b=lambda S,x:[S["weco"][:,x].min(),S["weco"][:,x].max()]
    new[n]={"from":o,"baseVertices":len(d["base"]),"evaluatedTriangles":d["tris"],"materials":d["materials"],"modifiers":[list(x) for x in d["mods"]],
            "worldBounds":{ax:[round(float(v),4) for v in b(d,i)] for i,ax in enumerate("xyz")},"r4Bounds":{ax:[round(float(v),4) for v in b(c,i)] for i,ax in enumerate("xyz")},
            "netNormalY":round(facing,4),"contacts":FC[n],"r4Contacts":CC[o]}
    if d["materials"]!=c["materials"] or [m[0] for m in d["mods"]]!=[m[0] for m in c["mods"]]:fail.append(f"{n}: finish or modifier stack differs from {o}")
    if not (d["finite"] and d["smooth"] and d["tris"]>0 and d["uv"]):fail.append(f"{n}: mesh data")
    if facing>.01:fail.append(f"{n}: faces point into the door")
    ren={v:k for k,v in ORIG.items()};allowed={ren.get(m,m) for m in CC[o]}
    if not set(FC[n])<=allowed|set(ORIG):fail.append(f"{n}: new contacts {sorted(set(FC[n])-allowed)}")
def inside(i,o,ax="xz",tol=1e-4):
    I,O=F_[i]["weco"],F_[o]["weco"];return all(I[:,k].min()>=O[:,k].min()-tol and I[:,k].max()<=O[:,k].max()+tol for k in ["xyz".index(x) for x in ax])
place={"switchInTray":inside("Passenger_window_switch","Passenger_switch_tray"),"markOnSwitch":inside("Passenger_window_switch_mark","Passenger_window_switch"),
       "trayWithinR4Tray":inside("Passenger_switch_tray","Passenger_switch_tray") and F_["Passenger_switch_tray"]["weco"][:,0].min()>=C["Driver_switch_tray"]["weco"][:,0].min()-1e-6 and F_["Passenger_switch_tray"]["weco"][:,0].max()<=C["Driver_switch_tray"]["weco"][:,0].max(),
       "lockButtonsInStrip":inside("Lock_button","Lock_control_recess") and inside("Unlock_button","Lock_control_recess"),
       "stripWithinR4Strip":F_["Lock_control_recess"]["weco"][:,2].max()<C["Memory_control_recess"]["weco"][:,2].max() and F_["Lock_control_recess"]["weco"][:,2].min()>=C["Memory_control_recess"]["weco"][:,2].min()-1e-6}
place={k:bool(v) for k,v in place.items()}
for k,v in place.items():
    if not v:fail.append(f"placement {k}")
if FR!=CR:fail.append("review rig differs from R4")
if FG!=CG:fail.append("material node graphs differ from R4")
pk=[{"name":i.name,"bytes":len(i.packed_file.data),"sha256":sha256(i.packed_file.data).hexdigest()} for i in bpy.data.images if i.packed_file]
if not any(p["sha256"]=="3b7e1262e0e91150a48c7baa8acecc217d70f52de2249b5336b48ea488cb8bc5" for p in pk):fail.append("PRIMARY not packed")
ident=None
if REBUILD:
    S2,_,R2,G2=load_candidate(True);ident=set(S2)==set(F_) and all(F_[n]["type"]!="MESH" or same(F_[n],S2[n]) for n in F_) and R2==FR and G2==FG
    if not ident:fail.append("rebuild differs from saved master")
M=[v for v in F_.values() if v["type"]=="MESH"]
out={"mode":"rebuild" if REBUILD else "fresh-open","blender":bpy.app.version_string,"root":rootname,"passed":not fail,"failures":fail,
 "components":len(M),"empties":sum(1 for v in F_.values() if v["type"]=="EMPTY"),"baseVertices":int(sum(len(v["base"]) for v in M)),"evaluatedTriangles":int(sum(v["tris"] for v in M)),
 "r4":{"components":sum(1 for v in C.values() if v["type"]=="MESH"),"evaluatedTriangles":int(sum(v["tris"] for v in C.values() if v["type"]=="MESH"))},
 "removed":sorted(removed),"added":sorted(added),"renamed":RENAMED,"rebuilt":new,"unchangedComponents":len([n for n in unchanged if C[n]["type"]=="MESH"]),"changedUnaffected":changed,
 "placement":place,"materialGraphsIdenticalToR4":FG==CG,"reviewRigIdenticalToR4":FR==CR,"packedReferences":pk,"frozenMasters":frozen,"identicalToSavedMaster":ident,"rootProperties":rootprops}
OUT.write_text(json.dumps(out,indent=1,sort_keys=True,default=str));print("PASSED" if not fail else "FAILED",fail[:8],out["components"],out["baseVertices"],out["evaluatedTriangles"],out["unchangedComponents"])
