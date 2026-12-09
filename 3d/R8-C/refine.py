"""R8-C: localized construction refinements and premium editable finishes on the approved R8-B rear-door master.

Opens the frozen R8-B master (hash-checked), rebuilds only the components behind the owner-listed
construction items, then assigns editable finish materials (finishes.py). Every other component's
geometry is carried over untouched. Construction helpers are the R4 definitions (AST-loaded).
Usage: blender -b --python refine.py -- [--save | --scratch OUT.blend] [--clay-only]
"""
import ast,math,sys,json
from hashlib import sha256
from pathlib import Path
sys.dont_write_bytecode=True
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import tessellate_polygon

D=Path(__file__).resolve().parent;ST=D.parent
sys.path.insert(0,str(D))
SRC=ST/"R8-B/R8-B-rear-door.blend";SRC_ID="634fc8fce9636522d716fb013f0ab244ef8ce791ccc8f44536d2ab806f872a06"
R4=ST/"workspace/build_pipeline/isolated/build_front_door_r4.py"
MASTER=D/"R8-C-rear-door.blend";ROOT="R8_C_REAR_DOOR_MASTER"
S=.00120
def loc(px,py,depth):return Vector(((px-620)*S,-depth,(632-py)*S))

assert sha256(SRC.read_bytes()).hexdigest()==SRC_ID,"R8-B master changed"
bpy.ops.wm.open_mainfile(filepath=str(SRC))
root=bpy.data.collections["R8_B_REAR_DOOR_MASTER"];root.name=ROOT
M={m["R8A_region"]:m for m in bpy.data.materials if "R8A_region" in m}
ns={"bpy":bpy,"math":math,"Vector":Vector,"BVHTree":BVHTree,"tessellate_polygon":tessellate_polygon,"loc":loc,"MM":S,"parts":[],"thread":M["stitching"]}
tree=ast.parse(R4.read_text());wanted={"linkmesh","curvepoints","slab","strip","sweep","stitches"}
defs=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in wanted];assert {n.name for n in defs}==wanted
exec(compile(ast.Module(body=defs,type_ignores=[]),str(R4),"exec"),ns)
linkmesh,curvepoints,slab,strip,sweep,stitches=(ns[k] for k in ("linkmesh","curvepoints","slab","strip","sweep","stitches"))
groups={c.name:c for c in root.children}
CHANGES={}
def remove(name):
    o=bpy.data.objects[name];m=o.data;bpy.data.objects.remove(o);bpy.data.meshes.remove(m)
def group(name):ns["components"]=groups[name]
def tag(o,region,why,action="replaced"):
    o.data.materials[0]=M[region];o["R8A_region"]=region;o["design_source"]="approved rear-door PRIMARY"
    o["dimension_status"]="Provisional isotropic image scale; inferred depth";o["R8C_change"]=why
    CHANGES[o.name]={"action":action,"reason":why};return o
def env(u,a=.06,b=.08):return math.sin(min(1,u/a if a else 1,(1-u)/b if b else 1)*math.pi/2)
def ss(e0,e1,x):x=min(1,max(0,(x-e0)/(e1-e0)));return x*x*(3-2*x)
def trees(names):
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
    return [BVHTree.FromObject(bpy.data.objects[n],dg) for n in names]
def front_depth(ts,px,py,default=None):
    p=loc(px,py,0);best=default
    for t in ts:
        h=t.ray_cast(Vector((p.x,-2,p.z)),Vector((0,1,0)),3)[0]
        if h is not None and (best is None or -h.y>best):best=-h.y
    return best

