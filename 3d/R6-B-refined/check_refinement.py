"""Fresh-open, read-only comparison in Blender 5.2.2. Distances are model mm."""
from hashlib import sha256
import json
from pathlib import Path
import sys

import bmesh
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
sys.path.insert(0,str(D.parent/"R6-B"))
import verify as previous
from refine import SOURCE, SOURCE_HASH, grid, read


def mm(values):
    return np.round(1000*np.asarray(values,dtype=float),2).tolist()


def segments(objects):
    result=[]
    for ob in objects:
        ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
        mesh=ev.to_mesh()
        try:
            mat=np.array(ev.matrix_world)
            p=read(mesh)@mat[:3,:3].T+mat[:3,3]
            indices=np.empty(2*len(mesh.edges),np.int32)
            mesh.edges.foreach_get("vertices",indices)
            result.append(p[indices.reshape(-1,2)])
        finally:
            ev.to_mesh_clear()
    return np.concatenate(result)


def section(e,axis,value):
    a,b=e.transpose(1,0,2)
    crosses=(a[:,axis]<value)!=(b[:,axis]<value)
    a,b=a[crosses],b[crosses]
    return a+(b-a)*((value-a[:,axis])/(b[:,axis]-a[:,axis]))[:,None]


def studio():
    sc=bpy.context.scene
    result=[sc.render.engine,sc.view_settings.view_transform,sc.view_settings.look,
            sc.view_settings.exposure,sc.view_settings.gamma]
    for ob in sorted(sc.objects,key=lambda ob:ob.name):
        if ob.type in ("CAMERA","LIGHT"):
            result.extend((ob.name,np.array(ob.matrix_world).tolist(),ob.data.type))
            if ob.type=="CAMERA":
                result.extend((ob.data.lens,ob.data.ortho_scale,ob.data.shift_x,ob.data.shift_y))
            else:
                result.extend((ob.data.energy,list(ob.data.color)))
    return result


def finish_settings():
    result={}
    for mat in bpy.data.materials:
        node=mat.node_tree.nodes.get(previous.FINISH) if mat.node_tree else None
        if node:
            result[mat.name]=(node.node_tree.name,[
                (s.name,s.default_value if isinstance(s.default_value,(float,int,bool))
                 else tuple(s.default_value)) for s in node.inputs if hasattr(s,"default_value")])
    return result


def landmarks(panels):
    out={}
    leaf=segments([bpy.data.objects["Centre • stowed armrest"]])
    for tag,sign in (("LH",-1),("RH",1)):
        back=segments([o for o in panels if o.name.startswith(tag+" back")])
        pan=segments([o for o in panels if o.name.startswith(tag+" pan")])
        side_gaps=[]
        for z in (.70,.82,.94,1.00):
            side_gaps.append(min(sign*section(back,2,z)[:,0])-max(sign*section(leaf,2,z)[:,0]))
        toe=[grid(panels[f"{tag} back • lumbar pad {i}"])[0,:,2].mean() for i in (1,2,3)]
        # Same lateral stations on each side of the inboard cushion nose.
        nose=[section(pan,0,sign*x)[:,1].min() for x in (.175,.30)]
        out[tag]={"leafToCoverAtZ700_820_940_1000":mm(side_gaps),
                  "meanLumbarToeZ":mm(toe),"innerNoseSetback":mm(nose[0]-nose[1]),
                  "outerShoulderXAtZ1000":mm(max(sign*section(back,2,1.)[:,0])),
                  "backTopZ":mm(back[:,:,2].max())}
    return out


def centre_checks():
    for name in ("lower bolster","headrest bridge","stowed armrest"):
        ob=bpy.data.objects["Centre • "+name]
        mesh=ob.data
        bm=bmesh.new()
        try:
            bm.from_mesh(mesh)
            assert all(e.is_manifold and e.is_contiguous for e in bm.edges) and bm.calc_volume(signed=True)>0
        finally:
            bm.free()
        assert all(p.area>1e-10 for p in mesh.polygons)
        uv=np.array([d.uv[:] for d in mesh.uv_layers.active.data])
        assert np.isfinite(uv).all()
        for face in mesh.polygons:
            p=uv[list(face.loop_indices)]; q=np.roll(p,1,axis=0)
            assert abs(np.sum(p[:,0]*q[:,1]-p[:,1]*q[:,0]))>1e-12
    leaf=bpy.data.objects["Centre • stowed armrest"]
    assert bpy.data.objects["Centre • armrest pull"].parent==leaf
    assert bpy.data.objects[leaf.name+" • topstitch"].parent==leaf


