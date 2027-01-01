"""Blender 5.2.2. Build the R10-refined-2 cabin shell and hardware interfaces. No approved component is loaded except R9-B materials.
Usage: blender -b --factory-startup --python-exit-code 1 -P shell.py -- OUT.blend"""
import json, math, sys
from pathlib import Path
import bpy
from mathutils import Vector

D = Path(__file__).resolve().parent
sys.path[:0] = [str(D),str(D.parent/"R9-B")]
import finish
from form import *

ROOF_FILE = D.parent/"R9-B-refined/R9-B-refined-headliner.blend"
LETTER = {1:"L",-1:"R"}
MAT = {}


def materials():
    with bpy.data.libraries.load(str(ROOF_FILE),link=False) as (_,dst):
        dst.materials = ["R9B • Nap","R9B • Seal","R9B • Satin","R9B • Grip"]
    for k,m in zip(("nap","seal","satin","plastic"),dst.materials):
        MAT[k] = m
    def make(key,rgb,rough,tex=None,**kw):
        m = finish.material(key,rgb,rough,**kw)
        m.name = "R10 • "+key
        if tex: finish.texture(m,*tex[:3],cloth=tex[3])
        MAT[key] = m
    make("pillar",(.47,.395,.325),.86,(1450,.00016,(.8,.92),False),Sheen_Weight=.12)   # warm taupe, Cabin PRIMARY
    make("steel",(.33,.335,.345),.34,Metallic=.9)
    make("carpet",(.017,.0165,.018),.95,(620,.0011,(.88,.99),True))
    make("trim",(.012,.0118,.0125),.55,(1300,.00006,(.5,.62),False))
    make("paint",(.075,.072,.068),.28,Metallic=.55,Coat_Weight=.8,Coat_Roughness=.06)
    make("frit",(.003,.003,.0035),.22)
    make("belt",(.012,.012,.013),.8,(2400,.0003,(.75,.88),False))
    make("glazing",(.86,.89,.88),.0,IOR=1.5,Transmission_Weight=1.)
    # Soft light passes the thin panes directly; camera and glossy rays still see real glass.
    t = MAT["glazing"].node_tree
    p,out = t.nodes["Principled BSDF"],t.nodes["Material Output"]
    path = finish.node(t,"ShaderNodeLightPath",60,640,"Ray type")
    either = finish.node(t,"ShaderNodeMath",250,640,"Shadow or diffuse")
    either.operation = "MAXIMUM"
    t.links.new(path.outputs["Is Shadow Ray"],either.inputs[0]); t.links.new(path.outputs["Is Diffuse Ray"],either.inputs[1])
    clear = finish.node(t,"ShaderNodeBsdfTransparent",60,40,"Clear path")
    clear.inputs[0].default_value = (.84,.87,.86,1)
    mix = finish.node(t,"ShaderNodeMixShader",330,300,"Pane")
    t.links.new(either.outputs[0],mix.inputs[0]); t.links.new(p.outputs[0],mix.inputs[1]); t.links.new(clear.outputs[0],mix.inputs[2])
    t.links.new(mix.outputs[0],out.inputs[0])
    make("mirror",(.8,.81,.82),.03,Metallic=1.)


def project(me):
    uv = me.uv_layers.active or me.uv_layers.new(name="Metres")
    for p in me.polygons:
        n = [abs(v) for v in p.normal]
        i,j = [(1,2),(0,2),(0,1)][n.index(max(n))]
        for l in p.loop_indices:
            co = me.vertices[me.loops[l].vertex_index].co
            uv.data[l].uv = (co[i],co[j])


def thicken(o,mm,offset):
    """Real sheet thickness, so the cut edges get usable UVs."""
    m = o.modifiers.new("Thickness","SOLIDIFY"); m.thickness = mm/1000; m.offset = offset
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    old = o.data; o.data = bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg)
    o.modifiers.clear(); name = old.name; bpy.data.meshes.remove(old); o.data.name = name
    project(o.data)


def mesh(col,name,verts,faces,mat,smooth=38):
    me = bpy.data.meshes.new(name)
    me.from_pydata([(x/1000,y/1000,z/1000) for x,y,z in verts],[],faces)
    me.validate()
    import bmesh
    b = bmesh.new(); b.from_mesh(me)
    bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-6)
    bmesh.ops.dissolve_degenerate(b,edges=b.edges,dist=1e-6)
    bmesh.ops.recalc_face_normals(b,faces=b.faces)
    if all(e.is_manifold for e in b.edges) and b.calc_volume(signed=True)<0:
        bmesh.ops.reverse_faces(b,faces=b.faces)
    b.to_mesh(me); b.free()
    project(me)
    me.shade_smooth()
    me.set_sharp_from_angle(angle=math.radians(smooth))
    o = bpy.data.objects.new(name,me)
    for m in (mat if isinstance(mat,(list,tuple)) else [mat]):
        me.materials.append(MAT[m])
    col.objects.link(o)
    return o


def spread(length,r=16):
    """0..1 samples, dense in the edge radius."""
    ends = [0,.04,.12,.26,.48,.75,1]
    r = min(r,length*.45)
    a = [e*r/length for e in ends]
    n = max(1,int((length-2*r)/28))
    mid = [r/length+(1-2*r/length)*k/n for k in range(1,n)]
    return sorted({round(v,6) for v in a+mid+[1-v for v in a]})


def slab(col,name,rows,inner,outer,mat,sx=1,r=16,cyclic=False,axis="x"):
    """Closed padded panel. rows[i] = 2-D polyline points (y,z); inner/outer give the third coordinate."""
    n,m = len(rows),len(rows[0])
    run = lambda pts: list(accumulate([0]+[math.dist(p,q) for p,q in zip(pts,pts[1:])]))
    along = [run(row) for row in rows]
    down = [run([row[j] for row in rows]) for j in range(m)]
    V,F = [],[]
    for face in (0,1):
        for i in range(n):
            for j in range(m):
                y,z = rows[i][j]
                e = min(along[i][j],along[i][-1]-along[i][j])
                if not cyclic: e = min(e,down[j][i],down[j][-1]-down[j][i])
                k = 1-min(1,e/r)
                h = .3+.7*math.sqrt(max(0,1-k*k))
                a,b = inner(y,z),outer(y,z)
                d = b if face else b+(a-b)*h
                V.append((d*sx,y,z) if axis=="x" else (y*sx,d,z))
    at = lambda f,i,j: f*n*m+(i%n)*m+j
    for i in range(n if cyclic else n-1):
        for j in range(m-1):
            F.append((at(0,i,j),at(0,i+1,j),at(0,i+1,j+1),at(0,i,j+1)))
            F.append((at(1,i,j),at(1,i,j+1),at(1,i+1,j+1),at(1,i+1,j)))
        for j in (0,m-1):
            F.append((at(0,i,j),at(1,i,j),at(1,i+1,j),at(0,i+1,j)))
    if not cyclic:
        for i in (0,n-1):
            for j in range(m-1):
                F.append((at(0,i,j),at(0,i,j+1),at(1,i,j+1),at(1,i,j)))
    return mesh(col,name,V,F,mat)


