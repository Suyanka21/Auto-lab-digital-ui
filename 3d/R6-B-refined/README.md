# R6-B-refined · Centre integration and lower inserts

**Awaiting owner visual approval.** This is one refinement of the [preserved R6-B construction checkpoint](../R6-B/README.md), not a new bench, production asset or approved design. Open the [review packet](R6-B-refined-review.zip): `sheets/bench.jpg` compares the front and three-quarter views. `sheets/primary.jpg` compares the approved design with the straight-on elevation; `sheets/details.jpg` and `sheets/placement.jpg` compare the close-ups and five-seat context. The six `views/` images preserve the full-resolution refined Cycles pixels. [Inspection and limits](INSPECTION.md) · [Measured changes](checks.json).

## Editing the master

Open the [Blender master](R6-B-refined-rear-bench.blend), expand `R6_REAR_BENCH_MASTER`, then:

| Area | Editable construction |
| --- | --- |
| Centre | The plain stowed leaf, lower bolster and headrest bridge use the same tapered edge profile. The pull and two removable side stitch runs follow the leaf. The original R6-B facing strips remain hidden in the construction-guide collection. There is no engineered fold. |
| Outer backs | Each side keeps its 13 R6-B panels. Both lumbar channels extend with their pad ends. The wing join turns upward sooner, without relocating the headrests or raising the backrests. |
| Cushions | Each retains six pieces. The centre saddle and cheeks meet on a common surface with less visible quilting; the inboard front edges carry through the joins. Three separate cushions and receiver wells remain. |
| Materials | The same six independent `Rear • LH/RH Yoke`, `Lumbar` and `Waterfall` materials use the approved front-seat finish. Toggle **Perforation** in the **Cognac finish** group. Plain surrounds stay plain. The fitted thread curves remain separately editable. |

Freehand changes to panel borders may require refitting adjacent edges and thread. For reproducible changes, edit the common profiles in [refine.py](refine.py) and build to a fresh destination. The master contains the approved primary; the render script loads the unchanged R5-D pair and cockpit for the cabin view only.

## Reproduce, inspect and verify

From repository root, use Blender **5.2.2 LTS**, Git LFS and Python with **Pillow 12.3.0** (lossless WebP enabled). The exact R6-B source hash is required. Do not overwrite either published master. The existing R6-B renderer is intentionally reused so both stages use the same cameras, resolution, lights, AgX settings and 40 Cycles samples.

```bash
set -eu
B=blender
D=3d/R6-B-refined
W=$(mktemp -d)
H=.agents/skills/autolab-premium-cabin-modeling/scripts
git lfs pull --include='3d/R6-B-refined/*.blend,3d/R6-B/*.blend,3d/R6-A/*.blend,3d/R5-D/*.blend,3d/R5-C-refined/*.blend' --exclude=''
sha256sum -c "$D/SHA256SUMS" 3d/R6-B/SHA256SUMS 3d/R6-A/SHA256SUMS 3d/R5-D/SHA256SUMS 3d/R5-C-refined/SHA256SUMS
M="$W/R6-B-refined-rear-bench.blend"
"$B" -b 3d/R6-B/R6-B-rear-bench.blend -t 2 --python-exit-code 1 -P "$D/refine.py" -- "$M"
"$B" -b "$M" -t 2 --python-exit-code 1 -P "$D/check_refinement.py" -- "$W/checks.json"
cmp "$D/checks.json" "$W/checks.json"
"$B" -b "$M" -t 2 --python-exit-code 1 -P "$H/audit_master.py" -- --collection R6_REAR_BENCH_MASTER --report "$W/audit.json"
"$B" -b "$M" -t 2 --python-exit-code 1 -P 3d/R6-B/render.py -- "$W/native" front three-quarter armrest backrest cabin construction
python3 "$D/evidence.py" build "$W/native" "$W/audit.json" "$W/review.zip"
```

For independent retrieval, start in an empty directory and clone `https://github.com/Suyanka21/Auto-lab-digital-ui.git` with `GIT_LFS_SKIP_SMUDGE=1`, `--single-branch --branch devin/r5-a-front-seat-form`. Run the LFS pull and checksum commands there. Set `M="$D/R6-B-refined-rear-bench.blend"` and run the fresh-open comparison and audit without rebuilding. Run `python3 "$D/evidence.py" verify "$D/R6-B-refined-review.zip"`; add `--raw /path/to/original/native` to compare every decoded RGB pixel to the original six PNGs. Rebuild equivalence uses evaluated geometry and the measurement report, not Blender's binary serialization.
