"""Matched comparisons from published R6-B pixels and native refined Cycles PNGs."""
import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from statistics import median
import sys
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/"R6-B"))
import packet as old

BEFORE=D.parent/"R6-B/R6-B-review.zip"
BEFORE_SHA="ba6753f660d3040da945c027ecd7aab3a165cb43cbd3bc53915219743ff6728a"
SHEETS=("primary","bench","details","placement")


def dark_framing(front):
    # Same mid-armrest bands in both uncropped native front views. Count all
    # dark pixels, not the full span between the two stripes in the old view.
    w,h=front.size
    assert (w,h)==(1680,1152)
    pix=front.load()
    result={}
    for name,lo,hi in (("imageLeft",.385,.455),("imageRight",.545,.615)):
        counts=[]
        for y in range(int(.36*h),int(.58*h)):
            row=[sum(c*k for c,k in zip(pix[x,y],(.2126,.7152,.0722))) for x in range(int(lo*w),int(hi*w))]
            threshold=.5*median(row)
            counts.append(sum(v<threshold for v in row))
        result[name]=median(counts)
    return result


def sheet(name,raw):
    assert sha256(BEFORE.read_bytes()).hexdigest()==BEFORE_SHA
    with ZipFile(BEFORE) as baseline:
        def pair(view,left,right):
            return [(left,old.rgb(BytesIO(baseline.read(f"views/{view}.webp")))),
                    (right,old.rgb(raw/(view+".png")))]
        if name=="primary":
            cells=[("Approved primary   ·   Supplied oblique image",old.rgb(old.base.PRIMARY)),
                   ("R6-B-refined   ·   Straight-on orthographic elevation",old.rgb(raw/"front.png"))]
            title="Rear bench   /   Primary design and front elevation"
        elif name=="bench":
            cells=pair("front","R6-B   ·   Wide centre frame","Refined   ·   Single tapered join on each side")
            cells+=pair("three-quarter","R6-B   ·   Repeated front seams","Refined   ·   Continuous plain centre cushion")
            title="Bench composition   /   Matched cameras"
        elif name=="details":
            cells=pair("armrest","R6-B   ·   Raised strips along armrest","Refined   ·   Inner bolsters meet the tapered leaf")
            cells+=pair("backrest","R6-B   ·   Plain band below the inserts","Refined   ·   Pad ends and channels extend lower")
            title="Centre and outer upholstery   /   Matched close-ups"
        elif name=="placement":
            cells=pair("cabin","R6-B   ·   Provisional five-seat assembly","Refined   ·   Same front pair, cockpit and camera")
            title="Cabin context   /   Static pose, not installed fit"
        else:
            raise ValueError(name)
    return old.base.sheet(title,cells)


def build(raw,audit_path,out):
    files={}
    for view in old.VIEWS:
        image=old.rgb(raw/(view+".png"))
        assert image.size==((1232,1232) if view in ("armrest","backrest") else (1680,1152))
        files[f"views/{view}.webp"]=old.base.encode(image,"WEBP",lossless=True,method=4)
    for name in SHEETS:
        files[f"sheets/{name}.jpg"]=sheet(name,raw)
    audit=json.loads(audit_path.read_bytes())
    assert audit["passed"] and audit["collection"]=="R6_REAR_BENCH_MASTER"
    audit["source"]=Path(audit["source"]).name
    files["audit.json"]=(json.dumps(audit,indent=2)+"\n").encode()
    for name in ("checks.json","INSPECTION.md"):
        files[name]=(D/name).read_bytes()
    with ZipFile(BEFORE) as baseline:
        framing={"before":dark_framing(old.rgb(BytesIO(baseline.read("views/front.webp")))),
                 "after":dark_framing(old.rgb(raw/"front.png"))}
    files["dark-framing-pixels.json"]=(json.dumps(framing,indent=2)+"\n").encode()
    files["SHA256SUMS"]="".join(f"{sha256(data).hexdigest()}  {name}\n" for name,data in sorted(files.items())).encode()
    with ZipFile(out,"x") as archive:
        for name,data in sorted(files.items()):
            archive.writestr(ZipInfo(name,(2020,1,1,0,0,0)),data,compress_type=ZIP_DEFLATED)
    verify(out,raw)


def verify(path,raw=None):
    with ZipFile(path) as archive:
        entries=[s.split("  ",1) for s in archive.read("SHA256SUMS").decode().splitlines()]
        want={f"views/{v}.webp" for v in old.VIEWS}|{f"sheets/{n}.jpg" for n in SHEETS}|{
            "audit.json","checks.json","INSPECTION.md","dark-framing-pixels.json"}
        assert archive.testzip() is None and set(archive.namelist())==want|{"SHA256SUMS"}
        assert {name for _,name in entries}==want
        for digest,name in entries:
            assert sha256(archive.read(name)).hexdigest()==digest,name
        for name in ("checks.json","INSPECTION.md"):
            assert archive.read(name)==(D/name).read_bytes()
        with ZipFile(BEFORE) as baseline:
            measured=[dark_framing(old.rgb(BytesIO(z.read("views/front.webp")))) for z in (baseline,archive)]
        assert json.loads(archive.read("dark-framing-pixels.json"))==dict(zip(("before","after"),measured))
        if raw:
            for v in old.VIEWS:
                source=old.rgb(raw/(v+".png"))
                recovered=old.rgb(BytesIO(archive.read(f"views/{v}.webp")))
                assert source.size==recovered.size and source.tobytes()==recovered.tobytes(),v
    print("Verified packet members and manifest."+(" Six native RGB arrays match." if raw else ""))


if __name__=="__main__":
    p=argparse.ArgumentParser()
    sub=p.add_subparsers(dest="cmd",required=True)
    pack=sub.add_parser("build")
    for k in ("raw","audit","out"):
        pack.add_argument(k,type=Path)
    check=sub.add_parser("verify")
    check.add_argument("archive",type=Path)
    check.add_argument("--raw",type=Path)
    compare=sub.add_parser("sheet")
    compare.add_argument("name",choices=SHEETS)
    compare.add_argument("raw",type=Path)
    compare.add_argument("out",type=Path)
    a=p.parse_args()
    if a.cmd=="build":
        build(a.raw,a.audit,a.out)
    elif a.cmd=="verify":
        verify(a.archive,a.raw)
    else:
        with a.out.open("xb") as f:
            f.write(sheet(a.name,a.raw))
