"""R7-A fixed cameras, contextual master instances and CPU Cycles inspection."""
import argparse
from hashlib import sha256
import json
from math import pi
from pathlib import Path
import sys
sys.dont_write_bytecode=True
import bpy
from mathutils import Vector

D=Path(__file__).resolve().parent
ST=D.parent
RIG="Inspection only"
ROOT="R7_A_COCKPIT_MASTER"
GROUPS=("01 • Dashboard","02 • Wheel and column","03 • Centre console")
SOURCES={
    "pair":(ST/"R5-D/R5-D-front-seat-pair.blend","R5_D_FRONT_SEAT_PAIR","821b2a5695caad7dc71e7e80124c8984f77ac5298f912d4c11c524dae2d1d619"),
    "bench":(ST/"R6-B-refined/R6-B-refined-rear-bench.blend","R6_REAR_BENCH_MASTER","ba624e0c43720c2d842ad62b7432686eaca6d233fe487ac115b5b5fdf0b10434"),
    "door":(ST/"workspace/working_models/R4-front-door-refined.blend","R4_FRONT_DOOR_MASTER","15bb8cecfdc0fff9d011bb159792a2076d24bfa67318a4f9198f992b64ec85e2")}
EYE=(.425,.192,1.205)
# Position, target, orthographic width (metres) or perspective lens (mm).
VIEWS={
    "overview":((-1.28,2.27,1.69),(0,-.36,.725),1.95),
    "face":((0,2,.762),(0,-.5,.762),1.84),
    "side":((-2.4,-.277,.725),(0,-.277,.725),1.75),
    "driver":(EYE,(.287,-.610,.842),21),
    "passenger":((-.425,.195,1.205),(-.185,-.620,.850),21),
    "rear-eye":((.0,1.145,1.275),(0,-.650,.871),22),
    "context":((2.30,1.68,2.53),(0,.105,.771),3.26),
    "dashboard":((-.70,1.98,1.40),(0,-.690,.843),1.72),
    "wheel":((.425,.61,1.254),(.425,-.377,.893),.515),
    "wheel-oblique":((1.06,.49,1.22),(.425,-.434,.890),.556),
    "wheel-side":((1.45,-.460,.880),(.425,-.460,.880),.556),
    "wheel-back":((.49,-1.32,.91),(.425,-.434,.874),.537),
    "console":((-.77,.78,1.22),(0,-.065,.489),1.43)}
CONTEXT={"context","driver","passenger","rear-eye"}
ISOLATE={"dashboard":0,"console":2,**{k:1 for k in VIEWS if k.startswith("wheel")}}
EXTRA=("baseline","clay")


def orient(ob,target):
    ob.rotation_euler=(Vector(target)-ob.location).to_track_quat("-Z","Y").to_euler()


def setup(sc,primary):
    rig=bpy.data.collections.new(RIG)
    sc.collection.children.link(rig)
    sc.render.engine="CYCLES"
    sc.cycles.device="CPU"
    sc.cycles.seed=17
    sc.cycles.use_denoising=True
    sc.cycles.samples=24
    sc.view_settings.view_transform="AgX"
    sc.view_settings.look="AgX - Medium High Contrast"
    sc.world=bpy.data.worlds.new("Neutral inspection studio")
    sc.world.use_nodes=True
    bg=sc.world.node_tree.nodes["Background"]
    bg.inputs[0].default_value=(.50,.50,.50,1); bg.inputs[1].default_value=.48
    for name,pos,size,power in (("Key",(-1.6,1.25,3.3),2.3,258),
                                ("Fill",(1.9,1.4,2.0),1.7,177),
                                ("Rim",(.16,-2.11,2.85),1.5,210)):
        light=bpy.data.lights.new(name,"AREA"); light.energy=power; light.shape="DISK"; light.size=size
        ob=bpy.data.objects.new(name,light); rig.objects.link(ob); ob.location=pos; orient(ob,(0,-.45,.78))
    for view,(eye,target,lens) in VIEWS.items():
        cam=bpy.data.cameras.new("Inspection "+view); ob=bpy.data.objects.new("R7 / "+view,cam)
        rig.objects.link(ob); ob.location=eye; orient(ob,target)
        cam.clip_start=.018
        if lens<10: cam.type="ORTHO"; cam.ortho_scale=lens
        else: cam.lens=lens
    sc.camera=bpy.data.objects["R7 / overview"]
    im=bpy.data.images.load(str(primary)); im.pack()
    ref=sc.camera.data.background_images.new(); ref.image=im; sc.camera.data.show_background_images=False
    sc.render.resolution_x,sc.render.resolution_y=1440,960
    sc.render.resolution_percentage=100
    sc.render.image_settings.color_mode="RGB"


