"""R8-A vs R8-B comparison sheets from actual Cycles renders (renders/R8-A, renders/R8-B) and the labelled reference images.
References are never presented as model output; every before/after pair uses the same camera, lights, exposure and samples."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
D=Path(__file__).resolve().parent;A=D/"renders/R8-A";B=D/"renders/R8-B";O=D/"sheets";O.mkdir(exist_ok=True)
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
Image.blend(pri,Image.open(B/"front.png").convert("RGB"),.5).save(B/"front_overlay_50.png")
def ab(v,s=""):return [(A/f"{v}.png",f"R8-A Cycles · {s or v}"),(B/f"{v}.png",f"R8-B Cycles · {s or v}")]
sheet("primary_vs_R8A_R8B.jpg",[(PRI,"Approved rear-door PRIMARY (reference image)"),(B/"front_overlay_50.png","50% overlay: PRIMARY + R8-B render (alignment only)")]+ab("front","front, normal viewing distance"),2)
sheet("clay_pocket_armrest.jpg",ab("front_clay","front · neutral clay")+ab("pocket_clay","pocket · clay")+ab("armrear_clay","armrest rear · clay"),2)
sheet("corrected_regions.jpg",ab("pocket","pocket mouth and end walls")+ab("armrear","armrest rear end")+ab("bezel","walnut reveal at release bezel")+ab("insert","insert lower front tip"),2)
sheet("threequarter_edge.jpg",[(ALT,"ALTERNATE (depth support only; reference image)"),(B/"threequarter_clay.png","R8-B Cycles · three-quarter clay")]+ab("threequarter")+ab("edge","edge depth")+[(A/"edge_clay.png","R8-A Cycles · edge clay"),(B/"edge_clay.png","R8-B Cycles · edge clay")],2)
sheet("details.jpg",ab("upper","upper cap and release")+ab("armrest","grip and armrest")+ab("lower","speaker and pocket")+ab("top","top-down depth"),2)
sheet("context.jpg",[(A/"context_side.png","R8-A context · bench and R4 door"),(B/"context_side.png","R8-B context · bench and R4 door"),
      (A/"context_door_pair.png","R8-A context · beside R4 front door"),(B/"context_door_pair.png","R8-B context · beside R4 front door"),
      (A/"context_rear3q.png","R8-A context · rear three-quarter"),(B/"context_rear3q.png","R8-B context · rear three-quarter")],2)
print("sheets",sorted(p.name for p in O.iterdir()))
