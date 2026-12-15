"""R8-F: passenger front door (-X) as a derivative of the owner-approved R4 refined master, switchgear only.
R4 is opened read-only and never saved. The four-window driver cluster and the seat-memory button are removed; a single passenger
window switch in a shortened tray on R4's unchanged leather deck, and a shortened lock strip holding R4's own lock and unlock buttons, are rebuilt with R4's
own construction functions (copied verbatim from build_front_door_r4.py), R4's materials and R4's 1200x670 analytical image frame.
Before anything is replaced, the same functions regenerate R4's original tray, deck, switch, mark and strip and are checked against
the saved R4 objects, so the rebuilt parts use the validated method rather than an approximation of it. Every other component is R4's.
Usage: blender -b --python build.py -- [--save]"""
import sys,json,math
from hashlib import sha256
from pathlib import Path
import bpy
from mathutils import Vector
D=Path(__file__).resolve().parent;ST=D.parent
SRC=ST/"workspace/working_models/R4-front-door-refined.blend";SRC_ID="15bb8cecfdc0fff9d011bb159792a2076d24bfa67318a4f9198f992b64ec85e2"
OUT=D/"R8-F-passenger-front-door.blend";ROOT="R8_F_PASSENGER_FRONT_DOOR_MASTER"
PLACEMENT={"yawDegrees":90,"location":[-.848,-.117,.190]}
assert sha256(SRC.read_bytes()).hexdigest()==SRC_ID,"R4 refined master changed"
bpy.ops.wm.open_mainfile(filepath=str(SRC))
components=bpy.data.collections["R4_FRONT_DOOR_MASTER"];parts=[]
M={n:bpy.data.materials["R4_MASTER_"+n] for n in ("Cognac_Padded_Leather","Soft_Black_Recess","Textured_Structural_Plastic","Satin_Aluminium")}
leather,rubber,plastic,metal=M["Cognac_Padded_Leather"],M["Soft_Black_Recess"],M["Textured_Structural_Plastic"],M["Satin_Aluminium"]
# ---- R4 construction functions, verbatim from 3d/workspace/build_pipeline/isolated/build_front_door_r4.py ----
MM=.00146
def loc(px,py,depth):return Vector(((px-620)*MM,-depth,(632-py)*MM))
def linkmesh(name,verts,faces,material,uv=None,subd=0,thickness=0):
 mesh=bpy.data.meshes.new(name+'_Topology');mesh.from_pydata(verts,[],faces);mesh.update();o=bpy.data.objects.new(name,mesh);components.objects.link(o);o.data.materials.append(material);o['design_source']='approved front PRIMARY';o['dimension_status']='Provisional image-derived scale and inferred depth';parts.append(o)
 for p in mesh.polygons:p.use_smooth=True
 layer=mesh.uv_layers.new(name='Surface_Metres')
 for loop in mesh.loops:
  vi=loop.vertex_index;v=mesh.vertices[vi].co;layer.data[loop.index].uv=uv[vi] if uv else (v.x,v.z)
 bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.normals_make_consistent(inside=False);bpy.ops.object.mode_set(mode='OBJECT');o.select_set(False)
 area=sum(p.area for p in mesh.polygons);facing=sum(p.normal.y*p.area for p in mesh.polygons)/max(area,1e-9)
 if facing>.01:
  o.select_set(True);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.flip_normals();bpy.ops.object.mode_set(mode='OBJECT');o.select_set(False)
 if subd:
  mod=o.modifiers.new('Editable curvature subdivision','SUBSURF');mod.levels=subd;mod.render_levels=subd
 if thickness:
  mod=o.modifiers.new('Real component wall thickness','SOLIDIFY');mod.thickness=thickness;mod.offset=-1
 return o
def curvepoints(points,count=64,closed=False):
 vs=[Vector(p) for p in points];result=[];segments=len(vs) if closed else len(vs)-1
 for j in range(count):
  t=j/count*segments if closed else j/(count-1)*segments;i=min(int(t),segments-1);t-=i
  a=vs[(i-1)%len(vs)] if closed else vs[max(0,i-1)];b=vs[i];c=vs[(i+1)%len(vs)];d=vs[(i+2)%len(vs)] if closed else vs[min(len(vs)-1,i+2)]
  result.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t))
 return result
