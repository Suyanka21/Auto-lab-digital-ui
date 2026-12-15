"""R9-A • Blender 5.2.2 LTS. Dimensions in inferred millimetres, +Y aft, Z up."""
from pathlib import Path
from math import sin, cos, pi, exp, hypot
from hashlib import sha256
import sys
import json
import random
import bpy
import bmesh
from mathutils import Vector

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D))
ROOT = D.parents[1]
MASTER = "R9_A_HEADLINER_MASTER"
FILE = D / "R9-A-headliner.blend"
PRIMARY = (0, 1.94, 1.21), (0, .94, 1.45), 20.8
SECONDARY = (0, 1.89, 1.11), (0, .89, 1.493), 21.5
groups = {}


def inputs():
    refs = []
    for line in (D / "inputs.sha256").read_text().splitlines():
        digest, name = line.split("  ")
        path = ROOT / name
        assert sha256(path.read_bytes()).hexdigest() == digest, name
        if path.suffix == ".jpg":
            refs.append(path)
    return refs


def material(name, rgb, rough, metal=0):
    m = bpy.data.materials.new("R9A • " + name)
    m.use_nodes = True
    m.diffuse_color = (*rgb, 1)
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = m.diffuse_color
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    return m


def finishes():
    global suede, soft, black, glass, satin, lens, key, clay
    suede = material("Graphite nap study", (.027, .025, .034), .83)
    nt = suede.node_tree
    p = nt.nodes["Principled BSDF"]
    p.inputs["Sheen Weight"].default_value = .018
    p.inputs["Specular IOR Level"].default_value = .18
    p.inputs["Sheen Roughness"].default_value = .64
    coord = nt.nodes.new("ShaderNodeTexCoord")
    coord.location = (-950, 0)
    for scale, y in [(16, 320), (2600, -280)]:
        n = nt.nodes.new("ShaderNodeTexNoise")
        n.location = (-720, y)
        n.inputs["Scale"].default_value = scale
        n.inputs["Detail"].default_value = 3
        nt.links.new(coord.outputs["Object"], n.inputs["Vector"])
        if y > 0:
            r = nt.nodes.new("ShaderNodeValToRGB")
            r.location = (-440, y)
            r.color_ramp.elements[0].color = (.004, .0035, .005, 1)
            r.color_ramp.elements[1].color = (.022, .020, .028, 1)
            nt.links.new(n.outputs["Fac"], r.inputs[0])
            nt.links.new(r.outputs[0], p.inputs["Base Color"])
        else:
            b = nt.nodes.new("ShaderNodeBump")
            b.location = (-420, y)
            b.inputs["Strength"].default_value = .22
            b.inputs["Distance"].default_value = .00012
            nt.links.new(n.outputs["Fac"], b.inputs["Height"])
            nt.links.new(b.outputs[0], p.inputs["Normal"])
    soft = material("Soft carbon", (.016, .016, .020), .42)
    black = material("Light trap", (.004, .004, .005), .65)
    glass = material("Smoke • opaque study", (.012, .026, .031), .16, .35)
    satin = material("Satin edge", (.32, .32, .34), .29, .78)
    lens = material("Prismatic lens • unlit", (.46, .47, .49), .28, .21)
    key = material("Rocker", (.039, .039, .046), .35)
    clay = material("Review clay", (.32, .32, .32), .58)
    clay.use_fake_user = True


def mesh(group, name, vertices, faces, mat, sub=0):
    data = bpy.data.meshes.new(name)
    data.from_pydata([tuple(v / 1000 for v in pt) for pt in vertices], [], faces)
    bm = bmesh.new()
    bm.from_mesh(data)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(data)
    bm.free()
    data.update()
    uv = data.uv_layers.new(name="Surface_Metres")
    for f in data.polygons:
        f.use_smooth = True
        i = max(range(3), key=lambda k: abs(f.normal[k]))
        for j in f.loop_indices:
            v = data.vertices[data.loops[j].vertex_index].co
            uv.data[j].uv = v[(i+1)%3], v[(i+2)%3]
    obj = bpy.data.objects.new(name, data)
    groups[group].objects.link(obj)
    data.materials.append(mat)
    if sub:
        mod = obj.modifiers.new("Cage smoothing", "SUBSURF")
        mod.levels = mod.render_levels = sub
        mod.use_limit_surface = False
        mod.quality = 1
        mod.uv_smooth = "NONE"
    return obj


def bridge(a, b):
    assert len(a) == len(b)
    return [(a[i-1], a[i], b[i], b[i-1]) for i in range(len(a))]


