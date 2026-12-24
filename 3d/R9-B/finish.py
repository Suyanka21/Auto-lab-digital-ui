"""Blender 5.2.2 LTS. Shade the pinned R9-A-refined copy without remeshing it."""
from hashlib import sha256
from pathlib import Path
import random
import sys

import bpy
from mathutils import Vector

D = Path(__file__).resolve().parent
BASE = D.parent / "R9-A-refined"
SOURCE = BASE / "R9-A-refined-headliner.blend"
FILE = D / "R9-B-headliner.blend"
sys.path[:0] = [str(D), str(BASE)]
import derive

TIPS = "Fibre tips • edit loose islands"
PANEL = "Moonroof • inset smoke panel"
LINER = "Canopy • wrapped aperture and returns"
LEVELS = {"off": 0., "low": .65, "medium": 3., "high": 10.}


def inputs():
    assert bpy.app.version == (5, 2, 2)
    for line in (D/"inputs.sha256").read_text().splitlines():
        digest, path = line.split("  ")
        assert sha256((D.parents[1]/path).read_bytes()).hexdigest() == digest, path
    derive.inputs()


def node(tree, kind, x, y, label, **settings):
    n = tree.nodes.new(kind)
    n.location = (x, y)
    n.label = label
    for name, value in settings.items():
        n.inputs[name.replace("_", " ")].default_value = value
    return n


def material(name, rgb, rough, **settings):
    m = bpy.data.materials.new("R9B • "+name)
    m.use_nodes = True
    m.diffuse_color = (*rgb, 1)
    tree = m.node_tree
    bsdf = tree.nodes["Principled BSDF"]
    bsdf.location = (60, 300)
    tree.nodes["Material Output"].location = (430, 300)
    for key, value in dict(Base_Color=m.diffuse_color, Roughness=rough, **settings).items():
        bsdf.inputs[key.replace("_", " ")].default_value = value
    return m


def ramp(t, source, x, y, label, a, b, ends=(.25, .75)):
    n = node(t, "ShaderNodeValToRGB", x, y, label)
    for e, c, pos in zip(n.color_ramp.elements, (a,b), ends):
        e.position, e.color = pos, (*c,1)
    t.links.new(source, n.inputs[0])
    return n.outputs[0]


def texture(m, scale, depth, roughness, *, cloth=False, ribs=False):
    t = m.node_tree
    p = t.nodes["Principled BSDF"].inputs
    link = t.links.new
    xyz = node(t,"ShaderNodeTexCoord",-1490,100,"Metres").outputs["Object"]
    if cloth:
        stretch = node(t,"ShaderNodeVectorMath",-1280,150,"Pile direction")
        stretch.operation = "MULTIPLY"
        stretch.inputs[1].default_value = (1.8,.83,1.15)
        link(xyz,stretch.inputs[0])
        xyz = stretch.outputs[0]
        lay = node(t,"ShaderNodeTexNoise",-1060,530,"Brushed patches",Scale=11.,Detail=4.,
                   Roughness=.62,Distortion=.32)
        link(xyz,lay.inputs[0])
    if ribs:
        grain = node(t,"ShaderNodeTexWave",-1030,-40,"Lens reeds",Scale=scale,Distortion=.04)
    else:
        grain = node(t,"ShaderNodeTexNoise",-1030,-40,"Surface tooth",Scale=scale,Detail=2.)
    link(xyz,grain.inputs["Vector"])
    fac = grain.outputs["Fac"]
    if cloth:
        mix = node(t,"ShaderNodeMixRGB",-775,490,"Fine pile over lay",Fac=.54)
        link(lay.outputs["Fac"],mix.inputs[1])
        link(fac,mix.inputs[2])
        c = m.diffuse_color[:3]
        tone = ramp(t,mix.outputs[0],-495,545,"Graphite", [x*.48 for x in c],
                    [x*1.52 for x in c],(.31,.69))
        link(tone,p["Base Color"])
    rough = ramp(t,fac,-490,180,"Micro roughness",*[3*(v,) for v in roughness])
    link(rough,p["Roughness"])
    bump = node(t,"ShaderNodeBump",-430,-185,"Relief · shading only",Strength=.32,Distance=depth)
    link(fac,bump.inputs["Height"])
    link(bump.outputs[0],p["Normal"])
    return m


def palette():
    mats = {}
    for name, color in [("Nap",(.015,.014,.019)), ("Visor",(.018,.017,.022)),
                        ("Vanity",(.012,.0115,.015))]:
        m = material(name,color,.81,Sheen_Weight=.044,Sheen_Roughness=.68,
                     Sheen_Tint=(.50,.48,.57,1),Specular_IOR_Level=.16,Diffuse_Roughness=.62)
        mats[name] = texture(m,1490,.00021,(.73,.92),cloth=True)
    for name, value, rough, depth in [
        ("Grip",.014,.43,64), ("Hinge",.021,.38,34), ("Carrier",.008,.54,52),
        ("Rockers",.027,.36,28), ("Pod",.011,.32,22), ("Hatch",.018,.39,30),
        ("Seal",.006,.64,70), ("Gasket",.0035,.55,37), ("Reveal",.009,.37,28),
        ("Sockets",.004,.62,23)]:
        m = material(name,(value,value*1.01,value*1.10),rough,Specular_IOR_Level=.36)
        mats[name] = texture(m,1850,depth*1e-6,(rough-.05,rough+.05))
    mats["Glass"] = material("Glass",(.245,.348,.39),.066,IOR=1.51,Transmission_Weight=1.)
    mats["Satin"] = texture(material("Satin",(.32,.325,.34),.31,Metallic=.91),
                             3200,.000009,(.27,.37))
    mats["Lens"] = texture(material("Lens",(.48,.51,.55),.22,Transmission_Weight=.64,
                                    IOR=1.49,Coat_Weight=.32,Coat_Roughness=.1),
                            164,.00014,(.14,.29),ribs=True)
    mats["Flutes"] = material("Flutes",(.29,.32,.36),.17,Transmission_Weight=.40,IOR=1.49)
    mats["Index"] = material("Index",(.45,.46,.47),.4)
    mats["Label"] = material("Label",(.39,.39,.36),.67)
    mats["Ochre"] = material("Ochre",(.46,.317,.064),.64)
    return mats


