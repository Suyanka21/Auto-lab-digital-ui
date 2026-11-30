"""Build labelled review sheets without retouching; preserve native Cycles RGB."""
import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from PIL import Image,ImageDraw,ImageFont,ImageOps

D=Path(__file__).resolve().parent
PRIMARY=next((D.parents[1]/"AUTOLAB_INTERIOR_3D_REFERENCE_PACK/05_DASHBOARD_AND_CONSOLE/PRIMARY").glob("*.jpg"))
VIEWS=("primary wheel wheel-side wheel-oblique wheel-centre spoke stack duct controls junction brow "
       "side-pocket rear-outlet clay context driver before-primary before-wheel before-junction before-stack before-brow").split()
SHEETS={
    "primary":("Cockpit  /  reference alignment",[(PRIMARY,"Approved bespoke design"),("primary","R7-B   /   neutral construction")]),
    "before-after":("Coordinated cockpit  /  matched cameras",[("before-primary","R7-A   /   approved overall form"),("primary","R7-B   /   detailed assembly"),
                  ("before-junction","R7-A   /   crossing deck and rails"),("junction","R7-B   /   separated structural returns")]),
    "brow-and-stack":("Driver brow and centre stack  /  matched cameras",[("before-brow","R7-A   /   hood and instrument well"),("brow","R7-B   /   swept visor and instrument carrier"),
                  ("before-stack","R7-A   /   control envelopes"),("stack","R7-B   /   formed fascia and recessed switch seats")]),
    "steering":("Three-spoke wheel  /  construction",[("before-wheel","R7-A   /   approved wheel form"),("wheel","R7-B   /   tapered shield and thumb bridges"),
                  ("wheel-side","R7-B   /   shroud and hub in profile"),("wheel-oblique","R7-B   /   three-quarter")]),
    "controls":("Controls and registers  /  neutral close-ups",[("wheel-centre","Centre pad and lower saddle"),("spoke","Thumb pod, switch basket and rim transition"),
                  ("duct","Passenger outlet and directional cascade"),("controls","Selector, controller, paired wells and mode crown")]),
    "tunnel":("Tunnel  /  assembly and cavities",[("junction","Rail parting line and stack landing"),("side-pocket","Drawn side pocket and lid split"),
                  ("controls","Welded deck and gathered selector boot"),("rear-outlet","Rear throat and divided register")]),
    "context":("Cabin  /  provisional datums",[("context","Frozen approved seating and door context"),("driver","Provisional driver-eye station"),
                  ("primary","Independently editable assembly"),("clay","Single material override")])}


def sheet(name,raw):
    title,cells=SHEETS[name];w,h=850,545
    out=Image.new("RGB",(w*2,104+((len(cells)+1)//2)*(h+47)+32),"#1b1c1e");p=ImageDraw.Draw(out)
    def label(x,y,text,size,fill="white"):
        p.text((x,y),text,font=ImageFont.truetype("DejaVuSans.ttf",size),fill=fill)
    label(20,12,"AUTOLAB   /   R7-B      •      OWNER REVIEW",18,"#cbcfd3");label(20,43,title,32)
    for i,(src,cap) in enumerate(cells):
        x=i%2*w;y=100+i//2*(h+47)
        with Image.open(src if isinstance(src,Path) else raw/(src+".png")) as im:
            v=ImageOps.contain(im.convert("RGB"),(w-12,h),Image.Resampling.LANCZOS)
            out.paste(v,(x+(w-v.width)//2,y+(h-v.height)//2))
        label(x+15,y+h+8,cap,20)
    label(16,out.height-23,"BLENDER CYCLES   /   Geometry inspection only. Image projections and installed fit are not calibrated.",14,"#b7bec3")
    return out


def verify(packet,raw=None):
    with ZipFile(packet) as z:
        members={f"views/{v}.webp" for v in VIEWS}|{f"sheets/{s}.jpg" for s in SHEETS}|{
            "INSPECTION.md","checks.json","audit.json","sources.json"}
        assert set(z.namelist())==members|{"SHA256SUMS"} and len(z.namelist())==len(members)+1
        hashes={name:sha for sha,name in (line.split("  ",1) for line in z.read("SHA256SUMS").decode().splitlines())}
        assert set(hashes)==members and all(sha256(z.read(n)).hexdigest()==v for n,v in hashes.items())
        for v in VIEWS:
            im=Image.open(BytesIO(z.read(f"views/{v}.webp"))).convert("RGB")
            assert im.size==((900,900) if v.removeprefix("before-").startswith("wheel") or v=="spoke" else (1280,820))
            if raw:
                with Image.open(raw/(v+".png")) as src:assert src.convert("RGB").tobytes()==im.tobytes(),v
        ids=json.loads(z.read("sources.json"))
        for rev in ("R7-A","R7-B"):
            assert ids[rev]==sha256((D.parent/rev/f"{rev}-cockpit.blend").read_bytes()).hexdigest()
        assert json.loads(z.read("audit.json"))["passed"]
        assert z.read("checks.json")== (D/"checks.json").read_bytes()
    print(f"Verified {len(VIEWS)} native views, {len(SHEETS)} sheets, reports and source identities"+
          ("; every decoded RGB pixel matches." if raw else "."))


def build(raw,audit,dest):
    files={}
    for v in VIEWS:
        with Image.open(raw/(v+".png")) as im:
            b=BytesIO();im.convert("RGB").save(b,"WEBP",lossless=True,method=4);files[f"views/{v}.webp"]=b.getvalue()
    for s in SHEETS:
        b=BytesIO();sheet(s,raw).save(b,"JPEG",quality=94);files[f"sheets/{s}.jpg"]=b.getvalue()
    files["checks.json"]=(D/"checks.json").read_bytes();files["INSPECTION.md"]=(D/"INSPECTION.md").read_bytes()
    data=json.loads(audit.read_bytes());data["source"]="R7-B-cockpit.blend"
    files["audit.json"]=json.dumps(data,indent=2).encode()
    files["sources.json"]=json.dumps({rev:sha256((D.parent/rev/f"{rev}-cockpit.blend").read_bytes()).hexdigest()
        for rev in ("R7-A","R7-B")},indent=2).encode()
    files["SHA256SUMS"]="".join(f"{sha256(v).hexdigest()}  {n}\n" for n,v in sorted(files.items())).encode()
    with ZipFile(dest,"x") as z:
        for n,v in sorted(files.items()):z.writestr(ZipInfo(n),v,compress_type=ZIP_DEFLATED)
    verify(dest,raw)


if __name__=="__main__":
    p=argparse.ArgumentParser();s=p.add_subparsers(dest="mode",required=True)
    a=s.add_parser("sheet");a.add_argument("name",choices=SHEETS);a.add_argument("raw",type=Path);a.add_argument("out",type=Path)
    a=s.add_parser("build");a.add_argument("raw",type=Path);a.add_argument("audit",type=Path);a.add_argument("out",type=Path)
    a=s.add_parser("verify");a.add_argument("packet",type=Path);a.add_argument("--raw",type=Path)
    a=p.parse_args()
    if a.mode=="sheet":sheet(a.name,a.raw).save(a.out,quality=94)
    elif a.mode=="build":build(a.raw,a.audit,a.out)
    else:verify(a.packet,a.raw)