# A. Release bezel and reveal as ONE satin trim: the reveal grows out of the bezel's rear-bottom corner as a
#    tail sharing the bezel's boundary vertices, so there is no second part and no overlapping step.
BZ="Release bezel and reveal rebuilt as one continuous satin trim; the reveal is a tail grown from the bezel's rear-bottom corner vertices (no overlapping step)"
for n in ("Release_housing_satin_bezel","Thin_decorative_reveal"):remove(n)
CHANGES["Thin_decorative_reveal"]={"action":"removed","reason":"merged into Release_housing_satin_bezel as a continuous tail"}
group("02 • Upper cap and trim")
outer=curvepoints([(350,143),(546,142),(562,153),(593,189),(597,199),(402,206),(386,192)],84,True)
inner=curvepoints([(366,152),(535,152),(548,162),(566,186),(556,194),(410,195),(398,184)],84,True)
po=[p.lerp(inner[i],.25) for i,p in enumerate(outer)]
v=[loc(p.x,p.y,.046) for p in po]+[loc(p.x,p.y,.047) for p in inner]
f=[(i,(i+1)%84,(i+1)%84+84,i+84) for i in range(84)]
chain=list(range(39,47));J=len(chain)
wal=curvepoints([(598,192),(713,190),(860,183),(926,174)],60)
cen=curvepoints([(606,194.8),(616,193.4),(640,192.4),(713,191.6),(800,188.4),(870,183.4),(912,177.2),(934,166),(948,154),(956,147.5)],96)
C=len(cen)
def half(s):return 1.9-0.7*ss(.80,1,s)
for k in range(1,C):
    s=k/(C-1);w=ss(0,1,min(1,k/10));nxt=cen[min(C-1,k+1)];prv=cen[k-1];t=(nxt-prv).normalized();up=Vector((t.y,-t.x))
    if up.y>0:up=-up
    d=.046-.0008*ss(.78,1,s)-.0022*ss(.92,1,s)
    for j in range(J):
        q=cen[k]+up*half(s)*(1-2*j/(J-1))
        p=po[chain[j]].lerp(q,w)
        v.append(loc(p.x,p.y,d+.00035*math.sin(math.pi*j/(J-1))*w))
base=168
def idx(k,j):return chain[j] if k==0 else base+(k-1)*J+j
for k in range(C-1):
    for j in range(J-1):f.append((idx(k,j),idx(k+1,j),idx(k+1,j+1),idx(k,j+1)))
tag(linkmesh("Release_housing_satin_bezel",v,f,M["metal"],subd=1,thickness=.002),"metal",BZ)

# B. Release housing: a filleted bowl recess replaces the flat-backed box; a sculpted lever sweep replaces the flat slab.
RL="Release recess rebuilt as a filleted bowl; flat lever slab replaced by a sculpted satin lever that thickens and rises toward the finger end, entering a dark pivot boss"
for n in ("Release_recess_walls_and_back","Sculpted_release_lever"):remove(n)
c0=Vector((470,174));rows=[(0,.045),(.03,.0415),(.075,.0355),(.13,.0295),(.20,.0255),(.34,.0225),(.60,.0205)]
v=[loc(*(p.lerp(c0,fr)),d) for fr,d in rows for p in inner]
f=[(r*84+i,r*84+(i+1)%84,(r+1)*84+(i+1)%84,(r+1)*84+i) for r in range(len(rows)-1) for i in range(84)]+[tuple(range((len(rows)-1)*84,len(rows)*84))]
tag(linkmesh("Release_recess_walls_and_back",v,f,M["recess"],subd=1),"recess",RL)
tag(slab("Release_lever_pivot_boss",[(441,180),(458,179),(462,186),(459,196),(442,197),(438,189)],.036,.014,M["recess"],.0016),"recess",RL,"added")
lever=[(452,188.5,.036,.0068,.0034),(462,188.3,.0405,.0072,.0036),(480,187.6,.0445,.0076,.0038),(505,186.2,.0465,.0080,.0040),
       (528,184.0,.0478,.0088,.0042),(546,181.0,.0486,.0097,.0044),(556,178.6,.0488,.0100,.0044),(561,177.2,.0486,.0090,.0040),(563.6,176.6,.0480,.0062,.0030),(564.6,176.4,.0474,.0030,.0016)]
tag(sweep("Sculpted_release_lever",lever,M["metal"],ns=110,sides=24,rectangular=True),"metal",RL)