def region(o):
    name = o.name
    if name == LINER:
        return "Nap"
    if name == PANEL:
        return "Glass"
    for token, slot in {
        "folded visor":"Visor", "vanity inset":"Vanity", "placard header":"Ochre",
        "placard":"Label","index":"Index","pinch seal":"Seal","inner gasket":"Gasket",
        "cassette lip":"Reveal","swept grip":"Grip","foot":"Carrier","hinge":"Hinge",
        "rocker":"Rockers","slide land":"Rockers","slide pull":"Hinge"," pad":"Carrier",
        " cap":"Hinge","fluting":"Flutes","lens":"Lens","reveal":"Satin","cup":"Satin",
        "socket":"Sockets","sunken back":"Sockets","central hatch":"Sockets",
        "thumb recess":"Sockets","hatch face":"Hatch","switch plate":"Hatch",
        "sculpted pocket":"Pod"
    }.items():
        if token in name:
            return slot
    raise ValueError(name)


def fibres(o):
    m = material("Optical ends",(.037,.038,.047),.31,IOR=1.49,Specular_IOR_Level=.28)
    o.active_material = m
    o.visible_diffuse = o.visible_glossy = o.visible_shadow = True
    o["enabled"],o["intensity"] = False, LEVELS["medium"]
    o.id_properties_ui("intensity").update(min=0.,max=LEVELS["high"],soft_max=LEVELS["high"],
                                            description="Cycles strength before per-end attenuation")
    mesh = o.data
    assert len(mesh.vertices)==321*30
    mesh.attributes.new("core_xy","FLOAT_VECTOR","POINT")
    gain = mesh.attributes.new("coupling","FLOAT","POINT")
    coord = mesh.attributes["core_xy"]
    rng = random.Random(902)
    for start in range(0,len(mesh.vertices),30):
        light = rng.uniform(.48,1.)
        diameter = rng.uniform(.64,.85)
        ring = [v.co for v in mesh.vertices[start+10:start+20]]
        centre = sum(ring,Vector())/10
        u = (ring[0]-centre).normalized()
        v = (ring[0]-centre).cross(ring[1]-centre).normalized().cross(u)
        radius = (ring[0]-centre).length*diameter
        for i in range(start,start+30):
            p = mesh.vertices[i].co-centre
            coord.data[i].vector = (p.dot(u)/radius,p.dot(v)/radius,0)
            gain.data[i].value = light
    t = m.node_tree
    p = t.nodes["Principled BSDF"].inputs
    xy = node(t,"ShaderNodeAttribute",-1350,180,"Local core")
    xy.attribute_name = coord.name
    radial = node(t,"ShaderNodeVectorMath",-1120,180,"Radial distance")
    radial.operation = "LENGTH"
    t.links.new(xy.outputs["Vector"],radial.inputs[0])
    profile = ramp(t,radial.outputs["Value"],-890,180,"Soft cut edge",
                   (.78,.759,1.),(0,0,0),(.63,1.))
    attenuation = node(t,"ShaderNodeAttribute",-880,-120,"Fixed gain")
    attenuation.attribute_name = gain.name
    tint = node(t,"ShaderNodeMixRGB",-470,110,"Optical attenuation",Fac=1.)
    tint.blend_type = "MULTIPLY"
    t.links.new(profile,tint.inputs[1])
    t.links.new(attenuation.outputs["Color"],tint.inputs[2])
    t.links.new(tint.outputs[0],p["Emission Color"])
    driver = p["Emission Strength"].driver_add("default_value").driver
    for name in ("enabled","intensity"):
        var = driver.variables.new()
        var.name = name
        var.targets[0].id = o
        var.targets[0].data_path = f'["{name}"]'
    driver.expression = "enabled * min(10, max(0, intensity))"
    m.cycles.emission_sampling = "FRONT"
    o.update_tag()


def finish(out):
    inputs()
    assert out.is_absolute() and not out.exists()
    bpy.ops.wm.open_mainfile(filepath=str(SOURCE))
    mats = palette()
    for o in bpy.data.collections[derive.build.MASTER].all_objects:
        if o.type=="MESH" and o.name!=TIPS:
            o.active_material = mats[region(o)]
    fibres(bpy.data.objects[TIPS])
    assert all(m.users for m in mats.values())
    from studio import lighting
    lighting(bpy.context.scene)
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)


if __name__=="__main__":
    finish(Path(sys.argv[sys.argv.index("--")+1]))
