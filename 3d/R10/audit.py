"""Interference, clearance, door-swing and preservation audit on the realized cache.
Usage: blender -b CACHE.blend --python-exit-code 1 -P audit.py -- OUT.json"""
import hashlib, json, struct, sys
from collections import defaultdict
from pathlib import Path
import bpy
from mathutils.bvhtree import BVHTree

sc = bpy.context.scene
NAMES = {"cockpit":"Cockpit • dash, steering, console","pair":"Front seats","bench":"Rear bench"}
ANGLES = (2,5,10,20,35,50,65)


def instances():
    out = {}
    for o in sc.objects:
        if o.instance_collection: out[o.name] = o
    return out


def meshes(name):
    if name=="Headliner":
        col = bpy.data.collections["R9_A_HEADLINER_MASTER"]
        for o in col.all_objects:
            if o.type=="MESH": yield o,o.matrix_world
        return
    i = instances()[name]
    for o in i.instance_collection.all_objects:
        if o.type=="MESH": yield o,i.matrix_world@o.matrix_world


CACHE = {}
def tree(name,part,obj,mw,key):
    k = (name,part,key)
    if k not in CACHE:
        dg = bpy.context.evaluated_depsgraph_get()
        e = obj.evaluated_get(dg); m = e.to_mesh()
        pts = [mw@v.co for v in m.vertices]
        t = BVHTree.FromPolygons(pts,[tuple(p.vertices) for p in m.polygons])
        lo = [min(p[i] for p in pts) for i in range(3)]; hi = [max(p[i] for p in pts) for i in range(3)]
        e.to_mesh_clear()
        CACHE[k] = (t,lo,hi,pts)
    return CACHE[k]


def group(name,key="closed"):
    return [(o.name,*tree(name,o.name,o,mw,key)) for o,mw in meshes(name) if len(o.data.polygons)]


def hits(a,b):
    rows = []
    for na,ta,la,ha,_ in a:
        for nb,tb,lb,hb,_ in b:
            if any(la[i]>hb[i] or lb[i]>ha[i] for i in range(3)): continue
            p = ta.overlap(tb)
            if p: rows.append([na,nb,len(p)])
    return rows


def clearance(a,b,limit=.12):
    best = (limit,None,None)
    for na,ta,la,ha,pa in a:
        for nb,tb,lb,hb,_ in b:
            if any(la[i]>hb[i]+best[0] or lb[i]>ha[i]+best[0] for i in range(3)): continue
            for p in pa[::max(1,len(pa)//6000)]:
                h = tb.find_nearest(p,best[0])
                if h[0] is not None and h[3]<best[0]: best = (h[3],na,nb)
    return [round(best[0]*1000,2) if best[1] else f">{limit*1000:.0f}",best[1],best[2]]


def digest(name):
    h = hashlib.sha256(); n = 0
    for o,mw in sorted(meshes(name),key=lambda t:t[0].name):
        h.update(o.name.encode())
        for v in o.data.vertices: h.update(struct.pack("<3f",*(round(c,6) for c in mw@v.co)))
        n += sum(len(p.vertices)-2 for p in o.data.polygons)
    return [h.hexdigest(),n]


def main(out):
    ins = instances()
    shell = [n for n in ins if n.startswith("Shell")]
    trims = {n.split(" • approved")[0]:n for n in ins if n.endswith("approved trim")}
    close = {n.split(" • R10")[0]:n for n in ins if n.endswith("R10 closure")}
    approved = list(NAMES.values())+["Headliner"]+list(trims.values())
    rep = dict(transforms={n:[round(v,6) for r in o.matrix_world for v in r] for n,o in ins.items()},
               geometry={n:digest(n) for n in approved+shell+list(close.values())})
    names = [o.name for n in approved+shell+list(close.values()) for o,_ in meshes(n)]
    rep["shellVersusApproved"] = {}
    for s in shell+list(close.values()):
        for a in approved:
            h = hits(group(s),group(a))
            if h: rep["shellVersusApproved"][s+" / "+a] = h
    rep["closureVersusShell"] = {c+" / "+s:h for c in close.values() for s in shell if (h:=hits(group(c),group(s)))}
    rep["approvedVersusApproved"] = {a+" / "+b:h for i,a in enumerate(approved) for b in approved[i+1:] if (h:=hits(group(a),group(b)))}
    rep["clearanceMm"] = {}
    pairs = [("Shell • floor, tunnel, mounts",n) for n in list(NAMES.values())]
    pairs += [("Shell • left side",n) for n in (trims[k] for k in trims if "left" in k)]+[("Shell • left side","Front seats"),("Shell • left side","Rear bench"),
              ("Shell • left side","Headliner"),("Shell • left side",NAMES["cockpit"]),("Shell • screens and tailgate",NAMES["cockpit"]),("Shell • screens and tailgate","Headliner"),("Shell • roof skin","Headliner")]
    pairs += [("Front seats",trims[k]) for k in trims if "front" in k]
    for a,b in pairs:
        p,q = clearance(group(a),group(b)),clearance(group(b),group(a))
        rep["clearanceMm"][a+" / "+b] = min(p,q,key=lambda r:r[0] if r[1] else 1e9)
    rep["swing"] = {}
    for door,t in trims.items():
        h = sc.objects[door]
        others = [n for n in shell+list(NAMES.values())+["Headliner"]+[x for k in trims if k!=door for x in (trims[k],close[k])]]
        rows = {}
        for a in ANGLES:
            h["open_deg"] = float(a); h.update_tag(); bpy.context.view_layer.update()
            moving = group(t,a)+group(close[door],a)
            found = [[n,*x] for n in others for x in hits(moving,group(n))]
            rows[a] = found
            for k in [k for k in CACHE if k[2]==a]: del CACHE[k]
        h["open_deg"] = 0.; h.update_tag(); bpy.context.view_layer.update()
        rep["swing"][door] = rows
    rep["duplicates"] = sorted({n for n in names if names.count(n)>1 and "Shell" in n})
    Path(out).write_text(json.dumps(rep,indent=1,ensure_ascii=False)+"\n")
    for k in ("shellVersusApproved","closureVersusShell","approvedVersusApproved"):
        for p,h in rep[k].items():
            for x in h: print("HIT",k[:9],p.split(" / ")[0][:34],"|",*x)
    for k,v in rep["clearanceMm"].items(): print("CLR",k,v)
    for d,r in rep["swing"].items():
        for a,f in r.items():
            for x in f: print("SWG",d,a,x)


if __name__=="__main__":
    main(sys.argv[sys.argv.index("--")+1])
