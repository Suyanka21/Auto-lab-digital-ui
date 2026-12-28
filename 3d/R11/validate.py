"""R11 validation of a realized cabin cache (R10 or R10-refined). Reports every finding; it does not decide pass or fail.
Usage: blender -b CACHE.blend --python-exit-code 1 -P validate.py -- OUT.json [quick]"""
import json, math, sys
from collections import Counter, defaultdict
from pathlib import Path
import bmesh, bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

sc = bpy.context.scene
TOUCH = 1.0          # mm: parts closer than this count as supported by each other
TRAVEL_Y = (-120,-90,-60,-30,30,60,90,120)   # assumed front-seat travel; no travel is specified anywhere
TRAVEL_Z = (0,20,40)
FIXED = ("Foot","Slider")


class Part:
    def __init__(s,group,o,mw):
        s.group,s.name,s.obj = group,o.name,o
        me = o.data
        s.pts = [mw@v.co for v in me.vertices]
        s.faces = [tuple(p.vertices) for p in me.polygons]
        s.build()
    def build(s):
        s.tree = BVHTree.FromPolygons(s.pts,s.faces)
        s.lo = [min(p[i] for p in s.pts) for i in range(3)]; s.hi = [max(p[i] for p in s.pts) for i in range(3)]
    def samples(s):
        """Vertices, plus a 3 mm grid across the faces of simple parts whose few vertices miss flat contact."""
        if not hasattr(s,"dense"):
            s.dense = s.pts
            if len(s.pts)<400:
                s.dense = list(s.pts)
                for f in s.faces:
                    a = s.pts[f[0]]
                    for i in range(1,len(f)-1):
                        u,v = s.pts[f[i]]-a,s.pts[f[i+1]]-a
                        n = min(20,max(1,int(max(u.length,v.length)/.003)))
                        s.dense += [a+u*(p/n)+v*(q/n) for p in range(n+1) for q in range(n+1-p)]
        return s.dense
    def moved(s,m):
        n = Part.__new__(Part); n.group,n.name,n.obj,n.faces = s.group,s.name,s.obj,s.faces
        n.pts = [m@p for p in s.pts]; n.build(); return n


def apart(a,b,d=0.): return any(a.lo[i]>b.hi[i]+d or b.lo[i]>a.hi[i]+d for i in range(3))


def crossings(A,B):
    rows = []
    for a in A:
        for b in B:
            if a is b or apart(a,b): continue
            n = len(a.tree.overlap(b.tree))
            if n: rows.append([a.group+" / "+a.name,b.group+" / "+b.name,n])
    return rows


