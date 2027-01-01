"""Blender 5.2.2. R6-B-refined rear bench with four ISOFIX bracket slots. The approved file is only read.
Usage: blender -b --factory-startup --python-exit-code 1 -P bench.py -- OUT.blend OUT.json"""
import json, sys
from hashlib import sha256
from pathlib import Path
import bmesh, bpy
from mathutils import Euler, Matrix, Vector
from mathutils.bvhtree import BVHTree

D = Path(__file__).resolve().parent
sys.path[:0] = [str(D),str(D.parent/"R10")]
from form import isofix
from inventory import sources

NAME = "R6_REAR_BENCH_ISOFIX"


def boxes():
    for r in isofix(json.loads((D/"fit.json").read_text())):
        for part in ("mouth","throat","link","shaft"):
            (x0,x1),y,z = r[part]
            x = sorted((x0*r["s"],x1*r["s"]))
            yield r,part,[v/1000 for v in (x[0],y[0],z[0])],[v/1000 for v in (x[1],y[1],z[1])]


def cut(b,M,lo,hi):
    """Remove the faces of b inside a world-space box, splitting only faces that touch it."""
    I = M.inverted(); R = M.to_3x3().transposed()
    def near(f):
        q = [M@v.co for v in f.verts]
        return all(min(p[i] for p in q)<=hi[i]+1e-6 and max(p[i] for p in q)>=lo[i]-1e-6 for i in range(3))
    if not any(near(f) for f in b.faces): return 0
    bmesh.ops.triangulate(b,faces=[f for f in b.faces if near(f) and len(f.verts)>3])
    for i in range(3):
        for c in (lo[i],hi[i]):
            fs = [f for f in b.faces if near(f)]
            p = Vector((0,0,0)); p[i] = c; n = Vector((0,0,0)); n[i] = 1
            bmesh.ops.bisect_plane(b,geom=fs+list({e for f in fs for e in f.edges})+list({v for f in fs for v in f.verts}),dist=1e-7,plane_co=I@p,plane_no=R@n)
    dead = [f for f in b.faces if all(lo[i]-1e-7<(M@f.calc_center_median())[i]<hi[i]+1e-7 for i in range(3))]
    bmesh.ops.delete(b,geom=dead,context="FACES")
    return len(dead)


def sleeve(col,name,lo,hi,mat):
    """Open-ended rectangular tube, 1.4 mm wall, lining the slot through the plinth."""
    t = .0014
    V,F = [],[]
    for z in (lo[2],hi[2]):
        for d in (0,t): V += [(x,y,z) for x,y in ((lo[0]+d,lo[1]+d),(hi[0]-d,lo[1]+d),(hi[0]-d,hi[1]-d),(lo[0]+d,hi[1]-d))]
    for k in range(4):
        j = (k+1)%4
        F += [(k,j,8+j,8+k),(4+j,4+k,12+k,12+j),(j,k,4+k,4+j),(8+k,8+j,12+j,12+k)]
    me = bpy.data.meshes.new(name); me.from_pydata(V,[],F)
    b = bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(me); b.free()
    uv = me.uv_layers.new(name="Metres")
    for p in me.polygons:
        n = [abs(v) for v in p.normal]; i,j = [(1,2),(0,2),(0,1)][n.index(max(n))]
        for l in p.loop_indices: co = me.vertices[me.loops[l].vertex_index].co; uv.data[l].uv = (co[i],co[j])
    me.materials.append(mat)
    o = bpy.data.objects.new(name,me); col.objects.link(o); return o


def main(out,report):
    path,name,digest,(rot,loc) = sources()["bench"]
    assert sha256(path.read_bytes()).hexdigest()==digest and not Path(out).exists()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(str(path),link=False) as (_,dst): dst.collections = [name]
    col = dst.collections[0]; col.name = NAME; bpy.context.scene.collection.children.link(col)
    W = Matrix.Translation(loc)@Euler(rot).to_matrix().to_4x4()
    for o in col.all_objects:      # slots cut the surface seen in renders, so smoothing is applied only where a slot passes
        for m in o.modifiers:
            m.show_viewport = m.show_render
            if m.type=="SUBSURF": m.levels = m.render_levels
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    rep = dict(source=path.name,sourceSha256=digest,changed={},added=[],unchanged=0)
    obs = [o for o in col.all_objects if o.type=="MESH"]
    for o in obs:
        M = W@o.matrix_world
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg)
        b = bmesh.new(); b.from_mesh(me)
        for _,_,lo,hi in boxes():      # split quads first, so the reference surface is the same triangles that get cut
            fs = [f for f in b.faces if len(f.verts)>3 and all(min((M@v.co)[i] for v in f.verts)<=hi[i]+1e-6 and max((M@v.co)[i] for v in f.verts)>=lo[i]-1e-6 for i in range(3))]
            if fs and not o.name.startswith("Foot"): bmesh.ops.triangulate(b,faces=fs)
        old = BVHTree.FromBMesh(b); before = [v.co.copy() for v in b.verts]
        n = sum(cut(b,M,lo,hi) for _,_,lo,hi in boxes() if not o.name.startswith("Foot"))
        if not n:
            rep["unchanged"] += 1; b.free(); bpy.data.meshes.remove(me); continue
        bmesh.ops.delete(b,geom=[v for v in b.verts if not v.link_faces],context="VERTS")
        edge = {v for v in b.verts if any(all(lo[i]-.001<(M@v.co)[i]<hi[i]+.001 for i in range(3)) for _,_,lo,hi in boxes())}
        bmesh.ops.dissolve_degenerate(b,edges=[e for e in b.edges if e.verts[0] in edge and e.verts[1] in edge],dist=3e-6)
        slip = max(old.find_nearest(v.co)[3] for v in b.verts)*1000
        new = BVHTree.FromBMesh(b)
        far = [p for p in before if not any(all(lo[i]-1e-6<=(M@p)[i]<=hi[i]+1e-6 for i in range(3)) for _,_,lo,hi in boxes())]
        lost = max(new.find_nearest(p)[3] for p in far)*1000
        assert slip<.01 and lost<.01,(o.name,slip,lost)
        b.to_mesh(me); b.free()
        mods = [m.type for m in o.modifiers]; o.modifiers.clear()
        nm = o.data.name; o.data = me; me.name = nm+" • ISOFIX slots"
        rep["changed"][o.name] = dict(facesRemoved=n,modifiersApplied=mods,maxSurfaceShiftMm=round(slip,4),outsideSlotLossMm=round(lost,4))
    mat = bpy.data.materials["R6 • structural graphite"]
    I = W.inverted()
    for i,(r,part,lo,hi) in enumerate(boxes()):
        if part!="shaft": continue
        s = sleeve(col,f"ISOFIX {i//4+1} • slot sleeve",[lo[0],lo[1],.334],[hi[0],hi[1],.480],mat)
        s.matrix_world = I; rep["added"].append(s.name)
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=str(Path(out).resolve()),compress=True)
    Path(report).write_text(json.dumps(rep,indent=1,ensure_ascii=False)+"\n")
    print("BENCH",rep)


if __name__=="__main__": main(*sys.argv[sys.argv.index("--")+1:])