def context():
    groups={}
    for key,(path,name,digest) in SOURCES.items():
        assert sha256(path.read_bytes()).hexdigest()==digest
        with bpy.data.libraries.load(str(path),link=False) as (src,dst):
            assert name in src.collections
            dst.collections=[name]
        coll=dst.collections[0]
        instance=bpy.data.objects.new("Context only • "+key,None)
        instance.instance_type="COLLECTION"; instance.instance_collection=coll
        bpy.context.scene.collection.objects.link(instance)
        if key=="door":
            instance.rotation_euler.z=pi/2
            instance.location=(-.848,-.117,.190)
        groups[key]=(instance,coll)
    bpy.context.view_layer.update()
    return groups


def baseline(path):
    data=json.loads(path.read_text())
    assert data["hash"]=="e5bdde016348df34889ec4c0ff0e406caad7e368504308bd5a4f5b725a55c056"
    baseline=bpy.data.collections.new("Comparison only • decoded Classic")
    bpy.context.scene.collection.children.link(baseline)
    for n in data["nodes"]:
        if not n["name"].startswith(("GEO_Dashboard","GEO_Steering","GEO_Console")):continue
        mesh=bpy.data.meshes.new(n["name"]); mesh.from_pydata(n["vertices"],[],n["faces"]); mesh.update()
        ob=bpy.data.objects.new(n["name"],mesh); baseline.objects.link(ob)
        mesh.materials.append(bpy.data.materials["Clay • padded surface"])
        for p in mesh.polygons:p.use_smooth=True
    assert len(baseline.objects)==7
    return baseline


def render(out,views,decoded,pilot):
    out.mkdir(parents=True,exist_ok=True)
    sc=bpy.context.scene; groups=None; old=None
    for view in views:
        dest=out/(view+".png")
        if dest.exists():raise FileExistsError(dest)
        if view in CONTEXT and groups is None:groups=context()
        if view=="baseline" and old is None:old=baseline(decoded)
        if old:old.hide_render=view!="baseline"
        if groups:
            for key,(ob,_) in groups.items():
                ob.hide_render=view not in CONTEXT
        for i,name in enumerate(GROUPS):
            bpy.data.collections[name].hide_render=view=="baseline" or (view in ISOLATE and ISOLATE[view]!=i)
        sc.view_layers[0].material_override=bpy.data.materials["Clay • padded surface"] if view in EXTRA else None
        sc.camera=bpy.data.objects["R7 / "+("overview" if view in EXTRA else view)]
        square=view.startswith("wheel")
        sc.render.resolution_x,sc.render.resolution_y=(1000,1000) if square else (1440,960)
        sc.render.resolution_percentage=43 if pilot else 100
        sc.cycles.samples=5 if pilot else 24
        sc.render.filepath=str(dest.resolve())
        bpy.ops.render.render(write_still=True)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("out",type=Path); p.add_argument("views",nargs="+",choices=tuple(VIEWS)+EXTRA)
    p.add_argument("--decoded",type=Path); p.add_argument("--pilot",action="store_true")
    a=p.parse_args(sys.argv[sys.argv.index("--")+1:]);render(a.out,a.views,a.decoded,a.pilot)
