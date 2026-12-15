# R8-F · passenger front door and four-door assembly

**Status:** checkpoint awaiting owner review. It is not approved and has no runtime derivative.

[`R8-F-passenger-front-door.blend`](R8-F-passenger-front-door.blend) (Git LFS) is a separate editable master derived from the owner-approved R4 refined front door (SHA-256 `15bb8cec…5e2`, [approval](../handover/APPROVAL.md)) for the passenger position (−X). Only the switchgear changed: the driver's four-switch cluster and the seat-memory key are replaced by one passenger window switch in a shortened tray and a shortened lock/unlock strip ([MODIFICATIONS.md](MODIFICATIONS.md), [REFERENCE.md](REFERENCE.md)). R4, R8-C, R8-D, R8-E and every earlier master are unchanged; [audit.json](audit.json) verifies their hashes.

| Item | R4 | R8-F |
|---|---|---|
| Position | −X (passenger) with driver switchgear: known mismatch | −X (passenger), same context transform |
| Components | 48 meshes / 8 empties | 41 meshes / 8 empties; 35 meshes identical to R4 |
| Evaluated triangles | 719,424 | 712,960 |
| Switchgear | tray, 4 window switches + marks; 3-key memory/lock/unlock strip | shortened tray, 1 window switch + mark; 2-key lock/unlock strip |
| Materials | 9 procedural finishes | the same graphs, unchanged ([MATERIALS.md](MATERIALS.md)) |

The four-door assembly uses R8-E (+X front), R8-F (−X front), R8-D (+X rear) and R8-C (−X rear) with R5-D, R6-B-refined and R7-C1, all at their existing provisional transforms. Nothing was moved. Clearances, the reproduced seat contacts, integration datums and the classification of open issues are in [INSPECTION.md](INSPECTION.md); results are summarised in [checks.json](checks.json).

No runtime GLB export, configurator change, binding change, roof or cabin-shell work was done.

## Reproduce

```bash
B=blender   # 5.2.2 LTS
$B -b --python 3d/R8-F/build.py -- --save     # needs the R4 master; refuses to overwrite an existing R8-F master
3d/R8-F/context_all.sh   # fresh-open + rebuild audits, datums, seat contacts, 18 assembly probes, cognac pads, 20 door views (render_door.sh), 25 context views (contact views isolate the two touching parts)
python3 3d/R8-F/sheets.py && python3 3d/R8-F/checks.py && python3 3d/R8-F/packet.py
```

`review.py VIEW OUT.png SAMPLES mat|clay F|R4` renders R4 and R8-F with R4's own saved review rig. `switch`, `switch-wide` and `lock` are extra close-ups aimed at parts with identical geometry in both doors, so before/after views share one camera. `context.py render VIEW OUT.png [samples] [--clay] [--variant]` renders the assembly; views with more than five masters render realized meshes (R8-E method, pixel-identical). Run one Blender process at a time; the VM has 7.8 GiB.
