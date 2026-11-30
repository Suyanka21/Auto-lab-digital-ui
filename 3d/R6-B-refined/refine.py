"""Blender 5.2.2 LTS. Refine the fitted covers in a copy of the R6-B master."""
from hashlib import sha256
from pathlib import Path
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.dont_write_bytecode = True
D = Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/"R6-B"))
import tailor as sewing

SOURCE = D.parent/"R6-B/R6-B-rear-bench.blend"
SOURCE_HASH = "85f65166eb878fde849edbef2bca8c08fca2c1d8cd3ee051579bd2fa39468d11"
tags = ("LH","centre","RH")


def smooth(x):
    x = np.clip(x,0,1)
    return x*x*(3-2*x)


def read(mesh):
    xyz=np.empty(3*len(mesh.vertices),np.float32)
    mesh.vertices.foreach_get("co",xyz)
    return xyz.reshape(-1,3).astype(float)


def write(mesh, xyz):
    mesh.vertices.foreach_set("co",xyz.astype("f").ravel())
    mesh.update()


def grid(ob):
    # First quad is reversed on the left back; stride is the largest index minus one.
    n=max(ob.data.polygons[0].vertices)
    return read(ob.data).reshape(-1,n-1,3)


def opening(z):
    """Half-width of the middle upholstery, shared by leaf, bolster and bridge."""
    return (.141-.024*smooth((z-.618)/.437)+.010*smooth((z-1.04)/.079)
            +.020*(1-smooth((z-.521)/.088)))


def edge_profile(pieces):
    # Slice R6-B's inner wall; its abscissa changes with both height and rake.
    segments=[]
    for ob in pieces:
        p=read(ob.data)
        ix=np.empty(2*len(ob.data.edges),np.int32)
        ob.data.edges.foreach_get("vertices",ix)
        e=p[ix.reshape(-1,2)]
        segments.extend(e[(abs(e[:,:,0]).min(1)<.204) & (np.ptp(e[:,:,2],axis=1)>1e-7)])
    e=np.array(segments)
    levels=np.arange(.519,1.103,.001)
    xs=[]
    for z in levels:
        a,b=e[(e[:,:,2].min(1)<=z)&(e[:,:,2].max(1)>=z)].transpose(1,0,2)
        xs.append(abs(a[:,0]+(b[:,0]-a[:,0])*(z-a[:,2])/(b[:,2]-a[:,2])).min())
    return levels,xs


def reshape_back(ob,profile):
    p=read(ob.data)
    x,y,z=p.T.copy()
    ax=abs(x)
    s=ax-.442
    # Lower the stitched toe while leaving the actual foam/cushion tuck in place.
    w=(1-smooth((abs(s)-.134)/.085))*smooth((z-.49)/.096)*(1-smooth((z-.603)/.285))
    dz=-.044*w
    # Both diagonal wing seams climb more steeply into the shoulders.
    dz+=.036*smooth((abs(s)-.135)/.112)*np.exp(-((z-.922)/.080)**2)
    inner=1-smooth((ax-.178)/.185)
    slide=(np.interp(z,*profile)-opening(z)-.0018)*inner*smooth((z-.519)/.074)
    # Keep the cap's original corner radius above the last reliable slice.
    p[:,0]-=np.sign(x)*slide
    p[:,2]+=dz
    p[:,1]+=.32*dz
    # Relax the forward-projecting inboard bolster into the middle seat.
    depth=y-(1.189+.32*(z-.505))
    p[:,1]+=inner*.68*np.maximum(0,-depth-.011)
    write(ob.data,p)


def pattern(ob,pts):
    ob.data.uv_layers.remove(ob.data.uv_layers[sewing.finish.PATTERN])
    ob.data.attributes.remove(ob.data.attributes[sewing.finish.MARGIN])
    sewing.punch_coordinates(ob,pts)


def restitch(ob, paths):
    orig=bpy.data.objects.get(ob.name+" • topstitch")
    if orig:
        bpy.data.objects.remove(orig,do_unlink=True)
    if paths:
        mat=bpy.data.materials[sewing.THREAD]
        detail=bpy.data.collections[sewing.DETAIL]
        # Keep the old curve datablock from claiming the generated object's name.
        old=bpy.data.curves.get(ob.name+" • topstitch")
        if old and old.users==0:
            bpy.data.curves.remove(old)
        sewing.finish.running_stitches(ob,paths,detail,mat)


