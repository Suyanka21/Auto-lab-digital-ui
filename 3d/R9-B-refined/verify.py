"""Fresh-open audit. Everything except the glass colour must equal the published R9-B audit."""
import json
from pathlib import Path
import sys

import bpy

sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine import BASE, GLASS, SIDES, inputs
from finish import PANEL
import validate


def check():
    inputs()
    report = validate.check()
    old = json.loads((BASE/"audit.json").read_text())
    new = json.loads(json.dumps(report))
    pane = "R9B • Glass"
    a,b = [r["illumination"]["shaders"].pop(pane) for r in (new,old)]
    assert a!=b and new==old
    sc = bpy.context.scene
    links = {}
    for o in sc.objects:
        group = o.light_linking.receiver_collection
        if group:
            links[o.name] = [[x.name,y.light_linking.link_state]
                             for x,y in zip(group.objects,group.collection_objects,strict=True)]
    assert links=={k:[[PANEL,"EXCLUDE"]] for k in SIDES}
    colour = bpy.data.materials[pane].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value
    assert all(abs(x-y)<1e-6 for x,y in zip(colour,GLASS))
    report["refinement"] = dict(onlyChangedShader=pane,glass=list(GLASS),lightLinks=links)
    return report


if __name__=="__main__":
    dest,*expected = sys.argv[sys.argv.index("--")+1:]
    data = json.dumps(check(),indent=1,ensure_ascii=False,allow_nan=False)+"\n"
    if expected:
        assert data==Path(expected[0]).read_text(),"Different reconstruction"
    Path(dest).write_text(data)
    print("PASS: R9-B geometry, UVs, 321 fibres, 8 controls and all other shaders unchanged; rebuild match:",bool(expected))
