"""Tonal thread follows the evaluated upholstery, not a projected line texture."""
from geometry import bpy, mesh, GROUPS, np, U, V, N, AXLE, cos, sin, pi
from cockpit import ledge


def fitted(name, source, rays, material, pitch, radius):
    dg=bpy.context.evaluated_depsgraph_get()
    host=bpy.data.objects[source]
    target=host.evaluated_get(dg)
    path=[]; normals=[]
    for start,direction in rays:
        hit,p,n,_=target.ray_cast(start,direction)
        if not hit: raise ValueError((name,start))
        path.append(tuple(p)); normals.append(tuple(n))
    path=np.asarray(path); normals=np.asarray(normals)
    length=np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]
    def sample(t,array):
        return np.array([np.interp(t,length,col) for col in array.T])
    pts=[]; faces=[]
    count=int(length[-1]/pitch)
    for k in range(count):
        mid=(k+.5)*length[-1]/count
        axis=sample(mid+.0004,path)-sample(mid-.0004,path)
        axis/=np.linalg.norm(axis)
        first=len(pts)
        for t,w,h in ((-.39,.25,-.50),(-.31,.85,.18),(0,1,.58),(.31,.85,.18),(.39,.25,-.50)):
            s=mid+t*pitch; p=sample(s,path); n=sample(s,normals); n/=np.linalg.norm(n)
            side=np.cross(n,axis); side/=np.linalg.norm(side)
            for j in range(6):
                a=2*pi*j/6
                pts.append(p+radius*(h*n+w*(cos(a)*side+.66*sin(a)*n)))
        for i in range(4):
            for j in range(6):
                a=first+6*i
                faces.append((a+j,a+(j+1)%6,a+6+(j+1)%6,a+6+j))
        faces.extend((tuple(first+j for j in reversed(range(6))),tuple(first+24+j for j in range(6))))
    ob=mesh(name,pts,faces,host.users_collection[0],[material])
    ob["sewnTo"]=host.name; ob["stitches"]=count


def sew(m):
    for s in (-1,1):
        rays=[]
        for a in np.linspace(0,2*pi,481):
            y=.202+.157*np.sign(sin(a))*abs(sin(a))**.48
            q=(y-.035)/.334
            from cockpit import smooth
            w=.121-.012*(1-smooth(0,.25,q))-.010*smooth(.84,1,q)
            x=s*(.0015+w*.5+(w*.5-.0065)*np.sign(cos(a))*abs(cos(a))**.48)
            rays.append(((x,y,.72),(0,0,-1)))
        fitted(f"Topstitch / console lid {s:+}",f"Armrest lid {s:+} • padded half",rays,m["ct"],.0043,.00038)
    fitted("Topstitch / padded dashboard shelf","Floating padded shelf • rolled leading edge",
           [((x,ledge(x)-.014,1.1),(0,0,-1)) for x in np.linspace(-.745,.167,360)],m["dt"],.0041,.00034)
    for idx,(lo,hi) in enumerate(((25,155),(206,248),(292,334))):
        rays=[]
        for a in np.radians(np.linspace(lo,hi,301)):
            radial=cos(a)*U+sin(a)*V
            rays.append((AXLE+.128*radial+.025*N,radial))
        fitted(f"Topstitch / inner grip {idx+1}","Rim • variable section and thumb swell",rays,m["wt"],.0039,.00035)
