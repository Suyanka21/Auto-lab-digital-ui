"""R8-B vs R8-C comparison sheets from actual Cycles renders (renders/R8-B, renders/R8-C, renders/coupons) and labelled reference images.
References are never presented as model output; every before/after pair uses the same camera, lights, exposure and samples."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
D=Path(__file__).resolve().parent;B=D/"renders/R8-B";C=D/"renders/R8-C";K=D/"renders/coupons";O=D/"sheets";O.mkdir(exist_ok=True)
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
pri=Image.open(PRI).convert("RGB").resize((1200,670),Image.LANCZOS)
Image.blend(pri,Image.open(C/"front.png").convert("RGB"),.5).save(C/"front_overlay_50.png")
def bc(v,s=""):return [(B/f"{v}.png",f"R8-B Cycles · {s or v}"),(C/f"{v}.png",f"R8-C Cycles · {s or v}")]
sheet("primary_vs_R8C.jpg",[(PRI,"Approved rear-door PRIMARY (reference image)"),(C/"front.png","R8-C Cycles · finished door, front")]
      +[(C/"front_overlay_50.png","50% overlay: PRIMARY + R8-C render (alignment only)"),(ALT,"ALTERNATE (depth support only; reference image)")],2)
sheet("R8B_vs_R8C_finish.jpg",bc("front","front, same rig and exposure")+bc("threequarter","three-quarter"),2)
sheet("clay_localized.jpg",bc("bezel_clay","reveal and bezel rail · clay")+bc("handle_clay","release recess and lever · clay")+bc("armrear_clay","armrest rear end · clay")
      +bc("pocket_clay","pocket lip and divider · clay")+bc("speaker_clay","speaker to pocket · clay")+bc("front_clay","front · clay"),2)
sheet("closeups.jpg",[(C/"grain.png","R8-C · leather grain and double stitching"),(C/"walnut.png","R8-C · walnut and satin trim junction"),
      (C/"handle.png","R8-C · release housing and lever"),(C/"switch.png","R8-C · window switch and housing"),
      (C/"speaker.png","R8-C · speaker grille and surround"),(C/"pocket.png","R8-C · storage pocket and courtesy lamp"),
      (C/"armrear.png","R8-C · armrest rear termination"),(C/"bezel.png","R8-C · reveal at release bezel")],2)
sheet("threequarter_edge.jpg",[(C/"threequarter.png","R8-C · three-quarter premium materials"),(C/"edge.png","R8-C · edge depth"),
      (C/"upper.png","R8-C · upper cap and release"),(C/"armrest.png","R8-C · grip and armrest"),(C/"lower.png","R8-C · speaker and pocket")],2)
sheet("context.jpg",[(C/"context_door_pair.png","R8-C context · beside approved R4 front door"),(C/"context_side.png","R8-C context · bench and R4 door"),
      (B/"context_cabin.png","R8-B context · five-seat cabin with R7-C1 cockpit"),(C/"context_cabin.png","R8-C context · five-seat cabin with R7-C1 cockpit"),
      (C/"context_rear3q.png","R8-C context · rear three-quarter")],2)
sheet("cognac_pads.jpg",[(K/"r8c-door.png","R8-C door hide · 96 mm pad"),(K/"r5c-surround.png","R5-C-refined surround · same pad"),
      (K/"r5d-surround.png","R5-D seat surround · same pad"),(K/"r7c1-dashboard.png","R7-C1 dashboard hide · same pad"),
      (K/"r7c1-console.png","R7-C1 console hide · same pad")],2,w=600)
print("sheets",sorted(p.name for p in O.iterdir()))
