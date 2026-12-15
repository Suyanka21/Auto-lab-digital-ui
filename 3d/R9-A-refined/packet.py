"""Build once; verify the same files, metadata, context and pixels after retrieval."""
import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
from PIL import Image

D = Path(__file__).resolve().parent
BASE = D.parent/"R9-A"
MASTER = "R9-A-refined-headliner.blend"
ZIP = D/"R9-A-refined-review.zip"
SOLO = "pivot pocket-points plan-clay plan-points quarter-clay opening-clay".split()
CABIN = "primary-points driver-points passenger-points rear-points assembly cutdriver".split()
LOWER = "lower/primary-points"
SHEETS = "grips moonroof plan clay fibres sightlines assembly".split()


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def check(files):
    for p in (D/"inputs.sha256", BASE/"inputs.sha256"):
        for line in p.read_text().splitlines():
            key, name = line.split("  ")
            assert digest(D.parents[1]/name) == key, name
    audit = json.loads((D/"audit.json").read_text())
    assert audit["passed"] and audit == json.loads((D/"audit_rebuild.json").read_text())
    assert audit["delta"]["unchanged"] == 80
    assert len(audit["fibres"]["centresMmTraceFirst"]) == 321
    assert audit["fibres"]["testStrengths"] == [2,4,0]
    report = dict(masterSha256=digest(D/MASTER), auditSha256=digest(D/"audit.json"),
                  renders={}, ownerReview="pending")
    for name,path in files.items():
        if path.suffix != ".png":
            continue
        with Image.open(path) as im:
            source = "R9-A-headliner.blend" if name.startswith("renders/before/") else MASTER
            assert Path(im.info["File"]).name == source, name
            assert im.info["cycles.ViewLayer.samples"] == "24",name
            assert im.format=="PNG" and min(im.size)>=850
            lo,hi = im.convert("L").getextrema()
            assert hi-lo>20
            report["renders"][name] = dict(size=im.size,samples=24,renderTime=im.info["RenderTime"],
                                            source=source,sha256=digest(path))
    for tag in SOLO+CABIN:
        a,b = [report["renders"]["renders/"+prefix+tag+".png"] for prefix in ("before/","")]
        assert a["size"]==b["size"]
    for tag in CABIN+[LOWER]:
        name = Path(tag).name+".json"
        context = json.loads((D/"renders"/(tag+".json")).read_text())
        assert context == json.loads((BASE/"renders"/name).read_text())
        assert set(context)=={"pair","bench","cockpit","frontF","frontE","rearC","rearD"}
        assert context["frontF"]["source"]=="R8-F-passenger-front-door.blend"
        hidden = {k for k,v in context.items() if v["hidden"]}
        expected = {"primary-points":{"bench"},"cutdriver":{"frontE","rearD"}}
        assert hidden == expected.get(Path(tag).name,set())
        assert all(v["verticalSeparationMm"]>0 for v in context.values())
    assert len(report["renders"]) == 25
    return (json.dumps(report,indent=2)+"\n").encode()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify-only", action="store_true")
    verify = parser.parse_args().verify_only
    names = [MASTER, "README.md","INSPECTION.md","CHANGES.md","derive.py","projection.py",
             "views.py","render.sh","verify.py","sheets.py","packet.py","inputs.sha256",
             "projection.json","audit.json","audit_rebuild.json","checks.json"]
    names += [f"sheets/{name}.jpg" for name in SHEETS]
    names += [f"renders/{tag}.png" for tag in SOLO+CABIN+[LOWER]]
    names += [f"renders/{tag}.json" for tag in CABIN+[LOWER]]
    files = {name:D/name for name in names}
    for tag in SOLO+CABIN:
        path = f"renders/before/{tag}.png"
        files[path] = D/path if tag in ("pivot","pocket-points") else BASE/"renders"/(tag+".png")
    checks = check(files)
    if not verify:
        (D/"checks.json").write_bytes(checks)
    assert (D/"checks.json").read_bytes() == checks
    manifest = "".join(f"{digest(path)}  {name}\n" for name,path in files.items()).encode()
    if not verify:
        with ZipFile(ZIP,"x") as z:
            for name in ["MANIFEST.sha256",*files]:
                data = manifest if name == "MANIFEST.sha256" else files[name].read_bytes()
                z.writestr(ZipInfo(name,(2026,12,15,0,0,0)),data,compress_type=ZIP_DEFLATED)
    with ZipFile(ZIP) as z:
        assert z.namelist() == ["MANIFEST.sha256",*files]
        assert z.read("MANIFEST.sha256") == manifest
        for name,path in files.items():
            data = z.read(name)
            assert data==path.read_bytes(),name
            if path.suffix==".png":
                with Image.open(BytesIO(data)) as a, Image.open(path) as b:
                    assert a.size==b.size and a.convert("RGBA").tobytes()==b.convert("RGBA").tobytes()
    sums = "".join(f"{digest(p)}  3d/{D.name}/{p.name}\n" for p in (D/MASTER,ZIP))
    if not verify:
        (D/"SHA256SUMS").write_text(sums)
    assert (D/"SHA256SUMS").read_text()==sums
    print(f"PASS: {len(files)} files; 25 PNGs pixel-compared\n{sums}")


if __name__=="__main__":
    main()
