"""Check the R10-refined-2 evidence and build the review ZIP, or check it with --verify-only."""
import json, sys
from hashlib import sha256
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo
from PIL import Image
from sheets import OLD, REF, SHEETS

D = Path(__file__).resolve().parent
ROOT = D.parents[1]
ZIP = D/"R10-refined-2-review.zip"
BLENDS = ["R10-refined-2-assembly.blend","R10-refined-2-shell.blend","R10-refined-2-bench.blend"]
TAGS = sorted({t for _,rows in SHEETS.values() for row in rows for t,_ in row if t not in REF and t not in OLD})
sha = lambda p: sha256(p.read_bytes()).hexdigest()


def check():
    a,b,v,inv = [json.loads((D/n).read_text()) for n in ("audit.json","audit_rebuild.json","validation.json","../R10/inventory.json")]
    assert a==b
    for r in inv.values(): assert sha(ROOT/r["file"])==r["sha256"],r["file"]
    assert not any(v[k] for k in ("crossings","closureVersusOwnTrim","contained","coincidentDuplicates","unsupported"))
    assert len(v["swing"])==4 and all(d[0]>65 for r in v["swing"].values() for d in r.values())
    assert not any(v["bothOpen"].values()) and not any(r["count"] for r in v["seatTravel"].values())
    assert not any(m[k] for m in v["meshes"].values() if m["group"].startswith("Shell") or m["group"].endswith("closure") for k in ("zeroArea","overusedEdges","nonFinite","uvNonFinite","uvCollapsedFaces","emptySlots"))
    assert all(r["openCount"]==0 for n in ("leaks.json","leaks-dense.json") for r in json.loads((D/n).read_text()).values())
    for t in TAGS:
        with Image.open(D/"renders"/(t+".png")) as im:
            im.load(); assert min(im.size)>=860
        assert (D/"renders"/(t+".json")).exists()
    assert {q.stem for q in (D/"renders").glob("*.png")}==set(TAGS)


def files():
    top = [p for p in D.iterdir() if p.is_file() and p.suffix in (".py",".md",".json",".sh")]
    return sorted(top+[p for s in ("renders","sheets") for p in (D/s).iterdir()])


if __name__=="__main__":
    check()
    if "--verify-only" not in sys.argv:
        with ZipFile(ZIP,"w",ZIP_DEFLATED) as z:
            for p in files():
                z.writestr(ZipInfo(str(p.relative_to(D)),(2027,1,1,0,0,0)),p.read_bytes(),ZIP_DEFLATED)
        (D/"SHA256SUMS").write_text("".join(f"{sha(D/n)}  3d/R10-refined-2/{n}\n" for n in [*BLENDS,ZIP.name]))
    with ZipFile(ZIP) as z:
        assert z.testzip() is None and sorted(z.namelist())==sorted(str(p.relative_to(D)) for p in files())
        for n in z.namelist(): assert z.read(n)==(D/n).read_bytes(),n
        print("PASS",len(z.namelist()),"files,",len(TAGS),"renders")
