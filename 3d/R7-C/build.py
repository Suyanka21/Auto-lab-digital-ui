"""Build with Blender 5.2.2 LTS. Always use a fresh output path."""
from pathlib import Path
from hashlib import sha256
import sys
sys.dont_write_bytecode = True
D = Path(__file__).resolve().parent
sys.path.insert(0, str(D))
from geometry import B, SOURCE, bpy, crown, landing


def build(dest, neutral=False):
    source = B/"R7-B-cockpit.blend"
    assert sha256(source.read_bytes()).hexdigest() == SOURCE
    if dest.exists() or dest.suffix != ".blend":
        raise ValueError("Use a new .blend path")
    bpy.ops.wm.open_mainfile(filepath=str(source))
    crown()
    landing()
    root = bpy.data.collections["R7_B_COCKPIT_MASTER"]
    root.name = "R7_C_COCKPIT_MASTER"
    root["r7bSha256"] = SOURCE
    root["checkpoint"] = "R7-C • premium materials; owner review pending"
    if not neutral:
        from finishes import apply
        apply()
    bpy.context.scene.camera = bpy.data.objects["R7 / primary"]
    bpy.context.view_layer.update()
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(dest), compress=True)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--")+1:]
    build(Path(args[0]).resolve(), "--neutral" in args)
