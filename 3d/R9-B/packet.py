"""Validate named Cycles records and verify the packet against checkout bytes."""
import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

import numpy as np
from PIL import Image

D = Path(__file__).resolve().parent
BASE = D.parent/"R9-A-refined"
R = D/"renders"
FILE = D/"R9-B-headliner.blend"
ZIP = D/"R9-B-review.zip"
CABIN = "primary rear driver passenger assembly cutdriver aft".split()
LEVELS = {"off":0, "low":.65, "medium":3, "high":10}
NORMAL = ([f"field-night-{level}" for level in LEVELS] +
          ["field-raw-medium","end-night-off","end-night-medium","quarter-night-medium"] +
          [f"{view}-day-off" for view in "pile end opening reveal pod visor handle".split()] +
          [f"{view}-{rig}" for rig in ("day-off","night-medium") for view in ["plan",*CABIN]])
CLAY = ["plan-clay","opening-clay"]
SHEETS = "roof canopy levels materials glass sightlines assembly clay".split()


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text())


def pixels(path):
    with Image.open(path) as im:
        return np.array(im.convert("RGB"),dtype=np.int16)


def light_test():
    # Exclude aperture, light reflections and frame edges. Compare the same tip pixels.
    def field(rig,level):
        return pixels(R/f"field-{rig}-{level}.png")[24:610,225:1135].mean(axis=2)

    baseline = field("night","off")
    mask = field("night","high")-baseline>110
    assert 500<mask.sum()<mask.size*.04
    means = [round(float(field("night",k)[mask].mean()),3) for k in LEVELS]
    assert all(a<b for a,b in zip(means,means[1:])),means
    raw = field("raw","medium")
    assert raw[mask].mean()>means[0]+30
    return dict(regionXYXY=[225,24,1135,610],pixels=int(mask.sum()),meanRGB=dict(zip(LEVELS,means)),
                mediumWithoutGlow=round(float(raw[mask].mean()),3))


def tip_visibility(centres):
    camera = read(R/"plan-night-medium.json")
    assert camera["lensOrNegativeOrtho"]<0 and camera["eye"][:2]==camera["target"][:2]
    image = pixels(R/"plan-night-medium.png").mean(axis=2)
    height,width = image.shape
    scale = max(width,height)/abs(camera["lensOrNegativeOrtho"])
    # Looking straight up, vehicle front at bottom: +X projects left and +Y up.
    offsets = np.array(centres)[:,:2]/1000-camera["eye"][:2]
    locations = np.floor([width/2,height/2]-offsets*scale).astype(int)
    peaks = []
    for x,y in locations:
        assert 1<=x<width-1 and 1<=y<height-1
        peaks.append(image[y-1:y+2,x-1:x+2].max())
    assert len(np.unique(locations,axis=0))==321 and min(peaks)>150
    return dict(distinctProjections=len(peaks),minimumPeakRGB3x3=round(float(min(peaks)),3))


