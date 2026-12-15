"""Fresh-open audit plus a constrained, measured delta from the pinned R9-A."""
import json
from pathlib import Path
import sys
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils.bvhtree import BVHTree
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from derive import BASE, D, SOURCE, X, Y, build, displacement, inputs
import audit
import projection

LINER = "Canopy • wrapped aperture and returns"
TIPS = "Fibre tips • edit loose islands"


def array(data, field="co", size=3):
    a = np.empty(len(data)*size, np.float32)
    data.foreach_get(field, a)
    return a.reshape(-1,size)


def mm(p):
    return [round(float(c)*1000,4) for c in p]


def hardware(sc, dg, parts):
    roof = BVHTree.FromObject(sc.objects[LINER],dg)
    tips = BVHTree.FromObject(sc.objects[TIPS],dg)
    trees = {o.name:BVHTree.FromObject(o,dg) for o in parts}
    evidence = {}
    for o in parts:
        name = o.name
        tree = trees[name]
        assert not tree.overlap(tips), name
        touch = bool(roof.overlap(tree))
        if "foot" in name:
            assert touch, name
            assert tree.overlap(trees[name.replace("foot","hinge")]), name
        if "hinge" in name:
            assert tree.overlap(trees[name.split(" hinge")[0]+" • swept grip"]), name
        vs = array(o.evaluated_get(dg).data.vertices)
        reserve = min(build.width(y*1000)-abs(x)*1000 for x,y,z in vs)
        assert reserve > 65, name
        gap = min(roof.ray_cast((x,y,2),(0,0,-1))[0].z-z for x,y,z in vs)
        assert gap > .007, name
        evidence[name] = dict(boundsCentreMm=mm((vs.min(0)+vs.max(0))/2),
                              backClearanceMm=round(float(gap)*1000,3),
                              sideReserveMm=round(float(reserve),2), touchesLiner=touch)
    centres = {}
    for row in ("Rear Driver","Rear Passenger"):
        pts = []
        for o in parts:
            if o.name.startswith(row):
                for vertex in o.evaluated_get(dg).data.vertices:
                    u,v,_ = world_to_camera_view(sc, sc.camera, vertex.co)
                    pts.append((1400*u,1400*1536/2752*(1-v)))
        centre = (np.min(pts,0)+np.max(pts,0))/2
        centres[row] = [round(float(c),2) for c in centre]
    return dict(parts=evidence, projectedBoundsCentresPx=centres)


def snapshot():
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = 2752,1536
    dg = bpy.context.evaluated_depsgraph_get()
    grips = [o for o in bpy.data.collections["R9A • Assist grips"].objects
             if o.name.startswith("Rear ")]
    assert len(grips)==10
    data = {k:sc.objects[k].data for k in (LINER,TIPS)}
    rig = {o.name:([list(r) for r in o.matrix_world],
                   o.data.lens if o.type=="CAMERA" else (o.data.energy,o.data.size))
           for o in sc.objects if o.type in {"CAMERA","LIGHT"}}
    return (hardware(sc,dg,grips), {k:array(m.vertices) for k,m in data.items()},
            {k:array(m.uv_layers.active.data,"uv",2) for k,m in data.items()}, rig)


def compare(report):
    old = json.loads((BASE/"audit.json").read_text())
    for key in ("meshComponents","baseVertices","evaluatedTriangles","interfaceCentresM",
                "throughOpeningToPanelM","sectionsMm","rearBand","joints","images"):
        assert report[key] == old[key], key
    assert projection.study() == json.loads((D/"projection.json").read_text())
    after, new, uv, rig = snapshot()
    bpy.ops.wm.open_mainfile(filepath=str(SOURCE))
    before, base, old_uv, old_rig = snapshot()
    assert old_rig == rig
    original = {o["name"]:o for o in old["objects"]}
    changes = []
    for row in report["objects"]:
        name = row["name"]
        prev = original[name]
        assert all(prev[k]==row[k] for k in prev if not k.endswith("Hash")),name
        if row!=prev:
            changes.append(name)
    assert set(changes) == {LINER,TIPS,*before["parts"]}
    for k in uv:
        assert np.array_equal(uv[k],old_uv[k])
    dz = new[LINER]-base[LINER]
    assert not dz[:,:2].any()
    changed = np.nonzero(dz[:,2])[0]
    half = len(dz)//2
    assert np.array_equal(dz[:half],dz[half:])
    for index in changed:
        x,y,z = base[LINER][index]*1000
        assert 510 < abs(x) < 740 and 680 < y < 1120
        assert abs(displacement(float(x),float(y))-1000*dz[index,2]) < .001
    moved = np.where((base[TIPS]!=new[TIPS]).reshape(-1,90).any(1))[0].tolist()
    assert moved == [251,277,285,317], moved
    tips = []
    for i in moved:
        a,b = [row["fibres"]["centresMmTraceFirst"][i] for row in (old,report)]
        tips.append(dict(index=i, source="trace" if i<old["fibres"]["traced"] else "inferred",
                         beforeMm=a, afterMm=b, deltaMm=[round(y-x,4) for x,y in zip(a,b)]))
    for key in ("traced","inferred","testStrengths"):
        assert report["fibres"][key] == old["fibres"][key]
    assert len(report["fibres"]["centresMmTraceFirst"]) == 321
    for label,target in (("Rear Driver",285),("Rear Passenger",1136)):
        a,b = [s["projectedBoundsCentresPx"][label][0] for s in (before,after)]
        assert abs(b-target) < abs(a-target)
    return dict(changed=changes, unchanged=len(original)-len(changes),
                liner=dict(changedVertices=len(changed),minMm=mm(base[LINER][changed].min(0)),
                           maxMm=mm(base[LINER][changed].max(0)),
                           maxAbsDeltaZmm=round(float(abs(dz).max())*1000,4)),
                movedTips=tips, rearStationsAbsXYmm=[[649,945],[X,Y]], before=before, after=after)


if __name__ == "__main__":
    dest,*expected = sys.argv[sys.argv.index("--")+1:]
    inputs()
    report = audit.inspect()
    report["delta"] = compare(report)
    if expected:
        assert report == json.loads(Path(expected[0]).read_text()),"audit mismatch"
    Path(dest).write_text(json.dumps(report,indent=1,ensure_ascii=False)+"\n")
    print("PASS",report["meshComponents"],"meshes;",len(report["delta"]["changed"]),
          "changed; matched published audit:",bool(expected))
