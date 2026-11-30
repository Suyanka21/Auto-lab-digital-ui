# R7-A · coordinated cockpit form

**Owner visual decision pending.** The [editable master](R7-A-cockpit.blend) opens on the elevated assembly camera. Use the Outliner’s **R7_A_COCKPIT_MASTER** collection to isolate the dashboard, wheel or tunnel. The three groups share cabin world coordinates and have independent mesh data. The camera's disabled background guide contains the packed primary; no reference photograph is applied to the geometry.

The [reference assessment](REFERENCE.md) identifies visible authority, contradictions and unsupported equipment. See the [inspection](INSPECTION.md), [static measurements](checks.json), [review packet](R7-A-review.zip) and [hashes](SHA256SUMS). Historical R4–R6 masters are read-only contextual inputs, not nested dependencies of the editable cockpit. [R6-B-refined approval](../handover/R6-B-refined-APPROVAL.md) is a separate owner record.

## Reproduce

Run from the repository root using Blender **5.2.2 LTS** (`d13f752e3b9c`), Node 22, Git LFS and Python 3 with Pillow's lossless WebP support. `npm ci` is required only to decode the existing production geometry for the matched baseline; the form builder does not read or write a GLB. Use fresh output paths.

```bash
set -eu
B=blender
D=3d/R7-A
W=$(mktemp -d)
M="$W/cockpit.blend"
git lfs pull --include='3d/R7-A/*.blend,3d/R5-D/*.blend,3d/R6-B-refined/*.blend,3d/workspace/working_models/R4-front-door-refined.blend' --exclude=''
sha256sum -c "$D/SHA256SUMS"
"$B" -b -t 2 --python-exit-code 1 -P "$D/cockpit.py" -- "$M"
OPENBLAS_NUM_THREADS=1 "$B" -b "$M" -t 2 --python-exit-code 1 -P "$D/check.py" -- "$W/checks.json"
cmp "$D/checks.json" "$W/checks.json"
"$B" -b "$M" -t 2 --python-exit-code 1 -P .agents/skills/autolab-premium-cabin-modeling/scripts/audit_master.py -- --collection R7_A_COCKPIT_MASTER --report "$W/audit.json"
npm ci
node 3d/R5-A/read-cabin.mjs "$W/cabin.json"
"$B" -b "$M" -t 2 --python-exit-code 1 -P "$D/review_rig.py" -- "$W/native" overview driver rear-eye face passenger context side dashboard wheel console wheel-side wheel-back wheel-oblique clay baseline --decoded "$W/cabin.json"
python3 "$D/evidence.py" build "$W/native" "$W/audit.json" "$W/review.zip"
```

The form builder starts in an empty scene. The checker appends frozen master collections into memory, instances the seat rows at identity and rotates/translates one door; it never saves. Checks include an evaluated geometry digest, source hashes, seat-envelope regression, ray hits on both instruments and both well floors, and BVH intersection tests between component groups and the contextual geometry. Reports do not certify exhaustive internal self-intersection, solids containment, UV bake quality or physical fit.

**Independent retrieval:** clone the development branch into an empty directory with LFS smudging disabled, then run the LFS pull and SHA-256 commands above. Reopen the **retrieved** master for the checker and audit (`M="$D/R7-A-cockpit.blend"`, no build step). Run `python3 "$D/evidence.py" verify "$D/R7-A-review.zip"`; `--raw /path/to/native` additionally compares every decoded pixel with the original native PNGs. A clean rebuild is compared by evaluated form/measurement digest, not by Blender’s serialized file bytes.

**Rendering:** 15 CPU Cycles views, seed 17, 24 maximum samples, denoising, AgX Medium High Contrast. Baseline and new single-clay use the exact same overview camera, three area lights and material override. The eye views use separate fixed 21/22 mm inspection cameras; none change viewer settings. All form colours are neutral. The contextual seat and door materials belong to their frozen masters. No R7-B detailing, R7-C finishes, runtime work, deployment or promotion.
