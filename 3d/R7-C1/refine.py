"""Change rail-edge shading and two plain-hide tones only; use a fresh path."""
import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from shared import bpy, SOURCE, SOURCE_ID, DECK, OLD_ROOT, ROOT, regions, sha256, seat_mat, tone, LEATHER, LEATHER_ID
import bmesh
from workshop import width, FRONT


def rim_edges(mesh):
    bm=bmesh.new()
    try:
        bm.from_mesh(mesh)
        # Split the complete top-to-generated-rim perimeter. Terminating a split
        # mid-run leaves a single bad corner that streaks across its triangle.
        boundary=[e for e in bm.edges if e.is_boundary]
        for e in boundary:
            assert (all(abs(abs(v.co.x)-width(v.co.y)+.017)<1e-5 for v in e.verts)
                    or any(all(abs(v.co.y-end)<1e-6 for v in e.verts) for end in (FRONT,.373)))
        return sorted(e.index for e in boundary)
    finally:bm.free()


def build(dest):
    if dest.suffix!=".blend" or dest.exists():raise ValueError("Use a new .blend path")
    assert sha256(SOURCE.read_bytes()).hexdigest()==SOURCE_ID
    bpy.ops.wm.open_mainfile(filepath=str(SOURCE))
    m=bpy.data.objects[DECK].data
    edges=rim_edges(m)
    assert edges and not any(m.edges[k].use_edge_sharp for k in edges)
    for k in edges:m.edges[k].use_edge_sharp=True
    m.update()
    ref=seat_mat(LEATHER,LEATHER_ID)
    rgb=tone(ref).default_value[:]
    mats=regions()
    for key in ("dash","console"):
        tone(mats[key]).default_value=rgb
        mats[key].diffuse_color=rgb
    bpy.data.materials.remove(ref)
    root=bpy.data.collections[OLD_ROOT]
    root.name=ROOT
    root["r7cSha256"]=SOURCE_ID
    root["checkpoint"]="R7-C1 • cockpit finish refinement; owner visual review pending"
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
    print(f"Split {len(edges)} existing boundary edges for shading; no vertex or face edits.")


if __name__=="__main__":build(Path(sys.argv[-1]).resolve())
