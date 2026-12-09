"""Geometry and material delta R8-B -> R8-C, written to delta.json from the two saved masters (no rendering).
Usage: blender -b --python delta.py -- OUT.json"""
import sys,json
from hashlib import sha256
from pathlib import Path
import bpy
D=Path(__file__).resolve().parent;ST=D.parent
OUT=Path(sys.argv[sys.argv.index("--")+1:][0])
SRC=ST/"R8-B/R8-B-rear-door.blend";SRC_ID="634fc8fce9636522d716fb013f0ab244ef8ce791ccc8f44536d2ab806f872a06"
assert sha256(SRC.read_bytes()).hexdigest()==SRC_ID
B=json.loads((ST/"R8-B/audit.json").read_text())["componentsDetail"];C=json.loads((D/"audit.json").read_text())["componentsDetail"]
def snap(path,root):
    bpy.ops.wm.open_mainfile(filepath=str(path));dg=bpy.context.evaluated_depsgraph_get();r={}
    for o in bpy.data.collections[root].all_objects:
        if o.type!="MESH":continue
        e=o.evaluated_get(dg);em=e.to_mesh();em.calc_loop_triangles();t=len(em.loop_triangles);e.to_mesh_clear();m=o.data
        mods=[]
        for md in o.modifiers:
            s={"type":md.type}
            for k in ("levels","render_levels","thickness","offset","use_even_offset","width","segments","limit_method","angle_limit"):
                if hasattr(md,k):v=getattr(md,k);s[k]=round(v,6) if isinstance(v,float) else v
            mods.append(s)
        r[o.name]={"collection":o.users_collection[0].name,"baseVertices":len(m.vertices),"faces":len(m.polygons),"evaluatedTriangles":t,
          "modifierSettings":mods,"allFacesSmooth":all(p.use_smooth for p in m.polygons),
          "sharpEdges":sum(1 for x in m.attributes.get("sharp_edge").data if x.value) if m.attributes.get("sharp_edge") else 0,
          "customNormals":m.has_custom_normals,"materials":[s.material.name if s.material else None for s in o.material_slots],
          "location":[round(x,6) for x in o.location],"rotation":[round(x,6) for x in o.rotation_euler]}
    return r,bpy.data.collections[root]
b,_=snap(SRC,"R8_B_REAR_DOOR_MASTER");c,root=snap(D/"R8-C-rear-door.blend","R8_C_REAR_DOOR_MASTER")
ch=json.loads(root["R8C_changes"]);objs={};same=[]
for n in sorted(set(b)|set(c)):
    geo=n not in b or n not in c or B[n]["cage"]!=C[n]["cage"]
    if geo:
        objs[n]={**ch[n],"R8-B":b.get(n),"R8-C":c.get(n),"cageChanged":n in b and n in c,
                 "modifiersChanged":bool(b.get(n) and c.get(n) and b[n]["modifierSettings"]!=c[n]["modifierSettings"])}
    else:
        assert b[n]["location"]==c[n]["location"] and b[n]["rotation"]==c[n]["rotation"],n
        same.append({"object":n,"materialR8B":b[n]["materials"],"materialR8C":c[n]["materials"]})
tot=lambda s,k:sum(v[k] for v in s.values())
out={"source":{"checkpoint":"R8-B","sha256":SRC_ID},"geometryChanges":objs,"geometryUnchanged":same,
 "materialsReplaced":"every R8-B zoning placeholder material is replaced by an R8-C finish; see MATERIALS.md and audit.json finishKeys",
 "totals":{k:{"R8-B":tot(b,k),"R8-C":tot(c,k)} for k in ("baseVertices","faces","evaluatedTriangles")}|{"components":{"R8-B":len(b),"R8-C":len(c)}}}
OUT.write_text(json.dumps(out,indent=1,sort_keys=True));print("DELTA",len(objs),len(same),out["totals"])
