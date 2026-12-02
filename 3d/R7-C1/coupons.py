"""Swap actual materials on a single, unmoved 96 mm bevelled pad. Render only."""
import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from shared import bpy, regions, LEATHER, LEATHER_ID, SOURCES, GROUPS, seat_mat
from review_rig import orient


def render(out):
    out.mkdir(parents=True,exist_ok=True)
    pair,_,digest=SOURCES["pair"]
    mats=regions()
    samples={"shelf":mats["dash"],"rails-lids":mats["console"],
             "r5c-surround":seat_mat(LEATHER,LEATHER_ID),"r5d-surround":seat_mat(pair,digest)}
    for g in GROUPS:bpy.data.collections[g].hide_render=True
    bpy.ops.mesh.primitive_cube_add(size=1)
    ob=bpy.context.object
    for v in ob.data.vertices:
        v.co.x*=.096;v.co.y*=.055;v.co.z*=.015
    ob.location=(0,-.5,.83)
    b=ob.modifiers.new("Padded turn","BEVEL");b.width=.006;b.segments=8
    ob.modifiers.new("Flat top","WEIGHTED_NORMAL")
    sc=bpy.context.scene
    cam=sc.camera; cam.location=(.04,-.30,1.07); orient(cam,ob.location)
    cam.data.type="ORTHO";cam.data.ortho_scale=.123
    sc.render.resolution_x,sc.render.resolution_y=480,300
    sc.render.resolution_percentage=100;sc.cycles.samples=32
    ob.data.materials.append(samples["shelf"])
    for key,m in samples.items():
        dest=out/(key+".png")
        if dest.exists():raise FileExistsError(dest)
        ob.data.materials[0]=m
        sc.render.filepath=str(dest.resolve());bpy.ops.render.render(write_still=True)


if __name__=="__main__":render(Path(sys.argv[-1]))
