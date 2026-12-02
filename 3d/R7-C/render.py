"""Render one or more views; fresh processes recommended for the seating context."""
import argparse
import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from geometry import bpy, GROUPS
from review_rig import orient, context, RIG
from forms import colour

DETAIL = {
    "cluster":((.02,.80,1.31),(.239,-.645,.979),.96),
    "armrest":((-.53,1.16,1.12),(0,.205,.568),.64),
    "veneer":((-.47,.46,.958),(-.434,-.555,.836),.355),
}
VIEWS = ("primary","driver","wheel-oblique","wheel-centre","cluster","stack","controls",
         "armrest","rear-outlet","veneer","context","clay")


def render(out,names,pilot):
    out.mkdir(parents=True,exist_ok=True)
    sc=bpy.context.scene
    sc.cycles.use_auto_tile=True
    sc.cycles.tile_size=256
    sc.cycles.debug_use_compact_bvh=True
    ctx=None
    gray=bpy.data.materials.get("Clay • padded surface") or colour("R7-C inspection grey",.35)
    for name in names:
        dest=out/(name+".png")
        if dest.exists(): raise FileExistsError(dest)
        needs=name in ("driver","context")
        if needs and ctx is None: ctx=context()
        for inst,_ in (ctx or {}).values(): inst.hide_render=not needs
        if name in DETAIL and "R7 / "+name not in bpy.data.objects:
            p,target,size=DETAIL[name]
            cam=bpy.data.cameras.new(name); ob=bpy.data.objects.new("R7 / "+name,cam)
            bpy.data.collections[RIG].objects.link(ob); ob.location=p; orient(ob,target)
            cam.type="ORTHO"; cam.ortho_scale=size; cam.clip_start=.01
        iso=(1 if name.startswith("wheel") else 0 if name in ("stack","cluster","veneer") else
             2 if name in ("controls","armrest","rear-outlet") else None)
        for i,g in enumerate(GROUPS): bpy.data.collections[g].hide_render=iso is not None and iso!=i
        sc.view_layers[0].material_override=gray if name=="clay" else None
        sc.camera=bpy.data.objects["R7 / "+("primary" if name=="clay" else name)]
        sc.render.resolution_x,sc.render.resolution_y=(900,900) if name.startswith("wheel") else (1280,820)
        sc.render.resolution_percentage=45 if pilot else 100
        sc.cycles.samples=6 if pilot else 40
        sc.render.filepath=str(dest.resolve()); bpy.ops.render.render(write_still=True)


if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("out",type=Path);p.add_argument("names",nargs="+",choices=VIEWS)
    p.add_argument("--pilot",action="store_true")
    a=p.parse_args(sys.argv[sys.argv.index("--")+1:]);render(a.out,a.names,a.pilot)