def check(files):
    for ledger in (D/"inputs.sha256", BASE/"inputs.sha256", D.parent/"R9-A/inputs.sha256"):
        for line in ledger.read_text().splitlines():
            key,path = line.split("  ")
            assert digest(D.parents[1]/path)==key,path
    audit = read(D/"audit.json")
    assert audit["passed"] and audit==read(D/"audit_rebuild.json")
    assert audit["meshComponents"]==92 and len(audit["fibres"]["centresMmTraceFirst"])==321
    assert len(audit["illumination"]["tests"])==8
    report = dict(masterSha256=digest(FILE),auditSha256=digest(D/"audit.json"),
                  ownerReview="pending",brightness=light_test(),clayMeanAbsoluteRGBDifference={},renders={},
                  planNightMedium=tip_visibility(audit["fibres"]["centresMmTraceFirst"]))
    for name,path in files.items():
        if path.suffix!=".png":
            continue
        with Image.open(path) as im:
            source = "R9-A-refined-headliner.blend" if name.startswith("renders/approved/") or path.stem=="lab" else FILE.name
            assert Path(im.info["File"]).name==source, name
            assert im.info["cycles.ViewLayer.samples"]=="24",name
            assert im.format=="PNG" and min(im.size)>=(640 if path.stem=="lab" else 850)
            lo,hi = im.convert("L").getextrema()
            assert hi-lo>20,name
            report["renders"][name] = dict(size=im.size,samples=24,renderTime=im.info["RenderTime"],
                                            source=source,sha256=digest(path))
    cameras = {}
    ref = read(BASE/"renders/assembly.json")
    for v in ref.values():
        del v["verticalSeparationMm"]
    for tag in NORMAL:
        view,rig,level = tag.split("-")
        row = read(R/(tag+".json"))
        assert row["view"]==view and row["rig"]==rig and row["glow"]==(rig=="night")
        assert abs(row["strength"]-LEVELS[level])<1e-6
        assert abs(row["exposure"]-(-1.13 if rig=="day" else 2.48))<1e-6
        camera = [row[k] for k in ("eye","target","lensOrNegativeOrtho")]
        camera.append(report["renders"][f"renders/{tag}.png"]["size"])
        assert camera==cameras.setdefault(view,camera)
        if view in CABIN:
            for k,v in ref.items():
                v["hidden"] = k in {"primary":{"bench"},"cutdriver":{"frontE","rearD"}}.get(view,set())
            assert row["context"]==ref,tag
        else:
            assert row["context"] is None
    for tag in CLAY:
        a,b = [pixels(root/"renders"/(tag+".png")) for root in (BASE,D)]
        assert a.shape==b.shape
        error = float(np.abs(a-b).mean())
        assert error<1.,(tag,error)
        report["clayMeanAbsoluteRGBDifference"][tag] = round(error,6)
    assert len(report["renders"])==36
    return (json.dumps(report,indent=2)+"\n").encode()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify-only",action="store_true")
    verify = parser.parse_args().verify_only
    names = [FILE.name,"README.md","INSPECTION.md","FINISHES.md","finish.py","studio.py",
             "lab.py","views.py","validate.py","render.sh","sheets.py","packet.py",
             "audit.json","audit_rebuild.json","inputs.sha256","comparison.json","checks.json"]
    names += [f"sheets/{name}.jpg" for name in SHEETS]
    names += [f"renders/{tag}.png" for tag in ["lab",*NORMAL,*CLAY]]
    names += [f"renders/{tag}.json" for tag in NORMAL]
    files = {name:D/name for name in names}
    for tag in CLAY:
        files[f"renders/approved/{tag}.png"] = BASE/"renders"/(tag+".png")
    checks = check(files)
    if not verify:
        (D/"checks.json").write_bytes(checks)
    assert (D/"checks.json").read_bytes()==checks
    manifest = "".join(f"{digest(path)}  {name}\n" for name,path in files.items()).encode()
    if not verify:
        with ZipFile(ZIP,"x") as z:
            for name in ["MANIFEST.sha256",*files]:
                data = manifest if name=="MANIFEST.sha256" else files[name].read_bytes()
                z.writestr(ZipInfo(name,(2026,12,24,0,0,0)),data,compress_type=ZIP_DEFLATED)
    with ZipFile(ZIP) as z:
        assert z.namelist()==["MANIFEST.sha256",*files]
        assert z.read("MANIFEST.sha256")==manifest
        for name,path in files.items():
            data = z.read(name)
            assert data==path.read_bytes(),name
            if path.suffix==".png":
                assert np.array_equal(pixels(BytesIO(data)),pixels(path))
    sums = "".join(f"{digest(p)}  3d/{D.name}/{p.name}\n" for p in (FILE,ZIP))
    if not verify:
        (D/"SHA256SUMS").write_text(sums)
    assert (D/"SHA256SUMS").read_text()==sums
    print(f"PASS: {len(files)} files; 36 PNGs pixel-compared\n{sums}")


if __name__=="__main__":
    main()
