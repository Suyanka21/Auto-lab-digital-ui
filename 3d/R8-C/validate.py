"""Fresh-open audit of the saved R8-C master, or (--rebuild) of an unsaved rebuild from refine.py; reports geometry and material deltas against R8-B.
Usage: blender -b --python validate.py -- OUT.json [--rebuild]"""
import sys,json,math
from hashlib import sha256
from pathlib import Path
sys.dont_write_bytecode=True
import bpy,numpy as np
D=Path(__file__).resolve().parent;ST=D.parent;REPO=ST.parent
a=sys.argv[sys.argv.index("--")+1:];OUT=Path(a[0]);REBUILD="--rebuild" in a
FROZEN={"R4":("workspace/working_models/R4-front-door-refined.blend","15bb8cecfdc0fff9d011bb159792a2076d24bfa67318a4f9198f992b64ec85e2"),
 "R5-D":("R5-D/R5-D-front-seat-pair.blend","821b2a5695caad7dc71e7e80124c8984f77ac5298f912d4c11c524dae2d1d619"),
 "R6-B-refined":("R6-B-refined/R6-B-refined-rear-bench.blend","ba624e0c43720c2d842ad62b7432686eaca6d233fe487ac115b5b5fdf0b10434"),
 "R8-B":("R8-B/R8-B-rear-door.blend","634fc8fce9636522d716fb013f0ab244ef8ce791ccc8f44536d2ab806f872a06"),
 "R5-C-refined":("R5-C-refined/R5-front-seat-refined.blend","c2674a427043db534e2408c447a7800dc3718a36aa40d33fff6ed7a3695c00f8"),
 "R8-A":("R8-A/R8-A-rear-door.blend","09291cee4cebe546cd478b2678b02456596bce0fda2bfb41c95cc94f198d05a7"),
 "R7-C1":("R7-C1/R7-C1-cockpit.blend","02a308194b0c52bbf49451dafd7a15defae87b0fabd2ade13d9566459d186250")}
REGIONS={"upholstery_primary","upholstery_secondary","trim","stitching","structure","metal","speaker","switchgear","recess","lens"}
if REBUILD:
    sys.argv=[sys.argv[0]];exec(compile((D/"refine.py").read_text(),str(D/"refine.py"),"exec"),{"__name__":"r8c_rebuild","__file__":str(D/"refine.py")})
else:
    bpy.ops.wm.open_mainfile(filepath=str(D/"R8-C-rear-door.blend"))
def cage(o):
    h=sha256();m=o.data
    for items,name,n,dt in [(m.vertices,"co",3,"<f4"),(m.loops,"vertex_index",1,"<i4"),(m.polygons,"loop_start",1,"<i4"),(m.polygons,"material_index",1,"<i4")]:
        x=np.empty(len(items)*n,dtype=dt);items.foreach_get(name,x);h.update(np.round(x,6).astype(dt).tobytes() if dt=="<f4" else x.tobytes())
    for l in m.uv_layers:x=np.empty(len(l.uv)*2,dtype="<f4");l.uv.foreach_get("vector",x);h.update(np.round(x,6).astype("<f4").tobytes())
    h.update(json.dumps([[md.type,md.name] for md in o.modifiers]).encode());return h.hexdigest()
root=bpy.data.collections["R8_C_REAR_DOOR_MASTER"];dg=bpy.context.evaluated_depsgraph_get()
objs=sorted([o for o in root.all_objects if o.type=="MESH"],key=lambda o:o.name)
fail=[];comp={};tris=0;base=0
for o in objs:
    m=o.data;co=np.empty(len(m.vertices)*3);m.vertices.foreach_get("co",co)
    e=o.evaluated_get(dg);em=e.to_mesh();em.calc_loop_triangles();t=len(em.loop_triangles)
    eco=np.empty(len(em.vertices)*3);em.vertices.foreach_get("co",eco);e.to_mesh_clear()
    reg=[s.material.get("R8C_region") if s.material else None for s in o.material_slots]
    fin=[s.material.get("R8C_finish") if s.material else None for s in o.material_slots]
    rec={"collection":o.users_collection[0].name,"baseVertices":len(m.vertices),"faces":len(m.polygons),"evaluatedTriangles":t,
         "uvLayers":len(m.uv_layers),"regions":reg,"finishes":fin,"materials":[s.material.name for s in o.material_slots],"modifiers":[md.type for md in o.modifiers],"cage":cage(o),
         "provenance":o.get("design_source"),"dimensionStatus":o.get("dimension_status")}
    comp[o.name]=rec;tris+=t;base+=len(m.vertices)
    if not (np.isfinite(co).all() and np.isfinite(eco).all()):fail.append(o.name+": non-finite")
    if not reg or None in reg or not set(reg)<=REGIONS:fail.append(o.name+": material region")
    if not o.name.startswith(("Insert_double","Armrest_upper_double")) and rec["uvLayers"]<1:fail.append(o.name+": no UV")
    if None in fin:fail.append(o.name+": no R8-C finish")
    if len(m.polygons)==0:fail.append(o.name+": empty")
    if rec["provenance"]!="approved rear-door PRIMARY":fail.append(o.name+": provenance")
