"""R8-D: opposite rear door as a handed derivative of the owner-approved R8-C master.
Every R8-C mesh is reflected in the master's local X (front/rear of the door), so the interior face stays at local -Y and the
front edge moves to local +X. Mesh winding is reversed with its corner UVs (flip_normals), so face normals, Solidify direction
and object-space material coordinates follow the reflection. Materials, regions, modifiers and stitch meshes are R8-C's own.
Usage: blender -b --python build.py -- [--save]"""
import sys,json
from hashlib import sha256
from pathlib import Path
import bpy
from mathutils import Matrix,Vector
D=Path(__file__).resolve().parent;ST=D.parent
SRC=ST/"R8-C/R8-C-rear-door.blend";SRC_ID="13e524eccf0d95f13d1fc7af1823d93c13370b0f0a3dd25ffbed2e429d2c9a1d"
OUT=D/"R8-D-rear-door.blend";ROOT="R8_D_REAR_DOOR_MASTER"
MIRROR=Matrix.Diagonal(Vector((-1,1,1,1)))
PLACEMENT={"yawDegrees":-90,"location":[.905,1.056,.361]}
assert sha256(SRC.read_bytes()).hexdigest()==SRC_ID,"R8-C master changed"
bpy.ops.wm.open_mainfile(filepath=str(SRC))
root=bpy.data.collections["R8_C_REAR_DOOR_MASTER"];root.name=ROOT
for o in root.all_objects:
    o.matrix_world=MIRROR@o.matrix_world@MIRROR
    if o.type=="MESH":
        o.data.transform(MIRROR);o.data.flip_normals();o.data.update()
    o["R8D_handed_from"]="R8-C"
    if "reference_pixel" in o:o["R8D_reference_pixel_mirrored"]=True
root["derived_from"]=json.dumps({"checkpoint":"R8-C","sha256":SRC_ID,"operation":"reflect local X (diag -1,1,1); flip_normals per mesh; transforms conjugated"})
root["provisional_installed_transform"]=json.dumps(PLACEMENT)
root["reference_frame"]="1200x670 resize of AUTOLAB_SUV_REAR_DOOR_PANEL_PRIMARY_01.jpg, mirrored horizontally (local x = -(px-620)*0.0012)"
root["handedness"]="opposite rear door (driver side, +X) of the R8-C passenger-side master; front edge at local +X"
root["checkpoint"]="R8-D • handed opposite rear door derived from approved R8-C; owner visual review pending"
if "--save" in sys.argv:
    assert not OUT.exists(),"refusing to overwrite an existing R8-D master"
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT))
    print("saved",OUT,sha256(OUT.read_bytes()).hexdigest())
