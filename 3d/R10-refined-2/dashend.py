"""Read-only: outline of the approved dash end caps and the space each front door needs beside them, world mm.
Usage: blender -b CACHE.blend --python-exit-code 1 -P dashend.py -- OUT.json   (CACHE from assemble.py --realize)"""
import json, math, sys
from pathlib import Path
from mathutils import Vector, Matrix

sys.path.insert(0,str(Path(__file__).resolve().parent.parent/"R11"))
import validate as v


def main(out):
    G = v.load()
    caps = {s:[p for p in G["Cockpit • dash, steering, console"] if p.name.startswith(n+" • dashboard end cap")] for s,n in ((1,"Driver"),(-1,"Passenger"))}
    edge,reach = [],{}
    for z in range(500,945,5):
        ys = []
        for s,c in caps.items():
            hit = []
            for y in range(-760,-480,1):
                for p in c:
                    h = p.tree.ray_cast(Vector((s,y/1000,z/1000)),Vector((-s,0,0)))
                    if h[0] is not None and abs(h[0].x)>.764: hit.append(y)
            ys.append(max(hit) if hit else None)
        if None not in ys: edge.append([z,min(ys)])
    for s,tag in ((1,"front left"),(-1,"front right")):
        d = next(o for o in v.sc.objects if tag in o.name and "open_deg" in o); h = d.matrix_world.translation
        pts = [q for n in G if tag in n for p in G[n] for q in p.samples() if q.y<-.35 and q.z<.98]
        for deg in range(0,71,2):
            a = -s*math.radians(deg); c,k = math.cos(a),math.sin(a)
            for q in pts:
                x,y = q.x-h.x,q.y-h.y
                X,Y = (h.x+x*c-y*k)*s*1000,(h.y+x*k+y*c)*1000
                if -760<Y<-500: 
                    key = (int(Y//10)*10,int(q.z*100)*10)
                    if X<reach.get(key,9999): reach[key] = X
    rows = [[z,*[round(reach.get((y,z),9999)) for y in range(-760,-500,20)]] for z in range(500,960,40)]
    Path(out).write_text(json.dumps(dict(capAftEdge=edge,doorInnermostByZ=dict(yFrom=-760,yStep=20,rows=rows)))+"\n")
    print("EDGE",edge[::4]); [print("REACH",r) for r in rows]


if __name__=="__main__": main(sys.argv[sys.argv.index("--")+1])