def slab(name,outline,depth,thick,material,bevel=.003):
 pts=curvepoints(outline,96,True);v=[loc(p.x,p.y,depth) for p in pts]+[loc(p.x,p.y,depth-thick) for p in pts];N=len(pts);faces=[tuple(range(N)),tuple(reversed(range(N,2*N)))]+[(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)];o=linkmesh(name,v,faces,material)
 if bevel:
  mod=o.modifiers.new('Manufactured edge radius','BEVEL');mod.width=bevel;mod.segments=3
  mod=o.modifiers.new('Face-weighted normals','WEIGHTED_NORMAL');mod.keep_sharp=True
 return o
def strip(name,top,bottom,material,depth=.03,crown=.01,nu=64,nv=12,subd=1,thickness=.003,depth_fn=None,left_boundary=None):
 a=curvepoints(top,nu);b=curvepoints(bottom,nu);verts=[];uv=[]
 left=curvepoints(left_boundary,nv+1) if left_boundary else None
 length=sum((a[i]-a[i-1]).length for i in range(1,nu))*MM
 for j in range(nv+1):
  t=j/nv
  for i in range(nu):
   u=i/(nu-1);q=a[i].lerp(b[i],t)
   if left is not None:q+=(left[j]-a[0].lerp(b[0],t))*(1-u)
   d=depth_fn(u,t,q) if depth_fn else depth+crown*math.sin(math.pi*t)**.8*(.7+.3*math.sin(math.pi*u))
   verts.append(loc(q.x,q.y,d));uv.append((u*length,t*(a[i]-b[i]).length*MM))
 faces=[]
 for j in range(nv):
  for i in range(nu-1):k=j*nu+i;faces.append((k,k+1,k+nu+1,k+nu))
 return linkmesh(name,verts,faces,material,uv,subd,thickness)
def sweep(name,path,material,vertical=.01,deep=.01,ns=120,sides=20,rectangular=False):
 pts=curvepoints(path,ns);verts=[];uv=[];length=0
 for i,p in enumerate(pts):
  prev=pts[max(0,i-1)];nxt=pts[min(ns-1,i+1)];t=Vector((nxt.x-prev.x,-nxt.y+prev.y));t.normalize();perp=Vector((-t.y,t.x));vr=p[3] if len(p)>3 else vertical;dr=p[4] if len(p)>4 else deep
  if i:length+=(loc(p.x,p.y,p.z)-loc(prev.x,prev.y,prev.z)).length
  for j in range(sides):
   th=2*math.pi*j/sides;c=math.cos(th);s=math.sin(th)
   if rectangular:c=math.copysign(abs(c)**.38,c);s=math.copysign(abs(s)**.38,s)
   co=loc(p.x,p.y,p.z);co.x+=perp.x*vr*c;co.z+=perp.y*vr*c;co.y-=dr*s;verts.append(co);uv.append((length,j/sides*2*math.pi*max(vr,dr)))
 faces=[(i*sides+j,i*sides+(j+1)%sides,(i+1)*sides+(j+1)%sides,(i+1)*sides+j) for i in range(ns-1) for j in range(sides)]
 faces+=[tuple(reversed(range(sides))),tuple(range((ns-1)*sides,ns*sides))]
 return linkmesh(name,verts,faces,material,uv,1)
# ---- method check: R4's own calls (build_front_door_r4.py lines 139, 161-165) regenerate the saved R4 parts ----
def same(new,old):
    a=[v.co for v in new.data.vertices];b=[v.co for v in bpy.data.objects[old].data.vertices]
    ok=len(a)==len(b) and max((p-q).length for p,q in zip(a,b))<1e-6 and [m.type for m in new.modifiers]==[m.type for m in bpy.data.objects[old].modifiers]
    bpy.data.objects.remove(new);parts.pop();return ok
