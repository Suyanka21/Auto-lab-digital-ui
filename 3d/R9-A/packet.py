"""Package the R9-A checkpoint or compare the downloaded ZIP with its source files."""
import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from PIL import Image, ImageChops

D = Path(__file__).resolve().parent
ZIP = D / "R9-A-review.zip"
MASTER = "R9-A-headliner.blend"
SOLO = ("secondary-points plan-points plan-clay quarter-clay quarter opening-clay "
        "opening reveal console visor grip").split()
CABIN = ("assembly forward side cabin driver-points passenger-points rear-points "
         "primary primary-points cutdriver cutpassenger").split()
SHEETS = "assembly construction details layout markers occupants references".split()


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def check_evidence():
    audit = json.loads((D / "audit.json").read_text())
    assert audit["passed"] and audit == json.loads((D / "audit_rebuild.json").read_text())
    assert audit["fibres"]["testStrengths"] == [2, 4, 0]
    assert len(audit["fibres"]["centresMmTraceFirst"]) == 321
    report = {"masterSha256": digest(D / MASTER), "matchingAuditSha256": digest(D / "audit.json"),
              "renders": {}, "ownerReview": "pending"}
    for view in SOLO + CABIN:
        with Image.open(D / "renders" / (view + ".png")) as im:
            assert Path(im.info["File"]).name == MASTER
            assert im.info["cycles.ViewLayer.samples"] == "24"
            assert im.format == "PNG" and min(im.size) >= 850
            lo, hi = im.convert("L").getextrema()
            assert hi - lo > 20, view
            report["renders"][view] = dict(size=im.size, samples=24, renderTime=im.info["RenderTime"])
    assembly = json.loads((D / "renders/assembly.json").read_text())
    assert set(assembly) == {"bench", "cockpit", "pair", "frontE", "frontF", "rearC", "rearD"}
    assert assembly["frontF"]["source"] == "R8-F-passenger-front-door.blend"
    assert all(row["verticalSeparationMm"] > 0 and not row["hidden"] for row in assembly.values())
    for view in CABIN:
        hidden = {"cutdriver": {"frontE","rearD"}, "cutpassenger": {"frontF","rearC"}}.get(view, set())
        if view.startswith("primary"):
            hidden = {"bench"}
        for key in assembly:
            assembly[key]["hidden"] = key in hidden
        assert assembly == json.loads((D / "renders" / (view + ".json")).read_text()), view
    with Image.open(D / "renders/primary.png") as off, Image.open(D / "renders/primary-points.png") as on:
        gain = ImageChops.subtract(on.convert("L"), off.convert("L"))
        report["pixelsBrighterByOver80"] = sum(gain.histogram()[81:])
        assert report["pixelsBrighterByOver80"] > 100
    return (json.dumps(report, indent=2) + "\n").encode()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify-only", action="store_true")
    verify = parser.parse_args().verify_only
    checks = check_evidence()
    if not verify:
        (D / "checks.json").write_bytes(checks)
    assert (D / "checks.json").read_bytes() == checks
    files = [MASTER, "audit.py", "build.py", "review.py", "trace.py", "packet.py", "sheets.py",
             "render.sh", "inputs.sha256", "landmarks.json", "audit.json", "audit_rebuild.json",
             "checks.json", "README.md", "INSPECTION.md", "MATERIALS.md", "MODIFICATIONS.md", "REFERENCE.md"]
    files += [f"renders/{v}.png" for v in SOLO + CABIN]
    files += [f"renders/{v}.json" for v in CABIN]
    files += [f"sheets/{v}.jpg" for v in SHEETS]
    manifest = "".join(f"{digest(D / f)}  {f}\n" for f in files).encode()
    if not verify:
        with ZipFile(ZIP, "x") as z:
            for name in ["MANIFEST.sha256", *files]:
                data = manifest if name == "MANIFEST.sha256" else (D / name).read_bytes()
                info = ZipInfo(name, (2026, 12, 15, 0, 0, 0))
                z.writestr(info, data, compress_type=ZIP_DEFLATED)
    with ZipFile(ZIP) as z:
        assert z.namelist() == ["MANIFEST.sha256", *files]
        assert z.read("MANIFEST.sha256") == manifest
        pixels = 0
        for name in files:
            data = z.read(name)
            assert data == (D / name).read_bytes(), name
            if name.endswith(".png"):
                with Image.open(BytesIO(data)) as a, Image.open(D / name) as b:
                    assert a.size == b.size and a.convert("RGBA").tobytes() == b.convert("RGBA").tobytes()
                pixels += 1
    sums = "".join(f"{digest(p)}  3d/R9-A/{p.name}\n" for p in (D / MASTER, ZIP))
    if not verify:
        (D / "SHA256SUMS").write_text(sums)
    assert (D / "SHA256SUMS").read_text() == sums
    print(f"PASS: {len(files)} files, {pixels} PNGs pixel-compared\n{sums}")


if __name__ == "__main__":
    main()
