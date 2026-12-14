# R8-E · handed opposite front door

**Status:** checkpoint awaiting owner visual review. It is not approved and has no runtime derivative.

[`R8-E-front-door.blend`](R8-E-front-door.blend) (Git LFS) is a separate editable master derived from the owner-approved R4 refined front door (SHA-256 `15bb8cec…5e2`, [approval](../handover/APPROVAL.md)). `build.py` verifies that hash, opens R4, reflects every object in the door's local X axis (front/rear) and reverses the face winding together with its corner UVs. No component, material or modifier was redesigned. R4, R8-C, R8-D and every earlier master are unchanged; [audit.json](audit.json) verifies their hashes.

| Item | R4 | R8-E |
|---|---|---|
| Hand | passenger side (−X) | driver side (+X) |
| Components / landmarks | 48 meshes / 8 empties, 7 review cameras | same, same names, review rig reflected |
| Base vertices / evaluated triangles | 50,916 / 719,424 | 50,916 / 719,424 |
| Materials | 9 procedural finishes, UV-mapped | the same graphs, unchanged ([MATERIALS.md](MATERIALS.md)) |
| Switchgear | 4 window switches, 3 memory buttons (driver equipment on the passenger door: known mismatch, R8-F) | the same, mirrored: correct for the driver (owner decision, [MODIFICATIONS.md](MODIFICATIONS.md)) |
| Context placement | yaw 90°, `(−0.848, −0.117, 0.190)` m | yaw −90°, `(+0.848, −0.117, 0.190)` m (world-X reflection) |

Checks are summarised in [checks.json](checks.json), visual findings and limitations in [INSPECTION.md](INSPECTION.md).

No runtime GLB export, configurator change or binding change was made.

## Reproduce

```bash
B=blender   # 5.2.2 LTS
$B -b --python 3d/R8-E/build.py -- --save               # needs the R4 master; refuses to overwrite an existing R8-E master
$B -b --python 3d/R8-E/validate.py -- audit.json        # fresh-open handedness audit against R4; add --rebuild to audit an unsaved rebuild
3d/R8-E/render_all.sh                                   # matched R4/R8-E views: review.py VIEW OUT.png 64 mat|clay E|R4
3d/R8-E/context_all.sh   # 6 context probes (one per process), 7 context views (nine-master views with --realize), realize check, seat-contact probe, cognac pads
python3 3d/R8-E/probe_merge.py && python3 3d/R8-E/mirror.py && python3 3d/R8-E/checks.py && python3 3d/R8-E/sheets.py && python3 3d/R8-E/packet.py
```

R4's own saved review cameras are used for both doors (reflected for R8-E); `switch` and `armrest` are extra close-ups aimed at component bounds with mirrored offsets. `mirror.py` compares each R8-E view with the matching R4 view flipped horizontally. Render one Blender process at a time (CPU Cycles, 256 px tiles, compact BVH); the VM has 7.8 GiB.

The provisional placement lets the pocket mouth lip of each front door touch the recline paddle of the seat beside it (R4 and R8-E alike, inherited from R4's context transform; see [INSPECTION.md](INSPECTION.md)). Nothing was moved.

Still open: the front- and rear-door hinge, pillar, sill, glass-line and mounting datums; the 322 mm dashboard-to-door-trim gap; the 66 mm front-seat mounting discrepancy; and the rear-bench anchorage. R8-F has not started.
