"""Blender 5.2.2. R5-D derivative: only the two recline paddles lose 4 mm of outboard depth to clear the front-door pocket lips.
Usage: blender -b --factory-startup --python-exit-code 1 -P seats.py -- OUT.blend"""
import sys
from hashlib import sha256
from pathlib import Path
import bpy

sys.path.insert(0,str(Path(__file__).resolve().parent))
from inventory import sources

PADDLES = ("Recline paddle","P • Recline paddle")
TRIM = .004


def main(out):
    path,name,digest,_ = sources()["pair"]
    assert sha256(path.read_bytes()).hexdigest()==digest and not out.exists()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(str(path),link=False) as (_,dst): dst.collections = [name]
    col = dst.collections[0]
    bpy.context.scene.collection.children.link(col)
    bpy.context.view_layer.update()
    for p in PADDLES:
        o = col.all_objects[p]
        assert not o.data.shape_keys
        if o.data.users>1: o.data = o.data.copy()
        m,inv = o.matrix_world,o.matrix_world.inverted()
        xs = [abs((m@v.co).x) for v in o.data.vertices]
        lo,hi = min(xs),max(xs)
        for v in o.data.vertices:
            w = m@v.co
            s = 1 if w.x>0 else -1
            w.x = s*(lo+(abs(w.x)-lo)*(hi-lo-TRIM)/(hi-lo))
            v.co = inv@w
        o["R10 change"] = "Outboard depth reduced 4 mm about the inboard face"
    bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
    print("SEATS",len(col.all_objects))


if __name__=="__main__":
    main(Path(sys.argv[sys.argv.index("--")+1]).resolve())
