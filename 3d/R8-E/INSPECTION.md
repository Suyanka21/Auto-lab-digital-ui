# R8-E · inspection report

All images are actual Blender 5.2.2 CPU Cycles renders (64 samples, OpenImageDenoise, AgX Medium High Contrast). R8-E views use R4's saved review rig reflected in local X, so every R8-E view is mirror-matched with an R4 view rendered by the same script in the same session. Reference images are labelled as references; the FRONT DOOR PRIMARY is shown flipped for the handed comparison. This report does not self-certify; owner visual review is required.

## What was done

R8-E is the approved R4 refined master reflected front-to-back: one transformation applied identically to all 48 meshes, 8 landmarks, 7 review cameras and the review lights ([REFERENCE.md](REFERENCE.md), [build.py](build.py)). No geometry, modifier, material, region, stitch or switch was edited individually ([MODIFICATIONS.md](MODIFICATIONS.md)). R4 was opened read-only and its hash is unchanged.

## Handedness checks ([checks.json](checks.json), [audit.json](audit.json))

| Check | Result |
|---|---|
| Fresh-open and source-rebuild audits | both PASS; rebuild component records identical to the saved master |
| Base mesh vs reflected R4 | 0 mm deviation on all 50,916 vertices; faces keep R4's vertex/UV corner pairs and material index |
| Evaluated (post-modifier) mesh vs reflected R4 | 719,424 triangles, max 0.0027 mm deviation |
| Evaluated face normals | min dot 0.9998 with R4's reflected normals: no inverted face |
| Object transforms | all determinants positive; no negative scale |
| UVs, materials, regions, modifiers | 9 finish graphs plus studio background identical to R4; modifier stacks and settings unchanged |
| Review rig | all 7 cameras, key/fill lights and ground reflected through the same matrix |
| Switchgear | tray, deck, 4 rockers, 4 marks, memory recess and 3 buttons at R4's local positions with x negated (e.g. `Window_switch_1` +0.146 m vs −0.146 m); marks stay centred on their rockers |
| Packed PRIMARY / frozen masters | PRIMARY `3b7e1262…c8bc5` packed; R4, R5-C-refined, R5-D, R6-B-refined, R7-C1, R8-A, R8-B, R8-C and R8-D hashes unchanged |

**Numerical residue.** Five corner normals differ slightly from R4's reflection: two on each of `Memory_button_1` and `Memory_button_2` (smallest agreement 0.985) and one on the release lever (0.997). Five lever slivers totalling 0.028 mm² agree to 0.9999. None is visible in the mirror renders.

## Render-level mirror check ([mirror.json](mirror.json), `renders/mirror_diff/`)

Each R8-E view was compared pixel by pixel with the matching R4 view flipped horizontally:

| View | Mean diff (8-bit levels) | 99th percentile | Pixels > 24 levels |
|---|---|---|---|
| front · clay / three-quarter · clay | 0.50 / 0.55 | 4 / 4 | 0.002 % / 0.0006 % |
| front / three-quarter / material | 0.61 / 0.63 / 0.65 | 5 / 5 / 5 | ≤ 0.009 % |
| handle-release / release-trim / pocket-speaker | 1.01 / 0.88 / 0.90 | 7 / 6 / 6 | ≤ 0.012 % |
| switch / armrest | 0.96 / 1.02 | 5 / 6 | ≤ 0.003 % |

All differences are Cycles sampling noise along edges. The largest 8×8 block (front views, 20 levels) is a single anti-aliased pixel at the upper cap's front corner. R4's finishes are UV-mapped, so unlike R8-D the walnut figure, leather pebbling and stitch rows are an exact book-matched mirror of R4, not a different patch of the same pattern.

## Observations

- **Silhouette and architecture:** R8-E is R4's mirror image against the flipped PRIMARY; the front edge is on the right of the trim face.
- **Speaker, pocket, release:** the speaker and pocket sit at the lower front, and the release lever sits in its satin bezel just forward of the door's mid-length, as on R4 at its hand.
- **Switchgear (driver door):** the four-switch cluster sits on the armrest top, rockers facing up toward the occupant, with the switch nearest the door's front edge in the same position relative to the front edge as on R4. The marks are symmetric bars, so no legend reads backwards. The three memory buttons stay in the bezel ahead of the release lever. This follows the owner's 2026-12-14 decision ([switchgear decision](../handover/R8-E-SWITCHGEAR-DECISION.md)). R4's identical cluster on the passenger door remains a recorded functional mismatch for R8-F.
- **Stitching and leather:** double stitching stays seated on the insert and armrest; pebble scale and sheen are R4's.
- **Walnut:** grain runs along the door as on R4, at the same satin finish and brightness.
- **Material regions:** the 48 components keep R4's independent assignments; no finish was baked or merged.

## Material consistency ([coupons/coupons.json](coupons/coupons.json))

On the same 96 mm pad and lighting, the R8-E and R4 cognac render identically (centre RGB 168.7, 121.0, 80.6). The R8-C/R8-D door hide, both seat-master surrounds and both R7-C1 hides render identically to each other at 173.6, 124.3, 83.8. The front-door leather is therefore about 3 % darker than the rest of the cabin cognac. That is R4's own approved finish, carried into R8-E unchanged; harmonising it would alter R4's approved material and was not done.

## Context ([checks_context.json](checks_context.json), [probe_seat.json](probe_seat.json))

R8-E at yaw −90°, `(+0.848, −0.117, 0.190)` m, the world-X reflection of R4's context transform (pair symmetric to within 0.0008 mm):

| Neighbour | Minimum gap | Intersecting face pairs |
|---|---|---|
| R5-D front pair | 0.5 mm | **16** |
| R7-C1 cockpit | 32.4 mm | 0 |
| R8-D rear door (same side) | 121.3 mm | 0 |
| R6-B-refined bench | 432.1 mm | 0 |
| R4 front door | 1,353.6 mm (across the cabin) | 0 |
| R8-C rear door | 1,587.3 mm (across the cabin) | 0 |

**Seat contact.** The 16 face pairs are R8-E's `Pocket_open_mouth_lip` against the driver seat's `Recline paddle`, around `(0.705, 0.035, 0.353)` m. R4 has exactly the same contact with the passenger seat's paddle at `(−0.705, 0.035, 0.353)` m. It is inherited from R4's provisional context transform, which predates R5-D and was never checked against it. Per the brief, no master was moved. It joins the open assembly items for shell integration. These are provisional scene checks, not installed fit.

**Full-cabin renders.** The three nine-master views (`cabin`, `cabin_E`, `overview`) ran out of memory in the 7.8 GiB VM. `context.py --realize` replaces each appended mesh with its render-level evaluated geometry before rendering, so Blender holds one copy rather than the original plus the evaluated mesh. Masters are not saved. On `front_pair_E`, which renders both ways, the realized render matches the normal render with mean difference 0.0 and maximum 1 level of 255 (`renders/realize_check_front_pair_E.png`), so the method does not change the image.

## Still open

Hinge, pillar, sill, glass-line and mounting datums for both front doors; the 322 mm dashboard-to-door-trim gap; the 66 mm front-seat mounting discrepancy; the rear-bench anchorage; the front-door/seat-paddle contact above; R4's driver switchgear on the passenger door (R8-F). R8-F has not started. No runtime export, configurator change, binding change or PR merge.
