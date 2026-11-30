"""Derive a new B master from the exact approved A bytes; never save back."""
from hashlib import sha256
from pathlib import Path
import sys
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
import workshop as w


def build(dest):
    source=w.A/"R7-A-cockpit.blend"
    identity=sha256(source.read_bytes()).hexdigest()
    assert identity=="b8c270adc305dc571811f1b4ced18be2282f0284d5ffa0e569f4b11fcfcbfa02"
    if dest.exists() or dest.suffix!=".blend":raise ValueError("Use a new Blender output path")
    w.bpy.ops.wm.open_mainfile(filepath=str(source))
    w.bind()
    import instruments as i
    import tunnel as t
    from views import cameras
    w.hood();w.wheel_core();w.joints()
    i.instruments();i.handwheel();t.deck_skin();t.console_controls()
    cameras()
    root=w.bpy.data.collections["R7_A_COCKPIT_MASTER"]
    root.name="R7_B_COCKPIT_MASTER";root["sourceSha256"]=identity
    root["checkpoint"]="R7-B • detailed neutral construction; visual decision pending"
    w.bpy.context.view_layer.update()
    w.bpy.ops.outliner.orphans_purge(do_recursive=True)
    w.bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)


if __name__=="__main__":build(Path(sys.argv[sys.argv.index("--")+1]).resolve())
