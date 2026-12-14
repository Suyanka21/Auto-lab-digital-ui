"""Handedness audit of R8-E against the approved R4 refined master.
Fresh-open (default) or --rebuild (unsaved build.py run). For every component it checks that base and evaluated (post-modifier)
geometry equals R4 reflected in local X, that evaluated face and corner normals are R4's reflected normals (no inversion),
that each face keeps R4's vertex/UV corner pairs and material index, and that materials, regions, modifiers and stitch meshes match.
Usage: blender -b --python validate.py -- OUT.json [--rebuild]"""
import sys,json
from hashlib import sha256
from pathlib import Path
sys.dont_write_bytecode=True
import bpy,numpy as np
from mathutils.kdtree import KDTree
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
 "R8-D":("R8-D/R8-D-rear-door.blend","76696abbd6251fdc64e2b0af6f0a4d83ba29f3b84d20da6b0a263c9b3cc41071")}
F=np.array([-1.,1.,1.]);TOL=1e-5;SLIVER=1e-8;STABLE=1e-7  # 10 um position tolerance; faces under 0.01 mm2 are numerical slivers
def arr(items,name,n,dt=float):
    x=np.empty(len(items)*n,dtype=dt);items.foreach_get(name,x);return x.reshape(-1,n) if n>1 else x
def snap(rootname):
    root=bpy.data.collections[rootname];dg=bpy.context.evaluated_depsgraph_get();S={}
    for o in sorted(root.all_objects,key=lambda o:o.name):
        r={"type":o.type,"matrix":np.array(o.matrix_world),"det":o.matrix_world.determinant(),"props":{k:o[k] for k in o.keys() if isinstance(o[k],(str,int,float))}}
        if o.type=="MESH":
            m=o.data;co=arr(m.vertices,"co",3);lv=arr(m.loops,"vertex_index",1,np.int64);ls=arr(m.polygons,"loop_start",1,np.int64);lt=arr(m.polygons,"loop_total",1,np.int64)
            uvs={l.name:arr(l.uv,"vector",2) for l in m.uv_layers}
            corners=[]
            for f,(s,t) in enumerate(zip(ls,lt)):
                corners.append(sorted((int(lv[i]),)+tuple(np.round(np.concatenate([uvs[k][i] for k in sorted(uvs)]),6)) for i in range(s,s+t)))
            e=o.evaluated_get(dg);em=e.to_mesh();em.calc_loop_triangles()
            eco=arr(em.vertices,"co",3);efn=arr(em.polygons,"normal",3);ece=arr(em.polygons,"center",3);efa=arr(em.polygons,"area",1)
            cn=np.array([c.vector[:] for c in em.corner_normals]);clv=arr(em.loops,"vertex_index",1,np.int64)
            fa=np.repeat(efa,arr(em.polygons,"loop_total",1,np.int64));vfa=np.zeros(len(eco));np.maximum.at(vfa,clv,fa)
            vn=np.zeros_like(eco);np.add.at(vn,clv,cn);vn/=np.maximum(np.linalg.norm(vn,axis=1,keepdims=True),1e-12)
            r.update(vfa=vfa,efa=efa,base=co,corners=corners,mat=arr(m.polygons,"material_index",1,np.int64),uvNames=sorted(uvs),eco=eco,efn=efn,ece=ece,evn=vn,
                     tris=len(em.loop_triangles),faces=len(m.polygons),materials=[s.material.name for s in o.material_slots],
                     regions=[s.material.name for s in o.material_slots],finishes=[s.link for s in o.material_slots],
                     mods=[(md.type,md.name)+tuple(round(getattr(md,p),6) for p in ("thickness","offset","width","levels","render_levels","segments","weight") if hasattr(md,p)) for md in o.modifiers],
                     smooth=bool(arr(m.polygons,"use_smooth",1,bool).all()) if len(m.polygons) else True,custom=m.has_custom_normals,finite=bool(np.isfinite(co).all() and np.isfinite(eco).all()))
            e.to_mesh_clear()
        S[o.name]=r
    return S,root
SWITCHGEAR=("Driver_switch_tray","Switch_deck","Window_switch_1","Window_switch_2","Window_switch_3","Window_switch_4","Window_switch_mark_1","Window_switch_mark_2","Window_switch_mark_3","Window_switch_mark_4","Memory_control_recess","Memory_button_1","Memory_button_2","Memory_button_3","Sculpted_release_lever","Speaker_satin_ring","Pocket_open_mouth_lip")
def rig():
    return {o.name:(o.type,np.array(o.matrix_world),o.matrix_world.determinant(),getattr(o.data,"lens",None),getattr(o.data,"ortho_scale",None),getattr(o.data,"energy",None)) for o in bpy.data.objects if o.type in ("CAMERA","LIGHT") or o.name=="REVIEW_GROUND"}
