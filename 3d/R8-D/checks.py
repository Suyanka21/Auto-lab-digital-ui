"""Summarise audit.json, audit_rebuild.json, mirror.json and checks_context.json into checks.json."""
import json
from pathlib import Path
D=Path(__file__).resolve().parent;L=lambda n:json.loads((D/n).read_text())
a,r,m,c=L("audit.json"),L("audit_rebuild.json"),L("mirror.json"),L("checks_context.json")
same=all(a["componentsDetail"][k]==r["componentsDetail"][k] for k in a["componentsDetail"])
out={"checkpoint":"R8-D","status":"owner visual review pending","derivedFrom":json.loads(a["rootProperties"]["derived_from"]),
 "freshOpen":{"passed":a["passed"],"failures":a["failures"]},"rebuild":{"passed":r["passed"],"failures":r["failures"],"identicalToSavedMaster":same and a["worst"]==r["worst"]},
 "counts":{k:a[k] for k in ("components","empties","baseVertices","evaluatedTriangles")},"worst":a["worst"],
 "normals":{k:{"sliverFaces":v["sliverFaces"],"vertexNormals":{x:y for x,y in v["vertexNormals"].items() if x!="below09Locations"}} for k,v in a["componentsDetail"].items() if v and (v["sliverFaces"]["belowDot0999"] or v["vertexNormals"]["below0999"])},
 "materialGraphsIdenticalToR8C":a["materialGraphsIdenticalToR8C"],"materials":a["materials"],"packedReferences":a["packedReferences"],"frozenMasters":a["frozenMasters"],
 "switch":{"R8D":a["switchCentroidsLocal"],"R8C":a["switchCentroidsR8C"]},"mirrorRenders":m,"context":c}
(D/"checks.json").write_text(json.dumps(out,indent=1));print(json.dumps({k:out[k] for k in ("freshOpen","rebuild","counts","worst")}))
