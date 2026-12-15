"""Read-only R9-A Cycles review. Pass one or more named views of the same rig."""
import ast
import json
import math
import sys
from pathlib import Path
import bpy
from mathutils import Vector

D = Path(__file__).resolve().parent
sys.path.insert(0,str(D))
from build import MASTER, PRIMARY, SECONDARY, inputs

VIEWS = {
    "primary": PRIMARY,
    "secondary": SECONDARY,
    "plan": ((0,.54,-2.5),(0,.54,1.5),-2.62),
    "quarter": ((1.52,2.19,-.49),(0,.82,1.52),29),
    "opening": ((.75,.72,.86),(0,-.04,1.56),28),
    "reveal": ((-.12,.08,1.32),(-.407,.253,1.56),45),
    "console": ((0,-.18,1.09),(0,-.49,1.5),49),
    "visor": ((-.27,.02,.91),(-.34,-.49,1.5),45),
    "grip": ((.262,1.14,1.21),(.624,.94,1.50),52),
    "driver": ((.37,.135,1.212),(-.035,-.370,1.518),16),
    "passenger": ((-.37,.135,1.212),(.035,-.370,1.518),16),
    "rear": ((-.40,1.144,1.204),(.19,.318,1.551),15),
    "assembly": ((2.73,2.98,1.26),(0,.39,.925),35),
    "forward": ((-2.22,-2.96,1.39),(0,.30,.911),35),
    "side": ((3,.53,.91),(0,.53,.91),-3.04),
    "cabin": ((0,1.235,1.246),(0,-.26,1.17),13),
    "cutdriver": ((3.20,1.32,1.06),(0,.31,.92),31),
    "cutpassenger": ((-2.9,-1.10,1.06),(0,.34,.895),29),
}
HIDDEN = {"primary": {"bench"}, "cutdriver": {"frontE","rearD"}, "cutpassenger": {"frontF","rearC"}}
CONTEXT = {"driver","passenger","rear","assembly","forward","side","cabin", *HIDDEN}


def assembly(scene):
    # Read R8-F's actual placement table and mesh realization helper, not its entrypoint.
    old = D.parent / "R8-F"
    env = dict(ST=D.parent,D=old,bpy=bpy,math=math)
    for node in ast.parse((old/"context.py").read_text()).body:
        if ((isinstance(node,ast.Assign) and isinstance(node.targets[0],ast.Name)
             and node.targets[0].id in {"SOURCES","XF","ASM"})
            or (isinstance(node,ast.FunctionDef) and node.name == "realize")):
            exec(compile(ast.Module([node],type_ignores=[]),"R8-F/context.py","exec"),env)
    assert env["ASM"] == ["pair","bench","cockpit","frontF","frontE","rearC","rearD"]
    report = {}
    for k in env["ASM"]:
        path, name, _ = env["SOURCES"][k]
        with bpy.data.libraries.load(str(path),link=False) as (_, dst):
            dst.collections = [name]
        col = dst.collections[0]
        o = bpy.data.objects.new("Static • "+k,None)
        o.instance_type = "COLLECTION"
        o.instance_collection = col
        scene.collection.objects.link(o)
        if k in env["XF"]:
            o.rotation_euler,o.location = env["XF"][k]
        env["realize"](col)
        bpy.context.view_layer.update()
        zmax = max((o.matrix_world @ part.matrix_world @ Vector(pt)).z
                   for part in col.all_objects if part.type=="MESH" for pt in part.bound_box)
        report[k] = dict(maxZ=round(zmax,6), origin=list(o.location), yaw=o.rotation_euler.z,
                         hidden=o.hide_render, source=path.name)
    return report


def render(name, out, samples, pct, report):
    sc = bpy.context.scene
    view = name.split("-")[0]
    camera = sc.camera
    pos,t,lens = VIEWS[view]
    camera.location = pos
    camera.rotation_euler = (Vector(t)-Vector(pos)).to_track_quat("-Z","Y").to_euler()
    if lens < 0:
        camera.data.type = "ORTHO"
        camera.data.ortho_scale = -lens
    else:
        camera.data.type = "PERSP"
        camera.data.lens = lens
    sc.render.resolution_x,sc.render.resolution_y = {
        "plan": (1120,1660), "primary": (1720,960), "secondary": (1720,960),
        "assembly": (1536,960), "cabin": (1536,960)
    }.get(view,(1360,850))
    sc.render.resolution_percentage = pct
    sc.cycles.samples = samples
    sc.cycles.adaptive_threshold = .032
    sc.render.filepath = str(out/(name+".png"))
    assert not Path(sc.render.filepath).exists(), name
    tips = bpy.data.collections["R9A • Fibre tips"].objects[0]
    tips["enabled"] = name.endswith("-points")
    tips.update_tag()
    tips.hide_render = name.endswith("-clay")
    if name.endswith("-clay"):
        sc.view_layers[0].material_override = bpy.data.materials.get("R9A • Review clay")
        assert sc.view_layers[0].material_override
    else:
        sc.view_layers[0].material_override = None
    if report:
        # The PRIMARY's virtual camera behind row two would look through the head rests.
        for key,fields in report.items():
            fields["hidden"] = key in HIDDEN.get(view,())
            bpy.data.objects["Static • "+key].hide_render = fields["hidden"]
        bpy.context.view_layer.update()
        minz = min((o.matrix_world @ Vector(p)).z for o in bpy.data.collections[MASTER].all_objects
                   if o.type=="MESH" for p in o.bound_box)
        for fields in report.values():
            fields["verticalSeparationMm"] = round(1000*(minz-fields["maxZ"]),1)
            assert fields["verticalSeparationMm"] > 0
        (out/(name+".json")).write_text(json.dumps(report,indent=2)+"\n")
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    inputs()
    out, samples, pct, *views = sys.argv[sys.argv.index("--")+1:]
    full = "--isolated" not in views
    if not full:
        views.remove("--isolated")
    assert views and (not full or all(v.split("-")[0] in CONTEXT for v in views))
    sc = bpy.context.scene
    sc.render.use_persistent_data = len(views)>1
    report = assembly(sc) if full else None
    for view in views:
        render(view,Path(out).resolve(),int(samples),int(pct),report)