def near(A,B,limit):
    """Smallest vertex-to-surface distance both ways, metres."""
    best = [limit,None,None]
    for a in A:
        for b in B:
            if apart(a,b,best[0]): continue
            for p,q in ((a,b),(b,a)):
                for v in p.samples()[::max(1,len(p.samples())//5000)]:
                    if any(v[i]<q.lo[i]-best[0] or v[i]>q.hi[i]+best[0] for i in range(3)): continue
                    h = q.tree.find_nearest(v,best[0])
                    if h[0] is not None and h[3]<best[0]: best = [h[3],p.name,q.name]
    return [round(best[0]*1000,2),*best[1:]] if best[1] else [f">{limit*1000:.0f}",None,None]


def inside(p,b):
    """Odd crossings along three directions: p lies inside closed mesh b."""
    votes = 0
    for d in (Vector((.577,.211,.789)),Vector((-.31,.85,.42)),Vector((.12,-.43,-.89))):
        d.normalize(); q,n = p.copy(),0
        while n<200:
            h = b.tree.ray_cast(q,d)
            if h[0] is None: break
            n += 1; q = h[0]+d*1e-5
        votes += n%2
    return votes==3


def closed(me):
    c = Counter()
    for p in me.polygons:
        for e in p.edge_keys: c[e] += 1
    return all(v==2 for v in c.values())


def load():
    G = defaultdict(list)
    for o in sc.objects:
        if o.instance_collection:
            for m in o.instance_collection.all_objects:
                if m.type=="MESH" and m.data.polygons: G[o.name].append(Part(o.name,m,o.matrix_world@m.matrix_world))
    for m in bpy.data.collections["R9_A_HEADLINER_MASTER"].all_objects:
        if m.type=="MESH" and m.data.polygons: G["Headliner"].append(Part("Headliner",m,m.matrix_world))
    return G


def meshes(G):
    rows = {}
    for g,parts in G.items():
        for p in parts:
            me = p.obj.data
            if p.obj.name in rows: continue
            areas = [f.area for f in me.polygons]
            open_edges = Counter(e for f in me.polygons for e in f.edge_keys)
            uv = me.uv_layers.active
            bad = uv is not None and any(not math.isfinite(c) for d in uv.data for c in d.uv)
            flat = 0
            if uv:
                for f in me.polygons:
                    q = [uv.data[l].uv for l in f.loop_indices]
                    if f.area>1e-8 and abs(sum(q[i].x*q[i-1].y-q[i-1].x*q[i].y for i in range(len(q))))<1e-12: flat += 1
            rows[p.obj.name] = dict(group=g,faces=len(areas),zeroArea=sum(a<1e-13 for a in areas),boundaryEdges=sum(v==1 for v in open_edges.values()),
                overusedEdges=sum(v>2 for v in open_edges.values()),nonFinite=any(not math.isfinite(c) for v in me.vertices for c in v.co),
                uv=bool(uv),uvNonFinite=bad,uvCollapsedFaces=flat,emptySlots=sum(s.material is None for s in p.obj.material_slots) or int(not p.obj.material_slots))
    return rows


def detached(parts):
    rows = []
    for p in parts:
        d = near([p],[q for q in parts if q is not p],.03)
        if not isinstance(d[0],str) and d[0]<=TOUCH: continue
        if any(not apart(p,q) and p.tree.overlap(q.tree) for q in parts if q is not p): continue
        rows.append([p.name,d[0],d[2] if d[1]==p.name else d[1]])
    return rows


def support(parts,units):
    """Connected components of touching or crossing parts, seeded from the floor and body."""
    n = len(parts); root = list(range(n))
    def find(i):
        while root[i]!=i: root[i] = root[root[i]]; i = root[i]
        return i
    first = {}
    for i,p in enumerate(parts):
        if p.group in units: root[find(i)] = find(first.setdefault(p.group,i))
    for i in range(n):
        for j in range(i+1,n):
            if find(i)==find(j) or apart(parts[i],parts[j],TOUCH/1000): continue
            if parts[i].tree.overlap(parts[j].tree) or near([parts[i]],[parts[j]],TOUCH/1000)[1]: root[find(i)] = find(j)
    base = find(next(i for i,p in enumerate(parts) if p.name.startswith("Floor carpet")))
    loose = defaultdict(list)
    for i,p in enumerate(parts):
        if find(i)!=base: loose[find(i)].append(p.group+" / "+p.name)
    return sorted(loose.values(),key=len,reverse=True)


def main(out,quick=False):
    G = load()
    names = list(G)
    shell = [n for n in names if n.startswith("Shell")]
    doors = {n.split(" • approved")[0]:(n,n.split(" • approved")[0]+" • R10 closure") for n in names if n.endswith("approved trim")}
    approved = [n for n in names if n not in shell and not n.endswith("R10 closure")]
    rep = dict(parts={n:len(v) for n,v in G.items()})
    # 1. Surface crossings between groups, plus hardware against everything.
    rep["crossings"] = []
    for i,a in enumerate(names):
        for b in names[i+1:]:
            if a in shell and b in shell: continue
            if a.split(" • R10")[0]==b.split(" • approved")[0] or b.split(" • R10")[0]==a.split(" • approved")[0]: 
                rep.setdefault("closureVersusOwnTrim",[]).extend(crossings(G[a],G[b])); continue
            rep["crossings"] += crossings(G[a],G[b])
    # 2. Parts wholly inside a closed part of another group: invisible to a surface test.
    rep["contained"] = []
    solids = [p for v in G.values() for p in v if closed(p.obj.data)]
    for a in (p for v in G.values() for p in v):
        for b in solids:
            if a.group==b.group or not all(a.lo[i]>=b.lo[i] and a.hi[i]<=b.hi[i] for i in range(3)): continue
            if all(inside(q,b) for q in a.pts[::max(1,len(a.pts)//12)]): rep["contained"].append([a.group+" / "+a.name,b.group+" / "+b.name])
    # 3. Duplicates by shape, wherever they are named.
    sig = defaultdict(list)
    for v in G.values():
        for p in v:
            c = [round(sum(q[i] for q in p.pts)/len(p.pts)*2000) for i in range(3)]
            sig[len(p.pts),len(p.faces),*c].append(p.group+" / "+p.name)
    rep["coincidentDuplicates"] = [v for v in sig.values() if len(v)>1]
    rep["meshes"] = meshes(G)
    # Approved masters count as one assembled unit each. Their own detached pieces are listed with the gap to the rest.
    rep["unsupported"] = support([p for v in G.values() for p in v],{n for n in approved})
    rep["detachedInsideMasters"] = {n:detached(G[n]) for n in approved}
    # 4. Lateral alignment of matching door features.
    rep["doorAlignment"] = {}
    for key,s in (("trim back",("Structural_carrier","max")),("walnut face",("Walnut_decorative_insert","min")),("padded top",("Upper_padded","min"))):
        row = {}
        for d,(t,_) in doors.items():
            c = [p for p in G[t] if p.name.startswith(s[0])]
            xs = [abs(v.x) for p in c for v in p.pts]
            row[d] = round((max if s[1]=="max" else min)(xs)*1000,1)
        rep["doorAlignment"][key] = row
    # 5. Clearances at rest.
    rep["clearanceMm"] = {}
    for d,(t,c) in doors.items():
        for o in ("Front seats","Rear bench","Cockpit • dash, steering, console"):
            rep["clearanceMm"][f"{d} trim / {o}"] = near(G[t],G[o],.12)
        for s in shell: rep["clearanceMm"][f"{d} trim / {s}"] = near(G[t],G[s],.05)
    for s in shell+approved:
        if s!="Headliner" and "Door" not in s: rep["clearanceMm"][f"Headliner / {s}"] = near(G["Headliner"],G[s],.05)
    if not quick:
        # 6. Every whole degree of every door, others closed; then front and rear open together.
        rep["swing"] = {}
        for d,(t,c) in doors.items():
            h = sc.objects[d].matrix_world.translation; sgn = -1 if h.x>0 else 1
            static = [p for n,v in G.items() if n not in (t,c) for p in v if abs(max(p.lo[0],p.hi[0],key=abs))>.55 and (p.lo[0]*h.x>0 or p.hi[0]*h.x>0)]
            moving = [p for n in (t,c) for p in G[n]]
            first,low = {},[9.,None,None,None]
            for deg in range(1,71):
                m = Matrix.Translation(h)@Matrix.Rotation(sgn*math.radians(deg),4,"Z")@Matrix.Translation(-h)
                now = [p.moved(m) for p in moving]
                for a,b,n in crossings(now,static): first.setdefault(a+" | "+b,[deg,n])
            rep["swing"][d] = first
            print("SWING",d,first,flush=True)
        rep["bothOpen"] = {}
        for side in ("left","right"):
            f = next(d for d in doors if "front "+side in d); r = next(d for d in doors if "rear "+side in d)
            def at(d,deg):
                h = sc.objects[d].matrix_world.translation; s = -1 if h.x>0 else 1
                m = Matrix.Translation(h)@Matrix.Rotation(s*math.radians(deg),4,"Z")@Matrix.Translation(-h)
                return [p.moved(m) for n in doors[d] for p in G[n]]
            rows = []
            R = {b:at(r,b) for b in (0,20,40,65)}
            for a in (0,20,40,65):
                F = at(f,a)
                for b in R:
                    x = crossings(F,R[b])
                    if x: rows.append([a,b,len(x),x[0]])
            rep["bothOpen"][side] = rows
        # 7. Front-seat travel: everything except feet and lower rails moves.
        rep["seatTravel"] = {}
        for tag,test in (("driver",lambda n:not n.startswith("P •")),("passenger",lambda n:n.startswith("P •"))):
            seat = [p for p in G["Front seats"] if test(p.name) and not p.name.replace("P • ","").startswith(FIXED)]
            others = [p for n,v in G.items() if n!="Front seats" for p in v]+[p for p in G["Front seats"] if not test(p.name)]
            for y in TRAVEL_Y:
                for z in TRAVEL_Z:
                    now = [p.moved(Matrix.Translation((0,y/1000,z/1000))) for p in seat]
                    x = crossings(now,others)
                    key = f"{tag} y{y:+d} z+{z}"
                    trims = [q for n in names if "front" in n and n.endswith("approved trim") for q in G[n]]
                    rep["seatTravel"][key] = dict(crossings=x[:8],count=len(x),doorClearanceMm=near(now,trims,.06)[0])
            print("TRAVEL",tag,flush=True)
    Path(out).write_text(json.dumps(rep,indent=1,ensure_ascii=False)+"\n")
    m = rep["meshes"]
    print("CROSS",len(rep["crossings"])); [print("  X",*x) for x in rep["crossings"][:40]]
    print("OWNTRIM",len(rep.get("closureVersusOwnTrim",[]))); [print("  O",*x) for x in rep.get("closureVersusOwnTrim",[])[:12]]
    print("CONTAINED",len(rep["contained"])); [print("  C",*x) for x in rep["contained"][:20]]
    print("DUP",rep["coincidentDuplicates"][:10])
    print("LOOSE",len(rep["unsupported"])); [print("  L",len(x),x[:3]) for x in rep["unsupported"][:40]]
    for n,x in rep["detachedInsideMasters"].items():
        if x: print("DET",n,len(x),"largest gaps",sorted(x,key=lambda r:-(99 if isinstance(r[1],str) else r[1]))[:4])
    print("MESH",{k:[sum(bool(v[k]) for v in m.values() if v["group"] in shell or v["group"].endswith("closure")),sum(bool(v[k]) for v in m.values())] for k in ("zeroArea","boundaryEdges","overusedEdges","nonFinite","uvNonFinite","uvCollapsedFaces","emptySlots")},"noUV",sum(not v["uv"] for v in m.values()))
    for k,x in m.items():
        if x["zeroArea"] or x["uvCollapsedFaces"] and "Shell" in x["group"]: print("BADMESH",k,x["zeroArea"],x["uvCollapsedFaces"])
    print("ALIGN",rep["doorAlignment"])
    for k,v in rep["clearanceMm"].items():
        if v[1]: print("CLR",k,v)


if __name__=="__main__":
    a = sys.argv[sys.argv.index("--")+1:]
    main(a[0],"quick" in a)
