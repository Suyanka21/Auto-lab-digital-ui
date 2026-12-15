"""Fresh-open and deterministic geometry checks, with selected construction probes."""
from hashlib import sha256
from math import dist
from pathlib import Path
import sys
import json
import bpy
import bmesh
from bpy_extras.object_utils import world_to_camera_view
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

D = Path(__file__).resolve().parent
sys.path[:0] = [str(D),str(D.parents[1]/".agents/skills/autolab-premium-cabin-modeling/scripts")]
import audit_master
from build import MASTER, inputs


def joints(objects, dg, roof):
    parts = [o for o in objects if o.type=="MESH"]
    trees = {o.name:BVHTree.FromObject(o,dg) for o in parts}
    edges = {o.name:[] for o in parts}
    for i,a in enumerate(parts):
        for b in parts[:i]:
            if trees[a.name].overlap(trees[b.name]):
                edges[a.name].append(b.name)
                edges[b.name].append(a.name)
    connected = set()
    stack = [roof.name]
    while stack:
        name = stack.pop()
        if name not in connected:
            connected.add(name)
            stack.extend(edges[name])
    detached = sorted(set(edges)-connected)
    assert not detached, detached
    gaps = {}
    for label in ("Visors","Assist grips","Command pod"):
        clearance = []
        for o in bpy.data.collections["R9A • "+label].objects:
            for v in o.evaluated_get(dg).data.vertices:
                x,y,z = v.co
                top = trees[roof.name].ray_cast((x,y,2),(0,0,-1))[0]
                clearance.append(top.z-z)
        gaps[label] = round(1000*min(clearance),2)
        assert gaps[label]>0, (label,gaps)
    return dict(connectedMeshes=len(connected),backClearanceMm=gaps,
                seatedInLiner=sorted(edges[roof.name]))


def signature(m):
    h = sha256()
    for data, attr, width, dtype in [(m.vertices,"co",3,np.float32),
                                     (m.loops,"vertex_index",1,np.int32),
                                     (m.polygons,"loop_start",1,np.int32),
                                     (m.uv_layers.active.data,"uv",2,np.float32)]:
        vals = np.empty(len(data)*width,dtype=dtype)
        data.foreach_get(attr,vals)
        assert np.isfinite(vals).all()
        h.update(vals.tobytes())
    return h.hexdigest()


def reprojection(sc, anchors):
    marks = json.loads((D/"landmarks.json").read_text())
    sc.render.resolution_x,sc.render.resolution_y = 2752,1536
    used = set()
    errors = []
    for centre in anchors:
        u,v,depth = world_to_camera_view(sc,sc.camera,Vector(centre)*.001)
        assert depth > 0
        pixel = (2752*u,1536*(1-v))
        error, index = min((dist(pixel,p),i) for i,p in enumerate(marks))
        assert index not in used and error < .5
        used.add(index)
        errors.append(error)
    return dict(distinctCandidates=len(used),maxPx=round(max(errors),3),
                meanPx=round(sum(errors)/len(errors),3))


