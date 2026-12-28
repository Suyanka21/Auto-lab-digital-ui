"""Read-only: where the approved rear bench leaves room for lower ISOFIX guides, in world mm.
Usage: blender -b --factory-startup --python-exit-code 1 -P fit.py -- OUT.json"""
import json, sys
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0,str(Path(__file__).resolve().parent.parent/"R10"))
from inventory import sources

# Two points per outer seat, 280 mm apart (the standard lower-anchor spacing), about X ±450.6.
STATIONS = [-590.6,-310.6,310.6,590.6]


def main(out):
    path,name,_,_ = sources()["bench"]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(str(path),link=False) as (_,dst): dst.collections = [name]
    bpy.context.scene.collection.children.link(dst.collections[0]); bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    trees = []
    for o in dst.collections[0].all_objects:
        if o.type=="MESH":
            e = o.evaluated_get(dg); m = e.to_mesh()
            trees.append(BVHTree.FromPolygons([o.matrix_world@v.co for v in m.vertices],[tuple(p.vertices) for p in m.polygons])); e.to_mesh_clear()
    def cast(p,d):
        hit = [h for t in trees if (h:=t.ray_cast(Vector(p)/1000,Vector(d)))[0]]
        return min(hit,key=lambda h:h[3])[0]*1000 if hit else None
    rows = []
    for x in STATIONS:
        xs = [x+k*3 for k in range(-8,9)]
        back = min(cast((a,1135,z),(0,1,0)).y for a in xs for z in range(524,546,3))
        pan = max(cast((a,y,900),(0,0,-1)).z for a in xs for y in range(int(back)-28,int(back)-2,3) if cast((a,y,900),(0,0,-1)).z<530)
        rows.append(dict(x=x,backY=round(back,2),cushionZ=round(pan,2)))
    Path(out).write_text(json.dumps(rows,indent=1)+"\n"); print("FIT",rows)


if __name__=="__main__":
    main(sys.argv[sys.argv.index("--")+1])
