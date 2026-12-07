"""R8-B: targeted refinement of the approved R8-A rear-door master.

Opens the frozen R8-A master (hash-checked), removes or replaces only the components behind the
four owner-identified defects, and saves a new master. Every other R8-A component is carried
over untouched. Construction helpers are the R4 definitions already used by R8-A (AST-loaded).
Usage: blender -b --python refine.py -- [--save]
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
SRC=ST/"R8-A/R8-A-rear-door.blend";SRC_ID="09291cee4cebe546cd478b2678b02456596bce0fda2bfb41c95cc94f198d05a7"
R4=ST/"workspace/build_pipeline/isolated/build_front_door_r4.py"
MASTER=D/"R8-B-rear-door.blend";ROOT="R8_B_REAR_DOOR_MASTER"
S=.00120
def loc(px,py,depth):return Vector(((px-620)*S,-depth,(632-py)*S))

assert sha256(SRC.read_bytes()).hexdigest()==SRC_ID,"R8-A master changed"
bpy.ops.wm.open_mainfile(filepath=str(SRC))
root=bpy.data.collections["R8_A_REAR_DOOR_MASTER"];root.name=ROOT
M={m["R8A_region"]:m for m in bpy.data.materials if "R8A_region" in m}
ns={"bpy":bpy,"math":math,"Vector":Vector,"BVHTree":BVHTree,"tessellate_polygon":tessellate_polygon,"loc":loc,"MM":S,"parts":[],"thread":M["stitching"]}
tree=ast.parse(R4.read_text());wanted={"linkmesh","curvepoints","slab","strip","sweep","stitches"}
defs=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in wanted];assert {n.name for n in defs}==wanted
exec(compile(ast.Module(body=defs,type_ignores=[]),str(R4),"exec"),ns)
linkmesh,curvepoints,slab,strip,sweep,stitches=(ns[k] for k in ("linkmesh","curvepoints","slab","strip","sweep","stitches"))
groups={c.name:c for c in root.children}
CHANGES={}
def drop(name,why):
    o=bpy.data.objects[name];m=o.data;bpy.data.objects.remove(o);bpy.data.meshes.remove(m);CHANGES[name]={"action":"removed","reason":why}
def group(name):ns["components"]=groups[name]
def tag(o,region,why,replaced=True):
    o.data.materials[0]=M[region];o["R8A_region"]=region;o["design_source"]="approved rear-door PRIMARY"
    o["dimension_status"]="Provisional isotropic image scale; inferred depth";o["R8B_change"]=why
    CHANGES[o.name]={"action":"replaced" if replaced else "added","reason":why};return o
def env(u,a=.06,b=.08):return math.sin(min(1,u/a if a else 1,(1-u)/b if b else 1)*math.pi/2)
def ss(e0,e1,x):x=min(1,max(0,(x-e0)/(e1-e0)));return x*x*(3-2*x)
def depth_at(objs,px,py):
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();p=loc(px,py,0);best=None
    for o in objs:
        h=BVHTree.FromObject(o,dg).ray_cast(Vector((p.x,-2,p.z)),Vector((0,1,0)),3)[0]
        if h is not None and (best is None or -h.y>best):best=-h.y
    return best

# A. Cognac insert lower front tip: narrower, higher, rounded tip traced from the PRIMARY.
INS="Cognac insert tip: front end moved to the PRIMARY tip (x 350, y 348-361); lower edge no longer drops below the grip"
for n in ("Sculpted_upholstery_insert","Insert_top_rolled_seam","Insert_double_stitch_A","Insert_double_stitch_B"):
    o=bpy.data.objects[n];m=o.data;bpy.data.objects.remove(o);bpy.data.meshes.remove(m)
group("03 • Upholstery")
ins=tag(strip("Sculpted_upholstery_insert",[(352,348),(386,314),(420,282),(458,262),(600,236),(800,228),(1008,220)],
    [(350,361),(384,370),(440,375),(510,392),(640,406),(880,402),(948,338)],M["upholstery_primary"],.045,.018,nu=112,nv=24,subd=2,
    depth_fn=lambda u,t,q:.022+(.018+.018*math.sin(math.pi*t)**.7+.007*math.sin(math.pi*u))*env(u,.022,.10)*(.55+.45*ss(0,.22,u)),
    left_boundary=[(352,348),(347,351),(346,356),(350,361)]),"upholstery_primary",INS)
roll=[(354,351),(387,318),(421,286),(460,266),(600,242),(800,234),(1004,226)]
pts=curvepoints(roll,60);path=[(p.x,p.y,depth_at([ins],p.x,p.y)-.0004) for p in pts]
tag(sweep("Insert_top_rolled_seam",path,M["upholstery_primary"],.0012,.0012,ns=180,sides=10),"upholstery_primary",INS)

# B. Walnut-to-bezel boundary: bezel rear end widened along the walnut's front edge; reveal hands off from the bezel's lower rail.
BZ="Release bezel rear end follows the walnut front edge; reveal starts tangent from the bezel lower rail (no diagonal reveal leg)"
for n in ("Release_housing_satin_bezel","Walnut_decorative_insert","Thin_decorative_reveal"):
    o=bpy.data.objects[n];m=o.data;bpy.data.objects.remove(o);bpy.data.meshes.remove(m)
group("02 • Upper cap and trim")
outer=curvepoints([(350,143),(546,142),(562,153),(593,189),(597,199),(402,206),(386,192)],84,True)
inner=curvepoints([(366,152),(535,152),(548,162),(566,186),(556,194),(410,195),(398,184)],84,True)
v=[loc(p.lerp(inner[i],.25).x,p.lerp(inner[i],.25).y,.046) for i,p in enumerate(outer)]+[loc(p.x,p.y,.047) for p in inner]
tag(linkmesh("Release_housing_satin_bezel",v,[(i,(i+1)%84,(i+1)%84+84,i+84) for i in range(84)],M["metal"],subd=1,thickness=.002),"metal",BZ)
tag(strip("Walnut_decorative_insert",[(555,145),(700,146),(850,146),(946,147)],[(598,192),(713,190),(860,183),(926,174)],M["trim"],.044,.006,nu=88,nv=14,subd=2),"trim",BZ)
tag(sweep("Thin_decorative_reveal",[(588,198,.0450,.0038,.0011),(606,197.2,.0463,.0030,.0011),(640,196,.0468,.0025,.0010),(713,194.5,.0470,.0024,.0010),(870,186.5,.0468,.0024,.0010),(930,172.5,.0452,.0022,.0010),(957,147,.042,.0018,.0009)],M["metal"],.0024,.0010,ns=140,sides=12,rectangular=True),"metal",BZ)

# C. Armrest rear end: rounded end with a constant back face, and a rear support ending on the PRIMARY diagonal.
AR="Armrest rear: back face held at 26 mm, quarter-round end; support ends on the PRIMARY diagonal and tapers into the lower panel"
for n in ("Continuous_grip_and_armrest_upholstery","Armrest_rear_support","Armrest_upper_double_stitch_A","Armrest_upper_double_stitch_B"):
    o=bpy.data.objects[n];m=o.data;bpy.data.objects.remove(o);bpy.data.meshes.remove(m)
group("04 • Armrest and grip")
path=[(432,262,.050,.015,.014),(442,288,.062,.017,.019),(478,328,.076,.020,.025),(533,352,.086,.023,.036),(610,358,.084,.025,.046),(735,354,.082,.042,.053),(860,350,.078,.042,.052)]
for x,y,vr,dr in [(885,349,.042,.052),(908,349,.041,.049),(925,350,.040,.043),(937,352,.037,.034),(944,354,.033,.023),(948,356,.028,.011)]:path.append((x,y,.026+dr,vr,dr))
arm=tag(sweep("Continuous_grip_and_armrest_upholstery",path,M["upholstery_primary"],ns=200,sides=32,rectangular=True),"upholstery_primary",AR)
tag(strip("Armrest_rear_support",[(691,374),(782,380),(900,378),(944,366)],[(699,406),(784,410),(898,412),(918,412)],M["upholstery_primary"],.070,.011,nu=72,nv=18,subd=2,
    depth_fn=lambda u,t,q:.030+(.056-.026*t+.007*math.sin(math.pi*t))*env(u,0,.24)**1.3),"upholstery_primary",AR)

# D. Pocket: one lower panel, a front wall rising from it, one continuous inner skin and floor; no separate end walls.
PK="Pocket rebuilt: continuous lower panel with recessed back, front wall that rises tangentially from the panel and fades at both arms, one inner skin and floor"
for n in ("Pocket_interior_back","Lower_rear_panel","Pocket_trailing_return","Pocket_Leading_end_wall","Pocket_Trailing_end_wall"):
    drop(n,PK)
for n in ("Pocket_front_moulded_wall","Pocket_open_mouth_lip","Pocket_inner_floor_and_front_return","Pocket_bottle_divider","Courtesy_lamp_recess","Courtesy_lamp_lens"):
    o=bpy.data.objects[n];m=o.data;bpy.data.objects.remove(o);bpy.data.meshes.remove(m)
CHANGES["Pocket_inner_floor_and_front_return"]={"action":"removed","reason":"merged into the single continuous Pocket_inner_skin_and_floor"}
group("07 • Pocket and lower panel")
def panel(u,t,q):
    r=(q-Vector((340,512))).length
    d=.030-.008*(1-ss(100,116,r))-.008*ss(418,432,q.x)*(1-ss(702,716,q.x))*ss(442,460,q.y)*(1-ss(588,598,q.y))
    edge=min(ss(0,.03,u),ss(0,.04,1-u),ss(0,.05,1-t))
    return .020+(d-.020)*edge
ptop=[(352,366),(400,376),(470,388),(560,410),(640,410),(712,408),(800,408),(890,406),(935,388)]
pbot=[(312,590),(400,604),(480,608),(560,613),(640,616),(722,618),(790,606),(845,562),(888,480)]
pan=tag(strip("Lower_door_panel",ptop,pbot,M["structure"],.030,.0,nu=150,nv=48,subd=1,depth_fn=panel),"structure",PK,False)
lip=[(410,428),(434,456),(444,496),(462,520),(560,527),(650,527),(686,502),(698,464),(702,424)]
out=[(404,428),(414,470),(420,520),(448,566),(560,594),(650,594),(704,572),(714,520),(708,424)]
H=.058
def E(u):return max(.02,math.sin(min(1,u/.10,(1-u)/.09)*math.pi/2))
def wall(u,t,q):return .030+H*E(u)*(1-t)**2*(1+2*t)-.002*t*t
wl=tag(strip("Pocket_front_moulded_wall",lip,out,M["structure"],.088,.0,nu=140,nv=30,subd=2,thickness=.004,depth_fn=wall),"structure",PK)
a=curvepoints(lip,140);b=curvepoints(out,140);rows=[[],[],[],[]]
for i,(p,q) in enumerate(zip(a,b)):
    u=i/139;e=E(u);n=(q-p);L=n.length;n=n/max(L,1e-6);F=min(52*e,.8*L)
    lipd=.030+H*e
    for k,(f,dd) in enumerate([(0,lipd-.004),(.45,None),(.85,None),(1.0,None)]):
        pp=p+n*F*f
        if dd is None:
            t=F*f/max(L,1e-6);wd=wall(u,t,pp)-.0045
            back=panel(.5,.5,pp)-.001
            dd=max(back,wd) if f<1 else back
            if f==.85:dd=back+(wd-back)*.35 if wd>back else back
        rows[k].append(loc(pp.x,pp.y,dd))
v=[x for r in rows for x in r];N=140
f=[(k*N+i,k*N+i+1,(k+1)*N+i+1,(k+1)*N+i) for k in range(3) for i in range(N-1)]
tag(linkmesh("Pocket_inner_skin_and_floor",v,f,M["recess"],subd=1,thickness=.002),"recess",PK,False)
lp=curvepoints(lip,90);lpath=[]
for i,p in enumerate(lp):
    u=i/89;e=E(u);r=max(.0007,.0034*math.sqrt(e));lpath.append((p.x,p.y,.030+H*e-.0012,r,r*1.15))
tag(sweep("Pocket_open_mouth_lip",lpath,M["structure"],ns=180,sides=16),"structure",PK)
tag(slab("Pocket_bottle_divider",[(531,494),(551,494),(550,534),(532,534)],.068,.048,M["structure"],.002),"structure",PK)
dl=depth_at([pan],686,609)
tag(slab("Courtesy_lamp_recess",[(657,600),(716,600),(720,618),(654,618)],dl+.004,.007,M["recess"],.0018),"recess",PK)
tag(slab("Courtesy_lamp_lens",[(661,603),(712,603),(715,614),(659,614)],dl+.0055,.004,M["lens"],.0013),"lens",PK)

# Re-project the double stitching onto the refined insert and armrest.
group("08 • Stitching")
seam=[(359,356,.05),(392,324,.05),(426,293,.05),(466,273,.05),(602,248,.05),(800,240,.05),(1000,232,.05)]
for n,o in (("Insert_double_stitch_A",0),("Insert_double_stitch_B",.0026)):tag(stitches(n,seam,o),"stitching",INS)
sp=[(432,262,.080),(443,288,.095),(480,326,.120),(535,342,.135),(613,345,.140),(735,340,.142),(863,338,.136),(914,336,.110)]
for n,o in (("Armrest_upper_double_stitch_A",0),("Armrest_upper_double_stitch_B",.0026)):tag(stitches(n,sp,o),"stitching",AR)

root["derived_from"]=json.dumps({"checkpoint":"R8-A","sha256":SRC_ID})
root["R8B_changes"]=json.dumps(CHANGES,sort_keys=True)
print("CHANGES",len(CHANGES),json.dumps({k:v["action"] for k,v in sorted(CHANGES.items())}))
if "--save" in sys.argv:
    MASTER.exists() and sys.exit("refusing to overwrite "+str(MASTER))
    bpy.ops.wm.save_as_mainfile(filepath=str(MASTER));print("SAVED",MASTER.name)
elif "--scratch" in sys.argv:
    bpy.ops.wm.save_as_mainfile(filepath=sys.argv[sys.argv.index("--scratch")+1]);print("SCRATCH")
