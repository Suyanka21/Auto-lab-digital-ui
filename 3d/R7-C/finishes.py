"""Local material datablocks. Coordinates and microrelief distances are metres."""
from hashlib import sha256
from geometry import D, GROUPS, bpy

LEATHER = D.parent/"R5-C-refined/R5-front-seat-refined.blend"
LEATHER_ID = "c2674a427043db534e2408c447a7800dc3718a36aa40d33fff6ed7a3695c00f8"


class Surface:
    def __init__(self, name, rgb, rough, metal=0, coat=0):
        self.mat = bpy.data.materials.new(name)
        self.mat.use_nodes = True
        self.t = self.mat.node_tree
        self.bs = self.t.nodes["Principled BSDF"]
        self.mat.diffuse_color = (*rgb,1)
        for k,v in {"Base Color":(*rgb,1),"Roughness":rough,"Metallic":metal,
                    "Coat Weight":coat,"Coat Roughness":.30}.items():
            self.set(self.bs,k,v)
        self.coord = self.node("ShaderNodeTexCoord","Component coordinates / metres").outputs["Object"]

    def node(self, kind, label):
        n = self.t.nodes.new(kind)
        n.label = label
        return n

    def set(self,n,k,v):
        if isinstance(v,bpy.types.NodeSocket):
            self.t.links.new(v,n.inputs[k])
        else:
            n.inputs[k].default_value = v

    def noise(self,label,coord,scale,detail,dist=0):
        n = self.node("ShaderNodeTexNoise",label)
        for k,v in {"Vector":coord,"Scale":scale,"Detail":detail,"Distortion":dist}.items():
            self.set(n,k,v)
        return n

    def vec(self,op,a,b,label):
        n = self.node("ShaderNodeVectorMath",label)
        n.operation = op
        self.set(n,0,a); self.set(n,1,b)
        return n.outputs[0]

    def ramp(self,label,value,stops):
        n = self.node("ShaderNodeValToRGB",label)
        self.set(n,0,value)
        ramp = n.color_ramp
        ramp.interpolation = "EASE"
        for i,(p,c) in enumerate(stops):
            e = ramp.elements[i] if i < 2 else ramp.elements.new(p)
            e.position = p
            e.color = (*(c if isinstance(c,tuple) else (c,)*3),1)
        return n.outputs[0]

    def bump(self,fac,strength,depth):
        n = self.node("ShaderNodeBump","Shallow surface relief")
        for k,v in {"Height":fac,"Strength":strength,"Distance":depth}.items():
            self.set(n,k,v)
        self.set(self.bs,"Normal",n.outputs[0])

    def organize(self):
        # Layer the graphs from output backwards so the shader editor is usable.
        out = self.t.nodes["Material Output"]
        levels = {}
        def walk(n,d):
            if levels.get(n,-1)>=d: return
            levels[n]=d
            for i in n.inputs:
                for l in i.links: walk(l.from_node,d+1)
        walk(out,0)
        counts={}
        for n,d in levels.items():
            i=counts.get(d,0); counts[d]=i+1
            n.location=(-230*d,-290*i)
        return self.mat


def textured(name,rgb,rough,low,high,scale,relief,metal=0,coat=0):
    g = Surface(name,rgb,rough,metal,coat)
    if not metal:
        g.set(g.bs,"Specular IOR Level",.21 if name.startswith(("Cowl","Instruments","Cavities")) else .32)
    broad = g.noise("Moulding finish variation",g.coord,37,2.3).outputs["Fac"]
    g.set(g.bs,"Roughness",g.ramp("Local gloss",broad,[(.23,low),(.78,high)]))
    if relief:
        fine = g.noise("Fine stipple",g.coord,scale,2.2).outputs["Fac"]
        g.bump(fine,.17,relief)
    return g.organize()


def veneer(name,dash):
    g = Surface(name,(.064,.028,.014),.36,0,.20)
    # Length of the dashboard runs across X, console fore–aft along Y. Use
    # a common object-space field per cut, continuous across the deck polygons.
    long = (2.9,28,39) if dash else (31,3.6,15)
    pores = (55,820,1080) if dash else (910,68,300)
    warp = g.noise("Slow wandering cut",g.coord,8,2.6,.36).outputs["Color"]
    v = g.vec("ADD",g.coord,g.vec("MULTIPLY",warp,(.018,.022,.016),"Figure displacement"),"Curved grain coordinates")
    figure = g.noise("Sliced walnut figure",g.vec("MULTIPLY",v,long,"Along the cut"),2.5,3.2,.48).outputs["Fac"]
    tone = g.ramp("Heartwood / latewood",figure,[(.23,(.030,.014,.008)),(.78,(.102,.054,.028)),
                   (.45,(.052,.026,.015)),(.56,(.077,.038,.019)),(.61,(.055,.026,.013))])
    g.set(g.bs,"Base Color",tone)
    p = g.noise("Elongated open pores",g.vec("MULTIPLY",v,pores,"Pore direction"),1.6,1.9).outputs["Fac"]
    g.bump(p,.12,.000095)
    g.set(g.bs,"Roughness",g.ramp("Satin varnish",p,[(.25,.32),(.75,.43)]))
    g.set(g.bs,"Coat Roughness",.275)
    return g.organize()


