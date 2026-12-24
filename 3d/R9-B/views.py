"""Direct Cycles evidence. Group only views sharing an assembly and lighting rig."""
import json
from pathlib import Path
import sys
import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
from finish import inputs, LEVELS, SOURCE, TIPS
from studio import preset, glow
import review

review.VIEWS.update({
    "end": ((.039,.577,1.529),(.03615,.61258,1.58596),55),
    "pile": ((.10,.451,1.472),(.023,.550,1.586),46),
    "handle": ((.205,1.205,1.142),(.617,.90,1.507),39),
    "pod": ((.102,-.288,1.259),(0,-.508,1.493),38),
    "field": ((.02,1.272,.732),(0,.72,1.553),23),
    "aft": ((0,-.74,1.195),(0,.66,1.085),15),
})
review.CONTEXT.add("aft")


def render(sc,out,name,report,samples,pct):
    view,rig,level = name.split("-")
    tips = sc.objects[TIPS]
    tips["intensity"] = LEVELS[level] if level!="off" else LEVELS["medium"]
    tips["enabled"] = level!="off"
    tips.update_tag()
    camera = sc.camera
    pos,target,lens = review.VIEWS[view]
    camera.location = pos
    camera.rotation_euler = (Vector(target)-Vector(pos)).to_track_quat("-Z","Y").to_euler()
    if lens<0:
        camera.data.type = "ORTHO"
        camera.data.ortho_scale = -lens
    else:
        camera.data.type = "PERSP"
        camera.data.lens = lens
    sc.render.resolution_x,sc.render.resolution_y = {
        "plan":(1120,1660),"primary":(1720,960),"assembly":(1536,960),"aft":(1536,960),
    }.get(view,(1360,850))
    sc.render.resolution_percentage = pct
    sc.cycles.samples = samples
    sc.cycles.adaptive_threshold = .032
    sc.cycles.seed = 0
    sc.render.filepath = str(out/(name+".png"))
    assert not Path(sc.render.filepath).exists()
    if report:
        for k,v in report.items():
            v["hidden"] = k in review.HIDDEN.get(view,())
            sc.objects["Static • "+k].hide_render = v["hidden"]
    bpy.context.view_layer.update()
    strength = tips.active_material.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    assert abs(strength.default_value-LEVELS[level])<1e-6
    log = dict(view=view,eye=pos,target=target,lensOrNegativeOrtho=lens,rig=rig,
               exposure=sc.view_settings.exposure,strength=strength.default_value,
               glow=bool(sc.compositing_node_group),context=report)
    bpy.ops.render.render(write_still=True)
    (out/(name+".json")).write_text(json.dumps(log,indent=2)+"\n")


if __name__=="__main__":
    inputs()
    dest,samples,pct,*tags = sys.argv[sys.argv.index("--")+1:]
    out = Path(dest).resolve()
    sc = bpy.context.scene
    sc.render.use_persistent_data = len(tags)>1
    if tags==["plan-clay","opening-clay"]:
        # Match the original R9-A-refined light rig, even the unused aisle cutoff.
        with bpy.data.libraries.load(str(SOURCE),link=False) as (src,dst):
            dst.worlds = ["Slate studio"]
        sc.world = dst.worlds[0]
        sc.objects["Aisle"].data.energy = 22
        sc.objects["Bounce"].hide_render = True
        for key in ("Header","Hatch"):
            sc.objects[key].visible_transmission = True
        for key,power in zip(("Port","Starboard","Header","Hatch"),(145,102,73,64)):
            light = sc.objects[key].data
            light.energy,light.color,light.specular_factor = power,(1,1,1),1.
        sc.cycles.filter_width = 1.5
        sc.cycles.max_bounces = 4
        for tag in tags:
            review.render(tag,out,int(samples),int(pct),None)
    else:
        rigs = {tag.split("-")[1] for tag in tags}
        full = {tag.split("-")[0] in review.CONTEXT for tag in tags}
        assert len(rigs)==len(full)==1 and rigs<={"day","night","raw"}
        preset(sc,"day" not in rigs)
        if "night" in rigs:
            glow(sc)
        report = review.assembly(sc) if True in full else None
        for tag in tags:
            render(sc,out,tag,report,int(samples),int(pct))
