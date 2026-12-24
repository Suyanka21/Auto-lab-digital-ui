"""Fresh-open checks. Compare base and evaluated mesh signatures with R9-A-refined."""
import json
import sys
from pathlib import Path
from hashlib import sha256
import bpy
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from finish import BASE, LINER, TIPS, PANEL, inputs, region
import audit


def value(x):
    return list(x) if hasattr(x,"__len__") and not isinstance(x,str) else x


def graph(tree):
    nodes = {}
    for n in tree.nodes:
        row = dict(type=n.bl_idname, inputs=[value(getattr(i,"default_value",None)) for i in n.inputs])
        for key in ("operation","attribute_name","blend_type","noise_dimensions","wave_type","bands_direction"):
            if hasattr(n,key):
                row[key] = getattr(n,key)
        if hasattr(n,"color_ramp"):
            row["ramp"] = [(e.position,list(e.color)) for e in n.color_ramp.elements]
        nodes[n.name] = row
    links = sorted((l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier)
                   for l in tree.links)
    return sha256(json.dumps([nodes,links],sort_keys=True).encode()).hexdigest()


def controls(sc):
    tips = sc.objects[TIPS]
    liner = sc.objects[LINER].active_material
    pane = sc.objects[PANEL].active_material
    assert tips.visible_diffuse and tips.visible_glossy and tips.visible_shadow
    assert tips.active_material.cycles.emission_sampling=="FRONT"
    assert not tips["enabled"] and tips["intensity"]==3
    assert pane.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value==1
    assert tips.active_material.users==1 and liner.users==1 and pane.users==1
    strength = tips.active_material.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    driven = [m for m in bpy.data.materials if m.node_tree and m.node_tree.animation_data
              and m.node_tree.animation_data.drivers]
    assert driven == [tips.active_material]
    driver, = driven[0].node_tree.animation_data.drivers
    assert driver.data_path==strength.path_from_id("default_value")
    assert all(v.targets[0].id==tips for v in driver.driver.variables)
    stable = {m.name:graph(m.node_tree) for m in bpy.data.materials if m!=tips.active_material}
    tests = []
    for enabled,request,expected in [(False,10,0),(True,-1,0),(True,0,0),(True,.65,.65),
                                     (True,3,3),(True,10,10),(True,20,10),(False,3,0)]:
        tips["enabled"], tips["intensity"] = enabled,float(request)
        tips.update_tag()
        bpy.context.view_layer.update()
        assert abs(strength.default_value-expected)<1e-6 and driver.is_valid
        assert all(graph(bpy.data.materials[k].node_tree)==s for k,s in stable.items())
        tests.append([enabled,request,round(strength.default_value,4)])
    stable[tips.active_material.name] = graph(tips.active_material.node_tree)
    mesh = tips.data
    xy = np.array([list(v.vector) for v in mesh.attributes["core_xy"].data])
    gain = np.array([v.value for v in mesh.attributes["coupling"].data]).reshape(321,30)
    assert np.all(gain==gain[:,:1]) and len(np.unique(gain))==321
    assert .4799<=gain.min()<gain.max()<=1
    rings = xy.reshape(321,3,10,3)
    assert np.abs(rings.mean(axis=2)).max()<.001
    xyz = np.array([list(v.co) for v in mesh.vertices]).reshape(321,3,10,3)[:,1]
    radii = np.linalg.norm(xyz-xyz.mean(axis=1,keepdims=True),axis=2)
    fraction = 1/np.linalg.norm(rings[:,1],axis=2)
    assert .639<fraction.min()<fraction.max()<.851
    diameter = 2000*radii*fraction
    return dict(tests=tests,driver=driver.driver.expression,shaders=stable,
                world=graph(sc.world.node_tree),gainRange=[gain.min(),gain.max()],
                fullFalloffDiameterMm=[diameter.min(),diameter.max()],
                opticalAttributesHash=sha256(xy.tobytes()+gain.tobytes()).hexdigest())


def check():
    inputs()
    previous = json.loads((BASE/"audit.json").read_text())
    report = audit.inspect()
    for k,v in report.items():
        if k!="objects":
            assert v==previous[k],k
    changes = {}
    for new,old in zip(report["objects"],previous["objects"],strict=True):
        name = new["name"]
        assert all(new[k]==v for k,v in old.items() if k!="materials"),name
        obj = bpy.data.objects[name]
        slot = "Optical ends" if name==TIPS else region(obj)
        assert new["materials"] == ["R9B • "+slot]
        changes[name] = [old["materials"][0],new["materials"][0]]
    report["assignments"] = changes
    report["illumination"] = controls(bpy.context.scene)
    return report


if __name__=="__main__":
    dest,*expected = sys.argv[sys.argv.index("--")+1:]
    data = json.dumps(check(),indent=1,ensure_ascii=False,allow_nan=False)+"\n"
    if expected:
        assert data==Path(expected[0]).read_text(),"Different reconstruction"
    Path(dest).write_text(data)
    print("PASS: 92 original meshes and UVs, 321 original tips, 8 control transitions; rebuild match:",bool(expected))
