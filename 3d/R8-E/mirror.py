"""Render-level handedness check: each R8-E Cycles view (rig reflected by build.py) against the horizontally flipped R4 view
rendered by the same review.py (same samples, exposure and denoiser). Writes mirror.json and amplified (x4) difference images.
Residual differences are expected from Cycles' non-symmetric sampling noise and the procedural finishes (a different patch of the
same pattern); an inverted normal, reversed bevel or missing region would appear as a localized bright patch."""
import json
from pathlib import Path
import numpy as np
from PIL import Image
D=Path(__file__).resolve().parent;R=D/"renders";O=R/"mirror_diff";O.mkdir(exist_ok=True)
out={}
for p in sorted(R.glob("E_*.png")):
    q=R/("R4_"+p.name[2:]);v=p.stem[2:]
    a=np.asarray(Image.open(q).convert("RGB").transpose(Image.FLIP_LEFT_RIGHT),dtype=np.int16);b=np.asarray(Image.open(p).convert("RGB"),dtype=np.int16)
    d=np.abs(a-b).max(axis=2);h,w=(d.shape[0]//8)*8,(d.shape[1]//8)*8;g=d[:h,:w].reshape(h//8,8,w//8,8).mean(axis=(1,3))
    out[v]={"size":list(b.shape[1::-1]),"meanAbsLevels":round(float(np.abs(a-b).mean()),3),"p99Levels":int(np.percentile(d,99)),"max8x8BlockMeanLevels":round(float(g.max()),2),
            "pixelsOver24Levels":round(float((d>24).mean()*100),4)}
    Image.fromarray(np.clip(d*4,0,255).astype(np.uint8)).save(O/f"{v}_diff.png")
(D/"mirror.json").write_text(json.dumps(out,indent=1));print(json.dumps(out,indent=0))