METHOD={
 "Switch_deck":same(strip('chk',[(470,321),(541,318),(624,319)],[(482,341),(550,346),(635,342)],leather,.083,.006,nu=48,nv=10),"Switch_deck"),
 "Driver_switch_tray":same(slab('chk',[(492,322),(623,322),(631,337),(506,342)],.103,.008,rubber,.004),"Driver_switch_tray"),
 "Window_switch_1":same(slab('chk',[(512,325),(527,325),(528,333),(513,334)],.109,.006,plastic,.001),"Window_switch_1"),
 "Window_switch_mark_1":same(sweep('chk',[(517,328,.110),(523,328,.110)],metal,.0003,.0002,ns=4,sides=4),"Window_switch_mark_1"),
 "Memory_control_recess":same(slab('chk',[(382,154),(410,155),(434,190),(414,191)],.047,.004,rubber,.001),"Memory_control_recess")}
assert all(METHOD.values()),METHOD
# ---- passenger switchgear (MODIFICATIONS.md) ----
REMOVED=["Driver_switch_tray"]+[f"Window_switch_{i}" for i in range(1,5)]+[f"Window_switch_mark_{i}" for i in range(1,5)]+["Memory_control_recess","Memory_button_1"]
roles={n:bpy.data.objects[n].get("runtime_role_candidate") for n in REMOVED}
for n in REMOVED:
    o=bpy.data.objects[n];me=o.data;bpy.data.objects.remove(o)
    if me.users==0:bpy.data.meshes.remove(me)
new={}
# R4's leather Switch_deck is kept unchanged: it closes the slot between insert and armrest (a shortened deck exposed it in draft).
# The tray keeps R4's front end, section and depth; its rear end comes forward to suit one switch (R4 rear end at x 623-631).
new["Passenger_switch_tray"]=(slab('Passenger_switch_tray',[(492,322),(553,322),(561,337),(506,342)],.103,.008,rubber,.004),"Driver_switch_tray")
# One window switch, R4's switch outline and mark, centred in the shorter tray.
X=518
new["Passenger_window_switch"]=(slab('Passenger_window_switch',[(X,325),(X+15,325),(X+16,333),(X+1,334)],.109,.006,plastic,.001),"Window_switch_1")
new["Passenger_window_switch_mark"]=(sweep('Passenger_window_switch_mark',[(X+5,328,.110),(X+11,328,.110)],metal,.0003,.0002,ns=4,sides=4),"Window_switch_mark_1")
# PRIMARY strip: seat-memory (top), lock, unlock. The top button and the strip above the lock are removed (R4 strip lerped 30% down both sides).
L=lambda a,b,t:(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)
new["Lock_control_recess"]=(slab('Lock_control_recess',[L((382,154),(414,191),.3),L((410,155),(434,190),.3),(434,190),(414,191)],.047,.004,rubber,.001),"Memory_control_recess")
for o,src in new.values():
    if roles.get(src):o["runtime_role_candidate"]=roles[src]
    o["R8F_rebuilt_from"]=src
for old,nm in (("Memory_button_2","Lock_button"),("Memory_button_3","Unlock_button")):
    o=bpy.data.objects[old];o.name=nm;o["R8F_renamed_from"]=old
components.name=ROOT
for o in bpy.data.objects:o["R8F_derived_from"]="R4-front-door-refined"
components["derived_from"]=json.dumps({"checkpoint":"R4-front-door-refined","sha256":SRC_ID,"operation":"passenger switchgear only; see MODIFICATIONS.md","methodCheck":METHOD})
components["provisional_installed_transform"]=json.dumps(PLACEMENT)
components["handedness"]="R4 handedness unchanged; passenger front door (-X) of the provisional cabin"
components["checkpoint"]="R8-F • passenger front door derived from approved R4 refined; owner visual review pending"
print("R8F",json.dumps({"method":METHOD,"removed":REMOVED,"rebuilt":{k:v[1] for k,v in new.items()},"renamed":{"Memory_button_2":"Lock_button","Memory_button_3":"Unlock_button"},"components":len([o for o in components.all_objects if o.type=="MESH"])}))
if "--save" in sys.argv:
    assert not OUT.exists(),"refusing to overwrite an existing R8-F master"
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT))
    print("saved",OUT,sha256(OUT.read_bytes()).hexdigest())
