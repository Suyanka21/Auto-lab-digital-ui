"""Label (never repaint) Cycles images, archive native RGB pixels and verify them."""
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import argparse
import json
from zipfile import ZipFile, ZIP_DEFLATED
from PIL import Image,ImageDraw,ImageFont,ImageOps

D=Path(__file__).resolve().parent
PACK=D.parents[1]/"AUTOLAB_INTERIOR_3D_REFERENCE_PACK"
VIEWS="overview face side driver passenger rear-eye context dashboard wheel wheel-side wheel-back wheel-oblique console clay baseline".split()
PRIMARY=next((PACK/"05_DASHBOARD_AND_CONSOLE/PRIMARY").glob("*.jpg"))
REAR=next((PACK/"00_MASTER_CABIN/SECONDARY").glob("*.jpg"))
ALT=next((PACK/"05_DASHBOARD_AND_CONSOLE/ALTERNATES").glob("*.jpg"))
SHEETS={
    "primary":("Coordinated cockpit | shape review",[(PRIMARY,"Approved design • primary"),("overview","R7-A • elevated three-quarter")]),
    "cabin":("Rear-forward cabin | placement study",[(REAR,"Approved cabin • supporting view"),("rear-eye","R7-A • fixed rear-eye perspective")]),
    "change":("Matched three-quarter | identical single clay",[("baseline","Production Classic • decoded geometry"),("clay","R7-A • new source geometry")]),
    "eyes":("Front row | two provisional eye stations",[("driver","Driver eye • instrument sightline"),("passenger","Passenger eye • shelf and end vent")]),
    "assembly":("Assembly | silhouette and context",[("face","From the seats • orthographic"),("side","Passenger side • orthographic"),("context","Five seats + one provisional R4 door"),("overview","Coordinated assembly")]),
    "components":("Isolated forms | shared studio",[("dashboard","Dashboard"),("wheel","Wheel • face"),("console","Console • deck and rear interface"),(ALT,"Approved alternate • depth only")]),
    "steering":("Steering wheel | opening and column",[("wheel","Front"),("wheel-oblique","Three-quarter"),("wheel-side","Side"),("wheel-back","Rear")])}
REPORTS=("audit.json","checks.json","INSPECTION.md","REFERENCE.md")


def font(n):
    try:return ImageFont.truetype("DejaVuSans.ttf",n)
    except OSError:return ImageFont.load_default(size=n)


def sheet(name,raw):
    title,cells=SHEETS[name]
    cw,ch=910,550
    paper=Image.new("RGB",(cw*2,112+((len(cells)+1)//2)*(ch+57)+35),(26,29,32));draw=ImageDraw.Draw(paper)
    draw.text((24,14),"AUTOLAB     /     R7-A      ·      FORM CHECKPOINT",font=font(19),fill=(191,194,195))
    draw.text((24,48),title,font=font(36),fill="white")
    for i,(source,label) in enumerate(cells):
        with Image.open(source if isinstance(source,Path) else raw/(source+".png")) as im:
            picture=ImageOps.contain(im.convert("RGB"),(cw-20,ch),Image.Resampling.LANCZOS)
        x=(i%2)*cw;y=108+(i//2)*(ch+57)
        paper.paste(picture,(x+(cw-picture.width)//2,y+(ch-picture.height)//2))
        draw.text((x+20,y+ch+10),label,font=font(23),fill="white")
    draw.text((24,paper.height-30),"BLENDER CYCLES    /    Neutral form review. Reference projection and physical dimensions are not calibrated.",
              font=font(15),fill=(200,202,203))
    return paper


def verify(path,raw=None):
    expected={f"views/{v}.webp" for v in VIEWS}|{f"sheets/{s}.jpg" for s in SHEETS}|set(REPORTS)
    with ZipFile(path) as z:
        assert set(z.namelist())==expected|{"SHA256SUMS"} and len(z.namelist())==len(expected)+1
        manifest={name:digest for digest,name in (line.split("  ",1) for line in z.read("SHA256SUMS").decode().splitlines())}
        assert set(manifest)==expected
        for key,digest in manifest.items():assert sha256(z.read(key)).hexdigest()==digest,key
        for view in VIEWS:
            im=Image.open(BytesIO(z.read(f"views/{view}.webp"))).convert("RGB")
            assert im.size==((1000,1000) if view.startswith("wheel") else (1440,960))
            if raw:
                with Image.open(raw/(view+".png")) as src:
                    assert src.size==im.size and src.convert("RGB").tobytes()==im.tobytes(),view
        assert json.loads(z.read("audit.json"))["passed"]
    print(f"Verified packet layout, every SHA-256 and {len(VIEWS)} decoded views"+(" against source RGB pixels." if raw else "."))


def build(raw,audit,packet):
    files={}
    for v in VIEWS:
        with Image.open(raw/(v+".png")) as im:
            out=BytesIO();im.convert("RGB").save(out,"WEBP",lossless=True,method=4);files[f"views/{v}.webp"]=out.getvalue()
    for s in SHEETS:
        out=BytesIO();sheet(s,raw).save(out,"JPEG",quality=93);files[f"sheets/{s}.jpg"]=out.getvalue()
    for r in REPORTS:files[r]=(audit if r=="audit.json" else D/r).read_bytes()
    files["SHA256SUMS"]="".join(f"{sha256(data).hexdigest()}  {n}\n" for n,data in sorted(files.items())).encode()
    with ZipFile(packet,"x",compression=ZIP_DEFLATED) as z:
        for k,v in files.items():z.writestr(k,v)
    verify(packet,raw)


if __name__=="__main__":
    a=argparse.ArgumentParser();sp=a.add_subparsers(dest="mode",required=True)
    s=sp.add_parser("sheet");s.add_argument("name",choices=SHEETS);s.add_argument("raw",type=Path);s.add_argument("out",type=Path)
    b=sp.add_parser("build");b.add_argument("raw",type=Path);b.add_argument("audit",type=Path);b.add_argument("out",type=Path)
    v=sp.add_parser("verify");v.add_argument("packet",type=Path);v.add_argument("--raw",type=Path)
    args=a.parse_args()
    if args.mode=="sheet":sheet(args.name,args.raw).save(args.out,quality=93)
    elif args.mode=="verify":verify(args.packet,args.raw)
    else:build(args.raw,args.audit,args.out)
