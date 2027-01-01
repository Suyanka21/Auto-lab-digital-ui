"""Fresh-open check of R10-refined-2-assembly.blend: sources, transforms, hierarchy, preservation and the shell digest.
Usage: blender -b R10-refined-2-assembly.blend --python-exit-code 1 -P verify.py -- OUT.json [EXPECTED.json]"""
import hashlib, json, struct, sys
from hashlib import sha256
from pathlib import Path
import bpy
from mathutils import Euler, Matrix

sys.path.insert(0,str(Path(__file__).resolve().parent))
sys.path.append(str(Path(__file__).resolve().parent.parent/"R10"))
from assemble import HINGE, LABEL, TRIM, placed

INV = json.loads((Path(__file__).resolve().parent.parent/"R10/inventory.json").read_text())


def digest(o):
    h = hashlib.sha256()
    me = o.data
    for v in me.vertices: h.update(struct.pack("<3f",*(round(c,6)+0. for c in v.co)))
    for p in me.polygons: h.update(struct.pack(f"<{len(p.vertices)+1}i",p.material_index,*p.vertices))
    for u in me.uv_layers:
        for d in u.data: h.update(struct.pack("<2f",*(round(c,5)+0. for c in d.uv)))
    h.update(json.dumps([[round(c,6)+0. for r in o.matrix_world for c in r],[m.type for m in o.modifiers],[s.material.name.split(".")[0] if s.material else None for s in o.material_slots]]).encode())
    return h.hexdigest()


def fresh(path,name):
    """A second in-memory copy of a frozen collection, digested then dropped."""
    before = set(bpy.data.collections)
    with bpy.data.libraries.load(str(path),link=False) as (_,dst): dst.collections = [name]
    col = dst.collections[0]
    bpy.context.scene.collection.children.link(col); bpy.context.view_layer.update()
    out = {}
    for o in col.all_objects:
        if o.type=="MESH": out[o.name] = digest(o)
    names = sorted(out)
    bpy.context.scene.collection.children.unlink(col)
    return sorted(out.values()),out


def main(out,expect=None):
    sc = bpy.context.scene
    src = placed()
    rep = {}
    libs = sorted(Path(bpy.path.abspath(l.filepath)).resolve() for l in bpy.data.libraries)
    assert all(l.filepath.startswith("//") for l in bpy.data.libraries)
    rep["libraries"] = {str(p.relative_to(Path(__file__).resolve().parent.parent)):sha256(p.read_bytes()).hexdigest()
                        for p in libs if not p.name.startswith("R10-")}
    rep["linkedR10Files"] = [p.name for p in libs if p.name.startswith("R10-")]
    masters = [o for o in sc.objects if o.instance_collection and "master" in o]
    assert sorted(o["master"] for o in masters)==sorted(k for k in src if k!="roof")
    for o in masters:
        k = o["master"]; rot,loc = src[k][3]
        want = Matrix.Translation(loc)@Euler(rot).to_matrix().to_4x4()
        assert all(abs(a-b)<2e-6 for r,s in zip(o.matrix_world,want) for a,b in zip(r,s)),k
    from inventory import sources
    base = sources()
    rep["movedFromR8FMm"] = {k:[round((a-b)*1000,3) for a,b in zip(src[k][3][1],base[k][3][1])] for k in src if k!="roof" and tuple(src[k][3][1])!=tuple(base[k][3][1])}
    assert sorted(rep["movedFromR8FMm"])==sorted(TRIM.values()) and not any(y or z for _,y,z in rep["movedFromR8FMm"].values())
    for k,t in TRIM.items():
        h = sc.objects[LABEL[k]]
        assert h["open_deg"]==0 and sorted(c.instance_collection.name for c in h.children)==sorted([src[t][1],"R10_DOOR_"+k])
    rep["doors"] = {k:LABEL[k] for k in HINGE}
    # Headliner copy equals the frozen master.
    col = bpy.data.collections["R9_A_HEADLINER_MASTER"]
    here = sorted(digest(o) for o in col.all_objects if o.type=="MESH")
    there,_ = fresh(src["roof"][0],src["roof"][1])
    assert here==there and len(here)==92
    rep["headliner"] = "92 meshes identical to R9-B-refined"
    tips = [o for o in col.all_objects if o.name.startswith("Fibre tips")][0]
    rep["starControls"] = {k:tips[k] for k in ("enabled","intensity")}
    assert tips.library is None
    # Every linked instance is the approved file itself, except the rear bench derivative.
    for o in masters:
        k = o["master"]; path = src[k][0]
        assert Path(bpy.path.abspath(o.instance_collection.library.filepath)).name==path.name,k
        if k!="bench": assert sha256(path.read_bytes()).hexdigest()==INV[k]["sha256"],k
    # The bench derivative equals the approved bench apart from the recorded slot parts and sleeves.
    log = json.loads((Path(__file__).resolve().parent/"bench-changes.json").read_text())
    assert log["sourceSha256"]==INV["bench"]["sha256"]==sha256(base["bench"][0].read_bytes()).hexdigest()
    col = next(o.instance_collection for o in masters if o["master"]=="bench")
    now = {o.name:digest(o) for o in col.all_objects if o.type=="MESH"}
    _,was = fresh(base["bench"][0],base["bench"][1])
    assert sorted(set(now)-set(was))==sorted(log["added"]) and not set(was)-set(now)
    assert sorted(n for n in was if was[n]!=now[n])==sorted(log["changed"])
    rep["benchDerivative"] = dict(approvedSource=log["sourceSha256"],identicalParts=sum(was[n]==now[n] for n in was),slotParts={n:now[n] for n in sorted(log["changed"])},sleeves=sorted(log["added"]))
    shell = {}
    for name in ("R10_BODY_L","R10_BODY_R","R10_FLOOR","R10_GLASS_AND_ENDS","R10_ROOF_SKIN","R10_DOOR_FL","R10_DOOR_FR","R10_DOOR_RL","R10_DOOR_RR"):
        c = next(c for c in bpy.data.collections if c.name==name and c.library)
        shell[name] = {o.name:digest(o) for o in sorted(c.all_objects,key=lambda o:o.name) if o.type=="MESH"}
    rep["shell"] = shell
    rep["hierarchy"] = {o.name:[c.name for c in o.children if c.instance_collection or c.children or "master" in c] for o in sc.objects if o.type=="EMPTY" and o.children}
    rep["missingImages"] = [i.name for i in bpy.data.images if i.source=="FILE" and not i.packed_file and not Path(bpy.path.abspath(i.filepath,library=i.library)).exists()]
    assert not rep["missingImages"]
    Path(out).write_text(json.dumps(rep,indent=1,ensure_ascii=False)+"\n")
    same = json.loads(json.dumps(rep))==json.loads(Path(expect).read_text()) if expect else None
    print("PASS",len(sum((list(v) for v in shell.values()),[])),"shell meshes; match:",same)
    assert same in (None,True)


if __name__=="__main__":
    main(*sys.argv[sys.argv.index("--")+1:])