def loft(group, name, rings, mat, sub=1, loop=False):
    v, f, rows = [], [], []
    for ring in rings:
        row = list(range(len(v), len(v) + len(ring)))
        v.extend(ring)
        if rows:
            f.extend(bridge(rows[-1], row))
        rows.append(row)
    if loop:
        f.extend(bridge(rows[-1], rows[0]))
    else:
        f.extend([rows[0][::-1], rows[-1]])
    return mesh(group, name, v, f, mat, sub)


def rounded(w, h, r, nx=32, ny=24):
    """CCW; each side includes two half corners. w,h are half extents."""
    for side in range(4):
        a, b, n = (w,h,nx) if side % 2 == 0 else (h,w,ny)
        arc = pi*r/4
        for i in range(n):
            s = (2*(a-r) + 2*arc)*i/n - arc
            x = max(0, min(2*(a-r), s))
            u, v = x - a + r + r*sin((s-x)/r), r - b - r*cos((s-x)/r)
            yield ((u,v), (-v,u), (-u,-v), (v,-u))[side]


def smooth(t):
    t = min(1, max(0, t))
    return t*t*(3-2*t)


def well(x, y, w, h, r, blend):
    u, v = abs(x)-w+r, abs(y)-h+r
    d = min(0, max(u,v)) + hypot(max(0,u), max(0,v)) - r
    return smooth(.5 - d/blend)


def crown(x, y):
    bow = (y-445)/1100
    return 1587 - 34*bow**2 - 28*bow**4 - 29*(x/700)**2


def width(y):
    return 748 - 69*smooth((-y+100)/790) - 56*smooth((y-965)/810)


def liner(x, y):
    a = abs(x)
    t = a/width(y)
    z = crown(x,y) - 114*t**8 - 12*exp(-((y-885)/110)**2)*(1-.65*t*t)
    z -= 26*smooth((-y-335)/250) + 29*smooth((y-1530)/175)
    z += 19*well(a-348, y+493, 219, 102, 38, 38)
    z -= 14*well(x, y+500, 117, 124, 38, 52)
    for cy in (-120, 945):
        z += 16*well(a-(width(y)-99), y-cy, 55, 139, 48, 66)
    return z


def surface(u, y):
    x = u + (width(y)-740)*smooth((abs(u)-500)/240)*(1 if u>0 else -1)
    end = 1710 if y > 0 else -630
    y += (-1 if y > 0 else 1)*smooth(1-abs(end-y)/205)*82*(abs(u)/740)**9
    return x,y,liner(x,y)


def opening(d, profile, zfun=crown):
    return [(x,y-10,zfun(x,y-10)+profile) for x,y in rounded(440+d,295+d,56+d,100,70)]


def canopy():
    v, f, idx = [], [], {}
    for y in range(-630,1711,10):
        for u in range(-740,741,10):
            if abs(u)<500 and -360<y<340:
                continue
            idx[u,y] = len(v)
            v.append(surface(u,y))
            quad = [(u-10,y-10),(u,y-10),(u,y),(u-10,y)]
            if all(p in idx for p in quad):
                f.append([idx[p] for p in quad])
    def border(w, y0, y1):
        return ([idx[x,y0] for x in range(-w,w,10)] + [idx[w,y] for y in range(y0,y1,10)] +
                [idx[x,y1] for x in range(w,-w,-10)] + [idx[-w,y] for y in range(y1,y0,-10)])
    inner, outer = border(500,-360,340), border(740,-630,1710)
    back = [(x,y,z+14) for x,y,z in v]
    for d, dz, bd, bz in [(36,0,36,14),(21,.4,25,14.5),(12,2,20,16),(6,5,17,19),
                           (2,11,15,23),(0,18,14,26),(0,24,14,27)]:
        row = list(range(len(v),len(v)+len(inner)))
        v.extend(opening(d,dz,liner))
        back.extend(opening(bd,bz,liner))
        f.extend(bridge(inner,row))
        inner = row
    # Return over the window heads and header. Keep the back continuous at the fold.
    n = len(v)
    v += back
    f += [[i+n for i in face[::-1]] for face in f]
    for edge in (outer,inner):
        f.extend(bridge(edge,[i+n for i in edge]))
    mesh("Lining","Canopy • wrapped aperture and returns",v,f,suede,1)
    for title, section, mat in [
        ("Aperture • pinch seal",[(6,18),(0,18),(-7,20),(-9,23),(-9,35),(5,35),(6,25)],black),
        ("Aperture • stepped cassette lip",[(-8,23),(-11,22),(-17,23),(-18,25),(-18,30),(-28,31),(-28,35),(-8,35)],soft),
        ("Aperture • inner gasket",[(-17,28),(-21,28),(-22,31),(-22,36),(-17,36)],black)]:
        loft("Moonroof",title,[opening(d,z) for d,z in section],mat,loop=True)
    pane = []
    for z, scales in [(35, [.02,.1,.25,.5,.75,.92,.99,1]), (40,[1,.99,.92,.75,.5,.25,.1,.02])]:
        pane.extend([[(x*s,y*s-10,crown(x*s,y*s-10)+z) for x,y in rounded(421,276,37,64,48)] for s in scales])
    loft("Moonroof","Moonroof • inset smoke panel",pane,glass)
    for side in (-1,1):
        for label, y in [("A",-505),("B",510),("C",1440)]:
            o = bpy.data.objects.new(f"{label} return {side:+}X",None)
            groups["Interfaces"].objects.link(o)
            o.location = Vector(surface(side*740,y))*.001
            o.empty_display_size = .032
            o["purpose"] = "Provisional trim handoff, not a mount"
            o["station_span_mm"] = 100


