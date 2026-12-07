"""R8-A rear-door geometry master from the approved rear-door PRIMARY.

Reuses the R4 builder's section/sweep helpers (function definitions only, via AST);
new rear-specific outlines, depths and components. Pixel landmarks refer to the
1200 x 670 analytical resize of the primary. Scale and depth are provisional.
"""
import ast,math,sys,json
from hashlib import sha256
from pathlib import Path
sys.dont_write_bytecode=True
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import tessellate_polygon

D=Path(__file__).resolve().parent;ST=D.parent;ROOT_DIR=ST.parent
R4=ST/"workspace/build_pipeline/isolated/build_front_door_r4.py"
R4_ID="see SHA256SUMS"
PRIMARY=ROOT_DIR/"AUTOLAB_INTERIOR_3D_REFERENCE_PACK/02_REAR_DOOR_PANELS/PRIMARY/AUTOLAB_SUV_REAR_DOOR_PANEL_PRIMARY_01.jpg"
PRIMARY_ID="70531b1ed2d7a7f82c7414e126f90500b0d1f1a9722e56f0341c853f4043f728"
MASTER=D/"R8-A-rear-door.blend";ROOT="R8_A_REAR_DOOR_MASTER"
S=.00120  # provisional metres per analytical reference pixel (isotropic)
# Context-only installed transform: yaw 90 deg, then translate (cabin metres, +X driver, -Y forward).
PLACEMENT={"yawDegrees":90,"location":(-.905,1.056,.361)}

def loc(px,py,depth):return Vector(((px-620)*S,-depth,(632-py)*S))

bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;sc.unit_settings.system="METRIC"
root=bpy.data.collections.new(ROOT);sc.collection.children.link(root)
ns={"bpy":bpy,"math":math,"Vector":Vector,"BVHTree":BVHTree,"tessellate_polygon":tessellate_polygon,
    "loc":loc,"MM":S,"parts":[]}
tree=ast.parse(R4.read_text())
wanted={"linkmesh","curvepoints","slab","strip","sweep","stitches"}
defs=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in wanted]
assert {n.name for n in defs}==wanted
exec(compile(ast.Module(body=defs,type_ignores=[]),str(R4),"exec"),ns)
groups={}
def group(name):
    if name not in groups:
        c=bpy.data.collections.new(name);root.children.link(c);groups[name]=c
    ns["components"]=groups[name]
linkmesh,curvepoints,slab,strip,sweep,stitches=(ns[k] for k in ("linkmesh","curvepoints","slab","strip","sweep","stitches"))

def env(u,a=.06,b=.08):
    return math.sin(min(1,u/a if a else 1,(1-u)/b if b else 1)*math.pi/2)
def lin(h):
    c=[int(h[i:i+2],16)/255 for i in (0,2,4)];return tuple(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in c)+(1,)
def mat(region,name,color,rough=.5,metal=0.):
    m=bpy.data.materials.new("R8A • "+name);m.use_nodes=True;m.diffuse_color=lin(color)
    p=m.node_tree.nodes["Principled BSDF"];p.inputs["Base Color"].default_value=lin(color)
    p.inputs["Roughness"].default_value=rough;p.inputs["Metallic"].default_value=metal
    m["R8A_region"]=region;m["finish_status"]="geometry-stage placeholder; finishes in R8-C";return m
M={k:mat(k,*v) for k,v in {
 "upholstery_primary":("Primary upholstery • cognac","7A4526",.55),
 "upholstery_secondary":("Secondary upholstery • black","15171A",.55),
 "trim":("Decorative trim • walnut placeholder","3E2A1C",.38),
 "stitching":("Stitching","6A4527",.65),
 "structure":("Structural plastics","1A1C1F",.62),
 "metal":("Metallic details","A8ACB0",.34,.9),
 "speaker":("Speaker treatment","4A4D4F",.55,.4),
 "switchgear":("Switchgear","101113",.45),
 "recess":("Soft black recess","0B0C0D",.7),
 "lens":("Courtesy lens","B6B9BA",.3)}.items()}
ns["thread"]=M["stitching"]
REGION={}
def tag(o,region):o.data.materials[0]=M[region];REGION[o.name]=region;return o

# 01 Carrier: traced rear-door silhouette with front flange, rear flange notch and wheel-arch cut.
group("01 • Carrier and structure")
outline=[(210,120),(242,107),(245,92),(265,67),(400,62),(650,56),(1000,46),(1030,47),(1042,58),(1042,135),(1052,142),
 (1040,210),(1022,282),(1004,284),(1003,299),(1015,307),(1000,350),(950,400),(910,445),(890,500),(860,560),(815,610),
 (765,627),(650,627),(500,615),(375,602),(300,588),(265,570),(250,550),(242,500),(235,400),(225,300),(212,200),(207,160)]
