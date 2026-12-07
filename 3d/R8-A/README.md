# R8-A · first rear-door geometry master

**Status:** geometry checkpoint awaiting owner visual review. It is not approved and has no runtime derivative.

[`R8-A-rear-door.blend`](R8-A-rear-door.blend) (Git LFS) is a new, independently editable rear-door master. It was traced from the approved rear-door PRIMARY, which is packed into the file; see [REFERENCE.md](REFERENCE.md). It was not scaled or copied from R4: only R4's construction helpers are reused (`build.py` loads their function definitions from the frozen R4 builder). R4, R5-D, R6-B-refined, R7-C1 and all other checkpoints are unchanged; their hashes are verified in [audit.json](audit.json).

| Item | Value |
|---|---|
| Components | 40 meshes in 8 editable collections, plus 12 non-rendering reference landmarks |
| Base vertices / evaluated triangles | 53,374 / 940,500 (master-level; runtime ceilings do not apply) |
| Editable regions | primary upholstery, secondary upholstery, decorative trim, stitching, structural plastics (plus soft recess), metallic details, speaker treatment, switchgear, courtesy lens |
| Provisional size | ≈ 1.01 m long × 0.70 m tall at 0.00120 m/reference pixel; depth inferred |
| Context placement | yaw 90°, `(−0.905, 1.056, 0.361)` m: no intersections with the bench, front pair, R4 door or cockpit; 53.3 mm to the bench ([checks_context.json](checks_context.json)) |

Finishes are placeholders for zoning only; leather grain, walnut and perforation follow in R8-C. No runtime GLB export, configurator change or binding change was made.

## Reproduce

```bash
B=blender   # 5.2.2 LTS
$B -b --python 3d/R8-A/build.py -- --save          # refuses to overwrite an existing master
$B -b --python 3d/R8-A/validate.py -- audit.json   # fresh-open audit; add --rebuild to audit an unsaved rebuild
$B -b --python 3d/R8-A/review.py -- front 3d/R8-A/renders/front.png 96 [clay]   # front threequarter upper armrest lower edge top (clay: VIEW_clay.png)
$B -b --python 3d/R8-A/context.py -- probe out.json | render side|rear3q|door_pair 3d/R8-A/renders/context_VIEW.png 96
python3 3d/R8-A/sheets.py
```

Render one Blender process per view (CPU Cycles, 256 px tiles, compact BVH); the VM has 7.8 GiB.

Open from earlier stages: the 322 mm dashboard-to-door-trim gap, the 66 mm front-seat mounting discrepancy and the rear-bench anchorage. R8-A adds the rear-door B/C-pillar and sill datums, which remain undefined. See [INSPECTION.md](INSPECTION.md).