def panel(group, name, fn, w, h, r, top, depth, fillet, mat):
    """Profile from mounting land to cabin face, with concentric crown support."""
    rings = []
    for inset, drop in [(fillet,0),(.3*fillet,.1*fillet),(0,fillet),
                         (0,depth-fillet),(.29*fillet,depth-.29*fillet),(fillet,depth)]:
        rings.append([fn(x,y,top-drop) for x,y in rounded(w-inset,h-inset,max(.2,r-inset),24,14)])
    for k in (.94,.73,.51,.29,.08):
        rings.append([fn(x*k,y*k,top-depth) for x,y in rounded(w-fillet,h-fillet,max(.2,r-fillet),24,14)])
    return loft(group,name,rings,mat)


def offset(fn, x, y):
    return lambda u,v,z: fn(x+u,y+v,z)


def hardware():
    for side, lab in [(-1,"Passenger"),(1,"Driver")]:
        g = "Visors"
        def pad(x,y,z):
            a = side*(348+x-6*y/90)
            b = -493+y
            return a,b,crown(a,b)-114*(a/width(b))**8-26*smooth((-b-335)/250)+z
        # A recessed visor sits just inside the liner's perimeter compression.
        panel(g,lab+" • folded visor",pad,202,84,26,12,26,9,suede)
        panel(g,lab+" • vanity inset",offset(pad,-21,0),108,52,11,-13.4,2.7,1,suede)
        panel(g,lab+" • slide pull",offset(pad,-107,0),10,27,7,-16,3,1.4,soft)
        panel(g,lab+" • slide land",offset(pad,-107,0),6,20,4,-18.8,1.8,.8,key)
        # Unlettered placard footprint only, without invented instructions or marks.
        panel(g,lab+" • placard",offset(pad,14,0),65,32,1.5,-16,1,.35,lens)
        panel(g,lab+" • placard header",offset(pad,14,25),64,5,1,-16.9,.4,.15,
              material(lab+" • ochre",(.44,.306,.057),.63))
        for title,x in [("pivot",161),("keeper",-169)]:
            fn = offset(pad,x,-86)
            panel(g,lab+" • "+title+" pad",fn,23,14,10,17,19,5,black)
            panel(g,lab+" • "+title+" cap",fn,18,12,9,-1,15,5,soft)
        for row,cy in [("Front",-120),("Rear",945)]:
            grip(side,cy,row+" "+lab)
    console()