tag(slab("Structural_carrier",outline,.018,.024,M["structure"],.006),"structure")
tag(sweep("Wheel_arch_edge_return",[(1016,309,.020),(1000,350,.021),(950,400,.022),(910,445,.022),(890,500,.022),(860,560,.021),(815,610,.020),(770,625,.019)],M["structure"],.004,.007,ns=120,sides=12),"structure")
tag(strip("Leading_side_sculpted_molding",[(240,118),(234,200),(232,300),(238,400),(246,470)],[(300,140),(334,210),(356,290),(344,350),(300,410)],M["structure"],.030,.014,nu=72,nv=18,subd=1),"structure")
tag(strip("Rear_edge_flange",[(1040,142),(1030,210),(1014,280)],[(1012,142),(1004,210),(992,280)],M["structure"],.026,.006,nu=32,nv=6,subd=1),"structure")

# 02 Upper cap, fascia, release and trim.
group("02 • Upper cap and trim")
tag(strip("Upper_padded_cap",[(266,70),(400,64),(650,58),(1000,49),(1036,52)],[(262,128),(400,136),(650,138),(1000,138),(1036,136)],M["upholstery_secondary"],.044,.026,nu=96,nv=20,subd=2,left_boundary=[(266,70),(250,90),(247,108),(262,128)]),"upholstery_secondary")
tag(sweep("Upper_cap_lower_welt",[(266,131,.047),(400,139,.047),(650,141,.047),(1000,141,.047),(1034,139,.047)],M["upholstery_secondary"],.0011,.0011,ns=100,sides=8),"upholstery_secondary")
tag(strip("Integrated_fascia_base",[(300,142),(500,143),(750,143),(1034,143)],[(380,214),(520,214),(750,213),(1018,213)],M["upholstery_secondary"],.034,.006,nu=80,nv=14),"upholstery_secondary")
tag(strip("Walnut_decorative_insert",[(553,145),(700,146),(850,146),(946,147)],[(602,192),(713,190),(860,183),(926,174)],M["trim"],.044,.006,nu=88,nv=14,subd=2),"trim")
tag(sweep("Thin_decorative_reveal",[(551,146,.047),(600,195,.048),(713,194,.048),(870,186,.047),(930,172,.045),(957,147,.042)],M["metal"],.0013,.0011,ns=140,sides=10),"metal")
outer=curvepoints([(350,143),(545,143),(562,154),(582,190),(570,203),(402,206),(386,192)],84,True)
inner=curvepoints([(366,152),(535,152),(548,162),(566,186),(556,194),(410,195),(398,184)],84,True)
v=[loc(p.lerp(inner[i],.25).x,p.lerp(inner[i],.25).y,.046) for i,p in enumerate(outer)]+[loc(p.x,p.y,.047) for p in inner]
f=[(i,(i+1)%84,(i+1)%84+84,i+84) for i in range(84)]
tag(linkmesh("Release_housing_satin_bezel",v,f,M["metal"],subd=1,thickness=.002),"metal")
back=[p.lerp(Vector((470,174)),.17) for p in inner];v=[loc(p.x,p.y,.045) for p in inner]+[loc(p.x,p.y,.014) for p in back]
f=[(i,(i+1)%84,(i+1)%84+84,i+84) for i in range(84)]+[tuple(range(84,168))]
tag(linkmesh("Release_recess_walls_and_back",v,f,M["recess"],subd=1),"recess")
tag(slab("Sculpted_release_lever",[(460,178),(486,170),(535,171),(558,181),(550,189),(466,189)],.052,.007,M["metal"],.0022),"metal")

# 03 Sculpted cognac insert with rolled top seam.
group("03 • Upholstery")
tag(strip("Sculpted_upholstery_insert",[(372,352),(410,295),(455,262),(600,236),(800,228),(1008,220)],[(366,368),(425,396),(540,406),(700,406),(880,402),(948,338)],M["upholstery_primary"],.045,.018,nu=112,nv=24,subd=2,depth_fn=lambda u,t,q:.022+(.018+.018*math.sin(math.pi*t)**.7+.007*math.sin(math.pi*u))*env(u,.05,.10)),"upholstery_primary")
tag(sweep("Insert_top_rolled_seam",[(373,356,.050),(412,298,.055),(458,267,.058),(600,242,.058),(800,234,.055),(1004,226,.048)],M["upholstery_primary"],.0012,.0012,ns=180,sides=10),"upholstery_primary")

