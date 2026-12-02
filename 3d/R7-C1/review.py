"""Bundle native RGB output, fixed crops, matched sheets and audit records."""
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED, ZipInfo
import argparse
import json
from PIL import Image, ImageDraw, ImageFont, ImageOps

D=Path(__file__).resolve().parent
C=D.parent/"R7-C"
BASE=C/"R7-C-review.zip"
BASE_ID="25b65547c45c332364afbb7987d3f5caf6c3a7a9e9e05a8755f1df88ed8e2d23"
VIEWS="controls primary driver wheel-centre clay context".split()
STUDIES=["plain","junction"]
PADS=["shelf","rails-lids","r5c-surround","r5d-surround"]
NAMES=[f"{prefix}/{v}" for prefix in ("before","final") for v in VIEWS]+[
    f"{stage}-{kind}/{v}" for stage in ("before","after") for kind,names in (("study",STUDIES),("coupons",PADS)) for v in names]
DOCS=["INSPECTION.md","checks.json","audit.json"]
CROP=(160,435,640,747)


def pair(name,kind="",crop=None):
    return [(f"{a}/{name}",s,crop) for a,s in zip(
        ("before"+kind,"after"+kind if kind else "final"),("R7-C","R7-C1"))]


SHEETS={
    "walnut":("Console deck • between controller and lid",pair("controls",crop=CROP)+pair("plain","-study")),
    "cabin":("Cognac at cabin viewing distance",pair("context")+pair("driver")),
    "cockpit":("Finished cockpit and constant-grey architecture",pair("primary")+pair("clay")),
    "details":("Material continuity at the stack / wheel centre",pair("junction","-study")+pair("wheel-centre")),
    "console":("Console • native controls camera",pair("controls")),
    "leather":("One 96 mm pad • fixed studio and exposure",[
        ("before-coupons/r5c-surround","R5-C-refined / plain surround",None),
        ("before-coupons/r5d-surround","R5-D / plain surround",None),
        *[(f"{a}-coupons/{n}",f"{s} / {cap}",None) for n,cap in (("shelf","dashboard shelf"),("rails-lids","console rails and lids"))
          for a,s in (("before","R7-C"),("after","R7-C1"))]])}


def digest(b):return sha256(b).hexdigest()


def baseline(raw):
    assert digest(BASE.read_bytes())==BASE_ID
    folder=raw/"before";folder.mkdir(exist_ok=True)
    with ZipFile(BASE) as z:
        for n in VIEWS:
            dst=folder/(n+".png")
            if dst.exists():raise FileExistsError(dst)
            Image.open(BytesIO(z.read(f"views/{n}.webp"))).convert("RGB").save(dst)


def sheet(raw,name):
    title,cells=SHEETS[name]
    w,h=(580,328) if name=="leather" else (704,447)
    canvas=Image.new("RGB",(w*2,90+(h+40)*((len(cells)+1)//2)+30),"#1c2022")
    d=ImageDraw.Draw(canvas)
    def label(x,y,t,size,ink="white"):
        d.text((x,y),t,font=ImageFont.truetype("DejaVuSans.ttf",size),fill=ink)
    label(14,10,"AUTOLAB   /   R7-C1     •     OWNER REVIEW",16,"#ddc4a5")
    label(14,39,title,28)
    for i,(src,cap,box) in enumerate(cells):
        x=(i%2)*w;y=87+(i//2)*(h+40)
        with Image.open(raw/(src+".png")) as im:
            cell=ImageOps.contain((im.crop(box) if box else im).convert("RGB"),(w-10,h),Image.Resampling.LANCZOS)
            canvas.paste(cell,(x+(w-cell.width)//2,y+(h-cell.height)//2))
        suffix=(" / walnut" if i<2 else " / constant grey, no grain, bump or coat") if name=="walnut" else ""
        label(x+11,y+h+4,cap+suffix,17)
    label(14,canvas.height-26,"Offline CPU Cycles   /   Unretouched renders, resized for comparison. Lossless originals in packet.",14,"#c4c8c7")
    return canvas


def verify(dest,raw=None):
    with ZipFile(dest) as z:
        manifest=json.loads(z.read("manifest.json"))
        assert set(z.namelist())=={f"views/{n}.webp" for n in NAMES}|{f"sheets/{n}.jpg" for n in SHEETS}|set(DOCS)|{"manifest.json"}
        assert all(digest(z.read(n))==h for n,h in manifest["entries"].items())
        assert set(manifest["entries"])==set(z.namelist())-{"manifest.json"}
        assert digest((D/"R7-C1-cockpit.blend").read_bytes())==manifest["master"]
        assert digest(BASE.read_bytes())==manifest["beforePacket"]==BASE_ID
        for n in DOCS:assert z.read(n)==(D/n).read_bytes()
        for n in NAMES:
            with Image.open(BytesIO(z.read(f"views/{n}.webp"))) as im:
                rgb=im.convert("RGB")
                assert digest(rgb.tobytes())==manifest["rgb"][n]
                if raw:
                    with Image.open(raw/(n+".png")) as src:
                        assert src.size==im.size and src.convert("RGB").tobytes()==rgb.tobytes(),n
    print(f"Verified {len(NAMES)} native images, {len(SHEETS)} sheets, master and documents"+
          ("; all raw RGB pixels match." if raw else "."))


def build(raw,dest):
    files={n:(D/n).read_bytes() for n in DOCS}; hashes={}
    for n in NAMES:
        with Image.open(raw/(n+".png")) as im:
            rgb=im.convert("RGB"); hashes[n]=digest(rgb.tobytes())
            b=BytesIO();rgb.save(b,"WEBP",lossless=True,method=4);files[f"views/{n}.webp"]=b.getvalue()
    for n in SHEETS:
        b=BytesIO();sheet(raw,n).save(b,"JPEG",quality=94);files[f"sheets/{n}.jpg"]=b.getvalue()
    manifest={"entries":{n:digest(b) for n,b in files.items()},"rgb":hashes,
              "master":digest((D/"R7-C1-cockpit.blend").read_bytes()),"beforePacket":BASE_ID}
    files["manifest.json"]=json.dumps(manifest,indent=2,sort_keys=True).encode()
    with ZipFile(dest,"x") as z:
        for n,b in sorted(files.items()):z.writestr(ZipInfo(n),b,compress_type=ZIP_DEFLATED)
    verify(dest,raw)


if __name__=="__main__":
    p=argparse.ArgumentParser();s=p.add_subparsers(dest="mode",required=True)
    a=s.add_parser("baseline");a.add_argument("raw",type=Path)
    a=s.add_parser("sheet");a.add_argument("raw",type=Path);a.add_argument("name",choices=SHEETS);a.add_argument("out",type=Path)
    a=s.add_parser("build");a.add_argument("raw",type=Path);a.add_argument("dest",type=Path)
    a=s.add_parser("verify");a.add_argument("dest",type=Path);a.add_argument("--raw",type=Path)
    args=p.parse_args()
    if args.mode=="baseline":baseline(args.raw)
    elif args.mode=="sheet":sheet(args.raw,args.name).save(args.out,quality=94)
    elif args.mode=="build":build(args.raw,args.dest)
    else:verify(args.dest,args.raw)
