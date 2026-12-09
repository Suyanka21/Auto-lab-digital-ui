"""Merge the per-neighbour context probes (probe_KEY.json) into checks_context.json."""
import json
from pathlib import Path
D=Path(__file__).resolve().parent;out={"status":"provisional context placement; not an installed fit","rearD":{}}
for k in ("bench","pair","door","cockpit","rearC"):
    r=json.loads((D/f"probe_{k}.json").read_text());out["placement"]=r["placement"];out["rearDWorldBounds"]=r["rearDWorldBounds"]
    out["rearD"][k]={x:r[x] for x in ("intersectingFacePairs","minVertexToSurfaceMm")}
    for x in ("pairWorldMirrorMaxDeviationMm","benchX"):
        if x in r:out[x]=r[x]
(D/"checks_context.json").write_text(json.dumps(out,indent=1));print(json.dumps(out))
