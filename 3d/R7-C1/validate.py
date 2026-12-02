"""Compare reopened C/C1 data, run geometric ray checks; no saves."""
from math import degrees
from pathlib import Path
import json
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from shared import *
from refine import rim_edges
from inspect_master import inventory, inspect_assembly
from mathutils import Vector
import numpy as np


def exact_cage(ob):
    h=sha256();m=ob.data
    def field(items,name,arity,dtype):
        a=np.empty(len(items)*arity,dtype=dtype)
        items.foreach_get(name,a);h.update(a.tobytes())
    field(m.vertices,"co",3,"<f4")
    field(m.edges,"vertices",2,"<i4")
    if ob.name!=DECK:field(m.edges,"use_edge_sharp",1,"?")
    field(m.loops,"vertex_index",1,"<i4")
    for name in ("loop_start","loop_total","material_index"):field(m.polygons,name,1,"<i4")
    field(m.polygons,"use_smooth",1,"?")
    for layer in m.uv_layers:
        h.update(layer.name.encode());field(layer.uv,"vector",2,"<f4")
    return h.hexdigest()


def snapshot():
    mats=regions()
    deck=bpy.data.objects[DECK]
    dg=bpy.context.evaluated_depsgraph_get()
    eo=deck.evaluated_get(dg)
    probes=[]
    for x,y in ((.0806,-.0238),(.0775,-.0268),(.0728,-.0312),(.0698,-.0009)):
        hit,p,n,i=eo.ray_cast(Vector((x,y,1)),Vector((0,0,-1)))
        assert hit
        face=eo.data.polygons[i]
        assert eo.data.materials[face.material_index]["R7C_region"]=="cw"
        probes.append({"xy":[x,y],"z":round(p.z,6),"face":i,
                       "faceNormal":[round(v,5) for v in n],
                       "cornerX":[round(eo.data.corner_normals[k].vector.x,5) for k in face.loop_indices],
                       "cornerDeviationDegrees":[round(degrees(n.angle(eo.data.corner_normals[k].vector)),2)
                                                 for k in face.loop_indices]})
    sc=bpy.context.scene
    rig=[(o.name,tuple(tuple(r) for r in o.matrix_world),
          (o.data.energy,o.data.size,o.data.color[:],o.data.shape) if o.type=="LIGHT" else
          (o.data.type,o.data.lens,o.data.ortho_scale)) for o in sc.objects if o.type in ("LIGHT","CAMERA")]
    bg=sc.world.node_tree.nodes["Background"]
    rig.extend([bg.inputs[0].default_value[:],bg.inputs[1].default_value,sc.view_settings.exposure,
                sc.view_settings.look,sc.view_settings.view_transform,sc.cycles.seed])
    return dict(inventory=inventory(),rig=rig,
                exactCages={o.name:exact_cage(o) for g in GROUPS for o in bpy.data.collections[g].objects},
                slots={o.name:[m.name for m in o.data.materials] for g in GROUPS for o in bpy.data.collections[g].objects},
                sharp={e.index for e in deck.data.edges if e.use_edge_sharp},
                tone={k:list(tone(mats[k]).default_value) for k in ("dash","console","rim","boot")},
                diffuse={k:list(m.diffuse_color) for k,m in mats.items()},
                graphs={k:graph_id(m) for k,m in mats.items()},probes=probes)


def validate():
    dest=bpy.data.filepath
    assert sha256(SOURCE.read_bytes()).hexdigest()==SOURCE_ID
    bpy.ops.wm.open_mainfile(filepath=str(SOURCE)); c=snapshot()
    bpy.ops.wm.open_mainfile(filepath=dest); c1=snapshot()
    assert all(c[k]==c1[k] for k in ("inventory","exactCages","rig","slots"))
    m=bpy.data.objects[DECK].data
    edges=rim_edges(m)
    assert len(edges)==336 and c1["sharp"]==c["sharp"].union(edges) and c["sharp"].isdisjoint(edges)
    assert all(a["faceNormal"]==b["faceNormal"] and a["z"]==b["z"] for a,b in zip(c["probes"],c1["probes"]))
    assert max(c["probes"][0]["cornerDeviationDegrees"])>40
    assert max(max(p["cornerDeviationDegrees"]) for p in c1["probes"][:3])<.1
    assert all(max(abs(x) for x in p["cornerX"])<.001 for p in c1["probes"])
    mats=regions()
    assert len(mats)==len(set(mats.values()))==21
    for field in ("graphs","tone","diffuse"):
        assert sorted(k for k in c[field] if c[field][k]!=c1[field][k])==["console","dash"]
    samples={}
    for key,path,digest in (("R5-C-refined",LEATHER,LEATHER_ID),("R5-D",SOURCES["pair"][0],SOURCES["pair"][2])):
        ref=seat_mat(path,digest)
        samples[key]=list(tone(ref).default_value)
        assert all(samples[key]==c1["tone"][k] for k in ("dash","console"))
        bpy.data.materials.remove(ref)
    for k in ("dash","console"):
        tone(mats[k]).default_value=c["tone"][k]
        assert all(graph_id(mat)==(c["graphs"][key] if key==k else c1["graphs"][key]) for key,mat in mats.items())
        tone(mats[k]).default_value=c1["tone"][k]
    root=bpy.data.collections[ROOT]
    assert root["r7cSha256"]==SOURCE_ID
    root.name="R7_B_COCKPIT_MASTER"
    measures=inspect_assembly()
    assert measures==json.loads((C/"checks.json").read_text())["assembly"]
    return {"frozenR7C":SOURCE_ID,"sameObjectStationsAndBaseCages":len(c["slots"]),
            "sameMaterialAssignments":True,"sameStudioAndCameras":True,
            "baseCoordinatesTopologyUVsAndFaceSmoothingSHA256":sha256(
                json.dumps(c1["exactCages"],sort_keys=True).encode()).hexdigest(),
            "oneShadingMesh":DECK,"sharpEdgesAdded":edges,"oldProbes":c["probes"],"newProbes":c1["probes"],
            "referenceHideTones":samples,
            "parameterChanges":{k:{s:[c[s][k],c1[s][k]] for s in ("tone","diffuse")} for k in ("dash","console")},
            "materialGraphDigests":c1["graphs"],"assembly":measures}


if __name__=="__main__":
    result=validate()
    with Path(sys.argv[-1]).open("x") as f:json.dump(result,f,sort_keys=True,indent=2);f.write("\n")
