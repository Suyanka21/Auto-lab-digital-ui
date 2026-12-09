"""R8-C editable finishes. Leather and thread are copies of the approved R5-C-refined graphs (same dye as the seat
surrounds and the R7-C1 cockpit hides); moulding, metal, walnut and cavity graphs reuse the approved R7-C functions.
All finishes are procedural node graphs in object-space metres: nothing is baked into geometry, UVs or images."""
import ast
from hashlib import sha256
from pathlib import Path
import bpy
D=Path(__file__).resolve().parent;ST=D.parent
LEATHER=ST/"R5-C-refined/R5-front-seat-refined.blend";LEATHER_ID="c2674a427043db534e2408c447a7800dc3718a36aa40d33fff6ed7a3695c00f8"
R7C=ST/"R7-C/finishes.py"
ns={"bpy":bpy}
tree=ast.parse(R7C.read_text());want={"Surface","textured","veneer"}
defs=[n for n in tree.body if isinstance(n,(ast.ClassDef,ast.FunctionDef)) and n.name in want];assert {n.name for n in defs}==want
exec(compile(ast.Module(body=defs,type_ignores=[]),str(R7C),"exec"),ns)
Surface,textured,veneer=ns["Surface"],ns["textured"],ns["veneer"]

def math_node(g,op,a,b=None,label=""):
    n=g.node("ShaderNodeMath",label);n.operation=op;g.set(n,0,a)
    if b is not None:g.set(n,1,b)
    return n.outputs[0]

def grille():
    g=Surface("Speaker / perforated graphite grille",(.055,.056,.060),.42,.78)
    sep=g.node("ShaderNodeSeparateXYZ","Grille plane (object X/Z, metres)");g.set(sep,0,g.coord)
    P,R=.0021,.00074
    X=math_node(g,"DIVIDE",sep.outputs["X"],P,"Hole columns");Z=math_node(g,"DIVIDE",sep.outputs["Z"],P*.866,"Hole rows")
    row=math_node(g,"FLOOR",Z,None,"Row index");odd=math_node(g,"MULTIPLY",math_node(g,"PINGPONG",row,1),.5,"Stagger alternate rows")
    fx=math_node(g,"SUBTRACT",math_node(g,"FRACT",math_node(g,"ADD",X,odd)),.5);fz=math_node(g,"SUBTRACT",math_node(g,"FRACT",Z),.5)
    d=math_node(g,"SQRT",math_node(g,"ADD",math_node(g,"POWER",fx,2),math_node(g,"POWER",math_node(g,"MULTIPLY",fz,.866),2)))
    g.set(g.bs,"Alpha",math_node(g,"GREATER_THAN",math_node(g,"MULTIPLY",d,P,"Distance to hole centre (m)"),R,"Metal between punched holes"))
    broad=g.noise("Finish variation",g.coord,40,2.0).outputs["Fac"];g.set(g.bs,"Roughness",g.ramp("Local gloss",broad,[(.25,.38),(.75,.47)]))
    return g.organize()

def cloth(name,rgb,sheen,scale):
    g=Surface(name,rgb,.92);g.set(g.bs,"Sheen Weight",sheen);g.set(g.bs,"Sheen Roughness",.5);g.set(g.bs,"Sheen Tint",(.16,.16,.17,1));g.set(g.bs,"Specular IOR Level",.18)
    g.bump(g.noise("Fibre texture",g.coord,scale,2.0).outputs["Fac"],.22,.00006);return g.organize()

def lens():
    g=Surface("Courtesy lamp / frosted diffuser",(.60,.59,.56),.42);g.set(g.bs,"Transmission Weight",.50);g.set(g.bs,"IOR",1.49)
    g.bump(g.noise("Frosted moulding",g.coord,5200,1.5).outputs["Fac"],.10,.00002);return g.organize()

def palette():
    assert sha256(LEATHER.read_bytes()).hexdigest()==LEATHER_ID,"R5-C-refined changed"
    with bpy.data.libraries.load(str(LEATHER),link=False) as (_,dst):dst.materials=["Cognac • surrounds","Topstitch • warm tonal thread"]
    sample,thread=dst.materials;m={}
    def hide(key,name,tone=None):
        h=sample.copy();h.name=name;f=h.node_tree.nodes["Cognac finish"];f.inputs["Perforation"].default_value=0
        if tone:f.inputs["Hide tone"].default_value=(*tone,1)
        h.diffuse_color=tuple(f.inputs["Hide tone"].default_value);m[key]=h
    hide("cognac","Door / cognac hide")
    hide("black_hide","Door upper / black hide",(.019,.018,.018))
    thread.name="Door / tonal double stitch";m["thread"]=thread
    m["walnut"]=veneer("Door / walnut along the door",True)
    m["moulding"]=textured("Door carrier / graphite moulding",(.022,.023,.024),.485,.43,.54,1850,.00016)
    m["recess"]=textured("Cavities / door charcoal lining",(.011,.012,.013),.685,.62,.75,1600,.00019)
    m["metal"]=textured("Door trim / satin nickel",(.46,.45,.43),.36,.33,.42,1900,.000035,.90)
    m["switch"]=textured("Window switch / satin elastomer",(.031,.032,.034),.585,.53,.64,2900,.00013)
    m["switch_housing"]=textured("Switch housing / gloss black",(.010,.010,.011),.14,.12,.17,0,0,0,.55)
    m["grille"]=grille()
    m["acoustic"]=cloth("Speaker / black acoustic cloth",(.008,.008,.009),.35,5200)
    m["pocket"]=cloth("Pocket / flocked lining",(.011,.011,.012),.55,3600)
    m["lens"]=lens()
    sample.user_clear();bpy.data.materials.remove(sample)
    return m

REGION={"cognac":"upholstery_primary","black_hide":"upholstery_secondary","thread":"stitching","walnut":"trim","moulding":"structure",
        "recess":"recess","metal":"metal","switch":"switchgear","switch_housing":"switchgear","grille":"speaker","acoustic":"speaker",
        "pocket":"recess","lens":"lens"}
DEFAULT={"upholstery_primary":"cognac","upholstery_secondary":"black_hide","stitching":"thread","trim":"walnut","structure":"moulding",
         "recess":"recess","metal":"metal","switchgear":"switch","speaker":"grille","lens":"lens"}
OVERRIDE={"Pocket_inner_skin_and_floor":"pocket","Acoustic_backing":"acoustic","Passenger_switch_tray":"switch_housing"}

def apply(changes):
    m=palette();old={x for x in bpy.data.materials if "R8A_region" in x};used={}
    for k,x in m.items():x["R8C_region"]=REGION[k];x["R8C_finish"]=k
    retag={}
    root=bpy.data.collections["R8_C_REAR_DOOR_MASTER"]
    for o in sorted(root.all_objects,key=lambda o:o.name):
        if o.type!="MESH":continue
        key=OVERRIDE.get(o.name,DEFAULT[o["R8A_region"]])
        if REGION[key]!=o["R8A_region"]:retag[o.name]=[o["R8A_region"],REGION[key]];o["R8A_region"]=REGION[key]
        for s in o.material_slots:s.material=m[key]
        used.setdefault(key,[]).append(o.name)
    for x in old:bpy.data.materials.remove(x)
    assert set(used)==set(m),set(m)-set(used)
    return {"materials":{k:{"material":m[k].name,"region":REGION[k],"objects":sorted(v)} for k,v in used.items()},"retagged":retag,
            "leatherSource":{"file":"R5-C-refined/R5-front-seat-refined.blend","sha256":LEATHER_ID,"material":"Cognac • surrounds"}}
