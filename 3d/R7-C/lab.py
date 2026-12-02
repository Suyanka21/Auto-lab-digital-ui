"""Small curved samples; diagnostic only, not geometry added to the master."""
from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from geometry import bpy, np
from finishes import palette
from review_rig import orient, GROUPS


def render(dest):
    if dest.exists(): raise FileExistsError(dest)
    m=palette()
    keys=("dash","dw","cw","metal","upper","rubber","airbag","glass")
    for group in GROUPS: bpy.data.collections[group].hide_render=True
    for i,key in enumerate(keys):
        bpy.ops.mesh.primitive_cube_add(size=1)
        ob=bpy.context.object
        for v in ob.data.vertices:
            v.co.x*=.080; v.co.y*=.044; v.co.z*=.013
        ob.location=((i%4-1.5)*.087,-.5+(.5-i//4)*.056,.83)
        b=ob.modifiers.new("Soft sample edge","BEVEL"); b.width=.005; b.segments=5
        ob.modifiers.new("Planar top","WEIGHTED_NORMAL"); ob.data.materials.append(m[key])
    sc=bpy.context.scene;cam=sc.camera
    cam.location=(.12,-.15,1.30); orient(cam,(0,-.5,.83))
    cam.data.type="ORTHO";cam.data.ortho_scale=.40
    sc.render.resolution_x=920;sc.render.resolution_y=480;sc.render.resolution_percentage=100
    sc.cycles.samples=24;sc.render.filepath=str(dest.resolve())
    bpy.ops.render.render(write_still=True)


if __name__=="__main__": render(Path(sys.argv[-1]))
