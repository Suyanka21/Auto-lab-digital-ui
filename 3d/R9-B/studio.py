"""Review lighting presets. No change of camera, components or exposure between levels."""
import bpy
from mathutils import Vector
from finish import node, ramp

DAY = {
    "Port": (141, (.94,.96,1)), "Starboard": (112,(1,.96,.91)),
    "Header": (76,(1,.93,.85)), "Hatch": (71,(.86,.91,1)),
    "Aisle": (0,(1,1,1)), "Bounce": (85,(1,.96,.93))}
NIGHT = {
    "Port": (8.3,(.62,.71,1)), "Starboard": (6.3,(.76,.8,1)),
    "Header": (3.7,(1,.64,.41)), "Hatch": (2.5,(.48,.59,1)),
    "Aisle": (0,(1,1,1)), "Bounce": (4.6,(1,.79,.65))}


def preset(sc, night):
    for name,(energy,rgb) in (NIGHT if night else DAY).items():
        light = sc.objects[name].data
        light.energy,light.color = energy,rgb
    sc.world.node_tree.nodes["Background"].inputs["Strength"].default_value = .019 if night else 1.
    sc.view_settings.exposure = 2.48 if night else -1.13


def lighting(sc):
    t = sc.world.node_tree
    coord = node(t,"ShaderNodeTexCoord",-1180,130,"Dome")
    z = node(t,"ShaderNodeSeparateXYZ",-955,130,"Altitude")
    t.links.new(coord.outputs["Normal"],z.inputs[0])
    remap = node(t,"ShaderNodeMapRange",-730,130,"Horizon",From_Min=-1.,From_Max=1.)
    t.links.new(z.outputs[2],remap.inputs[0])
    sky = ramp(t,remap.outputs[0],-485,130,"Soft sky",(.63,.76,.96),(.03,.034,.043),(.04,.62))
    t.links.new(sky,t.nodes["Background"].inputs[0])
    fill = bpy.data.lights.new("Bounce","AREA")
    fill.size = 2.15
    o = bpy.data.objects.new("Bounce",fill)
    sc.collection.objects.link(o)
    o.location = (0,.53,.22)
    o.rotation_euler = (Vector((0,.53,1.5))-o.location).to_track_quat("-Z","Y").to_euler()
    o.visible_glossy = False
    for name in ("Bounce","Header","Hatch"):
        sc.objects[name].visible_transmission = False
    for name in ("Port","Starboard"):
        sc.objects[name].data.specular_factor = .22
    sc.cycles.max_bounces = 7
    sc.cycles.transmission_bounces = 6
    sc.cycles.filter_width = 1.35
    preset(sc,False)


def glow(sc):
    # Only in review memory. Keep the saved shader independent of post effects.
    tree = bpy.data.node_groups.new("R9B • Review diffusion","CompositorNodeTree")
    sc.compositing_node_group = tree
    tree.interface.new_socket(name="Image",in_out="OUTPUT",socket_type="NodeSocketColor")
    src = node(tree,"CompositorNodeRLayers",-400,0,"Cycles")
    bloom = node(tree,"CompositorNodeGlare",-100,0,"Lens scatter",Type="Fog Glow",
                 Quality="High",Threshold=.12,Strength=.23,Size=.19)
    out = node(tree,"NodeGroupOutput",230,0,"Review")
    tree.links.new(src.outputs["Image"],bloom.inputs["Image"])
    tree.links.new(bloom.outputs["Image"],out.inputs[0])
