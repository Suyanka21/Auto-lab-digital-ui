# R7-C1 · cockpit finish refinement

**Owner visual decision pending.** This is an editable offline derivative of the [frozen R7-C master](../R7-C/), not a replacement or a runtime export. Open [the master](R7-C1-cockpit.blend) in Blender 5.2.2 LTS. In the [review packet](R7-C1-review.zip) start with `sheets/walnut.jpg` (production finish above, constant-material control below) and `sheets/cabin.jpg` (seat context). [Inspection and material audit](INSPECTION.md) · [exact mesh/parameter delta](checks.json) · [Blender audit](audit.json) · [published checksums](SHA256SUMS).

The root is `R7_C1_COCKPIT_MASTER`. Dashboard, wheel and console remain separate collections. The rig is outside the root. The frozen R5-D/R6-B-refined seats and R4 door are appended for contextual renders only. No GLB or application changes. Future enclosed-cabin requirements are [roadmap only](../../docs/3d-roadmap/FULL_CABIN_EXPANSION_ROADMAP.md).

## Independent retrieval and rebuild

From a clean clone of the development branch, use Bash, Git LFS, Blender **5.2.2 LTS d13f752e3b9c**, Python 3/Pillow with lossless WebP, DejaVu Sans, and a fresh work directory. Run from the repository root:

```bash
set -eu
export OPENBLAS_NUM_THREADS=1
B=blender; D=3d/R7-C1; C=3d/R7-C
OLD="$C/R7-C-cockpit.blend"; NEW="$D/R7-C1-cockpit.blend"
W=$(mktemp -d)
git lfs install --local
git lfs pull --include='3d/R7-C1/*.blend,3d/R7-C/*.blend,3d/R7-B/*.blend,3d/R7-A/*.blend,3d/R5-C-refined/*.blend,3d/R5-D/*.blend,3d/R6-B-refined/*.blend,3d/workspace/working_models/R4-front-door-refined.blend' --exclude=''
for d in 3d/R7-A 3d/R7-B "$C" "$D"; do sha256sum -c "$d/SHA256SUMS"; done
python3 "$D/review.py" verify "$D/R7-C1-review.zip"
run() { "$B" -b "$1" -t 2 --python-exit-code 1 -P "$2" -- "${@:3}"; }
"$B" -b -t 2 --python-exit-code 1 -P "$D/refine.py" -- "$W/rebuilt.blend"
for m in "$NEW" "$W/rebuilt.blend"; do
  check="$W/$(basename "$m").json"
  run "$m" "$D/validate.py" "$check"
  cmp "$D/checks.json" "$check"
done
run "$NEW" .agents/skills/autolab-premium-cabin-modeling/scripts/audit_master.py \
  --collection R7_C1_COCKPIT_MASTER --report "$W/audit.json"
```

The serialized master checksum verifies downloaded bytes; compare the validated *data*, not save-file bytes, on rebuild. For the generic audit, disregard only the `source` path prefix, which depends on the checkout. The assembly test uses the frozen source hashes, casts rays into the actual wells/joints and compares geometric and measurement digests against R7-C.

## Recreate the comparison evidence

The six inherited before views are decoded losslessly from the hash-checked R7-C packet, not rerendered under different conditions. New renders use the same CPU Cycles studio, cameras, seed, exposure and AgX look. All native output is lossless; only labelled sheets resize/crop it. No photographic or reference composites. Run **one Blender process at a time**, including the assembly validator, on memory-limited machines.

```bash
python3 "$D/review.py" baseline "$W"
for stage in before after; do
  m="$OLD"; if [ "$stage" = after ]; then m="$NEW"; fi
  for v in plain junction; do run "$m" "$D/study.py" "$W/$stage-study" "$v"; done
  run "$m" "$D/coupons.py" "$W/$stage-coupons"
done
for v in controls primary driver wheel-centre clay context; do
  run "$NEW" "$C/render.py" "$W/final" "$v"
done
python3 "$D/review.py" build "$W" "$W/review.zip"
python3 "$D/review.py" verify "$W/review.zip" --raw "$W"
```

`study.py` renders one fixed material-continuity camera and one native-density crop from the controls camera using an untextured Principled material on **only** the walnut. `coupons.py` renders material transfers onto one test pad in memory; those images are diagnostics, not additional cabin parts. The original master shaders and lights are never saved from either test.
