"""R8-C vs R8-D review sheets from actual Cycles renders (renders/R8-C from the published R8-C packet, renders/R8-D) and labelled reference images.
References are never presented as model output. R8-D views use R8-C's rig reflected in local X (review.py), so each pair is a mirror-matched comparison."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageOps
D=Path(__file__).resolve().parent;C=D/"renders/R8-C";R=D/"renders/R8-D";X=D/"renders/mirror_diff";O=D/"sheets";O.mkdir(exist_ok=True)
PRI=D.parent.parent/"AUTOLAB_INTERIOR_3D_REFERENCE_PACK/02_REAR_DOOR_PANELS/PRIMARY/AUTOLAB_SUV_REAR_DOOR_PANEL_PRIMARY_01.jpg"
try:F=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",22)
except OSError:F=ImageFont.load_default()
def tile(img,w,label):
    img=img.convert("RGB");h=round(img.height*w/img.width);c=Image.new("RGB",(w,h+40),(28,29,31));c.paste(img.resize((w,h),Image.LANCZOS),(0,40))
    ImageDraw.Draw(c).text((12,9),label,fill=(235,235,235),font=F);return c
def sheet(name,cells,cols,w=900):
    t=[tile(p if isinstance(p,Image.Image) else Image.open(p),w,l) for p,l in cells];rows=[t[i:i+cols] for i in range(0,len(t),cols)]
    H=sum(max(x.height for x in r) for r in rows);S=Image.new("RGB",(w*cols,H),(28,29,31));y=0
    for r in rows:
        for i,x in enumerate(r):S.paste(x,(i*w,y))
        y+=max(x.height for x in r)
    S.save(O/name,quality=92)
pri=ImageOps.mirror(Image.open(PRI).convert("RGB").resize((1200,670),Image.LANCZOS))
Image.blend(pri,Image.open(R/"front.png").convert("RGB"),.5).save(R/"front_overlay_50.png")
def cd(v,s):return [(C/f"{v}.png",f"R8-C Cycles · {s}"),(R/f"{v}.png",f"R8-D Cycles · {s} (reflected rig)")]
sheet("primary_vs_R8D.jpg",[(pri,"PRIMARY mirrored horizontally (reference image)"),(R/"front.png","R8-D Cycles · handed door, front"),
      (R/"front_overlay_50.png","50% overlay: mirrored PRIMARY + R8-D render (alignment only)"),(C/"front.png","R8-C Cycles · approved master, front")],2)
sheet("R8C_vs_R8D_matched.jpg",cd("front","front")+cd("threequarter","three-quarter")+cd("front_clay","front · clay")+cd("threequarter_clay","three-quarter · clay"),2)
mir=[]
for v,s in [("front","front"),("front_clay","front · clay"),("threequarter_clay","three-quarter · clay")]:
    mir+=[(ImageOps.mirror(Image.open(C/f"{v}.png")),f"R8-C flipped horizontally · {s}"),(R/f"{v}.png",f"R8-D Cycles · {s}"),(X/f"{v}_diff.png",f"|difference| x4 · {s}")]
sheet("mirror_check.jpg",mir,3,w=700)
sheet("details_pair.jpg",cd("switch","window switch")+cd("handle","release housing and lever")+cd("speaker","speaker grille")+cd("pocket","storage pocket, courtesy lamp")
      +cd("grain","leather grain, double stitching")+cd("walnut","walnut grain, satin trim")+cd("armrear","armrest rear end")+cd("bezel","bezel rail and reveal"),2,w=800)
sheet("context_pair.jpg",[(R/"context_rear_row.png","Both rear doors beside the R6-B-refined bench · from the front row"),(R/"context_rear_high.png","Rear-door pair, bench, R5-D seats, R4 door, R7-C1 · high rear"),
      (R/"context_cabin.png","R8-C side: R8-C behind R4 · R8-D opposite (cabin view)"),(R/"context_cabin_D.png","R8-D side: reflected cabin view with R7-C1 cockpit"),
      (R/"context_side_D.png","R8-D beside the bench and driver seat · reflected side view"),(R/"context_door_pair_D.png","R8-D with the driver seat and R7-C1 (no front door yet on this side; R8-E)")],2)
print(sorted(p.name for p in O.iterdir()))
