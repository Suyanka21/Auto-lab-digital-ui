"""Blender 5.2.2 LTS. Correct glass tint and studio reflection on a copy of R9-B. No mesh edits."""
from hashlib import sha256
from pathlib import Path
import sys

import bpy

D = Path(__file__).resolve().parent
BASE = D.parent/"R9-B"
SOURCE = BASE/"R9-B-headliner.blend"
FILE = D/"R9-B-refined-headliner.blend"
sys.path.insert(0,str(BASE))
import finish
import studio

GLASS = (.315,.333,.335)
SIDES = ("Port","Starboard")
NIGHT = {
    "Port": (7.,(.93,.95,1)), "Starboard": (5.5,(.96,.97,1)),
    "Header": (48.,(1,.93,.86)), "Hatch": (14.,(1,.97,.95)),
    "Aisle": (0,(1,1,1)), "Bounce": (1.5,(1,.96,.92))}
studio.NIGHT.update(NIGHT)


def inputs():
    for line in (D/"inputs.sha256").read_text().splitlines():
        digest,path = line.split("  ")
        assert sha256((D.parents[1]/path).read_bytes()).hexdigest()==digest,path
    finish.inputs()


def link_sides(sc):
    # Glass alone ignores the two side softboxes; trim and fabric still receive them.
    group = bpy.data.collections.new("Studio • glass ignores side lights")
    group.objects.link(sc.objects[finish.PANEL])
    group.collection_objects[0].light_linking.link_state = "EXCLUDE"
    for name in SIDES:
        sc.objects[name].light_linking.receiver_collection = group


def refine(out):
    inputs()
    assert out.is_absolute() and not out.exists()
    bpy.ops.wm.open_mainfile(filepath=str(SOURCE))
    glass = bpy.data.objects[finish.PANEL].active_material
    glass.diffuse_color = (*GLASS,1)
    glass.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*GLASS,1)
    link_sides(bpy.context.scene)
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)


if __name__=="__main__":
    refine(Path(sys.argv[sys.argv.index("--")+1]))
