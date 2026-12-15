"""Supplement R9-A's fixed review cameras. No changes to either saved scene."""
from math import atan, tan
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from derive import inputs
import review
import bpy

inputs()
review.VIEWS["pivot"] = ((.205,1.205,1.142),(.617,.90,1.507),39)
pitch = atan(.24) + atan(.496/1.655) - atan(.376/1.655)
review.VIEWS["pocket"] = ((-.554,.85,1.08),(-.554,.85,1.54),-0.72)

folder, samples, pct, *views = sys.argv[sys.argv.index("--")+1:]
if "--lower" in views:
    views.remove("--lower")
    assert views == ["primary-points"]
    review.VIEWS["primary"] = ((0,1.94,1.09),(0,.94,1.09+tan(pitch)),20.8)
out = Path(folder).resolve()
sc = bpy.context.scene
sc.render.use_persistent_data = len(views)>1
full = views[0].split("-")[0] in review.CONTEXT
assert all((v.split("-")[0] in review.CONTEXT) == full for v in views)
context = review.assembly(sc) if full else None
for name in views:
    review.render(name,out,int(samples),int(pct),context)
