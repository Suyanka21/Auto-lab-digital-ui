"""R4 vs R8-F review sheets and change masks from actual Cycles renders (renders/R4_*, renders/F_*, renders/context_*, coupons/) and the labelled PRIMARY.
References are never presented as model output. R4 and R8-F use R4's own saved review rig unchanged, so each pair is directly matched.
Change masks: |R8-F - R4| per pixel; pixels over 24 levels are counted and boxed (render noise stays below that)."""
import json
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
D=Path(__file__).resolve().parent;R=D/"renders";X=R/"change_mask";X.mkdir(exist_ok=True);O=D/"sheets";O.mkdir(exist_ok=True);E=D.parent/"R8-E/renders"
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
masks={}
for v in ("front-reference","front-reference_clay","three-quarter","three-quarter_clay","realistic-material"):
    a=np.asarray(Image.open(R/f"R4_{v}.png").convert("RGB"),dtype=np.int16);b=np.asarray(Image.open(R/f"F_{v}.png").convert("RGB"),dtype=np.int16)
    d=np.abs(a-b).max(2);m=d>24;ys,xs=np.nonzero(m)
    box=[int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())] if m.any() else None
    img=Image.fromarray(np.clip(d*4,0,255).astype(np.uint8)).convert("RGB")
    if box:ImageDraw.Draw(img).rectangle(box,outline=(255,80,40),width=3)
    img.save(X/f"{v}_mask.png");masks[v]={"pixels":int(d.size),"over24":int(m.sum()),"over24Fraction":round(float(m.mean()),5),"over24Box":box,"meanAbs":round(float(d.mean()),3)}
(D/"change_masks.json").write_text(json.dumps(masks,indent=1))
front=Image.open(R/"F_front-reference.png").convert("RGB");pri=Image.open(PRI).convert("RGB").resize(front.size,Image.LANCZOS)
Image.blend(pri,front,.5).save(R/"F_front_overlay_50.png")
def cd(v,s):return [(R/f"R4_{v}.png",f"R4 Cycles · {s} (before)"),(R/f"F_{v}.png",f"R8-F Cycles · {s} (after)")]
sheet("primary_vs_R8F.jpg",[(pri,"FRONT DOOR PRIMARY (reference image, driver switchgear)"),(R/"F_front-reference.png","R8-F Cycles · passenger derivative, front"),
      (R/"F_front_overlay_50.png","50% overlay: PRIMARY + R8-F render (alignment only)"),(R/"R4_front-reference.png","R4 Cycles · approved master, front")],2)
sheet("R4_vs_R8F_matched.jpg",cd("front-reference","front")+cd("three-quarter","three-quarter")+cd("front-reference_clay","front · clay")+cd("three-quarter_clay","three-quarter · clay"),2)
sheet("change_masks.jpg",[(X/f"{v}_mask.png",f"|R8-F − R4| x4 · {v} · box = pixels over 24 levels") for v in ("front-reference","front-reference_clay","three-quarter","three-quarter_clay")],2,w=800)
sheet("switchgear_before_after.jpg",cd("switch","switch tray")+cd("switch_clay","switch tray · clay")+cd("switch-wide","armrest and tray")+cd("lock","lock / unlock strip")+cd("lock_clay","lock / unlock strip · clay"),2,w=800)
sheet("front_doors_driver_passenger.jpg",[(R/"context_front_pair_F.png","R8-F beside the passenger seat (−X) · after"),(R/"context_front_pair_R4.png","R4 in the same place · before (driver cluster)"),
      (R/"context_front_pair_E.png","R8-E beside the driver seat (+X)"),(R/"context_front_row.png","Both front doors from the rear · R8-F left, R8-E right"),
      (E/"E_switch.png","R8-E driver switchgear (R8-E render, reflected rig)"),(R/"F_switch.png","R8-F passenger switchgear")],2)
sheet("context_four_doors.jpg",[(R/"context_rear_row.png","R8-C and R8-D beside the R6-B-refined bench"),(R/"context_overview.png","High three-quarter overview · four doors, five seats, R7-C1"),
      (R/"context_cabin.png","Cabin · R8-F / R8-C side"),(R/"context_cabin_E.png","Cabin · R8-E / R8-D side"),
      (R/"context_driver_eye.png","Driver position · towards R7-C1 and R8-F"),(R/"context_passenger_eye.png","Passenger position · towards R7-C1 and R8-E"),
      (R/"context_rear_eye.png","Rear-row position · towards the front row"),(R/"context_plan.png","Plan, orthographic · all seven masters")],2)
sheet("clay_vs_material.jpg",[(R/f"context_{v}_clay.png",f"{s} · neutral clay") if i==0 else (R/f"context_{v}.png",f"{s} · premium materials") for v,s in (("front_row","Front row"),("front_pair_F","R8-F and passenger seat"),("cabin","Cabin")) for i in (0,1)],2)
C=D/"coupons";cj=json.loads((C/"coupons.json").read_text())
pads=[(C/f"{k}.png",f"{k} · centre RGB {cj[k]['centreMeanRGB8']}") for k in ("r8f-door","r8f-variant","r8c-door","r5d-surround","r7c1-dashboard","r8e-door")]
sheet("cognac_pads.jpg",pads,3,w=600)
sheet("cognac_cabin_variant.jpg",[(R/f"context_{v}.png",f"{s} · front doors as approved (R4 cognac)") if i==0 else (R/f"context_{v}_variant.png",f"{s} · front doors with reversible variant") for v,s in (("front_row","Front row"),("front_pair_F","R8-F side"),("front_pair_E","R8-E side"),("driver_eye","Driver position"),("cabin","Cabin")) for i in (0,1)],2)
sheet("issues.jpg",[(R/"context_contact_F.png","1a · R8-F pocket lip touches passenger-seat recline paddle (16 face pairs)"),(R/"context_contact_E.png","1b · R8-E pocket lip touches driver-seat recline paddle (16 face pairs)"),
      (R/"context_gap_F.png","2a · passenger: door walnut 322 mm behind the dash trim blade"),(R/"context_gap_E.png","2b · driver: walnut 304.5 mm behind the outer register (no blade)"),
      (R/"context_plan.png","3 · plan: door joints, dash gap, seat and bench positions"),(R/"context_elevation.png","4 · elevation from +X (doors hidden): undefined floor, seat and bench bases")],2)
print(sorted(p.name for p in O.iterdir()),json.dumps(masks))