def inspect():
    refs = inputs()
    sc = bpy.context.scene
    r = audit_master.audit(MASTER)
    assert r["passed"],r["errors"]
    r.pop("source")
    for ref in refs[:2]:
        assert bpy.data.images[ref.name].packed_file.data == ref.read_bytes()
    objects = bpy.data.collections[MASTER].all_objects
    dg = bpy.context.evaluated_depsgraph_get()
    for row in r["objects"]:
        o = objects[row["name"]]
        assert o.matrix_world.is_identity and not o.hide_render
        row["baseHash"] = signature(o.data)
        m = o.evaluated_get(dg).data
        row["evaluatedHash"] = signature(m)
        bm = bmesh.new()
        bm.from_mesh(m)
        assert all(e.is_manifold and e.is_contiguous for e in bm.edges), o.name
        assert bm.calc_volume(signed=True)>0, o.name
        bm.free()
    assert sum("swept grip" in o.name for o in objects)==4
    assert sum("folded visor" in o.name for o in objects)==2
    r["interfaceCentresM"] = {o.name:list(o.location) for o in objects if o.type=="EMPTY"}
    assert len(r["interfaceCentresM"]) == 6
    roof = bpy.data.collections["R9A • Lining"].objects[0]
    r["joints"] = joints(objects,dg,roof)
    tree = BVHTree.FromObject(roof,dg)
    pane = BVHTree.FromObject(objects["Moonroof • inset smoke panel"],dg)
    probes = []
    for x in (-.38,0,.38):
        for y in (-.25,0,.23):
            origin = Vector((x,y,1.25))
            assert tree.ray_cast(origin,(0,0,1))[0] is None
            hit = pane.ray_cast(origin,(0,0,1))[0]
            assert hit is not None
            probes.append(list(hit))
    r["throughOpeningToPanelM"] = probes
    r["sectionsMm"] = []
    for x,y in [(0,.4),(.45,.4),(.64,.4),(.72,.4),(0,.885),(0,1.35),(0,1.62)]:
        pt,n,*_ = tree.ray_cast((x,y,1.15),(0,0,1))
        back = tree.ray_cast((x,y,1.8),(0,0,-1))[0]
        assert n.z<0 and back.z>pt.z
        r["sectionsMm"].append([round(c*1000,2) for c in (*pt,back.z-pt.z)])
    # Distinguish the transverse lighting boundary in plan-clay from a split liner.
    light = sc.objects["Aisle"]
    samples = [tree.ray_cast((0,y/1000,1.15),(0,0,1))[0] for y in range(940,991)]
    plane = light.matrix_world.inverted()
    crossing = min(samples,key=lambda p: abs((plane @ p).z))
    step = max(abs(a.z-b.z) for a,b in zip(samples,samples[1:]))
    assert step < .0002 and abs((plane @ crossing).z) < .001
    r["rearBand"] = dict(aislePlaneYmm=round(1000*crossing.y,1),
                         maxZChangePerMm=round(1000*step,4))
    tips = bpy.data.collections["R9A • Fibre tips"].objects[0]
    strength = tips.active_material.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    assert not tips["enabled"] and strength.default_value == 0
    original = tips["intensity"]
    transitions = []
    for enabled, value in [(True,2.),(True,4.),(False,original)]:
        tips["enabled"],tips["intensity"] = enabled,value
        tips.update_tag()
        bpy.context.view_layer.update()
        transitions.append(strength.default_value)
        assert signature(roof.evaluated_get(dg).data) == next(o["evaluatedHash"] for o in r["objects"] if o["name"]==roof.name)
    assert transitions == [2,4,0],transitions
    verts = tips.data.vertices
    anchors = []
    for i in range(0,len(verts),30):
        p = sum((verts[j].co for j in range(i+10,i+20)),Vector())/10
        h,n,_,dist = tree.find_nearest(p)
        assert dist<.00035 and (p-h).dot(n)>0 and n.z<-.73, i
        assert pane.ray_cast(p,(0,0,1))[0] is None
        anchors.append([round(c*1000,4) for c in p])
    assert len(anchors)==tips["traced"]+tips["inferred"] and tips["traced"]>0
    r["fibres"] = dict(traced=tips["traced"],inferred=tips["inferred"],testStrengths=transitions,
                       centresMmTraceFirst=anchors,
                       reprojection=reprojection(sc,anchors[:tips["traced"]]))
    return r


if __name__ == "__main__":
    dest,*baseline = sys.argv[sys.argv.index("--")+1:]
    report = inspect()
    Path(dest).write_text(json.dumps(report,indent=1,ensure_ascii=False)+"\n")
    if baseline:
        assert report == json.loads(Path(baseline[0]).read_text()),"Rebuild differs"
    print("PASS",report["meshComponents"],report["baseVertices"],report["evaluatedTriangles"],
          "rebuild comparison:",bool(baseline))
