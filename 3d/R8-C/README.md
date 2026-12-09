# R8-C · premium rear-door materials and final localized construction

**Status:** checkpoint awaiting owner visual review. It is not approved and has no runtime derivative.

[`R8-C-rear-door.blend`](R8-C-rear-door.blend) (Git LFS) is a separate editable master derived from the owner-approved [R8-B](../R8-B/README.md) (SHA-256 `634fc8fc…2a06`, [approval](../handover/R8-B-APPROVAL.md)). `refine.py` verifies that hash, opens R8-B, rebuilds only the components behind the owner-listed localized items, then `finishes.py` replaces every zoning placeholder with an independent procedural finish. R8-A, R8-B and every earlier master are unchanged; their hashes are verified in [audit.json](audit.json).

| Item | R8-B | R8-C |
|---|---|---|
| Components | 36 | 36 (1 removed, 1 added, 13 rebuilt, 22 geometry-unchanged) |
| Base vertices / evaluated triangles | 61,412 / 1,131,420 | 66,208 / 1,208,760 (master-level; runtime ceilings do not apply) |
| Material regions | 10 zoning placeholders | same 10 regions, 13 independent finish materials ([MATERIALS.md](MATERIALS.md)) |
| Stitching | 4 rows, 0 skipped | 4 rows re-projected; 177/177/224/224 hits, 0 skipped |
| Context placement | yaw 90°, `(−0.905, 1.056, 0.361)` m | unchanged ([checks_context.json](checks_context.json)) |

Each removed, added or rebuilt object is listed with its reason, mesh counts and modifier settings in [delta.json](delta.json); the root collection stores the same record (`R8C_changes`, `R8C_finishes`). Reference evidence: [REFERENCE.md](REFERENCE.md). Visual findings and limitations: [INSPECTION.md](INSPECTION.md).

No runtime GLB export, configurator change or binding change was made.

## Reproduce

```bash
B=blender   # 5.2.2 LTS
$B -b --python 3d/R8-C/refine.py -- --save            # needs the R8-B master; refuses to overwrite an existing R8-C master
$B -b --python 3d/R8-C/validate.py -- audit.json      # fresh-open audit and delta against R8-B; add --rebuild to audit an unsaved rebuild
$B -b --python 3d/R8-C/delta.py -- delta.json         # per-object geometry delta from both saved masters
$B -b --python 3d/R8-C/review.py -- VIEW OUT.png 96 mat|clay B|C   # VIEW: front threequarter upper armrest lower edge top insert bezel armrear pocket handle speaker grain walnut switch
$B -b --python 3d/R8-C/context.py -- probe out.json C  # or: render side|rear3q|door_pair|cabin OUT.png 96 B|C
$B -b --python 3d/R8-C/coupons.py -- OUTDIR           # matched cognac pads against R5-C-refined, R5-D and R7-C1
python3 3d/R8-C/sheets.py
```

`review.py` keeps the R8-A/R8-B cameras, lights and clay. Finish views (`mat`) use exposure −1.3 so this rig lands near the irradiance of the R7 cockpit finish renders; clay views keep exposure 0. `B` renders R8-B under the same settings, so its placeholder finishes appear at the same exposure. Render one Blender process per view (CPU Cycles, 256 px tiles, compact BVH); the VM has 7.8 GiB.

Still open: the rear-door hinge, pillar, sill, glass-line and mounting datums; the 322 mm dashboard-to-door-trim gap; the 66 mm front-seat mounting discrepancy; and the rear-bench anchorage. R8-D, R8-E and R8-F have not started.
