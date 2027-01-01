"""Cycles review views of the realized R10 cabin.
Usage: blender -b CACHE.blend --python-exit-code 1 -P shots.py -- OUTDIR SAMPLES PERCENT VIEW[-night|-clay] ..."""
import json, math, sys
from pathlib import Path
import bpy
from mathutils import Vector

# eye, target, lens (negative = ortho width), hidden shell/door groups, resolution
SIDE_L = ("Shell • left side","Door • front left • driver","Door • rear left")
SIDE_R = ("Shell • right side","Door • front right • passenger","Door • rear right")
V = {
    "master":((-1.28,1.02,1.23),(.75,.30,.80),19,SIDE_R,(1536,860)),
    "rearforward":((0,1.66,1.40),(0,-.6,.90),15,(),(1536,860)),
    "starlight":((0,1.24,1.20),(0,-.35,1.42),15,(),(1536,860)),
    "shellref":((-2.35,3.15,1.62),(.1,.35,.78),32,SIDE_R,(1536,860)),
    "driver":((.37,.17,1.19),(-.12,-1.2,.90),15,(),(1536,860)),
    "passenger":((-.37,.17,1.19),(.12,-1.2,.90),15,(),(1536,860)),
    "rearseat":((-.42,1.17,1.13),(.12,-.8,.92),15,(),(1536,860)),
    "aft":((0,-.62,1.20),(0,1.5,.86),15,(),(1536,860)),
    "exterior":((3.5,-2.7,1.75),(0,.42,.85),40,(),(1536,860)),
    "exteriorrear":((-3.2,4.1,1.7),(0,.42,.85),40,(),(1536,860)),
    "doorsopen":((3.5,3.5,1.95),(.35,.45,.72),36,(),(1536,860)),
    "cutside":((-6,.45,.95),(0,.45,.95),-3.7,SIDE_R,(1536,860)),
    "cutroof":((0,.45,6),(0,.4501,0),-3.8,("Shell • roof skin","Headliner • R9-B-refined copy"),(1536,860)),
    "bpillar":((-.05,.62,1.08),(.86,.47,.98),20,(),(1200,900)),
    "sill":((.10,.72,1.02),(.80,.42,.30),24,("Front seats",),(1200,900)),
    "apillar":((.12,.10,1.17),(.80,-.72,1.10),24,(),(1200,900)),
    "gap":((-.20,-.02,1.12),(-.79,-.58,.78),26,(),(1200,900)),
    "mounts":((-1.55,-.55,.62),(-.42,.05,.27),32,SIDE_R,(1200,900)),
    "benchmount":((-1.7,.35,.52),(-.45,1.05,.30),34,SIDE_R,(1200,900)),
    "latch":((1.75,.95,1.0),(.93,.44,.66),40,("Door • rear left","Door • rear right"),(1200,900)),
    "hinge":((1.95,-1.75,1.15),(.90,-.70,.71),55,("Shell • left side",),(1200,900)),
    "rearbelt":((1.75,.62,1.25),(.76,1.40,.86),34,("Door • rear left",),(1200,900)),
    "isofix":((.42,.70,.95),(.45,1.17,.53),40,("Front seats",),(1200,900)),
    "isofixclose":((.50,.86,.66),(.60,1.16,.53),50,("Front seats",),(1200,900)),
    "isofixbody":((.10,.30,1.35),(.42,1.28,.42),30,("Front seats","Rear bench"),(1200,900)),
    "gapdriver":((.20,-.02,1.12),(.79,-.58,.78),26,(),(1200,900)),
    "doorline":((0,.52,1.02),(.86,.52,.80),17,("Front seats",),(1536,860)),
    "cpillar":((-.10,.95,1.13),(.85,1.62,1.17),20,(),(1200,900)),
}


def area(sc,name,loc,target,size,power,rgb):
    d = bpy.data.lights.new(name,"AREA"); d.shape = "RECTANGLE"; d.size,d.size_y = size; d.energy = power; d.color = rgb
    o = bpy.data.objects.new(name,d); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(target)-Vector(loc)).to_track_quat("-Z","Y").to_euler()
    o.visible_camera = False
    return o