def palette():
    assert sha256(LEATHER.read_bytes()).hexdigest() == LEATHER_ID
    with bpy.data.libraries.load(str(LEATHER),link=False) as (_,dst):
        dst.materials = ["Cognac • surrounds","Topstitch • warm tonal thread"]
    sample, thread = dst.materials
    m={}
    def hide(key,name,tone):
        h = sample.copy(); h.name = name
        f = h.node_tree.nodes["Cognac finish"]
        f.inputs["Hide tone"].default_value = (*tone,1)
        f.inputs["Perforation"].default_value = 0
        h.diffuse_color = (*tone,1); m[key] = h
    hide("dash","Dashboard / cognac hide",(.168,.077,.029))
    hide("console","Console / cognac hide",(.168,.077,.029))
    hide("rim","Steering / espresso-black wrap",(.026,.019,.015))
    hide("boot","Selector / soft black hide",(.018,.016,.015))
    thread.name="Console / tonal topstitch"
    m["ct"]=thread
    m["dt"]=thread.copy(); m["dt"].name="Dashboard / tonal topstitch"
    m["wt"]=textured("Steering / graphite thread",(.053,.042,.034),.58,.53,.64,0,0)
    m["dw"]=veneer("Dashboard / cross-car walnut",True)
    m["cw"]=veneer("Console / longitudinal walnut",False)
    for k,name,rgb,lo,hi,f,d in (
        ("upper","Cowl / low-glare black skin",(.019,.018,.018),.54,.65,1250,.00029),
        ("structure","Carriers / graphite moulding",(.022,.023,.024),.43,.54,1850,.00016),
        ("case","Controls / anthracite housing",(.027,.028,.030),.31,.41,2100,.00007),
        ("rubber","Switches / elastomer",(.031,.032,.034),.53,.64,2900,.00013),
        ("well","Cavities / charcoal lining",(.011,.012,.013),.62,.75,1600,.00019),
        ("airbag","Steering / grained airbag skin",(.032,.031,.030),.45,.56,1350,.00024),
        ("dial","Instruments / matte dial",(.013,.015,.018),.35,.43,2200,.00006),
        ("indices","Instruments / pale mineral indices",(.63,.64,.61),.36,.44,0,0),
        ("touch","Controller / etched touch surface",(.021,.023,.026),.30,.38,2700,.00004)):
        m[k]=textured(name,rgb,(lo+hi)/2,lo,hi,f,d)
    m["metal"]=textured("Details / satin nickel",(.46,.45,.43),.36,.33,.42,1900,.000035,.90)
    m["darkmetal"]=textured("Hardware / graphite anodised",(.14,.135,.13),.34,.29,.40,1600,.00004,.83)
    g=Surface("Display / smoked cover glass",(.006,.008,.011),.16,0,.70)
    g.set(g.bs,"IOR",1.51); g.set(g.bs,"Coat IOR",1.51); g.set(g.bs,"Coat Roughness",.092)
    m["glass"]=g.organize()
    return m


def role(n,old,group):
    if n.startswith("Console deck"): return {"decorative insert":"cw","edge transition":"darkmetal","recess":"well"}[old]
    if old=="recess": return "well"
    if n.startswith("Passenger fascia • inlaid"): return "dw"
    if n.startswith(("Display • blank","Cluster • neutral")) and old=="control face": return "glass"
    if n.startswith("Rim •"): return "rim"
    if n.startswith("Airbag pad"): return "airbag"
    if n.startswith(("Selector • ergonomic","Selector • shaped")): return "boot"
    if n.startswith("Controller • touch"): return "touch"
    if "stepped indices" in n or "pointer" in n or n.endswith(" hand"): return "indices"
    if n.startswith(("Left instrument","Right instrument","Timepiece")) and old=="control face": return "dial"
    if old=="padded surface": return "console" if group==2 or n.startswith("Stack heel") else "dash"
    if n.startswith(("Mode selector • fluted","Selector • collar","Lower spoke • wrapped","Passenger trim blade")): return "metal"
    if old=="edge transition": return "metal"
    if "recessed duct" in n or "fitted switch basket" in n: return "darkmetal"
    if n.startswith(("Cup retainer","Switch bank")) or " • key " in n or "shortcut" in n or "trigger" in n: return "rubber"
    if old=="upper cowl": return "upper"
    if n.startswith(("Thumb pod","Switchpack","Audio ","Display ","Grip ","Timepiece","Instrument ")) or old=="control face": return "case"
    return "structure"


def apply():
    from stitches import sew
    m = palette()
    for i,g in enumerate(GROUPS):
        for ob in bpy.data.collections[g].objects:
            for j,mat in enumerate(list(ob.data.materials)):
                ob.data.materials[j] = m[role(ob.name,mat.name.split(" • ")[-1],i)]
    sew(m)
    for key,mat in m.items():
        mat["R7C_region"] = key
