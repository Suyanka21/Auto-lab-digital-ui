"""Cast 60,000 rays from each of six cabin points and count those that reach the outside without meeting any part or pane.
Usage: blender -b CACHE.blend --python-exit-code 1 -P leaks.py -- OUT.json"""
import json, math, sys
from pathlib import Path
import bpy
from mathutils import Vector

EYES = {"rear seat":(0,1.0,1.15),"driver":(.37,.17,1.19),"front passenger":(-.37,.17,1.19),
        "above bench":(0,1.4,1.38),"footwell":(0,.6,.6),"rear foot":(.45,.62,.35)}
N = 60000


def main(out):
    sc = bpy.context.scene
    dg = bpy.context.evaluated_depsgraph_get()
    rep = {}
    for tag,eye in EYES.items():
        e,open_rays = Vector(eye),[]
        for i in range(N):
            z = 1-2*(i+.5)/N; r = math.sqrt(1-z*z); a = i*2.399963
            d = Vector((r*math.cos(a),r*math.sin(a),z))
            if not sc.ray_cast(dg,e,d)[0]:
                t = min(((.80 if d.x>0 else -.80)-e.x)/d.x,((1.72 if d.y>0 else -1.1)-e.y)/d.y)
                open_rays.append([round(v*1000) for v in e+d*t])
        rep[tag] = dict(rays=N,openCount=len(open_rays),nearShellMm=open_rays)
        print("LEAK",tag,len(open_rays),open_rays[:8])
    Path(out).write_text(json.dumps(rep,indent=1)+"\n")


if __name__=="__main__":
    main(sys.argv[sys.argv.index("--")+1])
