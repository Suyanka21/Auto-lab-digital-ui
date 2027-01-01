"""Ten times the rays of R10/leaks.py from the same six points, listing the surfaces beside every ray that escapes.
Usage: blender -b CACHE.blend --python-exit-code 1 -P leaks_dense.py -- OUT.json"""
import json, math, sys
from pathlib import Path
import bpy
from mathutils import Vector

D = Path(__file__).resolve().parent
sys.path[:0] = [str(D),str(D.parent/"R10")]
import leaks
import validate as v

N = 600000


def main(out):
    sc = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get()
    parts = [p for x in v.load().values() for p in x]
    rep = {}
    for tag,eye in leaks.EYES.items():
        e,rows = Vector(eye),[]
        for i in range(N):
            z = 1-2*(i+.5)/N; r = math.sqrt(1-z*z); a = i*2.399963
            d = Vector((r*math.cos(a),r*math.sin(a),z))
            if sc.ray_cast(dg,e,d)[0]: continue
            near = {}
            for k in range(100,1500):
                q = e+d*k*.002
                for p in parts:
                    if any(q[j]<p.lo[j]-.01 or q[j]>p.hi[j]+.01 for j in range(3)): continue
                    h = p.tree.find_nearest(q,.01)
                    if h[0] is not None and (p.name not in near or h[3]<near[p.name][0]): near[p.name] = (h[3],[round(c*1000) for c in q])
            rows.append([[n,round(g*1000,1),q] for n,(g,q) in sorted(near.items(),key=lambda t:t[1][0])[:4]])
        rep[tag] = dict(rays=N,openCount=len(rows),beside=rows)
        print("DENSE",tag,len(rows),flush=True); [print("   ",r) for r in rows[:14]]
    Path(out).write_text(json.dumps(rep,indent=1,ensure_ascii=False)+"\n")


if __name__=="__main__": main(sys.argv[sys.argv.index("--")+1])
