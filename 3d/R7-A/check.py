"""Fresh-open R7-A static construction and sampled view/interface measurements."""
from hashlib import sha256
from pathlib import Path
import json
import sys
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
from cockpit import AXLE,N,V,top
from review_rig import EYE,GROUPS,ROOT,SOURCES,context
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import numpy as np


def mm(x):
    a=np.asarray(x,dtype=float)*1000
    return a.round(2).tolist()


class Part:
    def __init__(self,ob,mat):
        self.obj=ob
        self.mat=mat
        self.name=ob.name
        # Instanced bevel curves can return Blender's unavailable bound_box
        # sentinel even when they have valid tessellated geometry.
        me=ob.to_mesh()
        try:
            xyz=np.empty(len(me.vertices)*3,"f")
            me.vertices.foreach_get("co",xyz)
            world=xyz.reshape(-1,3)@np.asarray(mat)[:3,:3].T+mat.translation[:]
            self.bounds=np.array([world.min(0),world.max(0)])
        finally:ob.to_mesh_clear()
        self._tree=None

    @property
    def tree(self):
        if self._tree is None:
            me=self.obj.to_mesh()
            try:
                self._tree=BVHTree.FromPolygons([self.mat@v.co for v in me.vertices],
                    [tuple(f.vertices) for f in me.polygons])
            finally:self.obj.to_mesh_clear()
        return self._tree


def overlaps(parts,others):
    out=[]
    for a in parts:
        for b in others:
            if np.any(a.bounds[0]>b.bounds[1]) or np.any(b.bounds[0]>a.bounds[1]):continue
            if a.tree.overlap(b.tree):out.append([a.name,b.name])
    return sorted(out)


def envelope(parts):
    b=np.array([p.bounds for p in parts])
    return np.array([b[:,0].min(0),b[:,1].max(0)])


def geometry_digest(h,m):
    # OpenSubdiv may enumerate the same edge points in a different order.
    # Canonicalise by coordinates, preserving each oriented face and material.
    xyz=np.empty(len(m.vertices)*3,"f");m.vertices.foreach_get("co",xyz)
    points,index=np.unique(np.rint(xyz.astype("d").reshape(-1,3)*1e6).astype("<i4"),
                           axis=0,return_inverse=True)
    h.update(points.tobytes())
    ids=np.empty(len(m.loops),"i");m.loops.foreach_get("vertex_index",ids)
    start,size,mat=[np.empty(len(m.polygons),"i") for _ in range(3)]
    for field,arr in zip(("loop_start","loop_total","material_index"),(start,size,mat)):
        m.polygons.foreach_get(field,arr)
    for n in np.unique(size):
        sel=size==n
        loop=index[ids[start[sel,None]+np.arange(n)]]
        first=loop.argmin(axis=1)
        ordered=loop[np.arange(len(loop))[:,None],(first[:,None]+np.arange(n))%n]
        faces=np.column_stack((ordered,mat[sel])).astype("<i4")
        h.update(faces[np.lexsort(faces.T[::-1])].tobytes())