# C. Armrest rear termination: the last three sections of the sweep now close in height as well as depth (a rounded
#    end instead of a tall flat end disc whose lower corner creased against the support); the support's trailing
#    edge sinks behind the lower panel. The rest of the sweep keeps R8-B's control sections and sampling.
AR="Armrest rear termination: final three sweep sections close in height and depth into a rounded end (no flat end disc or underside crease); support trailing edge sinks behind the lower panel; stitching re-projected"
for n in ("Continuous_grip_and_armrest_upholstery","Armrest_rear_support","Armrest_upper_double_stitch_A","Armrest_upper_double_stitch_B"):remove(n)
group("04 • Armrest and grip")
path=[(432,262,.050,.015,.014),(442,288,.062,.017,.019),(478,328,.076,.020,.025),(533,352,.086,.023,.036),(610,358,.084,.025,.046),(735,354,.082,.042,.053),(860,350,.078,.042,.052)]
for x,y,vr,dr in [(885,349,.042,.052),(908,349,.041,.049),(925,350,.040,.043),(938,352.2,.035,.033),(946.2,354.8,.026,.020),(950.6,356.4,.012,.008)]:path.append((x,y,.026+dr,vr,dr))
tag(sweep("Continuous_grip_and_armrest_upholstery",path,M["upholstery_primary"],ns=200,sides=32,rectangular=True),"upholstery_primary",AR)
tag(strip("Armrest_rear_support",[(691,374),(782,380),(900,378),(944,366)],[(699,406),(784,410),(898,412),(918,412)],M["upholstery_primary"],.070,.011,nu=72,nv=18,subd=2,
    depth_fn=lambda u,t,q:.030-.0115*ss(.70,1,u)+(.056-.026*t+.007*math.sin(math.pi*t))*env(u,0,.34)**1.5),"upholstery_primary",AR)
group("08 • Stitching")
sp=[(432,262,.080),(443,288,.095),(480,326,.120),(535,342,.135),(613,345,.140),(735,340,.142),(863,338,.136),(914,336,.110)]
for n,o in (("Armrest_upper_double_stitch_A",0),("Armrest_upper_double_stitch_B",.0026)):tag(stitches(n,sp,o),"stitching",AR)

# D. Pocket mouth leading arm moved to the PRIMARY position (clear of the speaker), wall foot follows the panel,
#    speaker shoulder re-surfaced so its foot blends into the panel and pocket wall; tapered divider fin.
PK="Pocket mouth lip roll thickened from 6.8 to 9 mm diameter; leading arm moved to the PRIMARY mouth start (x≈438 px), clear of the speaker; wall foot follows the panel surface"
SP="Speaker shoulder re-surfaced: same ring position and crown, but its foot blends tangentially into the lower panel and pocket wall instead of ending as a separate boss"
DV="Bottle divider rebuilt as a tapered fin with a rounded top and flared base"
for n in ("Lower_door_panel","Pocket_front_moulded_wall","Pocket_inner_skin_and_floor","Pocket_open_mouth_lip","Pocket_bottle_divider","Integrated_speaker_shoulder"):remove(n)
group("07 • Pocket and lower panel")
def panel(u,t,q):
    r=(q-Vector((340,512))).length
    d=.030-.008*(1-ss(100,116,r))-.008*ss(436,452,q.x)*(1-ss(702,716,q.x))*ss(442,460,q.y)*(1-ss(588,598,q.y))
    edge=min(ss(0,.03,u),ss(0,.04,1-u),ss(0,.05,1-t))
    return .020+(d-.020)*edge
ptop=[(352,366),(400,376),(470,388),(560,410),(640,410),(712,408),(800,408),(890,406),(935,388)]
pbot=[(312,590),(400,604),(480,608),(560,613),(640,616),(722,618),(790,606),(845,562),(888,480)]
pan=tag(strip("Lower_door_panel",ptop,pbot,M["structure"],.030,.0,nu=150,nv=48,subd=1,depth_fn=panel),"structure",PK)
lip=[(438,450),(444,474),(450,500),(466,521),(560,527),(650,527),(686,502),(698,464),(702,424)]
out=[(430,450),(432,484),(436,524),(458,568),(560,594),(650,594),(704,572),(714,520),(708,424)]
H=.058
def E(u):return max(.02,math.sin(min(1,u/.10,(1-u)/.09)*math.pi/2))
def wall(u,t,q):
    pd=panel(.5,.5,q)-.0015
    return .030+(pd-.030)*ss(.55,1,t)+H*E(u)*(1-t)**2*(1+2*t)-.002*t*t
