"""Blender 5.2.2. R10-refined-2 five-seat assembly: approved masters plus the refined shell.
Usage: blender -b --factory-startup --python-exit-code 1 -P assemble.py -- OUT.blend SHELL.blend BENCH.blend [--realize]
Default links the masters (read-only) and copies the headliner in so its star controls stay editable.
--realize writes an unlinked evaluation cache for audits and renders."""
import ast, math, sys
from pathlib import Path
import bpy
from mathutils import Matrix

D = Path(__file__).resolve().parent
sys.path[:0] = [str(D),str(D.parent/"R10")]
from hashlib import sha256
from inventory import sources

from form import DOOR_X, HINGE as AXES
# Assumed hinge axes (mm), inside the outer skin.
HINGE = {k:(AXES["front" if k[0]=="F" else "rear"][0]*(1 if k[1]=="L" else -1),AXES["front" if k[0]=="F" else "rear"][1]) for k in ("FL","FR","RL","RR")}
TRIM = {"FL":"frontE","FR":"frontF","RL":"rearD","RR":"rearC"}
LABEL = {"FL":"Door • front left • driver","FR":"Door • front right • passenger","RL":"Door • rear left","RR":"Door • rear right"}
FIXED = {"cockpit":"Cockpit • dash, steering, console","pair":"Front seats","bench":"Rear bench"}


def placed(bench=None):
    """R8-F placement, with all four door trims on one lateral datum. Y, Z, yaw and every master are unchanged.
    The bench is the ISOFIX derivative, in the approved bench position."""
    rows = sources()
    for k in TRIM.values():
        path,name,digest,(rot,(x,y,z)) = rows[k]
        rows[k] = (path,name,digest,(rot,(math.copysign(DOOR_X/1000,x),y,z)))
    path,_,_,pose = rows["bench"]
    rows["bench"] = (bench or D/"R10-refined-2-bench.blend","R6_REAR_BENCH_ISOFIX",None,pose)
    return rows


def realize(col):
    obs = [o for o in col.all_objects if o.type=="MESH"]
    for o in obs:
        for m in o.modifiers:
            m.show_viewport = m.show_render
            if m.type=="SUBSURF": m.levels = m.render_levels
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    for o in obs:
        if o.modifiers:
            old = o.data
            o.data = bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg)
            o.modifiers.clear()
            if old.users==0: bpy.data.meshes.remove(old)


def empty(name,parent,col,size=.08):
    o = bpy.data.objects.new(name,None)
    o.empty_display_size = size
    col.objects.link(o); o.parent = parent
    return o


def main(out,shell,bench,flat):
    assert out.is_absolute() and not out.exists()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    top = bpy.data.collections.new("R10_ASSEMBLY"); sc.collection.children.link(top)
    bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=not flat)
    root = empty("R10-refined-2 • Five-seat cabin",None,top,.3)
    src = placed(bench)

    def load(path,names):
        with bpy.data.libraries.load(str(path),link=not flat,relative=not flat) as (_,dst): dst.collections = list(names)
        return dst.collections

    def instance(name,col,parent,world):
        o = empty(name,parent,top)
        o.instance_type = "COLLECTION"; o.instance_collection = col
        bpy.context.view_layer.update()
        o.matrix_world = world
        if flat: 
            sc.collection.children.link(col); realize(col); sc.collection.children.unlink(col)
        return o

    def master(key,parent,label):
        path,name,digest,(rot,loc) = src[key]
        assert not digest or sha256(path.read_bytes()).hexdigest()==digest,key
        from mathutils import Euler
        o = instance(label,load(path,[name])[0],parent,Matrix.Translation(loc)@Euler(rot).to_matrix().to_4x4())
        o["master"] = key; o["source"] = path.name; o["sha256"] = sha256(path.read_bytes()).hexdigest()

    parts = load(shell,["R10_BODY","R10_ROOF_SKIN","R10_GLASS_AND_ENDS","R10_FLOOR","R10_BODY_L","R10_BODY_R","R10_DOOR_FL","R10_DOOR_FR","R10_DOOR_RL","R10_DOOR_RR"])
    parts = {c.name:c for c in parts}
    body = empty("Shell",root,top)
    for n,label in (("R10_FLOOR","Shell • floor, tunnel, mounts"),("R10_BODY_L","Shell • left side"),("R10_BODY_R","Shell • right side"),
                    ("R10_GLASS_AND_ENDS","Shell • screens and tailgate"),("R10_ROOF_SKIN","Shell • roof skin")):
        instance(label,parts[n],body,Matrix())
    for key,label in FIXED.items(): master(key,root,label)
    # Headliner: a local copy keeps star brightness and on/off editable here.
    path,name,digest,_ = src["roof"]
    assert sha256(path.read_bytes()).hexdigest()==digest
    with bpy.data.libraries.load(str(path),link=False) as (_,dst): dst.collections = [name]
    col = dst.collections[0]; top.children.link(col)
    if flat: realize(col)
    head = empty("Headliner • R9-B-refined copy",root,top); head["master"] = "roof"; head["sha256"] = digest
    bpy.context.view_layer.update()
    for o in [o for o in col.all_objects if o.parent is None]:
        w = o.matrix_world.copy(); o.parent = head; o.matrix_world = w
    for k,(x,y) in HINGE.items():
        h = empty(LABEL[k],root,top,.12)
        h.location = (x/1000,y/1000,.6)
        h["open_deg"] = 0.
        h.id_properties_ui("open_deg").update(min=0.,max=65.,description="Door opening angle, degrees")
        d = h.driver_add("rotation_euler",2).driver
        v = d.variables.new(); v.name = "a"; v.targets[0].id = h; v.targets[0].data_path = '["open_deg"]'
        d.expression = f"{'-' if x>0 else ''}a*{math.pi/180:.12f}"
        bpy.context.view_layer.update()
        master(TRIM[k],h,LABEL[k]+" • approved trim")
        instance(LABEL[k]+" • R10 closure",parts["R10_DOOR_"+k],h,Matrix())
    bpy.context.view_layer.update()
    for o in top.objects:
        if o.instance_collection and "master" in o:
            rot,loc = src[o["master"]][3]
            assert all(abs(a-b)<1e-5 for a,b in zip(o.matrix_world.translation,loc)),o.name
    bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=not flat)
    print("ASSEMBLED",len(top.objects),len(bpy.data.libraries))


if __name__=="__main__":
    a = sys.argv[sys.argv.index("--")+1:]
    main(Path(a[0]),Path(a[1]).resolve(),Path(a[2]).resolve(),"--realize" in a)
