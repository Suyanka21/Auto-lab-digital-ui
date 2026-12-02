"""Review sheets are labelled/resampled; native Cycles images are lossless RGB."""
import argparse
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import json
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
from PIL import Image, ImageDraw, ImageFont, ImageOps

D=Path(__file__).resolve().parent
B=D.parent/"R7-B"
PRIMARY=(D.parents[1]/"AUTOLAB_INTERIOR_3D_REFERENCE_PACK/05_DASHBOARD_AND_CONSOLE/PRIMARY"
         /"AUTOLAB_SUV_DASHBOARD_CONSOLE_PRIMARY_01.jpg")
BEFORE=("primary","clay","wheel-centre","junction")
AFTER=("primary driver wheel-oblique wheel-centre cluster stack controls armrest rear-outlet veneer "
       "context clay fair-wheel-centre fair-junction lab").split()
NAMES=AFTER+["b-"+n for n in BEFORE]
SHEETS={
    "primary":("Dashboard and console",[(PRIMARY,"Design authority  /  Nano Banana primary"),("primary","R7-C  /  editable finishes")]),
    "assembly":("Same camera, same studio",[("b-primary","R7-B  /  construction clay"),("primary","R7-C  /  premium materials"),
          ("b-clay","R7-B  /  single-material override"),("clay","R7-C  /  single-material override")]),
    "corrections":("Surface corrections before finishes",[("b-wheel-centre","R7-B  /  dimple at airbag centre"),("fair-wheel-centre","R7-C  /  quad crown, same clay"),
          ("b-junction","R7-B  /  angular reflection below storage"),("fair-junction","R7-C  /  faired deck, parting line retained")]),
    "cockpit":("Driver controls and trim",[("wheel-oblique","Three-spoke wheel and rear housing"),("wheel-centre","Rim wrap, airbag and thumb controls"),
          ("cluster","Instrument brow and powered-off display"),("stack","Vents, satin surrounds and switch seats")]),
    "console":("Grain, stitching and recessed hardware",[("veneer","Cross-car walnut and outboard register"),("controls","Longitudinal walnut, selector and cup wells"),
          ("armrest","Separate split lids and tonal thread"),("rear-outlet","Rear outlet, moulding and lower lid edges")]),
    "cabin":("Approved seating in provisional coordinates",[("context","R5-D front pair and R6-B-refined bench"),("driver","Fixed driver-eye inspection camera")])}
DOCS=("INSPECTION.md","MATERIALS.md","checks.json","audit.json")


def digest(data): return sha256(data).hexdigest()


def baseline(out):
    path=B/"R7-B-review.zip"
    assert digest(path.read_bytes())=="a3707c423cb7600c1f5953f2582d3f4aad6d5cc1e24e1f8327ea40a8e9f7edd4"
    with ZipFile(path) as z:
        for n in BEFORE:
            dest=out/("b-"+n+".png")
            if dest.exists():raise FileExistsError(dest)
            Image.open(BytesIO(z.read("views/"+n+".webp"))).convert("RGB").save(dest)


