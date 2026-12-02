# R7-C · premium cockpit material master

**Owner review pending.** Open the [editable Blender master](R7-C-cockpit.blend) in Blender 5.2.2 LTS. Start with **sheets/primary.jpg**, **sheets/corrections.jpg** and **sheets/cabin.jpg** in the [review packet](R7-C-review.zip). [Inspection](INSPECTION.md) separates visible differences from measured checks. [Material map](MATERIALS.md) explains which regions can change independently here, and which the current showroom would have to share. [Checksums](SHA256SUMS).

The dashboard, wheel/column and tunnel are separate collections under `R7_C_COCKPIT_MASTER`. The comparison rig is outside that collection. The earlier seat, bench and door files are not linked dependencies of the saved master; context views append frozen instances in memory only. Units and object transforms are unchanged (+X driver, −Y forward, +Z up). Geometry, material slots and shader nodes are editable. No add-on or external material image is required.

**Design authority:** [bespoke dashboard primary](../../AUTOLAB_INTERIOR_3D_REFERENCE_PACK/05_DASHBOARD_AND_CONSOLE/PRIMARY/AUTOLAB_SUV_DASHBOARD_CONSOLE_PRIMARY_01.jpg). The brow/cowl remains black; the padded shelf, lower passenger upholstery, rising console rails and split lid are cognac. Off screens and unbranded instruments are intentional. The [refined seat master](../R5-C-refined/) supplies the plain leather and tonal thread; the walnut and other cockpit shaders are authored here. Nothing from the photographic gallery was copied into a material.

## Reproduce from an independent clone

Use an empty checkout of `devin/r5-a-front-seat-form`, Git LFS, Blender 5.2.2 LTS (build `d13f752e3b9c`), Python/Pillow with WebP and DejaVu Sans. Run commands from the root. Model builders and native render destinations refuse to overwrite. Do not run old production finalizers.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1
B=blender
D=3d/R7-C
PREV=3d/R7-B/R7-B-cockpit.blend
W=$(mktemp -d)
git lfs pull --include='3d/R7-C/*.blend,3d/R7-B/*.blend,3d/R7-A/*.blend,3d/R5-C-refined/*.blend,3d/R5-D/*.blend,3d/R6-B-refined/*.blend,3d/workspace/working_models/R4-front-door-refined.blend' --exclude=''
sha256sum -c 3d/R7-A/SHA256SUMS
sha256sum -c 3d/R7-B/SHA256SUMS
sha256sum -c "$D/SHA256SUMS"
python3 "$D/packet.py" verify "$D/R7-C-review.zip"

run() { "$B" -b "$1" -t 2 --python-exit-code 1 -P "$2" -- "${@:3}"; }
"$B" -b -t 2 --python-exit-code 1 -P "$D/build.py" -- "$W/rebuilt.blend"
for entry in "$D/R7-C-cockpit.blend" "$W/rebuilt.blend"; do
  dest="$W/$(basename "$entry").json"
  run "$entry" "$D/inspect_master.py" "$dest"
  cmp "$dest" "$D/checks.json"
done
run "$D/R7-C-cockpit.blend" .agents/skills/autolab-premium-cabin-modeling/scripts/audit_master.py \
    --collection R7_C_COCKPIT_MASTER --report "$W/retrieved-audit.json"
```

Use **Bash** for the `run` helper. Serialized rebuild hashes may differ: the published hash checks downloaded bytes; the independent rebuild check compares evaluated geometry, object stations, material assignments, graph signatures, thread counts and static assembly measurements.

## Reproduce review evidence

```sh
mkdir "$W/native"
python3 "$D/packet.py" baseline "$W/native"
run "$PREV" "$D/lab.py" "$W/native/lab.png"
"$B" -b -t 2 --python-exit-code 1 -P "$D/build.py" -- "$W/fair.blend" --neutral
run "$W/fair.blend" 3d/R7-B/views.py "$W/fair" wheel-centre junction
for v in wheel-centre junction; do cp "$W/fair/$v.png" "$W/native/fair-$v.png"; done
for v in primary driver wheel-oblique wheel-centre cluster stack controls armrest rear-outlet veneer context clay; do
  run "$D/R7-C-cockpit.blend" "$D/render.py" "$W/native" "$v"
done
python3 "$D/packet.py" build "$W/native" "$W/review.zip"
python3 "$D/packet.py" verify "$W/review.zip" --raw "$W/native"
```

Run one Blender process at a time on a memory-limited machine. R7-C finish views use CPU Cycles, denoising, 40 samples, the inherited studio lights, seed, exposure and AgX look. The two corrected clay macros use the R7-B renderer and its 24-sample settings. Four before views are decoded **losslessly from the checksum-verified R7-B packet**, not approximated with new lighting. The single-grey overview includes the thread geometry. The sample tiles are a material diagnostic, not photographed samples. Neither a render nor a static mesh check verifies showroom equivalence, manufacturing fit or ergonomics. No runtime delivery is included.
