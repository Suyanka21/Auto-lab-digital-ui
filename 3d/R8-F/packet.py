"""Build R8-F-review.zip (fixed timestamps, MANIFEST.sha256) from the checkpoint documents, checks, sheets and Cycles renders, then verify it.
Usage: python3 packet.py [--verify-only]"""
import sys,zipfile,hashlib,io
from pathlib import Path
from PIL import Image
D=Path(__file__).resolve().parent;Z=D/"R8-F-review.zip"
FILES=["INSPECTION.md","README.md","REFERENCE.md","MATERIALS.md","MODIFICATIONS.md","checks.json","change_masks.json","contacts.json","datums.json","audit.json","audit_rebuild.json","coupons/coupons.json"]+sorted(str(p.relative_to(D)) for p in (D/"probes").glob("*.json"))
FILES+=sorted(str(p.relative_to(D)) for p in (D/"sheets").glob("*.jpg"))
FILES+=sorted(str(p.relative_to(D)) for d in ("renders","renders/change_mask","coupons") for p in (D/d).glob("*.png"))
def h(b):return hashlib.sha256(b).hexdigest()
if "--verify-only" not in sys.argv:
    man="".join(f"{h((D/f).read_bytes())}  {f}\n" for f in FILES)
    with zipfile.ZipFile(Z,"w",zipfile.ZIP_DEFLATED) as z:
        for name,data in [("MANIFEST.sha256",man.encode())]+[(f,(D/f).read_bytes()) for f in FILES]:
            i=zipfile.ZipInfo(name,(2026,12,15,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED;z.writestr(i,data)
with zipfile.ZipFile(Z) as z:
    man=z.read("MANIFEST.sha256").decode().splitlines();bad=[];px=0
    for line in man:
        s,f=line.split("  ",1);b=z.read(f)
        if h(b)!=s:bad.append(f)
        if f.endswith(".png") and (D/f).exists():
            if Image.open(io.BytesIO(b)).convert("RGBA").tobytes()!=Image.open(D/f).convert("RGBA").tobytes():bad.append("pixels:"+f)
            px+=1
print("PACKET", "OK" if not bad else "FAILED", len(man),"entries",px,"PNGs pixel-compared",bad, h(Z.read_bytes()))
