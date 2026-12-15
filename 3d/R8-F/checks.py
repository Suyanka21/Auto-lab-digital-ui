"""Summarise audit.json, audit_rebuild.json, change_masks.json, contacts.json, datums.json, probes/*.json and coupons into checks.json."""
import json
from pathlib import Path
D=Path(__file__).resolve().parent;L=lambda n:json.loads((D/n).read_text())
a,r=L("audit.json"),L("audit_rebuild.json");P={p.stem:json.loads(p.read_text()) for p in sorted((D/"probes").glob("*.json"))};cp=L("coupons/coupons.json")
out={"checkpoint":"R8-F","status":"owner visual review pending","derivedFrom":json.loads(a["rootProperties"]["derived_from"]),
 "freshOpen":{"passed":a["passed"],"failures":a["failures"]},"rebuild":{"passed":r["passed"],"failures":r["failures"],"identicalToSavedMaster":r["identicalToSavedMaster"]},
 "counts":{k:a[k] for k in ("components","empties","baseVertices","evaluatedTriangles")},"r4Counts":a["r4"],"unchangedComponents":a["unchangedComponents"],
 "removed":a["removed"],"added":a["added"],"renamed":a["renamed"],"rebuilt":{k:{x:v[x] for x in ("from","worldBounds","r4Bounds","contacts","r4Contacts","materials")} for k,v in a["rebuilt"].items()},
 "placement":a["placement"],"materialGraphsIdenticalToR4":a["materialGraphsIdenticalToR4"],"reviewRigIdenticalToR4":a["reviewRigIdenticalToR4"],"frozenMasters":a["frozenMasters"],
 "changeMasks":L("change_masks.json"),"assembly":{"status":"provisional context placement; not an installed fit",
   "probes":{k:{x:v[x] for x in ("intersectingFacePairs","minVertexToSurfaceMm")} for k,v in P.items()},"seatContacts":L("contacts.json")},
 "datums":{k:v for k,v in L("datums.json").items() if k!="cockpitTrimBlades"},
 "cognacPads":{k:v["centreMeanRGB8"] for k,v in cp.items() if isinstance(v,dict) and "centreMeanRGB8" in v}}
(D/"checks.json").write_text(json.dumps(out,indent=1));print(json.dumps({k:out[k] for k in ("freshOpen","rebuild","counts","unchangedComponents")}),json.dumps(out["assembly"]["probes"]))
