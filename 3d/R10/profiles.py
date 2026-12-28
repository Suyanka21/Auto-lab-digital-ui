"""Blender 5.2.2. Read-only profiles of approved masters that the shell must meet. World mm, +X side.
Usage: blender -b --factory-startup --python-exit-code 1 -P profiles.py -- OUT.json"""
import json, math, sys
from pathlib import Path
import bpy
from mathutils import Euler, Matrix

sys.path.insert(0,str(Path(__file__).resolve().parent))
from inventory import sources

CANOPY = "Canopy • wrapped aperture and returns"
r1 = lambda v: round(v,1)


def points(keys):
    for key in keys:
        path,name,_,(rot,loc) = sources()[key]
        bpy.ops.wm.read_factory_settings(use_empty=True)
        with bpy.data.libraries.load(str(path),link=False) as (_,dst):
            dst.collections = [name]
        bpy.context.scene.collection.children.link(dst.collections[0])
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        world = Matrix.Translation(loc)@Euler(rot).to_matrix().to_4x4()
        parts = {}
        for o in dst.collections[0].all_objects:
            if o.type=="MESH":
                e = o.evaluated_get(dg)
                mw = world@o.matrix_world
                m = e.to_mesh()
                parts[o.name] = pts = [tuple(v*1000 for v in mw@p.co) for p in m.vertices]
                if key in ("frontE","rearD"):   # walk long edges so sparse faces cannot hide a silhouette
                    for a,b in (d.vertices for d in m.edges):
                        n = int(math.dist(pts[a],pts[b])/3)
                        pts += [tuple(u+(v-u)*k/n for u,v in zip(pts[a],pts[b])) for k in range(1,n)]
                e.to_mesh_clear()
        yield key,parts


def bins(pts,axis,lo,hi,step,pick):
    rows = []
    v = lo
    while v<hi:
        band = [p for p in pts if v<=p[axis]<v+step]
        if band:
            rows.append([r1(v+step/2),*pick(band)])
        v += step
    return rows


def main(out):
    res = {}
    for key,parts in points(("roof","frontE","rearD","bench","cockpit")):
        every = [p for v in parts.values() for p in v]
        if key=="roof":
            c = [p for p in parts[CANOPY] if p[0]>=0]
            res["linerSide"] = bins(c,1,-630,1710,40,lambda b:(r1(max(p[0] for p in b)),r1(max(b,key=lambda p:p[0])[2]),r1(min(p[2] for p in b)),r1(max(p[2] for p in b))))
            for tag,sel in (("linerFront",lambda p:p[1]<-600),("linerRear",lambda p:p[1]>1680)):
                res[tag] = bins([p for p in c if sel(p)],0,0,760,40,lambda b:(r1(min(p[1] for p in b)),r1(max(p[1] for p in b)),r1(min(p[2] for p in b)),r1(max(p[2] for p in b))))
            res["roofParts"] = {n:[[r1(f(p[i] for p in v)) for i in range(3)] for f in (min,max)] for n,v in parts.items()
                                if any(t in n for t in ("Glass","glass","seal","Seal","frame","Reveal","gasket","Gasket"))}
        elif key in ("frontE","rearD"):
            ext = lambda ax,lo,hi: bins(every,ax,lo,hi,4,lambda b:(r1(min(p[3-ax] for p in b)),r1(max(p[3-ax] for p in b))))
            res[key+"ByZ"] = ext(2,190,1070)
            res[key+"ByY"] = [r[:2] for r in ext(1,-712,1580)]
            res[key+"InnerByZ"] = bins(every,2,190,1070,40,lambda b:(r1(min(p[0] for p in b)),r1(min(p[1] for p in b)),r1(max(p[1] for p in b))))
        elif key=="bench":
            res["benchByZ"] = bins(every,2,250,1330,40,lambda b:(r1(min(p[1] for p in b)),r1(max(p[1] for p in b)),r1(max(p[0] for p in b))))
        else:
            res["cockpitFrontByZ"] = bins(every,2,280,1120,40,lambda b:(r1(min(p[1] for p in b)),r1(max(p[1] for p in b)),r1(max(p[0] for p in b))))
            res["cockpitBottomByY"] = bins(every,1,-980,410,60,lambda b:(r1(min(p[2] for p in b)),r1(max(p[2] for p in b)),r1(max(abs(p[0]) for p in b))))
            res["cockpitPedals"] = [n for n in parts if "edal" in n]
    Path(out).write_text(json.dumps(res,indent=None).replace("]], ","]],\n")+"\n")


if __name__=="__main__":
    main(sys.argv[sys.argv.index("--")+1])
