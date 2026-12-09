# R8-D · handed opposite rear door

**Status:** checkpoint awaiting owner visual review. It is not approved and has no runtime derivative.

[`R8-D-rear-door.blend`](R8-D-rear-door.blend) (Git LFS) is a separate editable master derived from the owner-approved [R8-C](../R8-C/README.md) (SHA-256 `13e524ec…9a1d`, [approval](../handover/R8-C-APPROVAL.md)). `build.py` verifies that hash, opens R8-C, reflects every component in the door's local X axis (front/rear) and reverses the face winding together with its corner UVs. No component, material or modifier was redesigned. R8-A, R8-B, R8-C and every earlier master are unchanged; [audit.json](audit.json) verifies their hashes.

| Item | R8-C | R8-D |
|---|---|---|
| Hand | passenger side (−X), front edge at local −X | driver side (+X), front edge at local +X |
| Components / landmarks | 36 meshes / 12 empties | same 36 / 12, same names |
| Base vertices / evaluated triangles | 66,208 / 1,208,760 | 66,208 / 1,208,760 |
| Materials | 13 independent procedural finishes in 10 regions | the same 13 graphs, unchanged ([MATERIALS.md](MATERIALS.md)) |
| Context placement | yaw 90°, `(−0.905, 1.056, 0.361)` m | yaw −90°, `(+0.905, 1.056, 0.361)` m (world-X reflection) |

The handing record is in [REFERENCE.md](REFERENCE.md). Checks are summarised in [checks.json](checks.json), visual findings and limitations in [INSPECTION.md](INSPECTION.md).

No runtime GLB export, configurator change or binding change was made.

## Reproduce

```bash
B=blender   # 5.2.2 LTS
$B -b --python 3d/R8-D/build.py -- --save               # needs the R8-C master; refuses to overwrite an existing R8-D master
$B -b --python 3d/R8-D/validate.py -- audit.json        # fresh-open handedness audit against R8-C; add --rebuild to audit an unsaved rebuild
$B -b --python 3d/R8-D/review.py -- VIEW OUT.png 96 mat|clay D|C   # R8-C's rig, reflected for D; VIEW as in R8-C/review.py
$B -b --python 3d/R8-D/context.py -- probe probe_KEY.json KEY      # KEY: bench pair door cockpit rearC (one process each)
$B -b --python 3d/R8-D/context.py -- render rear_row|rear_high|cabin|cabin_D|side_D|door_pair_D OUT.png 96
python3 3d/R8-D/probe_merge.py && python3 3d/R8-D/mirror.py && python3 3d/R8-D/checks.py && python3 3d/R8-D/sheets.py && python3 3d/R8-D/packet.py
```

`renders/R8-C/` holds the R8-C views extracted unchanged from the published `R8-C-review.zip`, plus one new R8-C clay three-quarter view rendered with the unreflected rig (`review.py … clay C`). `mirror.py` compares each R8-D view with the matching R8-C view flipped horizontally. Render one Blender process at a time (CPU Cycles, 256 px tiles, compact BVH); the VM has 7.8 GiB.

Still open: the rear-door hinge, pillar, sill, glass-line and mounting datums; the 322 mm dashboard-to-door-trim gap; the 66 mm front-seat mounting discrepancy; and the rear-bench anchorage. R8-E and R8-F have not started.