stitch={o.name:{"hits":o.get("surface_projected_stitches"),"skipped":o.get("skipped_outside_surface")} for o in bpy.data.collections["08 • Stitching"].objects}
for k,v in stitch.items():
    if not v["hits"]:fail.append(k+": no stitches")
regions_used=sorted({r for c in comp.values() for r in c["regions"]})
missing=REGIONS-set(regions_used)
if missing:fail.append("unused regions "+str(sorted(missing)))
out={"mode":"rebuild" if REBUILD else "fresh-open","blender":bpy.app.version_string,"root":root.name,
 "groups":[c.name for c in root.children],"components":len(objs),"baseVertices":base,"evaluatedTriangles":tris,
 "regionsUsed":regions_used,"materials":{m.name:{"region":m.get("R8C_region"),"finish":m.get("R8C_finish"),"users":m.users} for m in bpy.data.materials if m.get("R8C_finish")},
 "landmarks":{o.name:{"location":[round(x,5) for x in o.location],"referencePixel":list(o["reference_pixel"])} for o in bpy.data.collections["09 • Landmarks (not rendered)"].objects},
 "rootProperties":{k:root[k] for k in root.keys()},"stitching":stitch,"componentsDetail":comp}
if not REBUILD:
    im=[i for i in bpy.data.images if i.packed_file]
    pk=[{"name":i.name,"bytes":len(i.packed_file.data),"sha256":sha256(i.packed_file.data).hexdigest()} for i in im]
    out["packedReferences"]=pk
    if not any(p["sha256"]=="70531b1ed2d7a7f82c7414e126f90500b0d1f1a9722e56f0341c853f4043f728" for p in pk):fail.append("primary not packed")
    out["frozenMasters"]={k:{"path":"3d/"+p,"sha256":sha256((ST/p).read_bytes()).hexdigest(),"expected":h} for k,(p,h) in FROZEN.items()}
    for k,v in out["frozenMasters"].items():
        if v["sha256"]!=v["expected"]:fail.append(k+" changed")
A=json.loads((ST/"R8-B/audit.json").read_text())["componentsDetail"];ch=json.loads(root["R8C_changes"])
delta={"unchanged":sorted(k for k in comp if k in A and A[k]["cage"]==comp[k]["cage"]),"changedCage":sorted(k for k in comp if k in A and A[k]["cage"]!=comp[k]["cage"]),
 "added":sorted(k for k in comp if k not in A),"removed":sorted(k for k in A if k not in comp)}
out["deltaVsR8B"]=delta
if set(delta["changedCage"]+delta["added"]+delta["removed"])!=set(ch):fail.append("recorded changes differ from measured delta")
# finishes stay procedural and editable: no image textures other than packed reference images, every finish key independent
imgs=[n.image.name for m in bpy.data.materials if m.node_tree for n in m.node_tree.nodes if n.type=="TEX_IMAGE" and n.image]
if imgs:fail.append("image textures in materials "+str(imgs))
fins={}
for m in bpy.data.materials:
    if m.get("R8C_finish"):fins.setdefault(m["R8C_finish"],[]).append(m.name)
dup=[k for k,v in fins.items() if len(v)>1]
if dup:fail.append("finish keys shared by several materials "+str(dup))
def tone(n):
    g=bpy.data.materials[n].node_tree.nodes.get("Cognac finish");return [round(x,4) for x in g.inputs["Hide tone"].default_value[:3]] if g else None
out["finishKeys"]=fins;out["cognacTone"]={n:tone(n) for v in fins.values() for n in v if tone(n)}
out["failures"]=fail;out["passed"]=not fail
OUT.write_text(json.dumps(out,indent=1,sort_keys=True));print("PASSED" if not fail else "FAILED",fail,len(objs),base,tris)