def painted(o,sx,axis=0):
    """Paint only the outside face; inner faces and shut edges stay dark."""
    o.data.materials.append(MAT["seal"])
    for p in o.data.polygons: p.material_index = int(p.normal[axis]*sx<.5)
    return o


def between(a,b,r=16,n=None):
    """Rows joining matching points of two polylines."""
    L = max(math.dist(p,q) for p,q in zip(a,b))
    ts = spread(L,r)
    return [[(p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t) for t in ts] for p,q in zip(a,b)]


def frange(a,b,d):
    n = max(1,round((b-a)/d))
    return [a+(b-a)*i/n for i in range(n+1)]


def eased(a,b,d,r=16):
    return [a+(b-a)*t for t in spread(b-a,r)] if d is None else frange(a,b,d)


def tube(col,name,pts,radius,mat,closed=False,section=8,flat=1.):
    pts = [Vector(p) for p in pts]
    n = len(pts)
    V,F = [],[]
    for i,p in enumerate(pts):
        a = pts[(i-1)%n] if closed or i else p
        b = pts[(i+1)%n] if closed or i<n-1 else p
        t = (b-a).normalized()
        u = t.cross(Vector((1,0,0)))
        u = (u if u.length>.1 else t.cross(Vector((0,1,0)))).normalized()
        w = t.cross(u)
        for k in range(section):
            q = 2*math.pi*k/section
            V.append(tuple(p+u*math.cos(q)*radius+w*math.sin(q)*radius*flat))
    for i in range(n if closed else n-1):
        for k in range(section):
            F.append((i*section+k,((i+1)%n)*section+k,((i+1)%n)*section+(k+1)%section,i*section+(k+1)%section))
    if not closed:
        F += [tuple(range(section)),tuple((n-1)*section+k for k in range(section))]
    return mesh(col,name,V,F,mat,60)


def box(col,name,lo,hi,mat,bevel=2.):
    x0,y0,z0 = lo; x1,y1,z1 = hi
    V = [(x,y,z) for x in (x0,x1) for y in (y0,y1) for z in (z0,z1)]
    o = mesh(col,name,V,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],mat)
    b = o.modifiers.new("Edge radius","BEVEL"); b.width = bevel/1000; b.segments = 3
    return o


def resample(loop,n):
    """Closed 2-D loop with even spacing."""
    L = list(loop)+[loop[0]]
    run = list(accumulate([0]+[math.dist(p,q) for p,q in zip(L,L[1:])]))
    fy,fz = curve(list(zip(run,[p[0] for p in L]))),curve(list(zip(run,[p[1] for p in L])))
    return [(fy(run[-1]*i/n),fz(run[-1]*i/n)) for i in range(n)]


def rounded(poly,rad,n=7):
    out = []
    for i,p in enumerate(poly):
        p = Vector(p); a = Vector(poly[i-1]); b = Vector(poly[(i+1)%len(poly)])
        ra = min(rad,(a-p).length*.45); rb = min(rad,(b-p).length*.45)
        s,e = p+(a-p).normalized()*ra,p+(b-p).normalized()*rb
        for k in range(n+1):
            t = k/n
            out.append(tuple(s*(1-t)**2+p*2*t*(1-t)+e*t*t))
    return out


def inset(loop,d):
    """Offset a closed loop inward by d."""
    area = sum(p[0]*q[1]-q[0]*p[1] for p,q in zip(loop,loop[1:]+loop[:1]))
    s = 1 if area>0 else -1
    out = []
    for i,p in enumerate(loop):
        a,b = Vector(loop[i-1]),Vector(loop[(i+1)%len(loop)])
        t = (b-a).normalized()
        out.append((p[0]-t.y*d*s,p[1]+t.x*d*s))
    return out


WINDOWS = {
    "front":[(-692,1036),(-692,a_low(-692)-7)]+[(y,min(a_low(y)-7,rail(y)-5)) for y in frange(-660,440,44)]+[(456,rail(456)-5),(459,1064)],
    "rear":[(564,1042)]+[(566,rail(566)-5)]+[(y,rail(y)-5) for y in frange(610,1345,49)]+[(c_line(rail(1385)-5),rail(1385)-5),(c_line(1068),1068)],
    "quarter":[(1652,1100),(1846,1100),(1736,1232),(1626,1268)],
}


def glass_panel(col,name,loop,sx,d=5.):
    """Curved pane built from vertical columns on the side plane."""
    edges = list(zip(loop,loop[1:]+loop[:1]))
    lo,hi = min(p[0] for p in loop)+.6,max(p[0] for p in loop)-.6
    rows = []
    for y in [lo+(hi-lo)*t for t in spread(hi-lo,40)]:
        zs = [p[1]+(q[1]-p[1])*(y-p[0])/(q[0]-p[0]) for p,q in edges if (p[0]-y)*(q[0]-y)<=0 and p[0]!=q[0]]
        a,b = min(zs),max(zs)
        rows.append([(y,a+(b-a)*k/14) for k in range(15)])
    return slab(col,name,rows,lambda y,z:side(y,z)-4-d,lambda y,z:side(y,z)-4,"glazing",sx,.4)


def screen(col,name,edge,centre,power,nv=26,nu=60,frit=(.055,.06),thick=5.):
    """Curved front or rear glass with a painted black border; edge(v), centre(v) -> xyz."""
    V,F,black = [],[],[]
    for off in (0,1):
        for i in range(nv+1):
            v = i/nv
            e,c = edge(v),centre(v)
            for j in range(nu+1):
                u = -1+2*j/nu
                k = abs(u)**power
                V.append((e[0]*u,c[1]+(e[1]-c[1])*k+(thick*.6*(1 if c[1]<0 else -1))*off,c[2]+(e[2]-c[2])*k-thick*.8*off))
    at = lambda f,i,j:f*(nv+1)*(nu+1)+i*(nu+1)+j
    for i in range(nv):
        for j in range(nu):
            F += [(at(0,i,j),at(0,i,j+1),at(0,i+1,j+1),at(0,i+1,j)),(at(1,i,j),at(1,i+1,j),at(1,i+1,j+1),at(1,i,j+1))]
            dark = min((i+.5)/nv,1-(i+.5)/nv)<frit[1] or min((j+.5)/nu,1-(j+.5)/nu)<frit[0]
            black += [dark,dark]
    for i in range(nv):
        for j in (0,nu): F.append((at(0,i,j),at(0,i+1,j),at(1,i+1,j),at(1,i,j))); black.append(True)
    for j in range(nu):
        for i in (0,nv): F.append((at(0,i,j),at(0,i,j+1),at(1,i,j+1),at(1,i,j))); black.append(True)
    o = mesh(col,name,V,F,["glazing","frit"],60)
    assert len(o.data.polygons)==len(black)
    for p,b in zip(o.data.polygons,black): p.material_index = int(b)
    return o


