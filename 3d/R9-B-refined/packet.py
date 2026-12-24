"""Validate the R9-B-refined evidence, build the review ZIP, or verify it with --verify-only."""
import importlib.util
from io import BytesIO
import json
from pathlib import Path
import sys
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

import numpy as np
from PIL import Image

D = Path(__file__).resolve().parent
OLD = D.parent/"R9-B"
spec = importlib.util.spec_from_file_location("r9b_packet",OLD/"packet.py")
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
digest,pixels,read = base.digest,base.pixels,base.read

R = base.R = D/"renders"
FILE,ZIP = D/"R9-B-refined-headliner.blend", D/"R9-B-refined-review.zip"
GUIDE = next((D.parents[1]/"AUTOLAB_INTERIOR_3D_REFERENCE_PACK/07_STARLIGHT_HEADLINER/PRIMARY").glob("*.jpg"))
TAGS = ([f"{v}-day-off" for v in "exterior opening reveal pod visor handle primary driver passenger rear assembly aft".split()] +
        [f"{v}-night-medium" for v in "plan driver passenger rear assembly aft".split()] +
        [f"{v}-night-{k}" for v in ("field","primary") for k in base.LEVELS] + ["field-raw-medium"])
CLAY = ["plan-clay","opening-clay"]
SHEETS = "primary levels glass sightlines details cabin clay".split()
# Regions in a 1568 x 875 frame. Medians reduce the influence of star pixels.
ZONES = {"linerAboveGlass":(640,360,960,440),"rearField":(600,300,1100,345),
         "frontRail":(610,522,730,540),"glass":(640,460,940,500),"headrest":(500,640,570,720)}


def framed(path):
    with Image.open(path) as im:
        return np.asarray(im.convert("RGB").resize((1720,960),Image.Resampling.LANCZOS)).astype(float)


def against_primary():
    marks = np.array(read(D.parent/"R9-A/landmarks.json"))*1720/2752
    rows = {}
    for name,path in {"PRIMARY":GUIDE,"R9-B medium":OLD/"renders/primary-night-medium.png",
                      **{"refined "+k:R/f"primary-night-{k}.png" for k in base.LEVELS}}.items():
        a = framed(path)
        k = 1720/1568
        zones = {n:[round(float(v),1) for v in np.median(a[int(y*k):int(Y*k),int(x*k):int(X*k)].reshape(-1,3),axis=0)]
                 for n,(x,y,X,Y) in ZONES.items()}
        peaks,sizes = [],[]
        for x,y in marks.astype(int):
            if y<9:
                continue
            g = a[y-5:y+6,x-5:x+6].mean(axis=2)
            peaks.append(g.max())
            floor = np.median(g)
            sizes.append((g>floor+(230-floor)/2).sum())
        rows[name] = dict(medianRGB=zones,tracedPoints=len(peaks),medianPeak=round(float(np.median(peaks)),1),
                          nearWhiteShare=round(float((np.array(peaks)>245).mean()),3),
                          medianBrightPixels=float(np.median(sizes)))
    return rows


def reflection():
    # Patch on the rectangle in R9-B's seal view; the control patch is on the trim beside it.
    out = {}
    for name,root in (("R9-B",OLD/"renders"),("refined",R)):
        a = pixels(root/"reveal-day-off.png")
        out[name] = {k:[round(float(v),1) for v in a[y:Y,x:X].mean(axis=(0,1))]
                     for k,(x,y,X,Y) in {"rectangle":(240,40,400,120),"trim":(940,10,1000,40)}.items()}
    return out


def check(files):
    for ledger in [D/"inputs.sha256"]+[D.parent/s/"inputs.sha256" for s in ("R9-B","R9-A-refined","R9-A")]:
        for line in ledger.read_text().splitlines():
            key,path = line.split("  ")
            assert digest(D.parents[1]/path)==key,path
    audit,old = read(D/"audit.json"),read(OLD/"audit.json")
    assert audit==read(D/"audit_rebuild.json") and audit["passed"]
    centres = audit["fibres"]["centresMmTraceFirst"]
    assert centres==old["fibres"]["centresMmTraceFirst"] and len(centres)==321
    report = dict(masterSha256=digest(FILE),auditSha256=digest(D/"audit.json"),ownerReview="pending",
                  brightness=base.light_test(),planNightMedium=base.tip_visibility(centres),
                  againstPrimary=against_primary(),reflection=reflection(),clayMeanAbsoluteRGBDifference={},renders={})
    for name,path in files.items():
        if path.suffix!=".png":
            continue
        with Image.open(path) as im:
            source = "R9-B-headliner.blend" if "/before/" in name else FILE.name
            assert Path(im.info["File"]).name==source and im.info["cycles.ViewLayer.samples"]=="24",name
            report["renders"][name] = dict(size=im.size,renderTime=im.info["RenderTime"],source=source,sha256=digest(path))
    for tag in TAGS:
        row,(view,rig,level) = read(R/(tag+".json")),tag.split("-")
        assert abs(row["strength"]-base.LEVELS[level])<1e-6 and row["glow"]==(rig=="night")
        assert abs(row["exposure"]-(-1.13 if rig=="day" else 2.48))<1e-6
        twin = OLD/"renders"/(tag+".json")
        if twin.exists():
            assert row==read(twin),tag
    for tag in CLAY:
        report["clayMeanAbsoluteRGBDifference"][tag] = round(float(np.abs(
            pixels(OLD/"renders"/(tag+".png"))-pixels(R/(tag+".png"))).mean()),6)
    assert max(report["clayMeanAbsoluteRGBDifference"].values())<1
    return (json.dumps(report,indent=2)+"\n").encode()


def main():
    verify = sys.argv[1:]==["--verify-only"]
    names = [FILE.name,"README.md","INSPECTION.md","ASSESSMENT.md","refine.py","verify.py","shots.py","render.sh",
             "sheets.py","packet.py","inputs.sha256","audit.json","audit_rebuild.json","checks.json"]
    names += [f"sheets/{s}.jpg" for s in SHEETS]+[f"renders/{t}.{e}" for t in TAGS for e in ("png","json")]
    names += [f"renders/{t}.png" for t in CLAY]+[f"renders/before/exterior-day-off.{e}" for e in ("png","json")]
    files = {n:D/n for n in names}
    checks = check(files)
    if not verify:
        (D/"checks.json").write_bytes(checks)
    assert (D/"checks.json").read_bytes()==checks
    manifest = "".join(f"{digest(p)}  {n}\n" for n,p in files.items()).encode()
    if not verify:
        with ZipFile(ZIP,"x") as z:
            for name in ["MANIFEST.sha256",*files]:
                z.writestr(ZipInfo(name,(2026,12,24,0,0,0)),manifest if name=="MANIFEST.sha256" else files[name].read_bytes(),
                           compress_type=ZIP_DEFLATED)
    with ZipFile(ZIP) as z:
        assert z.namelist()==["MANIFEST.sha256",*files] and z.read("MANIFEST.sha256")==manifest
        for name,path in files.items():
            assert z.read(name)==path.read_bytes(),name
            if path.suffix==".png":
                assert np.array_equal(pixels(BytesIO(z.read(name))),pixels(path))
    sums = "".join(f"{digest(p)}  3d/{D.name}/{p.name}\n" for p in (FILE,ZIP))
    if not verify:
        (D/"SHA256SUMS").write_text(sums)
    assert (D/"SHA256SUMS").read_text()==sums
    print(f"PASS: {len(files)} files, {sum(p.suffix=='.png' for p in files.values())} PNGs\n{sums}")


if __name__=="__main__":
    main()
