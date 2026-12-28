"""Check the R10 evidence and build the review ZIP, or check it with --verify-only."""
import json, sys
from hashlib import sha256
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo
from PIL import Image
from sheets import SHEETS, REF

D = Path(__file__).resolve().parent
ROOT = D.parents[1]
ZIP = D/"R10-review.zip"
BLENDS = ["R10-assembly.blend","R10-shell.blend","R10-front-seats.blend"]
TAGS = sorted({t for _,rows in SHEETS.values() for row in rows for t,_ in row if t not in REF})
sha = lambda p: sha256(p.read_bytes()).hexdigest()


def check():
    a,b,c,inv = [json.loads((D/n).read_text()) for n in ("audit.json","audit_rebuild.json","clearance.json","inventory.json")]
    assert a==b
    for v in inv.values(): assert sha(ROOT/v["file"])==v["sha256"],v["file"]
    assert not any(c[k] for k in ("shellVersusApproved","closureVersusShell","approvedVersusApproved","duplicates"))
    assert len(c["swing"])==4 and not any(f for d in c["swing"].values() for f in d.values())
    leaks = json.loads((D/"leaks.json").read_text())
    assert sum(v["openCount"] for v in leaks.values())<=7
    for t in TAGS:
        with Image.open(D/"renders"/(t+".png")) as im:
            im.load(); assert min(im.size)>=860
        assert (D/"renders"/(t+".json")).exists()
    assert {p.stem for p in (D/"renders").glob("*.png")}==set(TAGS)


def files():
    top = [p for p in D.iterdir() if p.is_file() and p.suffix in (".py",".md",".json",".sh")]
    return sorted(top+[p for s in ("renders","sheets") for p in (D/s).iterdir()])


if __name__=="__main__":
    check()
    if "--verify-only" not in sys.argv:
        with ZipFile(ZIP,"w",ZIP_DEFLATED) as z:
            for p in files():
                z.writestr(ZipInfo(str(p.relative_to(D)),(2026,12,28,0,0,0)),p.read_bytes(),ZIP_DEFLATED)
        (D/"SHA256SUMS").write_text("".join(f"{sha(D/n)}  3d/R10/{n}\n" for n in [*BLENDS,ZIP.name]))
    with ZipFile(ZIP) as z:
        assert z.testzip() is None and sorted(z.namelist())==sorted(str(p.relative_to(D)) for p in files())
        for n in z.namelist(): assert z.read(n)==(D/n).read_bytes(),n
        print("PASS",len(z.namelist()),"files,",len(TAGS),"renders")
