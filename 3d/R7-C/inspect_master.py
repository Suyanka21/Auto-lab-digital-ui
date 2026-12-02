"""Fresh-open preservation, region independence and static checks. Never saves."""
from pathlib import Path
from hashlib import sha256
import json
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from geometry import D, B, SOURCE, bpy, GROUPS
from finishes import LEATHER_ID, LEATHER
from inspect_cockpit import inspect as inspect_assembly
from check import geometry_digest
import bmesh

AIRBAG="Airbag pad • tapered unbranded shield"
DECK="Console deck • paired cup well floors and selector seat"


def inventory():
    cages={}; stations={}
    for g in GROUPS:
        for ob in bpy.data.collections[g].objects:
            h=sha256();geometry_digest(h,ob.data)
            cages[ob.name]=h.hexdigest()
            stations[ob.name]=(g,tuple(tuple(v) for v in ob.matrix_world))
    return cages,stations


def graph_id(m):
    """Fingerprint socket defaults, group references and wiring (not UI positions)."""
    seen=set(); h=sha256()
    def tree(t):
        if t.name in seen:return
        seen.add(t.name)
        for n in sorted(t.nodes,key=lambda n:n.name):
            h.update(repr((n.name,n.bl_idname,tuple(getattr(n,k,None) for k in
                ("operation","noise_dimensions","feature","distance","invert")))).encode())
            for v in n.inputs:
                d=getattr(v,"default_value",None)
                if d is not None:
                    h.update(repr((v.identifier,list(d) if hasattr(d,"__len__") and not isinstance(d,str) else d)).encode())
            if n.type=="VALTORGB":
                h.update(repr([(e.position,e.color[:]) for e in n.color_ramp.elements]).encode())
            if n.type=="GROUP":tree(n.node_tree)
        h.update(repr(sorted((l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier)
                             for l in t.links)).encode())
    tree(m.node_tree)
    return h.hexdigest()


def inspect():
    file=Path(bpy.data.filepath)
    assert sha256((B/"R7-B-cockpit.blend").read_bytes()).hexdigest()==SOURCE
    assert sha256(LEATHER.read_bytes()).hexdigest()==LEATHER_ID
    bpy.ops.wm.open_mainfile(filepath=str(B/"R7-B-cockpit.blend"))
    original,stations=inventory()
    bpy.ops.wm.open_mainfile(filepath=str(file))
    corrected,now=inventory()
    changed=sorted(n for n in original if original[n]!=corrected[n])
    assert changed==[AIRBAG,DECK] and all(now[n]==s for n,s in stations.items())
    added=sorted(set(corrected)-set(original))
    assert len(added)==6 and all(n.startswith("Topstitch /") for n in added)
    deck=bmesh.new();deck.from_mesh(bpy.data.objects[DECK].data)
    seam=[e for e in deck.edges if all(abs(v.co.y+.418)<1e-6 for v in e.verts)]
    assert len(seam)==48 and all(len(e.link_faces)==2 for e in seam)
    deck.free()
    regions={}; assigned={}
    for g in GROUPS:
        for ob in bpy.data.collections[g].objects:
            for m in ob.data.materials:
                k=m["R7C_region"]
                assert k not in regions or regions[k]==m
                regions[k]=m
            assigned[ob.name]=[m.name for m in ob.data.materials]
    assert len(regions)==21 and len(set(regions.values()))==len(regions)
    hashes={k:graph_id(m) for k,m in regions.items()}
    for key in ("dash","console","rim","boot"):
        inp=regions[key].node_tree.nodes["Cognac finish"].inputs["Hide tone"]
        saved=inp.default_value[:]
        inp.default_value=(.01,.07,.2,1)
        assert [k for k,m in regions.items() if graph_id(m)!=hashes[k]]==[key]
        inp.default_value=saved
    assert all(graph_id(m)==hashes[k] for k,m in regions.items())
    assert all(im.packed_file for im in bpy.data.images if im.source=="FILE")
    root=bpy.data.collections["R7_C_COCKPIT_MASTER"]
    assert root["r7bSha256"]==SOURCE
    # The frozen inspector looks up its root by name; alias it IN MEMORY ONLY.
    root.name="R7_B_COCKPIT_MASTER"
    measures=inspect_assembly()
    root.name="R7_C_COCKPIT_MASTER"
    before=json.loads((B/"checks.json").read_bytes())
    for k,v in measures.items():
        if k not in ("evaluatedSHA256","meshCounts"):
            assert v==before[k],(k,v,before[k])
    return {"r7b":SOURCE,"leatherSource":LEATHER_ID,"unchangedObjectStations":len(stations),
            "changedSourceCages":changed,"forwardLandWeldedEdges":48,
            "topstitches":{n:bpy.data.objects[n]["stitches"] for n in added},
            "materialGraphs":dict(sorted(hashes.items())),"materialSlots":dict(sorted(assigned.items())),
            "independentHideToneTests":["dash","console","rim","boot"],"assembly":measures}


if __name__=="__main__":
    result=inspect()
    with Path(sys.argv[-1]).open("x") as f:json.dump(result,f,indent=2,sort_keys=True); f.write("\n")
