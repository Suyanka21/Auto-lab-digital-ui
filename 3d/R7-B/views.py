"""Native Cycles views; shared camera definitions also work on the frozen A master."""
from pathlib import Path
import argparse
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from workshop import bpy,GROUPS
from review_rig import orient,context,RIG

MACROS={
    "primary":((-1.14,2.15,1.67),(-.005,-.29,.700),2.05),
    "wheel-centre":((.60,.47,1.24),(.425,-.37,.882),.335),
    "spoke":((.94,.32,1.20),(.53,-.37,.900),.192),
    "stack":((-.39,.59,1.065),(0,-.548,.817),.505),
    "duct":((-.72,.62,1.011),(-.60,-.543,.822),.383),
    "controls":((-.40,.24,1.56),(.001,-.207,.621),.738),
    "junction":((-.57,.45,.93),(-.040,-.453,.645),.487),
    "side-pocket":((-.90,.22,.74),(-.061,-.083,.477),.893),
    "rear-outlet":((-.25,1.12,.81),(0,.367,.516),.346),
    "brow":((.015,.65,1.22),(.428,-.630,.966),.590)}


def cameras():
    for name,(p,t,size) in MACROS.items():
        if bpy.data.objects.get("R7 / "+name):continue
        data=bpy.data.cameras.new(name);ob=bpy.data.objects.new("R7 / "+name,data)
        bpy.data.collections[RIG].objects.link(ob);ob.location=p;orient(ob,t)
        data.type="ORTHO";data.ortho_scale=size;data.clip_start=.01


def render(out,names,pilot):
    cameras();out.mkdir(parents=True,exist_ok=True);ctx=None
    sc=bpy.context.scene
    for name in names:
        view=name.removeprefix("before-")
        dest=out/(name+".png")
        if dest.exists():raise FileExistsError(dest)
        if view in ("context","driver") and not ctx:ctx=context()
        if ctx:
            for ob,_ in ctx.values():ob.hide_render=view not in ("context","driver")
        isolate=1 if view.startswith("wheel") or view=="spoke" else 0 if view in ("brow","duct","stack") else 2 if view in ("side-pocket","rear-outlet","controls") else None
        for i,g in enumerate(GROUPS):bpy.data.collections[g].hide_render=isolate is not None and i!=isolate
        sc.view_layers[0].material_override=bpy.data.materials["Clay • padded surface"] if view=="clay" else None
        sc.camera=bpy.data.objects["R7 / "+("primary" if view=="clay" else view)]
        square=view.startswith("wheel") or view=="spoke"
        sc.render.resolution_x,sc.render.resolution_y=(900,900) if square else (1280,820)
        sc.render.resolution_percentage=45 if pilot else 100
        sc.cycles.samples=5 if pilot else 24
        sc.render.filepath=str(dest.resolve());bpy.ops.render.render(write_still=True)


if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("out",type=Path);p.add_argument("views",nargs="+")
    p.add_argument("--pilot",action="store_true")
    a=p.parse_args(sys.argv[sys.argv.index("--")+1:]);render(a.out,a.views,a.pilot)
