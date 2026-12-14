"""R4 vs R8-E review sheets from actual Cycles renders (renders/R4_*, renders/E_*, renders/context_*) and the labelled PRIMARY.
References are never presented as model output. R8-E views use R4's own review rig reflected by build.py, so each pair is mirror-matched."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageOps
D=Path(__file__).resolve().parent;R=D/"renders";X=R/"mirror_diff";O=D/"sheets";O.mkdir(exist_ok=True)
PRI=D.parent.parent/"AUTOLAB_INTERIOR_3D_REFERENCE_PACK/01_FRONT_DOOR_PANELS/PRIMARY/AUTOLAB_SUV_FRONT_DOOR_PANEL_PRIMARY_01.jpg"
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
front=Image.open(R/"E_front-reference.png").convert("RGB")
pri=ImageOps.mirror(Image.open(PRI).convert("RGB")).resize(front.size,Image.LANCZOS)
Image.blend(pri,front,.5).save(R/"E_front_overlay_50.png")
def cd(v,s):return [(R/f"R4_{v}.png",f"R4 Cycles · {s}"),(R/f"E_{v}.png",f"R8-E Cycles · {s} (reflected rig)")]
sheet("primary_vs_R8E.jpg",[(pri,"FRONT DOOR PRIMARY mirrored horizontally (reference image)"),(R/"E_front-reference.png","R8-E Cycles · handed door, front"),
      (R/"E_front_overlay_50.png","50% overlay: mirrored PRIMARY + R8-E render (alignment only)"),(R/"R4_front-reference.png","R4 Cycles · approved master, front")],2)
sheet("R4_vs_R8E_matched.jpg",cd("front-reference","front")+cd("three-quarter","three-quarter")+cd("front-reference_clay","front · clay")+cd("three-quarter_clay","three-quarter · clay"),2)
mir=[]
for v,s in [("front-reference","front"),("front-reference_clay","front · clay"),("three-quarter_clay","three-quarter · clay")]:
    mir+=[(ImageOps.mirror(Image.open(R/f"R4_{v}.png")),f"R4 flipped horizontally · {s}"),(R/f"E_{v}.png",f"R8-E Cycles · {s}"),(X/f"{v}_diff.png",f"|difference| x4 · {s}")]
sheet("mirror_check.jpg",mir,3,w=700)
sheet("details_pair.jpg",cd("switch","window switches, switch tray")+cd("handle-release-closeup","grab handle, release")+cd("release-trim-closeup","release, walnut, memory buttons")
      +cd("armrest","armrest, stitching")+cd("pocket-speaker-closeup","speaker, storage pocket")+cd("realistic-material","leather, walnut, satin trim"),2,w=800)
sheet("context_four_doors.jpg",[(R/"context_front_row.png","Both front doors beside the R5-D seats and R7-C1 · from the rear"),(R/"context_rear_row.png","Both rear doors beside the R6-B-refined bench · from the front row"),
      (R/"context_front_pair_E.png","R8-E beside the driver seat and R7-C1"),(R/"context_front_pair_R4.png","R4 beside the passenger seat (reflected view)"),
      (R/"context_cabin.png","Four doors, five seats, R7-C1 · R4/R8-C side"),(R/"context_cabin_E.png","Four doors, five seats, R7-C1 · R8-E/R8-D side"),
      (R/"context_overview.png","High three-quarter overview · all four doors, R7-C1 cockpit, five seats")],2)
print(sorted(p.name for p in O.iterdir()))