wl=tag(strip("Pocket_front_moulded_wall",lip,out,M["structure"],.088,.0,nu=140,nv=30,subd=2,thickness=.004,depth_fn=wall),"structure",PK)
a=curvepoints(lip,140);b=curvepoints(out,140);rows=[[],[],[],[]]
for i,(p,q) in enumerate(zip(a,b)):
    u=i/139;e=E(u);n=(q-p);L=n.length;n=n/max(L,1e-6);F=min(52*e,.8*L)
    lipd=.030+H*e
    for k,(fr,dd) in enumerate([(0,lipd-.004),(.45,None),(.85,None),(1.0,None)]):
        pp=p+n*F*fr
        if dd is None:
            t=F*fr/max(L,1e-6);wd=wall(u,t,pp)-.0045
            back=panel(.5,.5,pp)-.001
            dd=max(back,wd) if fr<1 else back
            if fr==.85:dd=back+(wd-back)*.35 if wd>back else back
        rows[k].append(loc(pp.x,pp.y,dd))
v=[x for r in rows for x in r];N=140
f=[(k*N+i,k*N+i+1,(k+1)*N+i+1,(k+1)*N+i) for k in range(3) for i in range(N-1)]
tag(linkmesh("Pocket_inner_skin_and_floor",v,f,M["recess"],subd=1,thickness=.002),"recess",PK)
lp=curvepoints(lip,90);lpath=[]
for i,p in enumerate(lp):
    u=i/89;e=E(u);r=max(.0008,.0045*math.sqrt(e));lpath.append((p.x,p.y,.030+H*e-.0012,r,r*1.15))
tag(sweep("Pocket_open_mouth_lip",lpath,M["structure"],ns=180,sides=16),"structure",PK)
fin=[(541,537,.042,.0150,.0190),(541,533,.043,.0150,.0215),(541,528,.044,.0142,.0226),(541,516,.044,.0128,.0218),(541,505,.044,.0120,.0210),
     (541,498.5,.0438,.0114,.0196),(541,495.4,.0432,.0094,.0160),(541,493.8,.0425,.0060,.0102),(541,493.2,.0420,.0026,.0046)]
tag(sweep("Pocket_bottle_divider",fin,M["structure"],ns=60,sides=24,rectangular=True),"structure",DV)
pt=trees(["Lower_door_panel"])
dl=front_depth(pt,686,609)
group("06 • Speaker")
bg=trees(["Lower_door_panel","Pocket_front_moulded_wall","Structural_carrier","Leading_side_sculpted_molding"])
c=Vector((340,512));NA=128;K=16;v=[]
def crown(fr):
    if fr<.06:return .061+.002*ss(0,.06,fr)
    return .024+.039*(1-ss(.06,1,fr))
for k in range(K):
    fr=k/(K-1)
    for j in range(NA):
        an=j*2*math.pi/NA;sn=math.sin(an);cs=math.cos(an)
        R=min(104,74/sn if sn>.001 else 104,92/-cs if cs<-.001 else 104);rad=70+(R-70)*fr
        p=c+Vector((cs*rad,sn*rad));s0=crown(fr)
        bd=front_depth(bg,p.x,p.y,.018)+.0006
        kk=.006*(1-ss(.7,1,fr))+1e-5
        d=(s0+bd+math.sqrt((s0-bd)**2+kk*kk))/2
        w=ss(.86,1,fr);d=d*(1-w)+(bd-.001)*w
        v.append(loc(p.x,p.y,d))
f=[(k*NA+j,k*NA+(j+1)%NA,(k+1)*NA+(j+1)%NA,(k+1)*NA+j) for k in range(K-1) for j in range(NA)]
tag(linkmesh("Integrated_speaker_shoulder",v,f,M["structure"],subd=2),"structure",SP)

root["derived_from"]=json.dumps({"checkpoint":"R8-B","sha256":SRC_ID})
if "--clay-only" not in sys.argv:
    import finishes
    FIN=finishes.apply(CHANGES)
    root["R8C_finishes"]=json.dumps(FIN,sort_keys=True)
root["R8C_changes"]=json.dumps(CHANGES,sort_keys=True)
root["checkpoint"]="R8-C • rear-door construction refinements and premium editable finishes; owner visual review pending"
print("CHANGES",len(CHANGES),json.dumps({k:v["action"] for k,v in sorted(CHANGES.items())}))
if "--save" in sys.argv:
    MASTER.exists() and sys.exit("refusing to overwrite "+str(MASTER))
    bpy.ops.wm.save_as_mainfile(filepath=str(MASTER));print("SAVED",MASTER.name)
elif "--scratch" in sys.argv:
    bpy.ops.wm.save_as_mainfile(filepath=sys.argv[sys.argv.index("--scratch")+1]);print("SCRATCH")
