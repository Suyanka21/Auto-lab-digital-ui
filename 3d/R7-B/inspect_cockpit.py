"""Reopen, inspect evaluated geometry in frozen context, and test the parting line."""
from pathlib import Path
from hashlib import sha256
import json
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from workshop import *
from check import Part,envelope,overlaps,geometry_digest,mm
from review_rig import context,EYE,SOURCES
from mathutils import Vector


def inspect():
    scene=bpy.context.scene
    root=bpy.data.collections["R7_B_COCKPIT_MASTER"]
    assert scene.render.engine=="CYCLES" and root["sourceSha256"]==sha256((A/"R7-A-cockpit.blend").read_bytes()).hexdigest()
    ctx=context();dg=bpy.context.evaluated_depsgraph_get()
    groups=[[Part(o.evaluated_get(dg),o.matrix_world) for o in bpy.data.collections[g].objects] for g in GROUPS]
    d,w,c=groups;parts=d+w+c;by={p.name:p for p in parts}
    assert len(by)==len(parts) and all(p.obj.type=="MESH" for p in parts)
    others={n:[] for n in SOURCES}
    for ins in dg.object_instances:
        if not ins.is_instance or ins.object.type not in ("CURVE","MESH"):continue
        k=next((k for k,(ob,_) in ctx.items() if ins.parent.original==ob),None)
        if k:others[k].append(Part(ins.object.original.evaluated_get(dg),ins.matrix_world.copy()))
    assert all(others.values())
    h=sha256()
    for p in sorted(parts,key=lambda p:p.name):
        m=p.obj.to_mesh()
        try:h.update(p.name.encode());geometry_digest(h,m)
        finally:p.obj.to_mesh_clear()
    def ray(start,dir,length=3):
        hit,loc,_,_,obj,_=scene.ray_cast(dg,Vector(start),Vector(dir).normalized(),distance=length)
        return (obj.name,np.array(loc)) if hit else (None,None)
    joins={"dashboard/console":overlaps(d,c),"dashboard/wheel":overlaps(d,w),"wheel/console":overlaps(w,c)}
    inter={k:overlaps(parts,o) for k,o in others.items()}
    assert not joins["dashboard/console"] and not joins["wheel/console"] and not any(inter.values()),(joins,inter)
    assert joins["dashboard/wheel"]==[
        ["Binnacle • instrument well","Column • telescoping shroud envelope"],
        ["Driver knee bolster • column return","Column • telescoping shroud envelope"]],joins
    gap={}
    for s in (-1,1):
        rail=by[f"Tunnel {s:+} • rising deck rail"];heel=by[f"Stack heel {s:+} • rail return"]
        # Ray into each wall from INSIDE the seam, rather than approximate closest bounding planes.
        origin=(s*(width(SEAM)-.006),SEAM,top(SEAM)+.009)
        na,pa=ray(origin,(0,-1,0),.005);nb,pb=ray(origin,(0,1,0),.005)
        assert na==heel.name and nb==rail.name,(s,na,nb)
        g=mm(pb[1]-pa[1]);assert 1.7<g<2.1,g
        gap[str(s)]=g
    sights={}
    for s in (-1,1):
        casts=[]
        for u,v in ((0,0),(-.033,0),(.033,0),(0,.031),(0,-.031)):
            end=np.array([.425+s*.088+u,-.675,.920+v]);n,_=ray(EYE,end-EYE)
            # A needle or pivot on the intended dial counts as instrument hardware,
            # a hit on its bezel, hood, opposite dial or steering wheel does not.
            assert n in ((("Left" if s>0 else "Right")+" instrument • dish"),
                         f"Instrument {s:+} • pivot",f"Instrument {s:+} • pointer"),(s,n)
            casts.append(n)
        sights[str(s)]=casts
    dep={}
    for name,x,y in (("frontCup",-.060,-.2195),("rearCup",-.060,-.1145),("sharedThroat",-.059,-.167),("frontTray",-.061,-.345)):
        n,pos=ray((x,y,top(y)+.07),(0,0,-1))
        assert n=="Console deck • paired cup well floors and selector seat",(name,n)
        depth=mm(top(y)-pos[2]);assert (18<depth<30 if name=="frontTray" else 55<depth<72),(name,depth)
        dep[name]=depth
    seats=[envelope([p for p in others["pair"] if p.name.startswith("P • ")==passenger]) for passenger in (False,True)]
    lid=envelope([p for p in c if p.name.startswith("Armrest lid")])
    gaps=mm([seats[0][0,0]-lid[1,0],lid[0,0]-seats[1][1,0]])
    assert all(abs(x-31.7)<.5 for x in gaps)
    door=next(p for p in others["door"] if p.name=="Walnut_decorative_insert")
    off=mm(door.bounds[0,1]-by["Passenger trim blade • tapered vent transition"].bounds[1,1])
    assert abs(off-322)<1
    pad=by["Airbag pad • tapered unbranded shield"]
    controls=[p for p in w if " • key " in p.name];assert len(controls)==10 and not any(
        overlaps([p],controls[i+1:]) for i,p in enumerate(controls))
    side_depth={}
    for s in (-1,1):
        # Start outside the panel but inside the seat-to-seat envelope.
        point=(s*.150,-.14,.454)
        n,loc=ray(point,(-s,0,0),.3)
        assert n==f"Tunnel {s:+} • drawn side pocket",(s,n)
        side_depth[str(s)]=mm(width(-.14)-abs(loc[0]))
        assert 20<side_depth[str(s)]<45,side_depth
    return {"sourceSha256":root["sourceSha256"],"evaluatedSHA256":h.hexdigest(),
        "unit":"static model millimetres; not installed or ergonomic fit",
        "contextSources":{k:v[2] for k,v in SOURCES.items()},"meshCounts":dict(zip(GROUPS,map(len,groups))),
        "crossGroupSurfaceIntersections":joins,"contextSurfaceIntersections":inter,
        "leftRightRailPartingGap":gap,"driverEye":mm(EYE),"dialRayFirstHits":sights,
        "cupAndTrayDepths":dep,"sidePocketSetbackFromLocalNominalWidth":side_depth,
        "seatEnvelopeGap":mm(seats[0][0,0]-seats[1][1,0]),"armrestLateralGaps":gaps,
        "rearConsoleToBenchEnvelope":mm(envelope(others["bench"])[0,1]-envelope(c)[1,1]),
        "browCowlMaxZ":mm(by["Windscreen cowl • extended padded brow"].bounds[1,2]),
        "airbagPadWidth":mm(pad.bounds[1,0]-pad.bounds[0,0]),"separateWheelKeys":len(controls),
        "doorTrimForeAftGap":off,"unresolvedFrontMountDiscrepancy":66}


if __name__=="__main__":
    path=Path(sys.argv[sys.argv.index("--")+1])
    with path.open("x") as f:json.dump(inspect(),f,sort_keys=True,indent=2);f.write("\n")