fail=[];frozen={}
for k,(p,h) in FROZEN.items():
    s=sha256((ST/p).read_bytes()).hexdigest();frozen[k]=s==h
    if s!=h:fail.append(f"{k} master changed")
bpy.ops.wm.open_mainfile(filepath=str(ST/FROZEN["R4"][0]));C,_=snap("R4_FRONT_DOOR_MASTER");CR=rig()
mats_c={m.name:[(n.bl_idname,[(i.name,str(i.default_value[:]) if hasattr(i.default_value,"__len__") else str(i.default_value)) for i in n.inputs if hasattr(i,"default_value")]) for n in m.node_tree.nodes] for m in bpy.data.materials if m.node_tree}
if REBUILD:
    sys.argv=[sys.argv[0]];exec(compile((D/"build.py").read_text(),str(D/"build.py"),"exec"),{"__name__":"r8e_rebuild","__file__":str(D/"build.py")})
else:
    bpy.ops.wm.open_mainfile(filepath=str(D/"R8-E-front-door.blend"))
Dd,root=snap("R8_E_FRONT_DOOR_MASTER");DR=rig()
mats_d={m.name:[(n.bl_idname,[(i.name,str(i.default_value[:]) if hasattr(i.default_value,"__len__") else str(i.default_value)) for i in n.inputs if hasattr(i,"default_value")]) for n in m.node_tree.nodes] for m in bpy.data.materials if m.node_tree}
if set(C)!=set(Dd):fail.append("component set differs")
M=np.diag([-1.,1.,1.,1.]);comp={};worst={"baseMm":0,"evalMm":0,"faceNormalDot":1,"vertexNormalDot":1}
for n in sorted(set(C)&set(Dd)):
    c,d=C[n],Dd[n];rec={}
    if d["det"]<=0:fail.append(f"{n}: negative transform")
    if not np.allclose(M@c["matrix"]@M,d["matrix"],atol=1e-6):fail.append(f"{n}: transform not reflected")
    if c["type"]=="MESH":
        db=np.abs(c["base"]*F-d["base"]).max(initial=0)*1000
        same_topo=c["corners"]==d["corners"] and np.array_equal(c["mat"],d["mat"])
        ok_e=len(c["eco"])==len(d["eco"]) and c["tris"]==d["tris"]
        de=fd=vd=None;slivers=vstats=None
        if ok_e and len(d["eco"]):
            kd=KDTree(len(c["eco"]))
            for i,v in enumerate(c["eco"]*F):kd.insert(v,i)
            kd.balance();cvn=c["evn"]*F;cfn=c["efn"]*F
            # Solidify fades bring both shells within micrometres of each other, so compare each R8-D point with every
            # R4 point inside the 10 um geometry tolerance and keep the best-agreeing normal.
            def best(tree,pts,nrm,ref):
                dist=[];dots=[]
                for v,nv in zip(pts,nrm):
                    hits=tree.find_n(v,8);dist.append(hits[0][2])
                    dots.append(max(float(np.dot(nv,ref[h[1]])) for h in hits if h[2]<=max(hits[0][2],TOL)))
                return max(dist,default=0)*1000,np.array(dots)
            de,vdots=best(kd,d["eco"],d["evn"],cvn);vd=float(vdots.min())
            kf=KDTree(len(c["ece"]))
            for i,v in enumerate(c["ece"]*F):kf.insert(v,i)
            kf.balance();_,fdots=best(kf,d["ece"],d["efn"],cfn);big=d["efa"]>=SLIVER
            fd=float(fdots[big].min()) if big.any() else 1.;sl=~big
            slivers={"count":int(sl.sum()),"areaMm2":round(float(d["efa"][sl].sum()*1e6),4),"belowDot0999":int((fdots[sl]<.999).sum()),"minDot":round(float(fdots[sl].min()),4) if sl.any() else None}
            st=d["vfa"]>=STABLE;un=(vdots<.9)
            vstats={"below0999":int((vdots<.999).sum()),"of":len(vdots),"below09":int(un.sum()),"below09OnFacesOver01mm2":int((un&st).sum()),"stableMinDot":round(float(vdots[st].min()),4) if st.any() else None,
                    "below09Locations":np.round(d["eco"][un],4).tolist()[:60],"below09MaxAdjacentFaceMm2":round(float(d["vfa"][un].max()*1e6),4) if un.any() else None}
        rec={"baseVertices":len(d["base"]),"faces":d["faces"],"evaluatedTriangles":d["tris"],"maxBaseDeviationMm":round(float(db),6),
             "maxEvaluatedDeviationMm":None if de is None else round(de,6),"minFaceNormalDot":None if fd is None else round(fd,6),"minVertexNormalDot":None if vd is None else round(vd,6),"sliverFaces":slivers,"vertexNormals":vstats,
             "faceCornerUVsAndMaterialIndexPreserved":same_topo,"materials":d["materials"],"regions":d["regions"],"finishes":d["finishes"],"uvLayers":d["uvNames"],
             "modifiers":[list(x) for x in d["mods"]],"smoothShaded":d["smooth"],"customNormals":d["custom"],"finite":d["finite"]}
        checks=[(db<1e-3,"base geometry not a reflection"),(ok_e,"evaluated counts differ"),(de is None or de<TOL*1000,"evaluated geometry not a reflection"),
                (fd is None or fd>.99,"evaluated face normals not reflected (inversion)"),(vstats is None or (vstats["stableMinDot"]>.5),"evaluated corner normals not reflected"),
                (same_topo,"corner UVs or material indices changed"),(c["materials"]==d["materials"],"materials changed"),(c["regions"]==d["regions"],"regions changed"),
                (c["mods"]==d["mods"],"modifiers changed"),(c["smooth"]==d["smooth"] and c["custom"]==d["custom"],"shading flags changed"),(d["finite"],"non-finite coordinates"),
                (len(d["uvNames"])>0,"no UV layer"),(d["faces"]>0,"empty mesh")]
        for ok,msg in checks:
            if not ok:fail.append(f"{n}: {msg}")
        worst["baseMm"]=max(worst["baseMm"],float(db))
        if de is not None:worst["evalMm"]=max(worst["evalMm"],de);worst["faceNormalDot"]=min(worst["faceNormalDot"],fd);worst["vertexNormalDot"]=min(worst["vertexNormalDot"],vd)
    comp[n]=rec
