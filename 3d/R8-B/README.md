# R8-B · rear-door construction refinement

**Status:** refinement checkpoint awaiting owner visual review. It is not approved and has no runtime derivative.

[`R8-B-rear-door.blend`](R8-B-rear-door.blend) (Git LFS) is a separate editable master derived from the owner-approved [R8-A](../R8-A/README.md) (SHA-256 `09291cee…05a7`, [approval](../handover/R8-A-APPROVAL.md)). `refine.py` verifies that hash, opens R8-A, and rebuilds only the components behind the four owner-identified defects; the other 18 components are carried over unchanged. R8-A and every earlier master are unchanged; their hashes are verified in [audit.json](audit.json).

| Item | R8-A | R8-B |
|---|---|---|
| Components | 40 | 36 (6 removed, 2 added, 16 rebuilt, 18 unchanged) |
| Base vertices / evaluated triangles | 53,374 / 940,500 | 61,412 / 1,131,420 (master-level; runtime ceilings do not apply) |
| Editable collections | 8 + landmarks | same 8 + landmarks |
| Material regions | 10 | same 10, same assignments per surviving component |
| Context placement | yaw 90°, `(−0.905, 1.056, 0.361)` m | unchanged; no intersections; 54.5 mm to the bench ([checks_context.json](checks_context.json)) |

Every removed, added or rebuilt object is listed with its reason, mesh counts and modifier stack in [delta.json](delta.json); the root collection stores the same record (`R8B_changes`). See [INSPECTION.md](INSPECTION.md) for the visual findings and limitations.

Finishes remain zoning placeholders; leather grain, walnut and perforation follow in R8-C. No runtime GLB export, configurator change or binding change was made.

## Reproduce

```bash
B=blender   # 5.2.2 LTS
$B -b --python 3d/R8-B/refine.py -- --save            # needs the R8-A master; refuses to overwrite an existing R8-B master
$B -b --python 3d/R8-B/validate.py -- audit.json      # fresh-open audit and delta against R8-A; add --rebuild to audit an unsaved rebuild
$B -b --python 3d/R8-B/review.py -- VIEW OUT.png 96 mat|clay A|B   # VIEW: front threequarter upper armrest lower edge top insert bezel armrear pocket
$B -b --python 3d/R8-B/context.py -- probe out.json    # or: render side|rear3q|door_pair OUT.png 96
python3 3d/R8-B/sheets.py
```

`review.py` uses R8-A's camera, lights, exposure and clay unchanged; with `A` it renders the R8-A master. Render one Blender process per view (CPU Cycles, 256 px tiles, compact BVH); the VM has 7.8 GiB.

Still open: the rear-door hinge, pillar, sill, glass-line and mounting datums; the 322 mm dashboard-to-door-trim gap; the 66 mm front-seat mounting discrepancy; and the rear-bench anchorage.