def run(out):
    assert not out.exists() and sha256(SOURCE.read_bytes()).hexdigest()==SOURCE_HASH
    assert sha256(previous.HIDE_FILE.read_bytes()).hexdigest()==previous.HIDE_HASH
    master=bpy.data.filepath
    base=D.parent/"R6-A/R6-A-rear-bench.blend"
    assert sha256(base.read_bytes()).hexdigest()==previous.FORM_HASH
    bpy.ops.wm.open_mainfile(filepath=str(base))
    bounds_a=previous.bounds(previous.snapshot(bpy.data.collections[previous.ROOT].all_objects)[0])
    bpy.ops.wm.open_mainfile(filepath=str(SOURCE))
    def collections():
        return [bpy.data.collections[n] for n in (previous.ROOT,previous.TAILOR,previous.DETAIL,previous.GUIDES)]
    root,panels,detail,guides=collections()
    before=landmarks(panels.objects)
    baseline=previous.snapshot(root.all_objects)[1]
    lighting,leather=studio(),finish_settings()
    unchanged=set(baseline)-set(panels.objects.keys())-set(detail.objects.keys())-{
        "Centre • "+s for s in ("stowed armrest","armrest pull","lower bolster","headrest bridge","reveal LH","reveal RH")}
    unchanged.update(n for n in detail.objects.keys() if n.startswith("Headrest"))
    bpy.ops.wm.open_mainfile(filepath=master)
    root,panels,detail,guides=collections()
    assert guides.hide_render and guides.hide_viewport
    assert len(guides.objects)==7 and {"Centre • reveal "+s for s in ("LH","RH")}<=set(guides.objects.keys())
    assert bytes(bpy.data.images[previous.PRIMARY.name].packed_file.data)==previous.PRIMARY.read_bytes()
    assert lighting==studio() and leather==finish_settings()
    previous.controls(root)
    centre_checks()
    groups={}
    for ob in panels.objects:
        groups.setdefault(ob["source_form"],[]).append(ob)
    assert sorted(map(len,groups.values()))==[6,6,6,13,13] and len(set(o.data.name for o in panels.objects))==44
    paired=0
    for key,pieces in groups.items():
        unmatched,count=previous.border_mates(pieces)
        assert unmatched==0,(key,unmatched)
        paired+=count
    stitches,max_dist=previous.thread_fit(detail)
    boxes,hashes=previous.snapshot(root.all_objects)
    assert all(hashes[n]==baseline[n] for n in unchanged)
    envelope_delta=previous.bounds(boxes)-bounds_a
    # Only the inboard cushion noses may project past the old envelope.
    assert np.max(abs(envelope_delta[:,[0,2]]))<.003 and abs(envelope_delta[1,1])<.003
    assert -.008<envelope_delta[0,1]<0
    nose=min(boxes,key=lambda n:boxes[n][0,1])
    assert nose.startswith("centre pan •")
    after=landmarks(panels.objects)
    for tag in after:
        b,a=before[tag],after[tag]
        assert min(b["leafToCoverAtZ700_820_940_1000"])>max(a["leafToCoverAtZ700_820_940_1000"])
        assert min(a["leafToCoverAtZ700_820_940_1000"])>0
        assert min(np.subtract(b["meanLumbarToeZ"],a["meanLumbarToeZ"]))>35
        assert abs(a["innerNoseSetback"])<abs(b["innerNoseSetback"])
        assert abs(b["backTopZ"]-a["backTopZ"])<.1
        assert abs(b["outerShoulderXAtZ1000"]-a["outerShoulderXAtZ1000"])<1
    dg=bpy.context.evaluated_depsgraph_get()
    for i in range(1,4):
        button=bpy.data.objects[f"Release • {i}"]
        tree=BVHTree.FromObject(button,dg)
        for ob in [*panels.objects,bpy.data.objects["Centre • lower bolster"]]:
            if np.all(boxes[button.name][0]<=boxes[ob.name][1]) and np.all(boxes[button.name][1]>=boxes[ob.name][0]):
                assert button.matrix_world==ob.matrix_world
                assert not tree.overlap(BVHTree.FromObject(ob,dg)),(button.name,ob.name)
    pair,cockpit=previous.context()
    gaps={c.name:mm(previous.bounds(boxes)[0,1]-previous.bounds(previous.snapshot(c.all_objects)[0])[1,1])
          for c in (*pair.children,cockpit)}
    assert len(gaps)==3 and min(gaps.values())>0
    report={"passed":True,"sourceSHA256":SOURCE_HASH,"units":"model mm","before":before,"after":after,
            "visibleEnvelopeDeltaFromR6A":mm(envelope_delta),"unchangedMeshesIncludingHeadrestsAndHardware":len(unchanged),
            "coverPieces":len(panels.objects),"pairedBoundaryEdges":paired,"independentPunchControls":6,
            "threadObjects":len(detail.objects),"fittedStitches":stitches,"maxStitchMidpointGap":max_dist,
            "clearReleaseFaces":3,"staticForeAftEnvelopeGap":gaps,
            "evaluatedGeometrySHA256":sha256(json.dumps(hashes,sort_keys=True).encode()).hexdigest(),
            "scope":"Static construction comparison only. Visual acceptance and installed fit are not established."}
    out.write_text(json.dumps(report,indent=2)+"\n")
    print(report)


if __name__=="__main__":
    run(Path(sys.argv[sys.argv.index("--")+1]))
