"""Fresh-open check of R10-assembly.blend: sources, transforms, hierarchy, preservation and the shell digest.
Usage: blender -b R10-assembly.blend --python-exit-code 1 -P verify.py -- OUT.json [EXPECTED.json]"""
import hashlib, json, struct, sys
from hashlib import sha256
from pathlib import Path
import bpy
from mathutils import Euler, Matrix

sys.path.insert(0,str(Path(__file__).resolve().parent))
from inventory import sources
from assemble import HINGE, LABEL, TRIM
from seats import PADDLES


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
    src = sources()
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
    rep["placement"] = "seven approved instances equal the R8-F frame"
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
    # Seat derivative differs only at two paddles.
    seat = next(o for o in masters if o["master"]=="pair").instance_collection
    ours = {o.name:digest(o) for o in seat.all_objects if o.type=="MESH"}
    _,base = fresh(src["pair"][0],src["pair"][1])
    strip = lambda n: n.rsplit(".",1)[0] if n[-3:].isdigit() else n
    from collections import Counter
    diff = (Counter(ours.values())-Counter(base.values()))
    changed = sorted(n for n,v in ours.items() if v in diff)
    assert changed==sorted(PADDLES) and len(ours)==len(base),changed
    rep["seatChanges"] = changed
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
