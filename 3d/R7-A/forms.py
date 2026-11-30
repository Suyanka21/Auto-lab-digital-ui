"""Section and aperture tools for the R7-A neutral master (Blender 5.2.2)."""
from math import cos, pi, sin
import bmesh
import bpy
import numpy as np


def colour(name,value):
    m=bpy.data.materials.new(name)
    m.diffuse_color=(value,value,value,1)
    m.use_nodes=True
    bs=m.node_tree.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value=m.diffuse_color
    bs.inputs["Roughness"].default_value=.63
    return m


def mesh(name,points,faces,group,materials,slots=None,sub=0):
    data=bpy.data.meshes.new(name)
    data.from_pydata(points,[],faces)
    data.update()
    for m in materials:
        data.materials.append(m)
    if slots is not None:
        data.polygons.foreach_set("material_index",np.asarray(slots,"i"))
    bm=bmesh.new()
    bm.from_mesh(data)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(data)
    bm.free()
    # Dominant-plane, metre-scale chart per face for clay inspection. Not a bake atlas.
    uv=data.uv_layers.new(name="Section projection • metres")
    for f in data.polygons:
        axes=((1,2),(0,2),(0,1))[np.argmax(np.abs(f.normal))]
        for i in f.loop_indices:
            p=data.vertices[data.loops[i].vertex_index].co
            uv.data[i].uv=(p[axes[0]],p[axes[1]])
        f.use_smooth=True
    ob=bpy.data.objects.new(name,data)
    group.objects.link(ob)
    if sub:
        mod=ob.modifiers.new("Surface from sections","SUBSURF")
        mod.levels=mod.render_levels=sub
    return ob


def loft(name,rows,group,materials,sub=1,bands=None,loop=False):
    n=len(rows[0]); m=len(rows)
    assert all(len(row)==n for row in rows)
    faces=[]; slots=[]
    for i in range(m if loop else m-1):
        j=(i+1)%m
        for k in range(n):
            l=(k+1)%n
            faces.append((i*n+k,i*n+l,j*n+l,j*n+k))
            slots.append(bands[i] if bands else 0)
    if not loop:
        faces.extend((tuple(range(n-1,-1,-1)),tuple(range((m-1)*n,m*n))))
        slots.extend((0,bands[-1] if bands else 0))
    return mesh(name,np.vstack(rows),faces,group,materials,slots,sub)


def shape(n=48,ex=.28,ez=None):
    ez=ex if ez is None else ez
    a=np.arange(n)*2*pi/n
    return np.column_stack((np.sign(np.cos(a))*abs(np.cos(a))**ex,
                            np.sign(np.sin(a))*abs(np.sin(a))**ez))


def section_range(a,b,n=33):
    return np.unique(np.r_[a,a+.0025,np.linspace(a+.008,b-.008,n),b-.0025,b])


def across(name,a,b,profile,group,mat,n=33):
    return loft(name,[[(x,y,z) for y,z in profile(x)] for x in section_range(a,b,n)],group,[mat],2)


def pad(name,mapping,w,h,d,group,mat,ex=.25):
    ring=shape(ex=ex)
    rows=[[mapping(x*w*s,z*h*s,depth) for x,z in ring] for s,depth in
          ((.93,-d),(.99,-d),(1,-d*.8),(1,-d*.20),(.986,0),(.95,d*.06))]
    return loft(name,rows,group,[mat],1)


def aperture(name,mapping,w,h,border,depth,group,frame,lining,ex=.26,profile=None):
    """Closed rear wall and rolled lip: no carrier surface across the mouth."""
    ring=shape(ex=ex) if profile is None else profile
    rows=[]
    for hx,hz,d in ((w-.002,h-.002,-depth-.004),(w,h,-depth),(w,h,-.002),
                    (w-.002,h-.002,0),(w-border+.001,h-border+.001,0),
                    (w-border,h-border,-.002),(w-border,h-border,-.006),
                    (w-border-.004,h-border-.004,-depth+.003),
                    (w-border-.006,h-border-.006,-depth)):
        rows.append([mapping(x*hx,z*hz,d) for x,z in ring])
    return loft(name,rows,group,[frame,lining],1,[0,0,0,0,0,1,1,1])


def straight(cx,y,z,rake=.0):
    return lambda u,v,d:(cx+u,y-rake*v+d,z+v)


def swept(name,sections,group,mat,sub=2):
    return loft(name,sections,group,[mat],sub)