def console():
    g = "Command pod"
    def plane(x,y,z):
        return x,-501+y,1482+.205*y-.00042*x*x+z
    def band(name, profile, mat):
        def rim(x,y,z):
            a,b,c = plane(x,y,z)
            return a,b,liner(a,b)+3.5 if z>=25 else c
        loft(g,name,[[rim(x,y,z) for x,y in rounded(w,h,r,36,32)] for w,h,r,z in profile],mat,loop=True)
    band("Console • sculpted pocket",[(107,108,28,30),(108,107,28,18),(105,103,25,6),
          (98,99,21,1),(93,95,17,0),(90,91,15,1),(88,89,14,6),(88,89,14,25)],soft)
    panel(g,"Console • sunken back",plane,89,90,14,26,18,3,black)
    panel(g,"Console • switch plate",offset(plane,0,24),84,60,10,9,4,1.5,soft)
    panel(g,"Console • central hatch",offset(plane,0,29),48,51,8,5.2,4,1.6,black)
    panel(g,"Console • hatch face",offset(plane,0,29),46,49,7,2,3,1.4,soft)
    panel(g,"Console • thumb recess",offset(plane,0,66),20,6,4,-.6,1.2,.5,black)
    for s,tag in [(-1,"L"),(1,"R")]:
        for i,y in enumerate((3,43)):
            fn = offset(plane,66*s,y)
            panel(g,f"{tag} key {i} • socket",fn,15,18,5,5.6,4,1.6,black)
            panel(g,f"{tag} key {i} • rocker",fn,13,16,4,2,4,1.5,key)
            panel(g,f"{tag} key {i} • index",offset(fn,0,6),4,.9,.75,-1.9,.5,.18,lens)
    for x,w,label in [(-68,14,"L"),(0,49,"Mid"),(68,14,"R")]:
        fn = offset(plane,x,-59)
        panel(g,label+" lamp • cup",fn,w+2,21,6,9,6,2,soft)
        panel(g,label+" lamp • lens",fn,w,19,5,3.5,3,1.2,lens)
        for j in range(-12,13,4):
            panel(g,label+f" lamp • fluting {j}",offset(fn,0,j),w-2,.69,.6,.7,.75,.28,satin)
    panel(g,"Console • reveal",offset(plane,0,-32),51,1.8,1.6,6,5.5,1,satin)


def grip(side,cy,label):
    group = "Assist grips"
    cx = side*(width(cy)-99)
    cz = liner(cx,cy)
    tangent = Vector((1,0,(liner(cx+1,cy)-liner(cx-1,cy))/2)).normalized()
    inward = Vector((tangent.z,0,-tangent.x))
    slope = (liner(cx,cy+89)-liner(cx,cy-89))/178
    def place(u,v,d):
        return Vector((cx,cy+v,cz+v*slope)) + tangent*u + inward*d
    for sign in (-1,1):
        def seat(x,y,z):
            p = place(x,sign*89+y,-z)
            p.z += smooth((z+11)/20)*(liner(p.x,p.y)+5-p.z)
            return p
        panel(group,f"{label} foot {sign}",seat,24,24,12,9,20,6,black)
        panel(group,f"{label} hinge {sign}",seat,21,22,11,-9,19,6,key)
    path = [(-89,17,0),(-89,23,0),(-89,36,0)]
    for i in range(1,10):
        a = pi*i/18
        path.append((-71-18*cos(a),36+18*sin(a),a))
    for i in range(1,15):
        y = -71+142*i/15
        path.append((y,54+3*(1-(y/71)**2)**2,pi/2))
    path += [(-y,d,pi-a) for y,d,a in path[:12][::-1]]
    rings = []
    for y,d,a in path:
        k = 1-.13*exp(-(y/66)**4)
        rings.append([place(u*k,y-v*cos(a),d+v*sin(a)) for u,v in rounded(18,13,10,14,12)])
    loft(group,label+" • swept grip",rings,soft,2)


def fibres(sc):
    """Ray transfer the two visible fields, then extend into the hidden returns."""
    from mathutils.bvhtree import BVHTree
    tree = BVHTree.FromObject(groups["Lining"].objects[0],bpy.context.evaluated_depsgraph_get())
    rng = random.Random(9051)
    cam = sc.camera
    points = []
    def add(hit, source, spacing):
        p,n,_,_ = hit
        if p is None or n.z > -.76:
            return
        x,y = abs(p.x*1000),p.y*1000
        if x > width(y)-175 or y > 1580 or y < -328 or (x < 480 and y < 325):
            return
        if any((p-q).length < spacing for q,_,_ in points):
            return
        points.append((p,n,source))
    for i,j in json.loads((D/"landmarks.json").read_text()):
        ray = Vector(((i-1376)*36/2752,(768-j)*36/2752,-cam.data.lens))
        add(tree.ray_cast(cam.location,cam.matrix_world.to_quaternion()@ray), "trace", .014)
    # Preserve the quiet transverse band between fields and the unlit visor rail.
    for a,b,count,spacing in [(-300,325,75,.039),(325,850,85,.044),(985,1580,100,.042)]:
        for _ in range(count):
            x,y = rng.uniform(-.56,.56),rng.uniform(a,b)*.001
            add(tree.ray_cast(Vector((x,y,1.25)),Vector((0,0,1))), "inferred", spacing)
    v,f = [],[]
    for p,n,_ in points:
        x = n.cross(Vector((0,1,0))).normalized()
        y = n.cross(x)
        radius = rng.uniform(1.22,2.03)
        first = len(v)
        for z,k in [(-.6,1),(.13,1),(.28,.82)]:
            for i in range(10):
                a = 2*pi*i/10
                v.append(p*1000+n*z+(x*cos(a)+y*sin(a))*k*radius)
        lo = list(range(first,first+10))
        mid,hi = [[i+d for i in lo] for d in (10,20)]
        f.extend([lo[::-1],*bridge(lo,mid),*bridge(mid,hi),hi])
    m = material("Fibre • position markers",(.24,.245,.28),.44)
    o = mesh("Fibre tips","Fibre tips • edit loose islands",v,f,m)
    o["traced"] = sum(src=="trace" for _,_,src in points)
    o["inferred"] = len(points)-o["traced"]
    o["enabled"] = False
    o["intensity"] = 6.
    o.id_properties_ui("intensity").update(min=0.,soft_max=12.)
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Emission Color"].default_value = (.75,.79,1,1)
    driver = p.inputs["Emission Strength"].driver_add("default_value").driver
    for name in ("enabled","intensity"):
        var = driver.variables.new()
        var.name = name
        var.targets[0].id = o
        var.targets[0].data_path = f'["{name}"]'
    driver.expression = "enabled * intensity"
    o.visible_diffuse = o.visible_glossy = o.visible_shadow = False
    print("Fibre islands:",o["traced"],"+",o["inferred"])