# 04 Grip and armrest: asymmetric rounded sections, open under-grip space, rear support.
group("04 • Armrest and grip")
path=[(432,262,.050,.015,.014),(442,288,.062,.017,.019),(478,328,.076,.020,.025),(533,352,.086,.023,.036),(610,358,.084,.025,.046),(735,354,.082,.042,.053),(860,350,.078,.042,.052),(915,347,.068,.036,.042),(935,349,.044,.028,.020)]
tag(sweep("Continuous_grip_and_armrest_upholstery",path,M["upholstery_primary"],ns=180,sides=32,rectangular=True),"upholstery_primary")
tag(sweep("Supported_under_grip_return",[(494,350,.070,.012,.018),(522,378,.068,.011,.018),(568,398,.062,.009,.016),(641,402,.058,.008,.015),(693,390,.064,.011,.017),(722,378,.070,.014,.022)],M["upholstery_primary"],ns=112,sides=24,rectangular=True),"upholstery_primary")
tag(strip("Armrest_rear_support",[(691,374),(782,380),(900,374),(933,360)],[(699,406),(784,408),(898,407),(926,386)],M["upholstery_primary"],.070,.011,nu=72,nv=18,subd=2,depth_fn=lambda u,t,q:.046+(.040-.026*t+.007*math.sin(math.pi*t))*env(u,0,.30)),"upholstery_primary")

# 05 Single passenger window switch on a small deck behind the pull.
group("05 • Switchgear")
tag(slab("Passenger_switch_tray",[(514,330),(646,328),(651,341),(520,345)],.098,.014,M["recess"],.0035),"recess")
tag(slab("Passenger_window_switch",[(566,332),(598,331),(600,339),(567,340)],.103,.006,M["switchgear"],.001),"switchgear")
tag(sweep("Passenger_window_switch_mark",[(577,335,.1035),(588,335,.1035)],M["metal"],.0003,.0002,ns=4,sides=4),"metal")

# 06 Speaker: shoulder swept from the grille opening into the carrier; ring, seal, backing, screen.
group("06 • Speaker")
c=Vector((340,512));v=[];f=[];N=128
for fraction,depth in [(1,.024),(.72,.034),(.32,.058),(.06,.063),(0,.061)]:
    for j in range(N):
        a=j*2*math.pi/N;sn=math.sin(a);cs=math.cos(a)
        out=min(104,74/sn if sn>.001 else 104,92/-cs if cs<-.001 else 104);rad=70+(out-70)*fraction
        p=c+Vector((cs*rad,sn*rad));v.append(loc(p.x,p.y,depth))
for k in range(4):
    for j in range(N):a=k*N+j;b=k*N+(j+1)%N;f.append((a,b,b+N,a+N))
tag(linkmesh("Integrated_speaker_shoulder",v,f,M["structure"],subd=2),"structure")
for name,rad,d,rr,key in [("Speaker_satin_ring",71,.064,.0016,"metal"),("Speaker_seal",69,.063,.0011,"recess")]:
    tag(sweep(name,[(340+rad*math.cos(a*2*math.pi/128),512+rad*math.sin(a*2*math.pi/128),d) for a in range(129)],M[key],rr,rr,ns=256,sides=12),key)
for name,depth,key in [("Acoustic_backing",.055,"recess"),("Speaker_perforated_screen",.065,"speaker")]:
    v=[loc(340,512,depth+.003)];f=[];rings=12
    for k in range(1,rings+1):
        rad=68*k/rings
        for j in range(N):a=j*math.tau/N;v.append(loc(340+rad*math.cos(a),512+rad*math.sin(a),depth+.003*(1-(k/rings)**2)))
    f=[(0,1+j,1+(j+1)%N) for j in range(N)]
    for k in range(rings-1):
        for j in range(N):a=1+k*N+j;b=1+k*N+(j+1)%N;f.append((a,b,b+N,a+N))
    tag(linkmesh(name,v,f,M[key]),key)

# 07 Lower pocket with real back, floor, moulded front wall, end returns; courtesy lamp.
group("07 • Pocket and lower panel")
tag(strip("Lower_rear_panel",[(700,404),(800,408),(890,406),(935,388)],[(730,614),(790,606),(845,562),(888,480)],M["structure"],.030,.012,nu=56,nv=24,subd=1),"structure")
tag(strip("Pocket_interior_back",[(425,408),(560,410),(712,408)],[(450,522),(600,528),(712,520)],M["recess"],.024,.003,nu=72,nv=14),"recess")
ptop=[(402,455),(432,480),(462,520),(560,526),(650,526),(698,494),(716,432)]
pbot=[(392,585),(430,598),(530,606),(650,614),(722,614)]
tag(strip("Pocket_front_moulded_wall",ptop,pbot,M["structure"],.09,.005,nu=100,nv=26,subd=2,depth_fn=lambda u,t,q:.088-.050*t+.006*math.sin(math.pi*t),left_boundary=[(402,455),(412,490),(415,530),(405,560),(392,585)]),"structure")
tag(strip("Pocket_trailing_return",[(716,432),(718,480),(720,530),(722,614)],[(778,424),(782,480),(786,530),(780,614)],M["structure"],.06,.004,nu=40,nv=12,subd=1,depth_fn=lambda u,t,q:(.088-.050*u+.006*math.sin(math.pi*u))*(1-t)**1.6+.036*(1-(1-t)**1.6)),"structure")
tag(sweep("Pocket_open_mouth_lip",[(p[0],p[1],.088) for p in ptop],M["structure"],.003,.004,ns=130,sides=16),"structure")
inn=curvepoints([(p[0],p[1]+5) for p in ptop],76);v=[]
for d in (.026,.084):
    for p in inn:v.append(loc(p.x,p.y,d))
