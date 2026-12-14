"""R8-E: opposite front door as a handed derivative of the owner-approved R4 refined master.
The whole R4 file (door, packed-reference review rig and ground) is reflected in the master's local X (front/rear of the door), so
the trim face stays at local -Y and the front edge changes side. Mesh winding is reversed together with its corner UVs (flip_normals),
so face normals, Solidify direction and UV-mapped finishes follow the reflection; camera and light transforms are conjugated
(M @ W @ M, a proper rotation) so each R4 review camera has an exact mirror. Materials, modifiers and stitch meshes are R4's own.
R4 itself is opened read-only and never saved.
Usage: blender -b --python build.py -- [--save]"""
import sys,json
from hashlib import sha256
from pathlib import Path
import bpy
from mathutils import Matrix,Vector
D=Path(__file__).resolve().parent;ST=D.parent
SRC=ST/"workspace/working_models/R4-front-door-refined.blend";SRC_ID="15bb8cecfdc0fff9d011bb159792a2076d24bfa67318a4f9198f992b64ec85e2"
OUT=D/"R8-E-front-door.blend";ROOT="R8_E_FRONT_DOOR_MASTER"
MIRROR=Matrix.Diagonal(Vector((-1,1,1,1)))
PLACEMENT={"yawDegrees":-90,"location":[.848,-.117,.190]}
assert sha256(SRC.read_bytes()).hexdigest()==SRC_ID,"R4 refined master changed"
bpy.ops.wm.open_mainfile(filepath=str(SRC))
root=bpy.data.collections["R4_FRONT_DOOR_MASTER"];root.name=ROOT
W={o.name:o.matrix_world.copy() for o in bpy.data.objects}
for o in bpy.data.objects:
    o.matrix_world=MIRROR@W[o.name]@MIRROR
    if o.type=="MESH":
        o.data.transform(MIRROR);o.data.flip_normals();o.data.update()
    o["R8E_handed_from"]="R4-front-door-refined"
    if "reference_pixel" in o:o["R8E_reference_pixel_mirrored"]=True
root["derived_from"]=json.dumps({"checkpoint":"R4-front-door-refined","sha256":SRC_ID,"operation":"reflect local X (diag -1,1,1) for every object; flip_normals per mesh; transforms conjugated"})
root["provisional_installed_transform"]=json.dumps(PLACEMENT)
root["reference_frame"]="AUTOLAB_SUV_FRONT_DOOR_PANEL_PRIMARY_01.jpg mirrored horizontally (R4 analytical frame reflected in local x)"
root["handedness"]="opposite front door (+X, driver side of the provisional cabin) of the R4 master placed at -X; front edge on the opposite local-x side"
root["checkpoint"]="R8-E • handed opposite front door derived from approved R4 refined; owner visual review pending"
if "--save" in sys.argv:
    assert not OUT.exists(),"refusing to overwrite an existing R8-E master"
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT))
    print("saved",OUT,sha256(OUT.read_bytes()).hexdigest())
