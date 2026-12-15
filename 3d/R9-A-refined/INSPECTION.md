# Roof geometry review · decision pending

## Reference and method

The [approved starlight PRIMARY](../../AUTOLAB_INTERIOR_3D_REFERENCE_PACK/07_STARLIGHT_HEADLINER/PRIMARY/AUTOLAB_STARLIGHT_HEADLINER_CABIN_VIEW_01.jpg) governs visible placement. The [SECONDARY](../../AUTOLAB_INTERIOR_3D_REFERENCE_PACK/07_STARLIGHT_HEADLINER/SECONDARY/AUTOLAB_STARLIGHT_HEADLINER_DETAIL_02.jpg) supports only the bent elbows and pivot-cover construction here. Neither provides calibrated intrinsics, dimensions or installation points. [Parent reference ledger](../R9-A/REFERENCE.md) · [pinned sources](../R9-A/inputs.sha256).

The comparison uses the original PRIMARY camera at (0, 1940, 1210) mm looking forward, 20.8 mm lens on 36 mm width. Reported pixels are normalised to 1400 px width, measured from top left. The entire frame is scaled, never the part alone. In the [grip sheet](sheets/grips.jpg) the common crop is (70,223)–(1330,493); in the [moonroof sheet](sheets/moonroof.jpg) it is (392,330)–(1008,549). Both retain the uncropped PNGs. No retouching. CPU Cycles, 24 samples maximum, adaptive threshold 0.032, denoising, AgX Medium High Contrast, exposure −1.13. Clay hides tips. The original studio rig and study finishes are intentionally unchanged.

## Why the grip move is both inward and forward

The old near pair occupied more of the frame than the design. The PRIMARY suggests rough centres near (285,340) and (1136,340). These are asymmetric about image centre, so a symmetric placement cannot hit both exactly. Moving straight inboard at the original Y would put the handles deeper into the fibre field. Moving them forward as well reduces apparent separation and apparent length while keeping the grips over the rear door area and away from the future window heads. The design choice is symmetric in cabin space, not traced in image space.

The new centre lands are 144 mm inboard of the nominal liner edge rather than 99 mm. The analytic liner centre at each land rises from Z 1528.69 to 1549.12 mm as the feet follow the crown. The bar itself does not undergo a simple translation. See [station, foot and fibre changes](CHANGES.md). The PRIMARY still shows more upright-looking elbows and a darker, more recessed bar. The unchanged studio light cutoff remains visible between the handles. The plan and macro views show the moved recesses and the continuous edge return; they do not establish a structural mounting surface.

| Projected centre of evaluated grip and both mounts | R9-A | Refined | Approx. PRIMARY |
|---|---:|---:|---:|
| Driver (+X, image left) | 190, 342 | 264, 348 | 285, 340 |
| Passenger (−X, image right) | 1210, 342 | 1136, 348 | 1136, 340 |

Both are now roughly 8 px lower than the design. The horizontal separation fell from about 1020 to 872 px, versus roughly 851 px in the PRIMARY. These are projected bounding-box centres including the feet, not image segmentation. The residual left-side offset is preferable to asymmetric mount positions without structural evidence.

**Attachment checks:** all four rear feet contact the liner, each hinge contacts its foot and bar, and no rear hardware surface intersects a tip. Minimum vertical clearance from evaluated rear hardware vertices to the liner back is 8.59 mm; the smallest lateral margin to the nominal edge at the same Y is 120.28 mm, formerly 74.33 mm. This leaves more room for future window-head trim, not a guaranteed fit. The relief changes affect 3,048 liner cage vertices including the back, each displaced by at most 16 mm vertically.

## Why the moonroof was not lengthened

The dark opening at the centre of the PRIMARY runs from approximately row 399 to 461, including the visible seal. Its shaded edges make a few pixels ambiguous. R9-A's wider-end outline already runs close to the reference; the far edge reads higher. The main comparison retains that difference.

**Camera test.** [Projection script](projection.py) casts centreline rays in steps of 0.1 px against the evaluated liner, seal, lip, inner gasket and panel, taking the first hit. The visible stack excludes the rolled liner; the visible panel excludes its seal. Each test keeps the same lens and fore-aft camera position, changing only camera height and aiming angle to retain the near shoulder in frame. No saved camera was moved.

| Camera drop | Pitch up | Visible stack, rows | Stack height | Panel only |
|---:|---:|---:|---:|---:|
| 0 mm · matched view | 13.50° | 398.1–448.0 | 50.0 px | 42.0 px |
| 60 mm | 15.46° | 397.9–454.7 | 56.9 px | 48.8 px |
| 120 mm · additional Cycles view | 17.38° | 397.7–461.2 | 63.6 px | 55.3 px |
| 180 mm | 19.27° | 397.6–467.4 | 69.9 px | 61.5 px |

**Curvature and size tests.** Separately project the nominal 880 × 590 mm throat at its unrolled crown elevations, not the occluded visible seal. The rear-to-front span is 54.05 px. Flattening to rear-edge height reduces that to 46.59 px: crown fall adds apparent depth rather than hiding it. Extending the front 60 mm would give 58.98 px and consume most of the remaining header space before the console. Extending the rear 60 mm gives 60.83 px but shifts the already close near boundary and cuts into the fibre field. These are analytical endpoint tests, not alternative builds. [Raw results](projection.json).

**Recommendation:** retain the throat, rolled corners, seal, lip, gasket and curved 842 × 552 mm inset as one system. A plausible change of viewpoint spans the observed discrepancy. It does not recover the unknown reference camera or prove the 3D proportions correct. Neither the image nor the clearance evidence justifies rebuilding that system. The panel remains an opaque study, not glass or a mechanical roof.

## What to look for in the renders

The lower-camera image also shifts the apparent seat and visor heights. It is not a substitute for the locked comparison. The two front upward views retain the bright softbox reflections on the panel; the rear-passenger view shows the nearer grip shifting towards the centre of the picture. The original star spacing and occasional short rows around the opening remain visible. In the four-door overview the untrimmed backs obscure much of the seating. The labelled cutaway exposes the seating and far rear handle without adjusting any positions.

## Verification boundaries

The [fresh-open audit](audit.json) checks the frozen R9-A geometry signatures and restricts changes to the [register](CHANGES.md). It compares front/back cage offsets, tip positions, interface centres, camera/light transforms, geometry, UV records, material assignments, modifier types, normals, volume, aperture probes, attachment contacts and rear hardware back clearance. The tip control test changes emission strength to 2, 4 and back to 0 without changing the liner. The 271 traced tips still project to distinct PRIMARY candidates within 0.389 px. This is a transfer test, not a fidelity score.

The [four-door view](renders/assembly.json) includes R5-D, R6-B-refined, R7-C1, R8-E and R8-D at +X and the R8-F passenger derivative and R8-C at −X. The source bounds still leave 26.7 mm above the bench and 50.7 mm above the front pair to the lowest global roof bound. These are separated Z intervals, not headroom. All six trim markers remain provisional. The [existing integration issues](../R8-F/INSPECTION.md#4-carried-forward-discrepancies-and-classification) remain open: 16 pocket/paddle face pairs per side, 322 mm passenger trim and 304.5 mm driver register comparisons, 66 mm seat-mount discrepancy, bench anchorage and missing hinge, sill, glass, pillar, door and roof datums.

**Confidence:** high in the reproducible geometry comparison; moderate in the image-based placement. No assessment of handle swing, occupant clearance, production mounting, final upholstery, night lighting or runtime equivalence. No structural shell, pillar, floor, GLB, configurator or merge work.