def sheet(name,raw):
    title,cells=SHEETS[name]; w,h=840,532
    out=Image.new("RGB",(2*w,97+((len(cells)+1)//2)*(h+45)+32),"#1c2022")
    draw=ImageDraw.Draw(out)
    def text(x,y,s,size,fill):
        draw.text((x,y),s,fill=fill,font=ImageFont.truetype("DejaVuSans.ttf",size))
    text(18,12,"AUTOLAB   /   R7-C      •      OWNER REVIEW",18,"#d4b899")
    text(18,40,title,32,"white")
    for i,(src,cap) in enumerate(cells):
        x=(i%2)*w; y=95+(i//2)*(h+45)
        with Image.open(src if isinstance(src,Path) else raw/(src+".png")) as im:
            v=ImageOps.contain(im.convert("RGB"),(w-12,h),Image.Resampling.LANCZOS)
            out.paste(v,(x+(w-v.width)//2,y+(h-v.height)//2))
        text(x+14,y+h+7,cap,19,"white")
    text(15,out.height-25,"Offline master inspection   /   Uncalibrated design reference; no installed-fit or runtime claim.",14,"#b8bec1")
    return out


def identities():
    return {n:digest(p.read_bytes()) for n,p in {
        "R7-B":B/"R7-B-cockpit.blend","R7-C":D/"R7-C-cockpit.blend",
        "R4":D.parent/"workspace/working_models/R4-front-door-refined.blend",
        "R5-D":D.parent/"R5-D/R5-D-front-seat-pair.blend",
        "R6-B-refined":D.parent/"R6-B-refined/R6-B-refined-rear-bench.blend",
        "R5-C-refined":D.parent/"R5-C-refined/R5-front-seat-refined.blend","primary":PRIMARY}.items()}


def verify(path,raw):
    with ZipFile(path) as z:
        expected={"views/"+n+".webp" for n in NAMES}|{"sheets/"+s+".jpg" for s in SHEETS}|set(DOCS)|{"sources.json"}
        manifest=dict(line.split("  ",1)[::-1] for line in z.read("SHA256SUMS").decode().splitlines())
        assert set(manifest)==expected and len(z.namelist())==len(expected)+1
        assert all(digest(z.read(n))==v for n,v in manifest.items())
        assert json.loads(z.read("sources.json"))==identities()
        assert all(z.read(n)==(D/n).read_bytes() for n in DOCS)
        assert json.loads(z.read("audit.json"))["passed"]
        for n in NAMES:
            rgb=Image.open(BytesIO(z.read("views/"+n+".webp"))).convert("RGB")
            assert rgb.size==((900,900) if "wheel" in n else (920,480) if n=="lab" else (1280,820))
            if raw:
                with Image.open(raw/(n+".png")) as src: assert src.convert("RGB").tobytes()==rgb.tobytes(),n
    print(f"Verified {len(NAMES)} views, {len(SHEETS)} sheets, documents and source hashes"+
          ("; every decoded RGB pixel matches." if raw else "."))


def build(raw,dest):
    files={n:(D/n).read_bytes() for n in DOCS}
    files["sources.json"]=json.dumps(identities(),sort_keys=True,indent=2).encode()
    for n in NAMES:
        b=BytesIO()
        with Image.open(raw/(n+".png")) as im: im.convert("RGB").save(b,"WEBP",lossless=True,method=4)
        files["views/"+n+".webp"]=b.getvalue()
    for n in SHEETS:
        b=BytesIO(); sheet(n,raw).save(b,"JPEG",quality=94); files["sheets/"+n+".jpg"]=b.getvalue()
    files["SHA256SUMS"]="".join(f"{digest(v)}  {n}\n" for n,v in sorted(files.items())).encode()
    with ZipFile(dest,"x") as z:
        for n,v in sorted(files.items()): z.writestr(ZipInfo(n),v,compress_type=ZIP_DEFLATED)
    verify(dest,raw)


if __name__=="__main__":
    p=argparse.ArgumentParser(); subs=p.add_subparsers(dest="mode",required=True)
    b=subs.add_parser("baseline"); b.add_argument("raw",type=Path)
    b=subs.add_parser("sheet"); b.add_argument("name",choices=SHEETS); b.add_argument("raw",type=Path); b.add_argument("dest",type=Path)
    b=subs.add_parser("build"); b.add_argument("raw",type=Path); b.add_argument("dest",type=Path)
    b=subs.add_parser("verify"); b.add_argument("dest",type=Path); b.add_argument("--raw",type=Path)
    a=p.parse_args()
    if a.mode=="baseline":baseline(a.raw)
    elif a.mode=="sheet":sheet(a.name,a.raw).save(a.dest,quality=94)
    elif a.mode=="build":build(a.raw,a.dest)
    else:verify(a.dest,a.raw)
