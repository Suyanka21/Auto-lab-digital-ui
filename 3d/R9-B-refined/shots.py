"""Matched Cycles evidence with R9-B cameras and exposure. One rig and context type per call."""
from pathlib import Path
import sys

import bpy

sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine import FILE, SIDES, SOURCE, inputs
from studio import preset, glow
import review
import views
from finish import SOURCE as GEOMETRY

review.VIEWS["exterior"] = ((1.25,-1.75,2.55),(0,0,1.6),42)


def clay(sc,out,tags):
    # The approved R9-A-refined rig, as in R9-B/views.py, without light linking.
    with bpy.data.libraries.load(str(GEOMETRY),link=False) as (_,dst):
        dst.worlds = ["Slate studio"]
    sc.world = dst.worlds[0]
    sc.objects["Aisle"].data.energy = 22
    sc.objects["Bounce"].hide_render = True
    for key in ("Header","Hatch"):
        sc.objects[key].visible_transmission = True
    for key,power in zip(("Port","Starboard","Header","Hatch"),(145,102,73,64)):
        light = sc.objects[key].data
        light.energy,light.color,light.specular_factor = power,(1,1,1),1.
    for key in SIDES:
        sc.objects[key].light_linking.receiver_collection = None
    sc.cycles.filter_width = 1.5
    sc.cycles.max_bounces = 4
    for tag in tags:
        review.render(tag,out,24,100,None)


if __name__=="__main__":
    inputs()
    dest,*tags = sys.argv[sys.argv.index("--")+1:]
    out = Path(dest).resolve()
    sc = bpy.context.scene
    assert Path(bpy.data.filepath) in (FILE,SOURCE)
    sc.render.use_persistent_data = len(tags)>1
    if all(t.endswith("-clay") for t in tags):
        clay(sc,out,tags)
    else:
        rig, = {t.split("-")[1] for t in tags}
        full, = {t.split("-")[0] in review.CONTEXT for t in tags}
        assert Path(bpy.data.filepath)==FILE or rig=="day"
        preset(sc,rig!="day")
        if rig=="night":
            glow(sc)
        report = review.assembly(sc) if full else None
        for tag in tags:
            views.render(sc,out,tag,report,24,100)
