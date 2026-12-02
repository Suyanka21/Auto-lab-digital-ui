"""Matched R7-C/C1 junction, or isolate deck normals with a constant material."""
from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from shared import bpy, DECK, regions
from render import render


def study(out,name):
    if name=="junction":
        render(out,[name],False)
        return
    assert name=="plain"
    deck=bpy.data.objects[DECK]
    i=list(deck.data.materials).index(regions()["cw"])
    m=bpy.data.materials.new("Test only • constant grey")
    m.use_nodes=True
    bs=m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value=(.09,.09,.09,1)
    bs.inputs["Roughness"].default_value=.32
    deck.data.materials[i]=m
    # Render a crop at original pixel density, without changing camera or studio.
    r=bpy.context.scene.render
    r.use_border=True;r.use_crop_to_border=True
    r.border_min_x=.125;r.border_max_x=.5
    r.border_min_y=.09;r.border_max_y=.47
    dest=out/"plain.png"
    if dest.exists():raise FileExistsError(dest)
    render(out,["controls"],False)
    (out/"controls.png").rename(dest)


if __name__=="__main__":study(Path(sys.argv[-2]),sys.argv[-1])