def cover_seams(ob):
    name,part=ob.name.split(" • ")
    if part.endswith("return"):
        return
    p=grid(ob)
    if ob.data.materials[0].name.startswith("Rear •"):
        pattern(ob,p)
    sides=[]
    if "back" in name:
        if part=="shoulder yoke":
            sides=[(k,.0027) for k in ("left","right","toe","crown")]
        elif "lumbar pad" in part:
            sides=[("left",.0025)]+([("right",.0025)] if part.endswith("3") else [])
        elif "bolster" in part or "wing" in part:
            inner=part.startswith("inner")
            sides=[("right" if inner else "left",.0038)]
            if "wing" in part:
                sides.append(("toe",.0029))
            elif not inner:
                sides.extend([("right",.012),("right",.0152)])
    elif part not in ("wrap apron",):
        if name.startswith("centre"):
            # A single plain waterfall; both attachment lines lie at its sides.
            if part in ("left cheek","right cheek"):
                sides=[("left" if part.startswith("left") else "right",.0032)]
        else:
            sides=[("toe",.0028)]
            if part.endswith("cheek"):
                sides.append(("right" if part=="left cheek" else "left",.003))
    if sides or bpy.data.objects.get(ob.name+" • topstitch"):
        ns=sewing.norm(np.cross(np.gradient(p,axis=1),np.gradient(p,axis=0)))
        if name=="LH back":
            ns*=-1
        restitch(ob,[sewing.seam_line(p,ns,side,inset) for side,inset in sides])


def cushion(tag, pieces):
    centre=tag=="centre"
    env=sewing.Envelope(bpy.data.objects["Cushion • "+tag],(15,17),False)
    for j,cut in enumerate((0,.002,.008,.011,.010,.006,.002)):
        env.points[:,j,2]-=cut*(.55+.45*np.sin(np.linspace(0,np.pi,15)))
    join={}
    for ob in sorted(pieces,key=lambda ob:ob.name.endswith("return")):
        old=read(ob.data)
        if ob.name.endswith("return"):
            p=np.array([join[tuple(np.round(v,6))] for v in old])
        else:
            p=old.copy()
            x,y,z=old.T
            # Gradually remove the independent cheek rolls across the middle
            # waterfall, stopping short of the buckle wells at the back.
            blend=(1-smooth((abs(x)-.164)/.115))*(1-smooth((y-1.02)/.085))
            loops=np.empty(len(ob.data.loops),np.int32)
            ob.data.loops.foreach_get("vertex_index",loops)
            uv=np.empty(len(loops)*2,np.float32)
            ob.data.uv_layers[0].data.foreach_get("uv",uv)
            st=np.empty((len(p),2))
            st[loops]=uv.reshape(-1,2)
            base=env.at(*st.T)
            p+=(base-old)*(1 if centre else blend[:,None])
            # Remove the scallop at the two internal nose junctions, not at the doors.
            near=np.exp(-((abs(x)-.165)/.044)**2)
            p[:,1]-=.0155*near*(1-smooth((y-.763)/.192))
            p[:,2]+=(.004*(1-smooth((abs(x)-.128)/.072))-.004*near)*blend*smooth((z-.46)/.061)
            d=grid(ob).shape
            # UVs at the apron wrap differ by one period. Carry a single
            # result across every original sewn edge despite float UV storage.
            indices=np.arange(len(p)).reshape(d[:2])
            for i in np.unique(np.r_[indices[0],indices[-1],indices[:,0],indices[:,-1]]):
                p[i]=join.setdefault(tuple(np.round(old[i],6)),p[i].copy())
            if centre:
                ob.data.materials[0]=bpy.data.materials["Cognac • surrounds"]
                ob.data.polygons.foreach_set("material_index",np.zeros(len(ob.data.polygons),np.int32))
        write(ob.data,p)