tag(linkmesh("Pocket_inner_floor_and_front_return",v,[(i,i+1,i+77,i+76) for i in range(75)],M["recess"],subd=1,thickness=.002),"recess")
for name,pp in [("Leading",[(404,456),(418,484),(430,506),(446,530)]),("Trailing",[(714,432),(712,465),(706,500),(698,530)])]:
    pts=curvepoints(pp,32);v=[loc(p.x,p.y,d) for d in (.026,.086) for p in pts]
    tag(linkmesh("Pocket_"+name+"_end_wall",v,[(i,i+1,i+33,i+32) for i in range(31)],M["structure"],subd=1,thickness=.003),"structure")
tag(slab("Pocket_bottle_divider",[(530,496),(550,496),(549,522),(531,522)],.070,.036,M["structure"],.002),"structure")
tag(slab("Courtesy_lamp_recess",[(657,600),(716,600),(720,618),(654,618)],.050,.007,M["recess"],.0018),"recess")
tag(slab("Courtesy_lamp_lens",[(661,603),(712,603),(715,614),(659,614)],.054,.004,M["lens"],.0013),"lens")

# 08 Surface-projected double stitching.
group("08 • Stitching")
seam=[(375,359,.052),(414,301,.058),(462,272,.060),(602,248,.060),(800,240,.057),(1000,232,.050)]
stitches("Insert_double_stitch_A",seam);stitches("Insert_double_stitch_B",seam,.0026)
sp=[(432,262,.080),(443,288,.095),(480,326,.120),(535,342,.135),(613,345,.140),(735,340,.142),(863,338,.136),(914,336,.110)]
stitches("Armrest_upper_double_stitch_A",sp);stitches("Armrest_upper_double_stitch_B",sp,.0026)
for o in groups["08 • Stitching"].objects:REGION[o.name]="stitching"

# Metadata, landmarks.
reg={"upholstery_primary":"primary upholstery","upholstery_secondary":"secondary upholstery","trim":"decorative trim","stitching":"stitching",
 "structure":"structural plastics","metal":"metallic details","speaker":"speaker treatment","switchgear":"switchgear","recess":"structural plastics (soft recess)","lens":"courtesy lamp"}
for o in ns["parts"]:
    o["design_source"]="approved rear-door PRIMARY";o["dimension_status"]="Provisional isotropic image scale; inferred depth"
    o["R8A_region"]=REGION[o.name]
group("09 • Landmarks (not rendered)")
LM={"Top_front":(266,70,.044),"Top_rear":(1036,52,.044),"Front_flange_top":(210,120,.018),"Arch_top_notch":(1003,299,.018),
    "Arch_mid":(910,445,.018),"Arch_bottom":(815,610,.018),"Speaker_centre":(340,512,.065),"Release_centre":(470,175,.046),
    "Grip_upper_attachment":(432,262,.050),"Armrest_rear_end":(935,349,.044),"Pocket_lip_low":(560,526,.088),"Window_switch":(582,336,.103)}
for k,p in LM.items():
    e=bpy.data.objects.new("REF_"+k,None);groups["09 • Landmarks (not rendered)"].objects.link(e);e.location=loc(*p)
    e.empty_display_size=.008;e.hide_render=True;e["reference_pixel"]=list(p[:2]);e["depth_status"]="inferred"
root["provisional_installed_transform"]=json.dumps(PLACEMENT);root["metres_per_reference_pixel"]=S
root["reference_frame"]="1200x670 resize of "+PRIMARY.name
if __name__=="__main__" and "--save" in sys.argv:
    assert sha256(PRIMARY.read_bytes()).hexdigest()==PRIMARY_ID
    im=bpy.data.images.load(str(PRIMARY));im.pack();im.use_fake_user=True;im["role"]="approved rear-door PRIMARY (design authority)"
    MASTER.exists() and sys.exit("refusing to overwrite "+str(MASTER))
    bpy.ops.wm.save_as_mainfile(filepath=str(MASTER))
    print("SAVED",len(ns["parts"]),"components")