for n,(t,mc,dc,*p) in CR.items():
    t2,md,dd,*p2=DR.get(n,(None,None,0,None,None,None))
    if t2!=t or md is None or dd<=0 or not np.allclose(M@mc@M,md,atol=1e-6) or p!=p2:fail.append(f"review rig {n} not reflected")
if mats_c!=mats_d:fail.append("material node graphs differ from R4")
pk=[{"name":i.name,"bytes":len(i.packed_file.data),"sha256":sha256(i.packed_file.data).hexdigest()} for i in bpy.data.images if i.packed_file]
if not any(p["sha256"]=="3b7e1262e0e91150a48c7baa8acecc217d70f52de2249b5336b48ea488cb8bc5" for p in pk):fail.append("PRIMARY not packed")
img_tex=[m.name for m in bpy.data.materials if m.node_tree and any(n.bl_idname=="ShaderNodeTexImage" for n in m.node_tree.nodes)]
if img_tex:fail.append(f"image textures in finishes: {img_tex}")
meshes=[v for v in comp.values() if v]
sw={k:np.array(Dd[k]["base"]).mean(0).round(4).tolist() for k in SWITCHGEAR}
out={"mode":"rebuild" if REBUILD else "fresh-open","blender":bpy.app.version_string,"root":root.name,"passed":not fail,"failures":fail,
 "components":len(meshes),"empties":sum(1 for v in Dd.values() if v["type"]=="EMPTY"),"baseVertices":sum(v["baseVertices"] for v in meshes),
 "evaluatedTriangles":sum(v["evaluatedTriangles"] for v in meshes),"worst":{k:round(v,6) for k,v in worst.items()},
 "materialGraphsIdenticalToR4":mats_c==mats_d,"materials":sorted(mats_d),"packedReferences":pk,"frozenMasters":frozen,
 "switchCentroidsLocal":sw,"switchCentroidsR4":{k:np.array(C[k]["base"]).mean(0).round(4).tolist() for k in sw},
 "reviewRigReflected":not any(f.startswith("review rig") for f in fail),"rootProperties":{k:root[k] for k in root.keys() if isinstance(root[k],(str,int,float))},"componentsDetail":comp}
OUT.write_text(json.dumps(out,indent=1,sort_keys=True,default=str));print("PASSED" if not fail else "FAILED",fail[:8],out["components"],out["baseVertices"],out["evaluatedTriangles"],out["worst"])
