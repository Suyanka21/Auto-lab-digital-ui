"""Blender 5.2.2. Read-only inventory of approved masters in the R8-F cabin frame. Units: mm.
Usage: blender -b --factory-startup --python-exit-code 1 -P inventory.py -- OUT.json"""
import ast, json, math, sys
from hashlib import sha256
from pathlib import Path
import bpy
from mathutils import Euler, Matrix, Vector

D = Path(__file__).resolve().parent
ST = D.parent


def sources():
    env = dict(ST=ST,D=ST/"R8-F",math=math)
    for n in ast.parse((ST/"R8-F/context.py").read_text()).body:
        if isinstance(n,ast.Assign) and getattr(n.targets[0],"id","") in {"SOURCES","XF","ASM"}:
            exec(compile(ast.Module([n],type_ignores=[]),"context","exec"),env)
    rows = {k:(*env["SOURCES"][k],env["XF"].get(k,((0,0,0),(0,0,0)))) for k in env["ASM"]}
    rows["roof"] = (ST/"R9-B-refined/R9-B-refined-headliner.blend","R9_A_HEADLINER_MASTER",
                    "8bcc1e46aa5a4245abd8a52ff36f3a3614c35742416adc49b9ea3c0e23e7d2d3",((0,0,0),(0,0,0)))
    return rows


def main(out):
    report = {}
    for key,(path,name,digest,(rot,loc)) in sources().items():
        actual = sha256(path.read_bytes()).hexdigest()
        assert not digest or digest==actual,key
        bpy.ops.wm.read_factory_settings(use_empty=True)
        with bpy.data.libraries.load(str(path),link=False) as (_,dst):
            dst.collections = [name]
        col = dst.collections[0]
        bpy.context.scene.collection.children.link(col)
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        world = Matrix.Translation(loc)@Euler(rot).to_matrix().to_4x4()
        parts,empties = {},{}
        for o in col.all_objects:
            mw = world@o.matrix_world
            if o.type!="MESH":
                empties[o.name] = [round(v*1000,1) for v in mw.translation]
                continue
            e = o.evaluated_get(dg)
            m = e.to_mesh()
            pts = [mw@v.co for v in m.vertices]
            tris = sum(len(p.vertices)-2 for p in m.polygons)
            e.to_mesh_clear()
            if pts:
                parts[o.name] = dict(min=[round(min(p[i] for p in pts)*1000,1) for i in range(3)],
                                     max=[round(max(p[i] for p in pts)*1000,1) for i in range(3)],
                                     triangles=tris,materials=[s.name for s in o.material_slots if s.material])
        report[key] = dict(file=str(path.relative_to(ST.parent)),sha256=actual,collection=name,
                           yawDeg=round(math.degrees(rot[2]),3),locationMm=[round(v*1000,3) for v in loc],
                           min=[min(p["min"][i] for p in parts.values()) for i in range(3)],
                           max=[max(p["max"][i] for p in parts.values()) for i in range(3)],
                           triangles=sum(p["triangles"] for p in parts.values()),parts=parts,empties=empties)
        print("INV",key,len(parts),report[key]["min"],report[key]["max"],report[key]["triangles"])
    Path(out).write_text(json.dumps(report,indent=1,ensure_ascii=False)+"\n")


if __name__=="__main__":
    main(sys.argv[sys.argv.index("--")+1])
