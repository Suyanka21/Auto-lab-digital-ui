"""Summarise audit.json, audit_rebuild.json, mirror.json and checks_context.json into checks.json."""
import json
from pathlib import Path
D=Path(__file__).resolve().parent;L=lambda n:json.loads((D/n).read_text())
a,r,m,c=L("audit.json"),L("audit_rebuild.json"),L("mirror.json"),L("checks_context.json")
same=all(a["componentsDetail"][k]==r["componentsDetail"][k] for k in a["componentsDetail"])
out={"checkpoint":"R8-E","status":"owner visual review pending","derivedFrom":json.loads(a["rootProperties"]["derived_from"]),
 "freshOpen":{"passed":a["passed"],"failures":a["failures"]},"rebuild":{"passed":r["passed"],"failures":r["failures"],"identicalToSavedMaster":same and a["worst"]==r["worst"]},
 "counts":{k:a[k] for k in ("components","empties","baseVertices","evaluatedTriangles")},"worst":a["worst"],"reviewRigReflected":a["reviewRigReflected"],
 "normals":{k:{"sliverFaces":v["sliverFaces"],"vertexNormals":{x:y for x,y in v["vertexNormals"].items() if x!="below09Locations"}} for k,v in a["componentsDetail"].items() if v and (v["sliverFaces"]["belowDot0999"] or v["vertexNormals"]["below0999"])},
 "materialGraphsIdenticalToR4":a["materialGraphsIdenticalToR4"],"materials":a["materials"],"packedReferences":a["packedReferences"],"frozenMasters":a["frozenMasters"],
 "switchgear":{"R8E":a["switchCentroidsLocal"],"R4":a["switchCentroidsR4"]},"mirrorRenders":m,"context":c}
(D/"checks.json").write_text(json.dumps(out,indent=1));print(json.dumps({k:out[k] for k in ("freshOpen","rebuild","counts","worst")}))