def centre_block(name, section):
    ob=bpy.data.objects["Centre • "+name]
    a=np.arange(64)*(np.pi/32)
    x=np.sign(np.cos(a))*abs(np.cos(a))**.23
    face=np.sign(np.sin(a))*abs(np.sin(a))**.27
    # A shallow swept seam above/below the armrest, instead of rectangular borders.
    seam_lo=.620+.012*x*x
    seam_hi=1.057-.008*x*x
    lo,hi={
        "leaf":(seam_lo+.0013,seam_hi-.0013),
        "base":(.488+0*x,seam_lo-.0013),
        "bridge":(seam_hi+.0013,1.124-.005*x*x),
    }[section]
    points=[]
    for t,edge in ((0,.0028),(.008,.0010),(.028,0),(.10,0),(.24,0),(.47,0),
                   (.70,0),(.89,0),(.972,0),(.992,.0010),(1,.0028)):
        z=lo+(hi-lo)*t
        width=opening(z)-edge
        station=x*width
        depth=.074-2*edge
        y=(1.189+.32*(z-.505)-.019+depth*(face+1)/2+edge
           -.008*(1-x*x)*np.maximum(0,-face)-.0025*np.sin(t*np.pi)*np.maximum(0,-face))
        points.extend(np.column_stack((station,y,z))-np.array(ob.matrix_world.translation))
    n=len(a); m=len(points)//n
    faces=[(i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k) for i in range(m-1) for k in range(n)]
    faces.extend((tuple(reversed(range(n))),tuple(range((m-1)*n,m*n))))
    mesh=bpy.data.meshes.new("Refitted "+name)
    mesh.from_pydata(points,[],faces)
    mesh.update()
    rings=np.array(points).reshape(m,n,3)
    # Cut at the rear centre; use surface distances rather than angular spacing
    # on the superellipse. Give each end cap its own planar island.
    start=n//4
    ordered=np.roll(rings,-start,axis=1)
    u=sewing.finish.length(np.concatenate([ordered,ordered[:,:1]],axis=1),1)
    v=sewing.finish.length(ordered,0)
    uv=[]
    for i in range(m-1):
        for k in range(n):
            j=(k-start)%n
            uv.extend([(u[row,col],v[row,col%n]) for row,col in
                       ((i,j),(i,j+1),(i+1,j+1),(i+1,j))])
    for face,shift in zip(faces[-2:],(.0,.36)):
        planar=np.array(points)[list(face),:2]
        uv.extend(planar-planar.min(axis=0)+[shift,v.max()+.012])
    mesh.uv_layers.new(name="Padded cover • metre unwrap").data.foreach_set("uv",np.asarray(uv,"f").ravel())
    mesh.polygons.foreach_set("use_smooth",np.ones(len(faces),bool))
    mesh.materials.append(ob.data.materials[0])
    ob.data=mesh
    return ob


def middle():
    for tag in ("LH","RH"):
        # The old raised facing strips are retained only as editable guides.
        ob=bpy.data.objects["Centre • reveal "+tag]
        for coll in list(ob.users_collection):
            coll.objects.unlink(ob)
        bpy.data.collections[sewing.GUIDES].objects.link(ob)
    centre_block("lower bolster","base")
    centre_block("headrest bridge","bridge")
    arm=centre_block("stowed armrest","leaf")
    bpy.context.view_layer.update()
    tree=BVHTree.FromObject(arm,bpy.context.evaluated_depsgraph_get())
    pivot=np.array(arm.matrix_world.translation)
    paths=[]
    for side in (-1,1):
        p,n=[],[]
        for z in np.linspace(.638,1.041,161):
            x=side*(opening(z)-.005)
            loc,no,_,_=tree.ray_cast(np.array((x,0,z))-pivot,(0,1,0))
            assert loc is not None
            p.append(tuple(loc)); n.append(tuple(no))
        paths.append((np.array(p),np.array(n)))
    restitch(arm,paths)
    seam=bpy.data.objects[arm.name+" • topstitch"]
    seam.parent=arm
    seam.matrix_parent_inverse=arm.matrix_world.inverted()
    # Re-seat the pull over the raised top edge and against the new face.
    tab=bpy.data.objects["Centre • armrest pull"]
    tab.location+=Vector((0,-.009,.013))


def build(out):
    if out.exists() or out.suffix!=".blend" or sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()!=SOURCE_HASH:
        raise ValueError("Open the published R6-B master; use a fresh .blend destination")
    panels=bpy.data.collections[sewing.TAILOR]
    for tag in tags:
        if tag!="centre":
            pieces=[o for o in panels.objects if o.name.startswith(tag+" back")]
            profile=edge_profile(pieces)
            for ob in pieces:
                reshape_back(ob,profile)
        cushion(tag,[ob for ob in panels.objects if ob.name.startswith(tag+" pan")])
    for ob in panels.objects:
        cover_seams(ob)
    middle()
    bpy.data.collections[sewing.ROOT]["stage"]="R6-B-refined • stowed; awaiting owner visual review"
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)


if __name__=="__main__":
    build(Path(sys.argv[sys.argv.index("--")+1]).resolve())