def rig(scene, refs):
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 32
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 4
    scene.cycles.diffuse_bounces = 2
    scene.cycles.use_auto_tile = True
    scene.cycles.tile_size = 256
    scene.cycles.debug_use_compact_bvh = True
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = -1.13
    scene.render.resolution_x, scene.render.resolution_y = 1440,804
    world = bpy.data.worlds.new("Slate studio")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (.19,.206,.223,1)
    bg.inputs[1].default_value = .46
    for name,p,t,e,s in [
        ("Port",(-1.65,.75,1.04),(0,.56,1.55),145,1.8),
        ("Starboard",(1.52,.18,.92),(0,.4,1.54),102,1.45),
        ("Header",(0,-1.54,.88),(0,-.25,1.45),73,1.3),
        ("Aisle",(0,.77,1.13),(0,.05,1.45),22,1.02),
        ("Hatch",(.14,2.37,1.10),(0,.84,1.55),64,1.55)]:
        l = bpy.data.lights.new(name,"AREA")
        l.energy, l.size = e,s
        o = bpy.data.objects.new(name,l)
        if name in {"Hatch","Header","Aisle"}:
            o.visible_glossy = False
        scene.collection.objects.link(o)
        o.location = p
        o.rotation_euler = (Vector(t)-Vector(p)).to_track_quat("-Z","Y").to_euler()
    for name, (pos,target,mm), ref in zip(("PRIMARY","SECONDARY"),(PRIMARY,SECONDARY),refs):
        cam = bpy.data.cameras.new(name)
        o = bpy.data.objects.new(name,cam)
        scene.collection.objects.link(o)
        o.location = pos
        o.rotation_euler = (Vector(target)-Vector(pos)).to_track_quat("-Z","Y").to_euler()
        cam.lens, cam.clip_start = mm,.005
        g = cam.background_images.new()
        g.image = bpy.data.images.load(str(ref))
        g.image.pack()
        g.image.filepath = "//" + ref.name
        g.alpha = .35
        cam.show_background_images = False
    scene.camera = bpy.data.objects["PRIMARY"]


def build():
    refs = inputs()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.unit_settings.system = "METRIC"
    root = bpy.data.collections.new(MASTER)
    sc.collection.children.link(root)
    for name in ["Lining","Moonroof","Command pod","Visors","Assist grips","Fibre tips","Interfaces"]:
        groups[name] = bpy.data.collections.new("R9A • " + name)
        root.children.link(groups[name])
    rig(sc,refs)
    finishes()
    canopy()
    hardware()
    bpy.context.view_layer.update()
    fibres(sc)
    bpy.context.view_layer.update()
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                viewport = area.spaces.active
                viewport.overlay.show_overlays = False
                viewport.shading.color_type = "MATERIAL"
                view = viewport.region_3d
                view.view_location = (0,.54,1.53)
                view.view_distance = 2.75
                view.view_rotation = Vector((-.45,-.64,.87)).to_track_quat("-Z","Y")
    return sc


if __name__ == "__main__":
    build()
    args = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    out = Path(args[0]).resolve() if args else FILE
    assert not out.exists() and out.suffix == ".blend", out
    bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