def rig(sc,night):
    w = bpy.data.worlds.new("R10 studio"); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (.10,.12,.17,1) if night else (.92,.94,.97,1)
    bg.inputs[1].default_value = .012 if night else 1.0
    k = .012 if night else 1
    area(sc,"Key L",(3.6,.2,3.0),(0,.4,.9),(3.6,2.2),420*k,(.97,.98,1))
    area(sc,"Key R",(-3.6,.4,3.0),(0,.4,.9),(3.6,2.2),330*k,(1,.98,.95))
    for i,(y,power) in enumerate(((-.12,5.5),(.78,7.),(1.45,2.2))):   # soft cabin fill without a cut-off plane
        d = bpy.data.lights.new(f"Cabin fill {i}","POINT"); d.shadow_soft_size = .16; d.energy = power*(.085 if night else 1); d.color = (1,.96,.91)
        o = bpy.data.objects.new(d.name,d); sc.collection.objects.link(o); o.location = (0,y,1.18)
        o.visible_glossy = o.visible_camera = o.visible_transmission = False
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.exposure = 4.1 if night else 1.0


def group(sc,name):
    out = []
    def walk(o):
        out.append(o)
        for c in o.children: walk(c)
    walk(sc.objects[name])
    return out


def main(dest,samples,pct,tags):
    out = Path(dest); out.mkdir(parents=True,exist_ok=True)
    sc = bpy.context.scene
    modes = {("night" if t.endswith("-night") else "clay" if t.endswith("-clay") else "day") for t in tags}
    mode, = modes
    rig(sc,mode=="night")
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = .03
    sc.cycles.use_denoising = True; sc.cycles.max_bounces = 8; sc.cycles.transmission_bounces = 8
    sc.cycles.transparent_max_bounces = 12; sc.cycles.seed = 0; sc.cycles.sample_clamp_indirect = 6
    sc.render.use_persistent_data = len(tags)>1
    tips = sc.objects["Fibre tips • edit loose islands"]
    tips["enabled"] = mode=="night"; tips["intensity"] = 3.; tips.update_tag()
    if mode=="clay":
        sc.view_settings.exposure = -.7
        m = bpy.data.materials.new("Clay"); m.use_nodes = True
        p = m.node_tree.nodes["Principled BSDF"].inputs
        p["Base Color"].default_value = (.42,.42,.42,1); p["Roughness"].default_value = .75
        bpy.context.view_layer.material_override = m
    cam = bpy.data.objects.new("R10 camera",bpy.data.cameras.new("R10 camera")); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.clip_start = .01
    everything = [o for o in sc.objects]
    base = {o:o.hide_render for o in everything}
    for tag in tags:
        view = tag.split("-")[0]
        eye,target,lens,hide,res = V[view]
        for o,h in base.items(): o.hide_render = h
        for g in hide:
            for o in group(sc,g): o.hide_render = True
        if mode=="clay":
            for o in everything:
                if "glass" in o.name.lower(): o.hide_render = True
        for d in [o for o in everything if "open_deg" in o]:
            d["open_deg"] = 58. if view in ("doorsopen","latch") else 0.; d.update_tag()
        if mode=="day": sc.view_settings.exposure = .2 if hide or view.startswith(("exterior","doors")) else 1.
        cam.location = eye
        cam.rotation_euler = (Vector(target)-Vector(eye)).to_track_quat("-Z","Y").to_euler()
        if view=="cutroof": cam.rotation_euler = (0,0,math.pi/2)
        cam.data.type = "ORTHO" if lens<0 else "PERSP"
        if lens<0: cam.data.ortho_scale = -lens
        else: cam.data.lens = lens
        sc.render.resolution_x,sc.render.resolution_y = res
        sc.render.resolution_percentage = pct
        sc.render.filepath = str(out/(tag+".png"))
        bpy.context.view_layer.update()
        bpy.ops.render.render(write_still=True)
        (out/(tag+".json")).write_text(json.dumps(dict(eye=eye,target=target,lensOrNegativeOrtho=lens,hidden=hide,samples=samples,
            percent=pct,exposure=round(sc.view_settings.exposure,3),mode=mode),ensure_ascii=False,indent=1)+"\n")
        print("SHOT",tag,flush=True)


if __name__=="__main__":
    a = sys.argv[sys.argv.index("--")+1:]
    main(a[0],int(a[1]),int(a[2]),a[3:])
