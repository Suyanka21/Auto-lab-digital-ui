# R8-D · inspection report

All images are actual Blender 5.2.2 CPU Cycles renders (96 samples, OpenImageDenoise, AgX Medium High Contrast; finish views exposure −1.3, clay exposure 0). R8-D views use R8-C's review rig reflected in local X, so each one is mirror-matched with an R8-C view. The R8-C views come unchanged from the published R8-C packet, except the clay three-quarter, which was newly rendered with the unreflected rig. Reference images are labelled as references, and the PRIMARY is shown flipped for the handed comparison. This report does not self-certify; owner visual review is required.

## What was done

R8-D is R8-C reflected front-to-back: one transformation applied identically to all 36 meshes and 12 landmarks. No geometry, modifier, material, region or stitch was edited individually ([REFERENCE.md](REFERENCE.md), [build.py](build.py)). Two independent builds wrote byte-identical files (SHA-256 `76696abb…1071`).

## Handedness checks ([checks.json](checks.json), [audit.json](audit.json))

| Check | Result |
|---|---|
| Fresh-open and source-rebuild audits | both PASS; rebuild component records identical to the saved master |
| Base mesh vs reflected R8-C | 0 mm deviation on all 66,208 vertices; every face keeps R8-C's vertex/UV corner pairs and material index |
| Evaluated (post-modifier) mesh vs reflected R8-C | 1,208,760 triangles, max 0.007 mm deviation |
| Evaluated face normals (faces ≥ 0.01 mm²) | min dot 0.9994 with R8-C's reflected normals: no inverted face |
| Object transforms | all determinants positive; no negative scale |
| UVs, materials, regions, modifiers, smoothing | `Surface_Metres` on every mesh; 13 material graphs identical to R8-C; 10 regions and finish tags unchanged; modifier stacks and settings unchanged |
| Window switch | tray, rocker and mark reflected to local x = +0.045 m (R8-C −0.045 m); the mark stays centred on the rocker |
| Packed PRIMARY / frozen masters | PRIMARY `70531b1e…f728` packed; R4, R5-C-refined, R5-D, R6-B-refined, R7-C1, R8-A, R8-B and R8-C hashes unchanged |

**Numerical residue.** On the pocket front wall, 36 of 134,794 evaluated vertices have corner normals more than 26° from R8-C's reflection, and 77 slivers under 0.01 mm² differ in face normal. All of them sit at the two ends where the wall's Solidify thickness fades to zero, and every adjacent face is at most 0.27 mm². None of these points has turned over: the smallest agreement on faces of 0.1 mm² or more is 0.73. They are not visible in the mirror renders. The upper cap has 27 such vertices (min dot 0.95) and the insert has 1.

## Render-level mirror check ([mirror.json](mirror.json), `renders/mirror_diff/`)

Each R8-D view was compared pixel by pixel with the matching R8-C view flipped horizontally:

| View | Mean diff (8-bit levels) | 99th percentile | Notes |
|---|---|---|---|
| front · clay | 0.55 | 4 | Cycles sampling noise only |
| three-quarter · clay | 0.47 | 3 | Cycles sampling noise only |
| front / three-quarter | 0.92 / 0.71 | 8 / 6 | difference concentrated in walnut figure |
| pocket / speaker / edge | 0.93 / 1.22 / 0.73 | 7 / 7 / 6 | |
| armrear / bezel / handle | 2.0 / 3.8 / 3.7 | 17 / 19 / 19 | walnut figure and satin-metal sparkle |
| switch / grain / walnut | 4.4 / 4.4 / 5.4 | 23 / 24 / 22 | close-up leather and walnut figure |

The clay views show the same shading to within render noise, so the geometry and normals read as a true mirror. The finish views differ more only where a procedural texture is visible. The finishes sample object coordinates, so R8-D shows a different section of the same field: the same grain direction, scale, sheen and colour, but not a mirror copy of R8-C's walnut figure or leather pebbling. The stitching rows, their spacing and their attachment are mirror-identical.

## Observations

- **Silhouette and architecture:** R8-D is R8-C's mirror image against the flipped PRIMARY, with the front edge now on the right of the trim face.
- **Grain:** walnut grain runs along the door as on R8-C. Its figure differs, at the same brightness: R8-D's walnut is not darkened.
- **Stitching:** double stitching stays seated on the insert and armrest, with the same tonal thread.
- **Switch:** the window switch sits on the armrest top facing the occupant, with the satin mark centred.
- **Release lever:** the lever, pivot boss and recess are mirrored together, so the lever still lies inside its recess and points the same way along the bezel rail relative to the door's front edge.
- **Speaker, pocket and lamp:** these sit at the front of the door on this hand.
- **Inherited limitations:** all four accepted R8-C limitations are present in mirror image: the bezel-rail pinch, the faint line under the armrest end, the pocket-lip irregularity near the speaker and the broader lever. They were not repaired, per the R8-C approval.

## Context ([checks_context.json](checks_context.json))

R8-D at yaw −90°, `(+0.905, 1.056, 0.361)` m:

| Neighbour | Minimum gap | Intersections |
|---|---|---|
| R6-B-refined bench | 54.4 mm (same as R8-C; bench is symmetric about X = 0) | 0 |
| R5-D front pair | 270.0 mm | 0 |
| R7-C1 cockpit | 765.0 mm | 0 |
| R4 front door | 1,586.9 mm (across the cabin) | 0 |
| R8-C | 1,539.8 mm (across the cabin) | 0 |

The pair is mirror-symmetric in world X to within 0.0015 mm. These are provisional scene checks, not installed fit. R4 remains a passenger-side datum study behind which R8-C sits. The +X front-door position is empty until R8-E, so R8-D's relationship to a front door on its own side cannot be shown yet. Its relationship to R4 is shown in the high rear view, and to the R7-C1 cockpit in the side and door-pair views.

## Still open

Hinge, pillar, sill, glass-line and mounting datums; the 322 mm dashboard-to-door-trim gap; the 66 mm front-seat mounting discrepancy; the rear-bench anchorage. R8-E and R8-F have not started. No runtime export, configurator change, binding change or PR merge.
