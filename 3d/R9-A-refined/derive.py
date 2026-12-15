"""Blender 5.2.2 LTS. Local rear grip refinement in R9-A millimetres."""
from hashlib import sha256
from pathlib import Path
import sys
from types import FunctionType
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

D = Path(__file__).resolve().parent
BASE = D.parent / "R9-A"
sys.path.insert(0, str(BASE))
import build

SOURCE = BASE / "R9-A-headliner.blend"
FILE = D / "R9-A-refined-headliner.blend"
X, Y = 604, 855


def inputs():
    build.inputs()
    for line in (D/"inputs.sha256").read_text().splitlines():
        key, path = line.split("  ")
        assert sha256((D.parents[1]/path).read_bytes()).hexdigest() == key, path


def displacement(x,y):
    def pocket(cx, cy):
        return 16*build.well(abs(x)-cx, y-cy, 55, 139, 48, 66)
    return pocket(X,Y)-pocket(build.width(y)-99,945)


def surface(x,y):
    return build.liner(x,y) + displacement(x,y)


def seat_grips():
    # Reuse the original sweep and fitted feet. Its width lookup sets only the
    # centre (width - 99); surface() still uses the actual unmodified roof width.
    grips = bpy.data.collections["R9A • Assist grips"]
    for o in list(grips.objects):
        if o.name.startswith("Rear "):
            data = o.data
            bpy.data.objects.remove(o, do_unlink=True)
            bpy.data.meshes.remove(data)
    build.groups["Assist grips"] = grips
    station = dict(vars(build), width=lambda y: X+99, liner=surface,
                   soft=bpy.data.materials["R9A • Soft carbon"],
                   black=bpy.data.materials["R9A • Light trap"],
                   key=bpy.data.materials["R9A • Rocker"])
    grip = FunctionType(build.grip.__code__, station)
    for side, label in [(1,"Rear Driver"),(-1,"Rear Passenger")]:
        grip(side,Y,label)


def reseat_tips(before, after):
    tips = bpy.data.collections["R9A • Fibre tips"].objects[0]
    eye = bpy.context.scene.camera.location
    for i in range(tips["traced"]+tips["inferred"]):
        vs = tips.data.vertices[30*i:30*i+30]
        mid = sum((v.co for v in vs[10:20]), Vector())/10
        if not (.49 < abs(mid.x) < .75 and .65 < mid.y < 1.15):
            continue
        base = sum((v.co for v in vs[:10]),Vector())/10
        normal = (mid-base).normalized()
        anchor = mid - .00013*normal
        ray = (eye,anchor-eye) if i < tips["traced"] else ((anchor.x,anchor.y,1.25),(0,0,1))
        p,n,*_ = before.ray_cast(*ray)
        q,m,*_ = after.ray_cast(*ray)
        assert (p-anchor).length < .00001 and m.z < -.73
        if (q-p).length < 1e-7 and (m-n).length < 1e-5:
            continue
        rot = n.rotation_difference(m)
        for v in vs:
            v.co = q + rot @ (v.co-p)
        print("Reseated tip",i,tuple(round(c*1000,3) for c in q))
    tips.data.update()


def derive():
    inputs()
    bpy.ops.wm.open_mainfile(filepath=str(SOURCE))
    roof = bpy.data.collections["R9A • Lining"].objects[0]
    dg = bpy.context.evaluated_depsgraph_get()
    before = BVHTree.FromObject(roof,dg)
    for v in roof.data.vertices:
        x,y,z = v.co*1000
        if 650 < y < 1150 and abs(x)>490:
            dz = displacement(x,y)
            if dz:
                v.co.z += dz*.001
    roof.data.update()
    seat_grips()
    bpy.context.view_layer.update()
    reseat_tips(before, BVHTree.FromObject(roof,dg))
    bpy.context.view_layer.update()


if __name__ == "__main__":
    dest = Path(sys.argv[-1]).resolve() if "--" in sys.argv else FILE
    assert dest.suffix == ".blend" and not dest.exists(), dest
    derive()
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
