# R7-B · detailed cockpit construction

**Pending owner visual review.** Open the [independent editable master](R7-B-cockpit.blend) in Blender **5.2.2 LTS**. Under `R7_B_COCKPIT_MASTER`, the dashboard, wheel/column and centre console remain three independently editable collections in the approved cabin coordinates (metres, +X driver, −Y forward, +Z up). The inspection rig is separate. The scene contains no external seat, bench or door dependency; contextual masters are loaded only for checks and rendering.

Start with `sheets/primary.jpg` and `sheets/before-after.jpg` in the [review packet](R7-B-review.zip). See the [inspection and discrepancies](INSPECTION.md), [machine-readable measurements](checks.json), [source and packet hashes](SHA256SUMS), [R7-A owner decision](../handover/R7-A-APPROVAL.md) and [reference map](../R7-A/REFERENCE.md).

**Design basis.** [05 primary](../../AUTOLAB_INTERIOR_3D_REFERENCE_PACK/05_DASHBOARD_AND_CONSOLE/PRIMARY/AUTOLAB_SUV_DASHBOARD_CONSOLE_PRIMARY_01.jpg) governs the visor, three-spoke shield, split lid, console handedness and connected cup opening. Original gallery 33, 34 and 35 corroborate spoke backs, selector/control separation, radial controls and vent construction. They are internal modelling evidence, not distributed textures. The row counts, switch functions, concealed ducts, uncalibrated camera projection and installation dimensions are not established by those images. No manufacturer identity, equipment claim, screen artwork or final finish.

## Reproduce

Use Git LFS, Blender 5.2.2 (`d13f752e3b9c`), Python 3/Pillow with lossless WebP support, and DejaVu Sans. No add-on, network asset, GLB decode or application build is required. From the repository root:

```bash
set -eu
export OPENBLAS_NUM_THREADS=1
B=blender
D=3d/R7-B
A=3d/R7-A/R7-A-cockpit.blend
W=$(mktemp -d)
M="$W/rebuilt.blend"
git lfs pull --include='3d/R7-B/*.blend,3d/R7-A/*.blend,3d/R5-D/*.blend,3d/R6-B-refined/*.blend,3d/workspace/working_models/R4-front-door-refined.blend' --exclude=''
sha256sum -c 3d/R7-A/SHA256SUMS
sha256sum -c "$D/SHA256SUMS"
"$B" -b -t 2 --python-exit-code 1 -P "$D/build.py" -- "$M"
"$B" -b "$M" -t 2 --python-exit-code 1 -P "$D/inspect_cockpit.py" -- "$W/checks.json"
cmp "$W/checks.json" "$D/checks.json"
"$B" -b "$M" -t 2 --python-exit-code 1 -P .agents/skills/autolab-premium-cabin-modeling/scripts/audit_master.py -- --collection R7_B_COCKPIT_MASTER --report "$W/audit.json"
"$B" -b "$M" -t 2 --python-exit-code 1 -P "$D/views.py" -- "$W/native" primary wheel wheel-side wheel-oblique wheel-centre spoke stack duct controls junction brow side-pocket rear-outlet clay
"$B" -b "$M" -t 2 --python-exit-code 1 -P "$D/views.py" -- "$W/native" context driver
"$B" -b "$A" -t 2 --python-exit-code 1 -P "$D/views.py" -- "$W/native" before-primary before-wheel before-junction before-stack before-brow
python3 "$D/evidence.py" build "$W/native" "$W/audit.json" "$W/review.zip"
```

The builder verifies the source SHA-256 **before** opening R7-A, changes selected cages and replaces selected parts in memory, then saves only to a fresh path. The check compares canonical evaluated faces/positions/material assignments across rebuilds, not serialized Blender byte order. Source identity in the packet refers to the published masters, not a possibly byte-different rebuild.

**Verify the publication independently:** clone the branch with `GIT_LFS_SKIP_SMUDGE=1` into an empty directory. Run the LFS and hash commands above. Set `M="$D/R7-B-cockpit.blend"` and use fresh report destinations for the checker and audit. Run `python3 "$D/evidence.py" verify "$D/R7-B-review.zip"` (add `--raw /path/to/original/native` to compare every decoded RGB pixel). Run Blender jobs sequentially on a memory-limited machine.

All R7-B renders use CPU Cycles, 24 samples, denoising and neutral diagnostic materials. The primary, wheel, junction, stack and brow pairs share cameras, inherited studio lights, exposure and AgX colour management with R7-A. The single-clay view uses one material override; contextual seat and door finishes are from the frozen masters. These renders do not establish runtime equivalence, installed fit or material quality. No production files or earlier checkpoints are build outputs. Stop before final decorative materials.