def evaluate():
    sc=bpy.context.scene
    assert sc.render.engine=="CYCLES" and sc.camera is not None
    ctx=context()
    dg=bpy.context.evaluated_depsgraph_get()
    sub=[[Part(o.evaluated_get(dg),o.matrix_world) for o in bpy.data.collections[c].objects] for c in GROUPS]
    dash,wheel,tunnel=sub
    all_parts=dash+wheel+tunnel
    by={p.name:p for p in all_parts}
    others={k:[] for k in ctx}
    for inst in dg.object_instances:
        if not inst.is_instance or inst.object.type not in ("MESH","CURVE"):continue
        key=next((k for k,(o,_) in ctx.items() if inst.parent.original==o),None)
        if key:
            # DepsgraphObjectInstance owns a transient object wrapper. Retain
            # the persistent evaluated original plus this instance's matrix.
            ev=inst.object.original.evaluated_get(dg)
            others[key].append(Part(ev,inst.matrix_world.copy()))
    assert all(others.values())
    d={p.name:p for p in others["door"]}
    seats=[envelope([p for p in others["pair"] if p.name.startswith("P • ")==passenger]) for passenger in (False,True)]
    # Use all evaluated vertices and faces (not just object counts) for clean rebuild comparison.
    h=sha256()
    for p in sorted(all_parts,key=lambda p:p.name):
        m=p.obj.to_mesh()
        try:
            h.update(p.name.encode());geometry_digest(h,m)
        finally:p.obj.to_mesh_clear()

    def ray(origin,direction,limit=5):
        hit,loc,_,_,ob,_=sc.ray_cast(dg,Vector(origin),Vector(direction).normalized(),distance=limit)
        return (ob.name,np.array(loc)) if hit else (None,None)

    sights={}
    for s in (-1,1):
        seen=[]
        for u,v in ((0,0),(-.033,0),(.033,0),(0,.031),(0,-.031)):
            target=np.array([.425+s*.088+u,-.675,.920+v])
            name,_=ray(EYE,target-EYE)
            seen.append(name)
        sights["driver-side" if s>0 else "passenger-side"]=seen
    cup_depths=[]
    for y in (-.2195,-.1145):
        name,point=ray((-.060,y,top(y)+.12),(0,0,-1))
        assert name and "cup well" in name and "floor" in name,(name,point)
        cup_depths.append(mm(top(y)-point[2]))
    axis_name,axis_point=ray(AXLE-.285*N,N)
    rim=by["Rim • variable section and thumb swell"]
    assert abs(rim.bounds.mean(axis=0)[0]-.425)<.001
    footprint={}
    for tag,x in (("driver",.425),("passenger",-.425)):
        # Horizontal probes forward from the same Y station at three heights.
        rows=[]
        for z in (.48,.62,.74):
            name,point=ray((x,-.32,z),(0,-1,0),.8)
            rows.append({"z":mm(z),"firstSurface":name,"forwardRun":mm(-.32-point[1]) if name else None})
        footprint[tag]=rows
    cushions=[p for p in others["pair"] if "cushion" in p.name.lower() or "waterfall" in p.name.lower()]
    cushions=[p for p in cushions if "stitch" not in p.name.lower()]
    assert cushions
    lid=envelope([p for p in tunnel if "Armrest lid" in p.name])
    # Name a single reference point on the door treatment. Actual door yaw,
    # opening width and the start of any wrap-around trim remain undetermined.
    trim=envelope([d["Walnut_decorative_insert"]])
    blade=by["Passenger trim blade • tapered vent transition"].bounds
    a=envelope(tunnel); r=envelope(others["bench"])
    inter={k:overlaps(all_parts,p) for k,p in others.items()}
    joins={"dashboard/console":overlaps(dash,tunnel),"dashboard/wheel":overlaps(dash,wheel),
           "wheel/console":overlaps(wheel,tunnel)}
    report={"unit":"model mm; +X driver, -Y forward, +Z up","frozenSources":{k:v[2] for k,v in SOURCES.items()},
        "evaluatedGeometrySHA256":h.hexdigest(),"objectsByCollection":dict(zip(GROUPS,map(len,sub))),
        "envelopes":{k:mm(envelope(v)) for k,v in zip(GROUPS,sub)},
        "contextTriangleSurfaceIntersections":inter,"componentTriangleSurfaceIntersections":joins,
        "wheelCentre":mm(AXLE),"driverSeatEnvelopeMidX":mm(seats[0].mean(axis=0)[0]),"columnAxisDirection":N.round(5).tolist(),
        "fromBeyondColumnRearFirstAxialHit":axis_name,"axialHitPoint":mm(axis_point) if axis_name else None,
        "driverEye":mm(EYE),"dialSightRaysCentreLeftRightTopBottom":sights,"cupDepths":cup_depths,
        "seatGapWidthAtEnvelope":mm(seats[0][0,0]-seats[1][1,0]),
        "armrestEnvelopeLateralGapToDriverPassenger":mm([seats[0][0,0]-lid[1,0],lid[0,0]-seats[1][1,0]]),
        "wheelToDriverSeatForeAftEnvelopeGap":mm(seats[0][0,1]-rim.bounds[1,1]),
        "maxTunnelWidth":mm(a[1,0]-a[0,0]),"armrestLidMaxHeight":mm(lid[1,2]),
        "highestCushionSurfaceBoundingPlane":mm(envelope(cushions)[1,2]),"cushionSelection":sorted(p.name for p in cushions),
        "rearConsoleToBenchForeAftEnvelopeGap":mm(r[0,1]-a[1,1]),
        "dashboardDoorDatum":{"doorTranslation":mm(ctx["door"][0].location),"doorYawDegrees":90,
            "endCapToDoorInnerPlaneLateralEnvelopeGap":mm(envelope(dash)[0,0]-envelope(others["door"])[1,0]),
            "doorVeneerZRange":mm(trim[:,2]),"dashBladeZRange":mm(blade[:,2]),
            "nearestForeAftEnvelopeSeparationOfTheseTrimParts":mm(trim[0,1]-blade[1,1])},
        "lowerCabinProbes":footprint,"openMountDiscrepancy":66,
        "scope":"Static evaluated-mesh surfaces in one provisional pose. Not solids containment, anthropometry, travel, door closure or installed fit."}
    assert not any(inter.values()),inter
    seat_datum=json.loads((D.parent/"R5-D/checks.json").read_text())["pairBoundsMetres"]
    for measured,side in zip(seats,("Driver","Passenger")):
        assert np.allclose(measured,seat_datum[side],atol=.001),(measured,side)
    assert r[0,1]>a[1,1]+.30
    assert len(joins["dashboard/console"])==6 and all(
        x.startswith(("Centre stack •","Stack toe •")) and y.startswith(("Deck ","Tunnel "))
        for x,y in joins["dashboard/console"])
    assert len(joins["dashboard/wheel"])==2 and all(y.startswith("Column •") for _,y in joins["dashboard/wheel"])
    assert not joins["wheel/console"] and all(45<d<80 for d in cup_depths)
    assert all(any("instrument • dish" in (n or "") for n in rays) for rays in sights.values()),sights
    return report


if __name__=="__main__":
    dest=Path(sys.argv[sys.argv.index("--")+1])
    if dest.exists():raise FileExistsError(dest)
    result=evaluate()
    dest.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
    print(json.dumps({k:v for k,v in result.items() if k not in ("cushionSelection","frozenSources")},indent=2))
