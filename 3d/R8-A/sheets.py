"""Comparison sheets from actual R8-A Cycles renders and the reference images (labelled; references are never presented as model output)."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
D=Path(__file__).resolve().parent;R=D/"renders";O=D/"sheets";O.mkdir(exist_ok=True)
PK=D.parent.parent/"AUTOLAB_INTERIOR_3D_REFERENCE_PACK/02_REAR_DOOR_PANELS"
PRI=PK/"PRIMARY/AUTOLAB_SUV_REAR_DOOR_PANEL_PRIMARY_01.jpg";ALT=PK/"ALTERNATES/AUTOLAB_SUV_REAR_DOOR_PANEL_ALTERNATE_02.jpg"
try:F=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",22)
except OSError:F=ImageFont.load_default()
def tile(img,w,label):
    img=img.convert("RGB");h=round(img.height*w/img.width);c=Image.new("RGB",(w,h+40),(28,29,31));c.paste(img.resize((w,h),Image.LANCZOS),(0,40))
    ImageDraw.Draw(c).text((12,9),label,fill=(235,235,235),font=F);return c
def sheet(name,cells,cols,w=900):
    t=[tile(Image.open(p),w,l) for p,l in cells];rows=[t[i:i+cols] for i in range(0,len(t),cols)]
    H=sum(max(x.height for x in r) for r in rows);S=Image.new("RGB",(w*cols,H),(28,29,31));y=0
    for r in rows:
        for i,x in enumerate(r):S.paste(x,(i*w,y))
        y+=max(x.height for x in r)
    S.save(O/name,quality=92)
pri=Image.open(PRI).convert("RGB").resize((1200,670),Image.LANCZOS);front=Image.open(R/"front.png").convert("RGB")
Image.blend(pri,front,.5).save(R/"front_overlay_50.png")
sheet("primary_vs_front.jpg",[(PRI,"Approved rear-door PRIMARY (reference)"),(R/"front.png","R8-A Cycles · front orthographic, analytical frame"),
      (R/"front_clay.png","R8-A Cycles · neutral clay"),(R/"front_overlay_50.png","50% overlay: PRIMARY + R8-A render (alignment only)")],2)
sheet("alternate_vs_threequarter.jpg",[(ALT,"ALTERNATE (depth support only)"),(R/"threequarter.png","R8-A Cycles · three-quarter"),(R/"threequarter_clay.png","R8-A Cycles · three-quarter clay")],3,700)
sheet("details.jpg",[(R/"upper.png","Upper cap, release and walnut insert"),(R/"armrest.png","Grip, armrest and single window switch"),
      (R/"lower.png","Speaker and storage pocket"),(R/"edge.png","Edge thickness and wheel-arch contour"),(R/"edge_clay.png","Edge · clay"),(R/"top.png","Top-down depth")],2)
sheet("context.jpg",[(R/"context_side.png","Context only · beside R6-B-refined bench and R4 door"),(R/"context_door_pair.png","Context only · R4 front door and R8-A"),
      (R/"context_rear3q.png","Context only · rear three-quarter")],1,1400)
print("sheets",sorted(p.name for p in O.iterdir()))