def body(col,sx):
    L = LETTER[sx]
    name = lambda s: f"{L} • {s}"
    # A pillar: columns between the windscreen edge and the door window, blending into the liner side edge.
    ys = frange(-1168,-466,20)
    top = [(y,min(a_line(y)+4,rail(y)-1) if y>-640 else a_line(y)+4) for y in ys]
    low = [(y,max(1030,min(a_low(y),t[1]-6))) for y,t in zip(ys,top)]
    slab(col,name("A-pillar trim"),between(low,top),lambda y,z:side(y,z)-54,lambda y,z:side(y,z)-3.5,"pillar",sx,18)
    slab(col,name("A-pillar outer"),between(low,top),lambda y,z:side(y,z)-3,lambda y,z:side(y,z)+3,"paint",sx,6)
    # Fixed front quarter light and division post.
    q = rounded([(-716,1040),(-716,a_low(-716)+6),(-1002,1050),(-996,1040)],14)
    glass_panel(col,name("Front quarter glass"),q,sx)
    slab(col,name("Quarter division post"),between([(-721,z) for z in frange(1071,a_low(-701)+4,40)],[(-701,z) for z in frange(1071,a_low(-701)+4,40)],5),
         lambda y,z:side(y,z)-26,lambda y,z:side(y,z)+3,"seal",sx,5)
    # Hinge pillar and footwell side.
    zs = frange(232,1034,28)
    slab(col,name("Hinge pillar and cowl side trim"),between([(-1008,z) for z in zs],[(FRONT_LEAD(z,SHUT),z) for z in zs]),
         lambda y,z:max(791,side(y,z)-60 if z>1000 else 791),lambda y,z:skin(y,z)-9 if y<-805 else 878,"trim",sx,14)
    zs = frange(850,1034,28)
    slab(col,name("Cowl side trim"),between([(-1186,z) for z in zs],[(-1004,z) for z in zs]),
         lambda y,z:791,lambda y,z:skin(y,z)-9,"trim",sx,10)
    # Dash end finisher: fills the space beside the approved dash end cap, 14 mm or more clear of the swinging door.
    cap = curve(json.loads((D/"dashend.json").read_text())["capAftEdge"])
    V,F = [],[]
    zs = frange(560,912,11)
    for i,z in enumerate(zs):
        e = cap(z)-7; k = 4 if i in (0,len(zs)-1) else 0
        V += [(x*sx,y-k,z) for x,y in ((770.4,-765),(770.4,e-10),(772.5,e-4),(778,e-.8),(786,e),(800,e-1),(808,e-4),(813.5,e-9),(816,e-17),(816,-765))]
    for i in range(len(zs)-1): F += [(i*10+k,(i+1)*10+k,(i+1)*10+(k+1)%10,i*10+(k+1)%10) for k in range(10)]
    F += [tuple(range(10)),tuple((len(zs)-1)*10+k for k in range(10))]
    mesh(col,name("Dash end finisher"),V,F,"trim",45)
    box(col,name("Windscreen corner plug"),*lohi(786*sx,822*sx,-1184,-1146,1012,1036),"seal",1)
    # B pillar: graphite fabric upper, moulded lower in the measured door gap.
    zs = frange(1071,LINER_Z(510)-10,24)
    w = lambda z:58+20*step(1290,1438,z)
    slab(col,name("B-pillar upper trim"),between([(510-w(z),z) for z in zs],[(510+w(z),z) for z in zs]),
         lambda y,z:side(510,z)-(98-38*step(1083,1330,z)),lambda y,z:side(y,z)-32,"nap",sx,20)
    slab(col,name("B-pillar outer applique"),between([(463,z) for z in frange(1069,rail(510)-2,30)],[(557,z) for z in frange(1069,rail(510)-2,30)],6),
         lambda y,z:side(y,max(z,BELT))-31,lambda y,z:side(y,max(z,BELT))-7,"frit",sx,5)
    zs = frange(300,1070,22)
    f = [(FRONT_TAIL(z,SHUT),z) for z in zs]
    b = [(min(606,REAR_LEAD(z,SHUT)),z) for z in zs]
    slab(col,name("B-pillar lower trim"),between(f,b),lambda y,z:806,lambda y,z:884,"trim",sx,14)
    zs = frange(1071,rail(510)-2,30)
    slab(col,name("B-pillar inner stop plate"),between([(450,z) for z in zs],[(577,z) for z in zs],4),
         lambda y,z:side(y,z)-31.5,lambda y,z:side(y,z)-29.5,"seal",sx,1)
    zs = frange(380,1064,38)   # plate behind the shut line between front and rear door skins
    slab(col,name("B-pillar shut-line plate"),between([(476,z) for z in zs],[(547,z) for z in zs],3),
         lambda y,z:882,lambda y,z:893,"seal",sx,1)
    # Belt-line baffles close the slits where the door shut lines meet the window frames.
    slab(col,name("B-pillar belt baffle"),between([(462,z) for z in frange(985,1100,12)],[(563,z) for z in frange(985,1100,12)],3),
         lambda y,z:880,lambda y,z:893,"seal",sx,1)
    slab(col,name("Front shut-line belt baffle"),between([(-728,z) for z in frange(940,1076,12)],[(-703,z) for z in frange(940,1076,12)],3),
         lambda y,z:880,lambda y,z:891,"seal",sx,1)
    # C and D: one graphite panel around the rear quarter light, moulded trim below the belt.
    zs = frange(1074,rail(1400)-1,20)
    slab(col,name("C-pillar inner stop plate"),between([(c_line(z)-13,z) for z in zs],[(c_line(z)+40,z) for z in zs],4),
         lambda y,z:side(y,z)-31.5,lambda y,z:side(y,z)-29.5,"seal",sx,1)
    hole = resample(rounded(WINDOWS["quarter"],26),96)
    ys = frange(1400,1700,30)
    outer = [(c_line(1082)+13,1082)]+[(c_line(z)+13,z) for z in frange(1110,1370,26)]+[(y,rail(y)+2) for y in ys if y>c_line(rail(1412))+13]
    outer = [(y,min(z,rail(y)+2)) if y<1700 else (y,z) for y,z in outer]
    outer += [(y,rear_line(y)-6) for y in frange(1712,2030,30)]+[(2046,1082)]
    oloop = resample(outer,960)
    ring = []
    cy,cz = 1730,1175
    for p in hole:
        ang = math.atan2(p[1]-cz,p[0]-cy)
        best = min(oloop,key=lambda q:abs((math.atan2(q[1]-cz,q[0]-cy)-ang+math.pi)%(2*math.pi)-math.pi))
        ring.append((best,p))
    slab(col,name("C and D-pillar trim"),between([r[0] for r in ring],[r[1] for r in ring],18),
         lambda y,z:side(y,z)-54,lambda y,z:side(y,z)-10,"nap",sx,18,cyclic=True)
    slab(col,name("C and D-pillar outer"),between([r[0] for r in ring],[r[1] for r in ring],6),
         lambda y,z:side(y,z)-8,lambda y,z:side(y,z)+3,"paint",sx,5,cyclic=True)
    glass_panel(col,name("Rear quarter glass"),inset(hole,-6),sx)
    lz = LATCH_Z["rear"]
    zs = sorted(set(frange(362,lz-34,26)+[lz-28,lz-26,lz,lz+26,lz+28]+frange(lz+34,1078,26)))
    def arch(y,z):
        bulge = 205*step(1425,1540,y)*(1-step(1880,1985,y))*(1-step(700,835,z))
        return 806+(side(y,1070)-60-806)*step(840,1078,z)-bulge
    slab(col,name("Rear quarter lower trim"),between([(REAR_TAIL(z,SHUT),z) for z in zs],[(2086,z) for z in zs]),
         arch,lambda y,z:881 if abs(z-lz)<27 and y<REAR_TAIL(lz)+90 else skin(y,z)-9,"trim",sx,14)
    # Roof side rail outside the liner edge.
    V,F = [],[]
    ys = frange(-600,1712,30)
    for y in ys:
        x,z,s = LINER_X(y)+4,rail(y)+3,side(y,rail(y))
        V += [(p*sx,y,q) for p,q in ((x,z),(s+3,z),(s+4,z+14),(s-6,z+34),(x+6,z+46),(x,z+40))]
    for i in range(len(ys)-1):
        F += [(i*6+k,(i+1)*6+k,(i+1)*6+(k+1)%6,i*6+(k+1)%6) for k in range(6)]
    F += [tuple(range(6)),tuple((len(ys)-1)*6+k for k in range(6))]
    mesh(col,name("Roof side rail"),V,F,"paint")
    V,F = [],[]
    for y in ys:
        x,z,s = LINER_X(y),LINER_Z(y),side(y,rail(y))
        V += [(p*sx,y,q) for p,q in ((x-15,z-6.5),(x-12,z-4),(s-1,z-4),(s-1,z-9),(x-12,z-9))]
    for i in range(len(ys)-1): F += [(i*5+k,(i+1)*5+k,(i+1)*5+(k+1)%5,i*5+(k+1)%5) for k in range(5)]
    F += [tuple(range(5)),tuple((len(ys)-1)*5+k for k in range(5))]
    mesh(col,name("Liner edge finisher"),V,F,"seal",60)
    # Stop lip inboard of the window frames closes the light gap above them.
    V,F = [],[]
    ys = frange(-455,1420,25)
    for y in ys:
        s,z = side(y,rail(y)),rail(y)
        V += [(p*sx,y,q) for p,q in ((s-35.5,z-17),(s-30,z-17),(s-29.5,z+1),(s-36,z+1))]
    for i in range(len(ys)-1): F += [(i*4+k,(i+1)*4+k,(i+1)*4+(k+1)%4,i*4+(k+1)%4) for k in range(4)]
    F += [(0,1,2,3),tuple((len(ys)-1)*4+k for k in range(4))]
    mesh(col,name("Window frame stop lip"),V,F,"seal",60)
    # Sill: carpet edge to rocker. Height steps between the measured front and rear door undersides.
    V,F = [],[]
    ys = frange(-1008,1396,18)
    for y in ys:
        h,z = HALF(y),sill_top(y)
        fl = FLOOR_F+(FLOOR_R-FLOOR_F)*step(560,735,y) if y>-690 else 236
        xo = skin(y,230)-9
        V += [(p*sx,y,q) for p,q in ((h-26,fl-9),(h,fl-7),(h+7,(fl+z)/2-3),(h+20,z-3),(h+28,z),(xo-8,z),(xo-2,z-3),(xo,z-10),(xo-4,120),(xo-30,104),(h-26,104))]
    m = 11
    for i in range(len(ys)-1):
        F += [(i*m+k,(i+1)*m+k,(i+1)*m+(k+1)%m,i*m+(k+1)%m) for k in range(m)]
    F += [tuple(range(m)),tuple((len(ys)-1)*m+k for k in range(m))]
    mesh(col,name("Sill trim"),V,F,"trim",50)
    V,F = [],[]
    ys = frange(-430,120,20)
    for y in ys:
        for x in (742,790):
            for d in (.2,2.2): V.append((x*sx,y,sill_top(y)+d))
    for i in range(len(ys)-1):
        a,b2 = i*4,(i+1)*4
        F += [(a+1,b2+1,b2+3,a+3),(a,a+2,b2+2,b2),(a,b2,b2+1,a+1),(a+2,a+3,b2+3,b2+2)]
    F += [(0,1,3,2),tuple(4*(len(ys)-1)+k for k in (0,2,3,1))]
    mesh(col,name("Front sill plate"),V,F,"satin")
    # Upstand behind the front door bottom edge.
    ys = frange(-200,300,20); V,F = [],[]
    for y in ys: V += [(x*sx,y,sill_top(y)+d) for x,d in ((886,-4),(890,-4),(890,7),(886,7))]
    for i in range(len(ys)-1): F += [(i*4+k,(i+1)*4+k,(i+1)*4+(k+1)%4,i*4+(k+1)%4) for k in range(4)]
    F += [(0,1,2,3),tuple((len(ys)-1)*4+k for k in range(4))]
    mesh(col,name("Front sill upstand"),V,F,"seal",60)
    # Door aperture seals in the shut gaps.
    zf = frange(240,1040,5)
    g = 7.5
    tube(col,name("Front aperture seal"),[(866*sx,FRONT_LEAD(z,g),z) for z in reversed(zf) if FRONT_LEAD(z,g)<-630]
         +[(866*sx,y,BOTTOM_F(y,g)) for y in frange(-626,290,6)]+[(866*sx,FRONT_TAIL(z,g),z) for z in frange(240,1066,12) if FRONT_TAIL(z,g)>294],3.4,"seal")
    tube(col,name("Rear aperture seal"),[(869*sx,REAR_LEAD(z,g),z) for z in frange(420,1050,15) if REAR_LEAD(z,g)<632][::-1]
         +[(869*sx,y,BOTTOM_R(y,g)) for y in frange(640,1290,10)]+[(869*sx,REAR_TAIL(z,g),z) for z in frange(380,1062,15) if REAR_TAIL(z,g)>1296],3.4,"seal")
    # Quarter and fender skins.
    def arch_z(y):   # assumed wheel opening
        c = 335**2-(y-1652)**2
        return 330+math.sqrt(c) if c>0 else 190
    top_z = lambda y: BOTTOM_R(y,DOOR_LAP+7) if y<REAR_TAIL(1066,DOOR_LAP+7)-1 else 1076
    ys = frange(REAR_TAIL(372,DOOR_LAP+7)+1,2110,8)
    lo = [(y,min(arch_z(y),top_z(y)-14)) for y in ys]
    hi = [(y,top_z(y)) for y in ys]
    painted(slab(col,name("Quarter skin"),between(lo,hi,6),lambda y,z:skin(y,z)-5,skin,"paint",sx,3),sx)
    zs = frange(189,1068,28)
    painted(slab(col,name("Fender section"),between([(-1210,z) for z in zs],[(-717,z) for z in zs],6),lambda y,z:skin(y,z)-5,skin,"paint",sx,3),sx)
    zs = frange(106,186,20)
    painted(slab(col,name("Rocker skin"),between([(y,108) for y in frange(-1210,1330,40)],[(y,185) for y in frange(-1210,1330,40)],6),
         lambda y,z:skin(y,z)-5,skin,"paint",sx,3),sx)
    # Front belt: guide on the B pillar, webbing to the sill.
    bx = lambda z:(side(510,z)-(98-38*step(1083,1330,z)) if z>1083 else 806)-5
    zs = frange(500,1290,30)
    slab(col,name("Front belt webbing"),between([(487,z) for z in zs],[(533,z) for z in zs],4),lambda y,z:bx(z)-1.4,lambda y,z:bx(z),"belt",sx,2)
    slab(col,name("Front belt guide"),between([(472,z) for z in frange(1262,1318,8)],[(548,z) for z in frange(1262,1318,8)],8),
         lambda y,z:bx(z)-13,lambda y,z:bx(z)-2,"plastic",sx,8)
    slab(col,name("Front belt lower cover"),between([(474,z) for z in frange(462,520,8)],[(546,z) for z in frange(462,520,8)],8),
         lambda y,z:bx(z)-11,lambda y,z:bx(z)+4,"plastic",sx,8)
    # Rear outer belt: guide on the C panel, webbing past the bench shoulder, anchor bracket on the floor.
    cx = lambda y,z:side(y,z)-59
    zs = frange(1214,1270,8)
    slab(col,name("Rear belt guide"),between([(1532,z) for z in zs],[(1592,z) for z in zs],8),
         lambda y,z:cx(y,z)-13,lambda y,z:cx(y,z)+2,"plastic",sx,8)
    path = [Vector(p) for p in SEATBELT]
    pts = []
    for i in range(len(path)-1):
        for k in range(12):
            t = k/12; p0,p1,p2,p3 = path[max(i-1,0)],path[i],path[i+1],path[min(i+2,len(path)-1)]
            pts.append(.5*((2*p1)+(p2-p0)*t+(2*p0-5*p1+4*p2-p3)*t*t+(3*p1-p0-3*p2+p3)*t**3))
    pts.append(path[-1])
    bx = lambda z:SEATBELT_X(z) if z<1010 else 775+(cx(1562,1236)-16-775)*step(1010,1236,z)
    rows = []
    for i,p in enumerate(pts):
        d = (pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized(); w = Vector((-d.y,d.x))*23
        rows.append([tuple(p-w),tuple(p-w*.5),tuple(p),tuple(p+w*.5),tuple(p+w)])
    slab(col,name("Rear belt webbing"),rows,lambda y,z:bx(z)-.7,lambda y,z:bx(z)+.7,"belt",sx,2)
    m = pts[17]
    zs = frange(m.y-24,m.y+24,8)
    slab(col,name("Rear belt tongue"),between([(m.x-27,z) for z in zs],[(m.x+27,z) for z in zs],6),
         lambda y,z:bx(z)-3.4,lambda y,z:bx(z)-.8,"steel",sx,3)
    box(col,name("Rear belt floor anchor"),*[tuple(v) for v in zip(*[sorted(p) for p in ((735*sx,753*sx),(1296,1340),(246.5,300))])],"steel",1.5)
    # Body side of each hinge and the latch strikers.
    for kind,(hx,hy) in HINGE.items():
        face = 877 if kind=="front" else 883
        for i,z in enumerate(HINGE_Z,1):
            box(col,name(f"{kind} hinge {i} body leaf"),*lohi((hx-3)*sx,(hx+3)*sx,hy-34,hy-5,z-22,z+22),"steel",1)
            box(col,name(f"{kind} hinge {i} pillar plate"),*lohi(face*sx,(hx+3)*sx,hy-39,hy-33,z-22,z+22),"steel",1)
            tube(col,name(f"{kind} hinge {i} knuckle"),[(hx*sx,hy,z-22),(hx*sx,hy,z+22)],6.5,"steel",False,14)
    for kind,edge,face in (("front",FRONT_TAIL,884),("rear",REAR_TAIL,882)):
        striker(col,name(kind+" striker"),sx,face,edge(LATCH_Z[kind],SHUT)+(16 if kind=="front" else 6),LATCH_Z[kind],24 if kind=="front" else 13)
    # Dash end bracket and headliner clips: hidden supports.
    box(col,name("Dash end bracket"),*lohi(770.2*sx,793*sx,-880,-830,700,760),"steel",1.5)
    for tag,yy in (("A",-477),("B",560),("C",1440)):
        box(col,name(f"Headliner clip {tag}"),*lohi((max(LINER_X(yy-10),LINER_X(yy+10),LINER_X(yy))+.3)*sx,(LINER_X(yy)+6)*sx,yy-10,yy+10,LINER_Z(yy)+4,LINER_Z(yy)+13),"plastic",.5)


def lohi(x0,x1,y0,y1,z0,z1):
    return (min(x0,x1),min(y0,y1),min(z0,z1)),(max(x0,x1),max(y0,y1),max(z0,z1))


def striker(col,name,sx,x,y,z,w):
    """Closed wire loop on a base plate; the door latch jaws pass above and below it."""
    box(col,name+" plate",*lohi((x-1)*sx,(x+3)*sx,y-5,y+w+5,z-14,z+14),"steel",1)
    tube(col,name+" loop",[(a*sx,b,z) for a,b in ((x+2,y),(x+19,y),(x+19,y+w),(x+2,y+w))],3.5,"steel",False,12)


def door(col,sx,kind):
    """Assumed closure structure behind each approved trim: moves with the hinge."""
    L = LETTER[sx]
    lead,tail = (FRONT_LEAD,FRONT_TAIL) if kind=="front" else (REAR_LEAD,REAR_TAIL)
    x0 = CARRIER[kind]+.4
    base = 262 if kind=="front" else 442
    zs = frange(base,TOP[kind](500)-2,24)
    n = f"{L} {kind} door • "
    f = [(lead(z,1.6)+(34 if kind=="front" else 8),z) for z in zs]; b = [(tail(z,1.6)-8,z) for z in zs]   # front edge set back for the hinges
    slab(col,n+"inner structure",between(f,b,8),lambda y,z:x0,lambda y,z:max(x0+3,skin(y,z)-7),"trim",sx,6)
    if kind=="front":
        f = [(-712,z) for z in frange(191,BELT+2,26)]; b = [(507,z) for z in frange(191,BELT+2,26)]
        rows = between(f,b,6)
        t = TOP[kind]
    else:
        zz = frange(191,BELT+4,26)
        rows = between([(513,z) for z in zz],[(REAR_TAIL(max(z,372),DOOR_LAP),z) for z in zz],6)
        t = TOP[kind]
    painted(slab(col,n+"outer skin",rows,lambda y,z:skin(y,z)-5,skin,"paint",sx,3),sx)
    hx,hy = HINGE[kind]
    for i,z in enumerate(HINGE_Z,1):
        edge = lead(z,1.6)+(37 if kind=="front" else 11)
        for tag,a,b2 in (("upper",z+22.6,z+34),("lower",z-34,z-22.6)):   # goose-neck clears the panel ahead of the shut line
            tube(col,n+f"hinge {i} {tag} knuckle",[(hx*sx,hy,a),(hx*sx,hy,b2)],6.5,"steel",False,14)
            box(col,n+f"hinge {i} {tag} neck",*lohi((hx-25.5)*sx,(hx-3)*sx,hy-3,hy+3,a,b2),"steel",1)
            box(col,n+f"hinge {i} {tag} arm",*lohi((hx-25.5)*sx,(hx-19.5)*sx,hy-3,edge,a,b2),"steel",1)
    z = LATCH_Z[kind]
    end,reach = tail(z-16,1.6)-11,tail(z,SHUT)+(48 if kind=="front" else 22)
    for tag,a,b2 in (("upper",z+5,z+15),("lower",z-15,z-5)):
        box(col,n+f"latch {tag} jaw",*lohi(889*sx,913*sx,end,reach,a,b2),"plastic",1)
    box(col,n+"latch back",*lohi(909*sx,913*sx,end,reach,z-15,z+15),"plastic",1)
    # Lips on the doors overlap the body baffles from outside.
    lips = ([("leading",-716,-668,892.5,896.5,940,1040),("trailing",450,467,905.5,909,985,1085)] if kind=="front" else [("leading",558.5,576,894.5,898.5,985,1110)])
    for tag,y0,y1,xa,xb,z0,z1 in lips:
        zz = frange(z0,z1,12)
        slab(col,n+tag+" lip",between([(y0,z) for z in zz],[(y1,z) for z in zz],3),lambda y,z:xa,lambda y,z:xb,"seal",sx,1)
    # Belt ledge closes the gap between trim carrier and glass.
    ys = frange(-690,455,30) if kind=="front" else frange(570,1566,30)
    V,F = [],[]
    for y in ys:
        z = t(y)
        V += [(p*sx,y,q) for p,q in ((x0,z-22),(x0,z-4),(x0+3,z-1),(side(y,z)-12,z+2),(side(y,z)-10,z-22))]
    for i in range(len(ys)-1): F += [(i*5+k,(i+1)*5+k,(i+1)*5+(k+1)%5,i*5+(k+1)%5) for k in range(5)]
    F += [tuple(range(5)),tuple((len(ys)-1)*5+k for k in range(5))]
    mesh(col,n+"belt ledge",V,F,"trim")
    loop = resample(rounded(WINDOWS[kind],26 if kind=="front" else 34),220)
    inner = inset(loop,24)
    slab(col,n+"window frame",between(loop,inner,8),lambda y,z:side(y,z)-27,lambda y,z:side(y,z)+1,"trim",sx,7,cyclic=True)
    mid = inset(loop,25.5)
    tube(col,n+"glass run seal",[((side(*p)-13)*sx,*p) for p in mid],3.6,"seal",True)
    glass_panel(col,n+"glass",inset(loop,20),sx,4.)


def floor(col):
    path = []
    for (a,b),(c,d) in zip(FLOOR_PATH,FLOOR_PATH[1:]):
        n = max(1,int(math.dist((a,b),(c,d))/26))
        path += [(a+(c-a)*i/n,b+(d-b)*i/n) for i in range(n)]
    path.append(FLOOR_PATH[-1])
    for _ in range(3):   # soften moulded folds, keep the long flats
        path = [path[0]]+[((a[0]+2*p[0]+c[0])/4,(a[1]+2*p[1]+c[1])/4) for a,p,c in zip(path,path[1:],path[2:])]+[path[-1]]
    us = [-1+2*i/90 for i in range(91)]
    V = [(u*HALF(y),y,z+tunnel(y,u*HALF(y))) for y,z in path for u in us]
    w = len(us)
    F = [(i*w+j,i*w+j+1,(i+1)*w+j+1,(i+1)*w+j) for i in range(len(path)-1) for j in range(w-1)]
    o = mesh(col,"Floor carpet and bulkheads",V,F,"carpet",80)
    if o.data.polygons[len(o.data.polygons)//2].normal.z<0: o.data.flip_normals()
    thicken(o,12,-1)
    for sx in (1,-1):
        for tag,x0,x1 in (("inboard",218,264),("outboard",586,632)):
            for end,y0,y1 in (("front",-321,-222),("rear",190,289)):
                a,b = sorted((x0*sx,x1*sx))
                box(col,f"{LETTER[sx]} • Front seat mount {tag} {end}",(a-7,y0-7,231),(b+7,y1+7,MOUNT_F),"plastic")
    for i,x in enumerate((-616,-259,259,616),1):
        box(col,f"Rear bench mount {i}",(x-33,768,241),(x+33,1307,MOUNT_R),"plastic")
        box(col,f"Rear bench underfloor plate {i}",(x-42,760,FLOOR_R-17),(x+42,1318,FLOOR_R-12.5),"steel",1)
        for yy in (786,1290):
            tube(col,f"Rear bench mount {i} bolt {yy}",[(x,yy,FLOOR_R-22),(x,yy,FLOOR_R-10)],8,"steel",False,6)
    # ISOFIX: floor-bolted strips rise through the sleeved slots of the bench derivative. Strength is not assessed.
    fit = json.loads((D/"fit.json").read_text())
    for i,(g,r) in enumerate(zip(fit,isofix(fit)),1):
        x,y,z = g["x"],g["backY"]+(.2 if i in (1,4) else -.15),g["cushionZ"]+.1
        for t,a,b in (("left",-23,-19),("right",19,23)): box(col,f"ISOFIX {i} guide side {t}",(x+a,y-26,z),(x+b,y,z+24),"plastic",1)
        box(col,f"ISOFIX {i} guide sill",(x-23,y-26,z),(x+23,y,z+3),"plastic",1)
        box(col,f"ISOFIX {i} guide hood",(x-23,y-22,z+21),(x+23,y,z+25),"plastic",1)
        sx,yy,zz = r["s"],r["strip"],r["z"]; (r0,r1),(b0,b1) = r["riser"],r["bar"]
        tube(col,f"ISOFIX {i} anchor bar",[(b0*sx,yy,zz),(b0*sx,r["y"],zz),(b1*sx,r["y"],zz),(b1*sx,yy,zz)],3,"steel",False,12)
        box(col,f"ISOFIX {i} head plate",*lohi((b0-1.5)*sx,(b1+1.5)*sx,yy-2,yy+2,488,zz+5),"steel",.6)
        box(col,f"ISOFIX {i} guide tongue",(x-15.5,y-4,z+18.6),(x+15.5,g["backY"]+26,z+22.2),"plastic",.6)
        box(col,f"ISOFIX {i} riser",*lohi(r0*sx,r1*sx,yy-2,yy+2,FLOOR_R+.5,500),"steel",.6)
        box(col,f"ISOFIX {i} floor plate",*lohi((r0-4)*sx,r1*sx,yy-2,yy+52,FLOOR_R-.4,FLOOR_R+4),"steel",1)
        tube(col,f"ISOFIX {i} floor bolt",[((r0+r1)/2*sx,yy+32,FLOOR_R-22),((r0+r1)/2*sx,yy+32,FLOOR_R+10)],7,"steel",False,6)
    for tag,p,q in (("LH",0,1),("RH",2,3)):
        R = isofix(fit); u,v = R[p],R[q]
        xs = sorted((sum(k["riser"])/2*k["s"],k["strip"]-8) for k in (u,v))
        tube(col,f"ISOFIX {tag} tie tube",[(xs[0][0],xs[0][1],292),(xs[1][0],xs[1][1],292)],7,"steel",False,16)
    for tag,(x,y) in zip(("LH","RH"),TETHER):
        box(col,f"Top tether {tag} plate",(x-24,y-18,CARGO-.4),(x+24,y+18,CARGO+3),"steel",1)
        tube(col,f"Top tether {tag} loop",[(x-15,y,CARGO+1),(x-15,y,CARGO+22),(x+15,y,CARGO+22),(x+15,y,CARGO+1)],3.5,"steel",False,12)
    box(col,"Console foot",(-58,120,272),(58,270,280.2),"plastic",1)
    # Generic pedals: position assumed, not evidenced by a PRIMARY.
    for n,x,w2,y,z,h in (("brake",330,46,-806,408,58),("accelerator",452,27,-800,372,130)):
        o = box(col,"Pedal • "+n,(-w2,-7,-h/2),(w2,7,h/2),"plastic",5)
        o.location = (x/1000,y/1000,z/1000); o.rotation_euler = (math.radians(-28),0,0)
        tube(col,"Pedal arm • "+n,[(x,y-8,z+10),(x,y-58,z+90),(x,-1000,z+175)],8,"plastic")


def ends(col):
    a = lambda v:(-612-556*v,)
    def e(v):
        y = a(v)[0]; z = a_line(y)+5
        return (side(y,z)-3,y,z)
    screen(col,"Windscreen",e,lambda v:(0,-658-600*v-16*math.sin(math.pi*v),1534-536*v+16*math.sin(math.pi*v)),2.3)
    def r(v):
        y = 1712+343*v; z = rear_line(y)
        return (side(y,z)-3,y,z+3)
    screen(col,"Rear glass",r,lambda v:(0,1726+368*v+10*math.sin(math.pi*v),1506-430*v+10*math.sin(math.pi*v)),2.6)
    # Dashboard-to-windscreen closing shelf.
    xs = [-800+1600*i/80 for i in range(81)]
    back = lambda x:-978+10*(abs(x)/790)**2
    V,F = [],[]
    for x in xs:
        k = (abs(x)/806)**2.3
        yf,zf = -1258+90*k,996+38*k
        zb = curve([(0,985),(560,975),(700,935),(790,900)])(abs(x))
        for t in (0,.05,.3,.6,.9,1,1.03): V.append((x,back(x)+(yf-back(x))*t,zb+(zf-5-zb)*t-(8 if t==0 else 0)))
    for i in range(80): F += [(i*7+k,i*7+k+1,(i+1)*7+k+1,(i+1)*7+k) for k in range(6)]
    o = mesh(col,"Cowl closing shelf",V,F,"trim",60)
    thicken(o,4,-1)
    k = lambda x:(abs(x)/806)**2.3
    tube(col,"Windscreen lower seal",[(x,-1254+90*k(x),992+38*k(x)) for x in [-798+1596*i/80 for i in range(81)]],7.5,"seal")
    # Header closers join liner edge, screen and roof skin.
    for tag,edge_y,rows in (("front",-634,"linerFront"),("rear",1714,"linerRear")):
        d = 1 if tag=="front" else -1
        lz = curve([(q[0],q[3]) for q in P[rows]]+[(690,1398 if d>0 else 1372)],True)
        ly = curve([(q[0],q[1] if d>0 else q[2]) for q in P[rows]]+[(690,-592 if d>0 else 1668)],True)
        V,F = [],[]
        xs = [-700+1400*i/100 for i in range(101)]
        for x in xs:
            a = abs(x); k = min(1,a/703)
            if d>0: sy,sz = -658+46*k**2.3,1534+(a_line(-612)+5-1534)*k**2.3
            else:   sy,sz = 1726-14*k**2.6,1506+(rear_line(1712)+3-1506)*k**2.6
            y0 = ly(a)-3*d
            V += [(x,y0,lz(a)-2),(x,y0,lz(a)-17),(x,(y0+sy)/2-2*d,min(lz(a)-19,sz-11)),(x,sy-12*d,sz-13),(x,sy-12*d,sz-7),(x,(y0+sy)/2,max(sz-5,lz(a)-1))]
        for i in range(100): F += [(i*6+k,(i+1)*6+k,(i+1)*6+(k+1)%6,i*6+(k+1)%6) for k in range(6)]
        F += [tuple(range(6)),tuple(600+k for k in range(6))]
        mesh(col,f"Header closer • {tag}",V,F,"nap",60)
        pts = []
        for x in [-742+1484*i/106 for i in range(107)]:
            k = min(1,abs(x)/703)
            pts.append((x,-656+46*k**2.3,1535+(a_line(-612)+5-1534)*k**2.3) if d>0 else (x,1724-14*k**2.6,1507+(rear_line(1712)+3-1506)*k**2.6))
        tube(col,f"Screen upper seal • {tag}",pts,3.2,"seal")
        V,F = [],[]
        xs = [-738+1476*i/100 for i in range(101)]
        for x in xs:
            a = abs(x); k = min(1,a/703)
            yr = -655 if d>0 else 1722
            t = min(1,a/(side(yr,rail(yr))+1)); zc0 = 1541 if d>0 else 1514
            zr = zc0-(zc0-(rail(yr)+38))*t**5.5
            if d>0: sy,sz = -658+46*k**2.3,1534+(a_line(-612)+5-1534)*k**2.3
            else:   sy,sz = 1726-14*k**2.6,1506+(rear_line(1712)+3-1506)*k**2.6
            yr += 43*k**2.4 if d>0 else -14*k**2.4
            V += [(x,yr,zr-1),(x,yr-3*d,zr-5),(x,min(sy,yr)-4 if d>0 else max(sy,yr)+4,sz+3),(x,sy+1*d,sz+2),(x,yr-1*d,zr-6)]
        for i in range(100): F += [(i*5+k,(i+1)*5+k,(i+1)*5+(k+1)%5,i*5+(k+1)%5) for k in range(5)]
        F += [tuple(range(5)),tuple(500+k for k in range(5))]
        mesh(col,f"Roof edge closer • {tag}",V,F,"frit",60)
    # Tailgate lower: interior panel and outer skin.
    zs = frange(588,1066,24)
    hw = lambda z:764+36*step(588,1000,z)
    yi = lambda x,z:2112-22*step(700,1066,z)-14*(abs(x)/800)**3
    rows = [[(-hw(z)+2*hw(z)*t,z) for t in spread(2*hw(z),18)] for z in zs]
    slab(col,"Tailgate trim",rows,yi,lambda x,z:2169.5-26*step(800,1070,z)-46*(abs(x)/860)**4,"trim",1,18,axis="y")
    zs = frange(330,1070,26)
    ho = lambda z:skin(2110,z)-4
    rows = [[(-ho(z)+2*ho(z)*t,z) for t in spread(2*ho(z),8)] for z in zs]
    painted(slab(col,"Tailgate skin",rows,lambda x,z:2170-26*step(800,1070,z)-46*(abs(x)/860)**4,lambda x,z:2176-26*step(800,1070,z)-46*(abs(x)/860)**4,"paint",1,5,axis="y"),1,1)
    # Unbranded interior mirror.
    o = box(col,"Mirror • housing",(-124,-15,-33),(124,15,33),"plastic",12)
    g = box(col,"Mirror • glass",(-117,15.2,-27),(117,16.6,27),"mirror",.6)
    for m in (o,g): m.location = (0,-.700,1.408); m.rotation_euler = (math.radians(-6),0,0)
    tube(col,"Mirror • stay",[(0,-714,1420),(0,-728,1446),(0,-736,1478)],9,"plastic")


def roof(col):
    zc = curve([(-655,1541),(-570,1576),(-450,1610),(-330,1634),(-200,1646),(500,1647),(900,1636),(1300,1612),(1560,1566),(1722,1514)],True)
    ys = sorted(set(frange(-655,-338,22)+frange(-338,318,24)+frange(318,1722,26)))
    us = sorted({round(u,5) for u in [k/40 for k in range(-40,41)]})
    X = lambda y:side(y,rail(y))+1
    hx = 472
    V,idx,F = [],{},[]
    for i,y in enumerate(ys):
        xs = sorted([u*X(y) for u in us])
        near = [min(range(len(xs)),key=lambda k:abs(xs[k]-s*hx)) for s in (-1,1)]
        for k,s in zip(near,(-1,1)): xs[k] = s*hx
        for j,x in enumerate(xs):
            t = min(1,abs(x)/X(y)); ze = rail(y)+38; k = min(1,abs(x)/703)**2.4
            yy = y+43*k*(1-step(-655,-430,y))-14*k*step(1560,1722,y)
            idx[i,j] = len(V); V.append((x,yy,zc(y)-(zc(y)-ze)*t**5.5))
        for s,k in zip((0,1),near): idx["h",i,s] = k
    n = len(us)
    for i in range(len(ys)-1):
        for j in range(n-1):
            if -338.1<=ys[i] and ys[i+1]<=318.1 and idx["h",i,0]<=j<idx["h",i,1]: continue
            F.append((idx[i,j],idx[i,j+1],idx[i+1,j+1],idx[i+1,j]))
    o = mesh(col,"Roof skin",V,F,"paint",50)
    thicken(o,4,-1)


def build(out):
    assert out.is_absolute() and not out.exists()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    materials()
    root = bpy.data.collections.new("R10_SHELL")
    bpy.context.scene.collection.children.link(root)
    def new(n,parent=root):
        c = bpy.data.collections.new(n); parent.children.link(c); return c
    b = new("R10_BODY")
    for sx in (1,-1): body(new("R10_BODY_"+LETTER[sx],b),sx)
    floor(new("R10_FLOOR",b)); ends(new("R10_GLASS_AND_ENDS",b)); roof(new("R10_ROOF_SKIN",b))
    for sx in (1,-1):
        for kind in ("front","rear"): door(new(f"R10_DOOR_{kind[0].upper()}{LETTER[sx]}"),sx,kind)
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
    print("SHELL",len(bpy.data.objects),sum(len(o.data.polygons) for o in bpy.data.objects))


if __name__=="__main__":
    build(Path(sys.argv[sys.argv.index("--")+1]))
