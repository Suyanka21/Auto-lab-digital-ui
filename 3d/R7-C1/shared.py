from hashlib import sha256
from pathlib import Path
import sys
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent
C=D.parent/"R7-C"
sys.path.insert(0,str(C))
from geometry import bpy, GROUPS
from inspect_master import graph_id, DECK
from finishes import LEATHER, LEATHER_ID
from review_rig import SOURCES

SOURCE=C/"R7-C-cockpit.blend"
SOURCE_ID="5abb852f639357233ff4eea018bb63fbd7ec9b51c1f739262594b8b7d26e546f"
MASTER=D/"R7-C1-cockpit.blend"
OLD_ROOT="R7_C_COCKPIT_MASTER"
ROOT="R7_C1_COCKPIT_MASTER"


def regions():
    return {m["R7C_region"]:m for m in bpy.data.materials if "R7C_region" in m}


def seat_mat(path,digest):
    assert sha256(path.read_bytes()).hexdigest()==digest
    with bpy.data.libraries.load(str(path),link=False) as (_,dst):
        dst.materials=["Cognac • surrounds"]
    return dst.materials[0]


def tone(m):
    return m.node_tree.nodes["Cognac finish"].inputs["Hide tone"]
