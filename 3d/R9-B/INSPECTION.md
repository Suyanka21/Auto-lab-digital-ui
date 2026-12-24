# R9-B · inspection for owner review

**Decision requested:** judge the graphite nap, night point size and brightness, and glass tint in the [review sheets](README.md#review). Start with medium. High tends to flatten differences between the brighter points. Compare at native resolution before judging the smallest ends. No visual score is assigned.

## Changes and preservation

| Item | Evidence | Result |
|---|---|---|
| Approved roof, returns and hardware | [Fresh-open audit](audit.json) vs [R9-A-refined](../R9-A-refined/audit.json) | All 92 base and evaluated mesh signatures unchanged. 157,850 base vertices, 1,364,584 evaluated triangles. Same identity transforms, topology, active UVs, modifier types, aperture probes, grip contacts and six interface positions. |
| Moonroof | [Neutral pair](sheets/clay.jpg) | The nominal 880 × 590 mm throat, rolled aperture, seal, reveal and curved 842 × 552 mm panel remain intact. Both neutral RGB images match the previous renders pixel for pixel. No mechanical or structural additions. |
| Materials | `assignments` and `illumination.shaders` in the audit | 21 named R9-B finishes plus the separate inherited review clay. The nap, glass and optical ends have distinct single-user materials. Fittings share finishes by function. No change to the cabin palette. |
| Optical ends | [Rebuild audit](audit_rebuild.json) and [render checks](checks.json) | Same 321 centres and contact tests. New `core_xy` and `coupling` point attributes, shader, ray visibility and driver limits only. No moved or additional points. |
| Review light | [Specification](FINISHES.md) | New gradient environment and broad bounce. Adjusted studio powers, reflection visibility, sampling and exposure. Night glow is added in memory only. |

The comparison hashes cover vertex coordinates, loop vertex indices, polygon starts and UV coordinates, both before and after modifiers. Manifold edges, winding and positive volume are checked separately. The inherited `fibres.testStrengths` 2 → 4 → 0 is a geometry regression check, **not** the review brightness scale. Eight additional transitions in `illumination.tests` check disabled, zero, below-range, three lit levels, above-range and return to off. No other material graph changes while the control moves. Fresh-open and rebuilt JSON must match, including optical attribute, world and material graph signatures.

## Illumination evidence

[Fixed field](sheets/levels.jpg), 23 mm lens, +2.48 EV throughout. In a fixed crop, select the 1,263 pixels where high exceeds off by more than 110 mean RGB levels. Compare those same pixels at each setting:

| Off | Low | Medium | High | Medium without glow |
|---:|---:|---:|---:|---:|
| 43.267 | 146.620 | 201.638 | 232.897 | 198.267 |

These are display values out of 255, not linear radiance, a count of stars or a whole-image exposure metric. Off includes reflected studio light. The [no-glow image](renders/field-raw-medium.png) retains the points. In [night plan](renders/plan-night-medium.png) all 321 approved centres project to distinct pixels; the dimmest local peak in a 3 × 3 window is 212. This test is for the plan only. Angled views compress some points below a pixel. Only the neutral images hide the tips on the roof; no diagnostic marker renders are used as night evidence.

## Visual observations and limitations

- [PRIMARY comparison](sheets/canopy.jpg): the night render is darker around the grips, forward liner and seats, with less side wash and less violet fringing than the synthetic reference. The [numeric comparison](comparison.json) gives 0.535 luminance histogram overlap and lower edge density. It measures the entire image including the missing shell and different lighting. Its border-based silhouette estimate is not a geometry or finish score. No physical textile or glass sample was supplied for colour calibration.
- [Full underside](sheets/roof.jpg): the broad brushed variation is easier to see by day. The fabric is shaded, not individual hairs. In plan, a sparse strip crosses the field near the rear grips: there are no tip centres between Y 869.0 and 989.6 mm in the approved layout. Short rows remain near the opening. Neither was filled in. The sharp light boundary in [clay](renders/plan-clay.png) is the old studio cutoff preserved for comparison, not a new seam.
- [Macro](sheets/materials.jpg): unlit ends catch small edge glints. At extreme magnification the outer cap shows its original ten sides, while the lit core is rounder and narrower. The soft grip has a bright lower rim; hinge and foot separation becomes subtle at night. The visor cards are deliberately blank.
- [Glass and controls](sheets/glass.jpg): the day panel can look like a flat blue-grey insert against a featureless sky. The split backing in the lab and angled seal view distinguish transmission from surface glare. A rectangular side softbox remains visible from the front seats. The three frosted lenses are bright even though unlit; the fluting softens at distance. Reassess reflections with an exterior and window surrounds before treating this as installed glazing.
- [Occupant views](sheets/sightlines.jpg): the two front cameras look up and forward, so the moonroof and header dominate. The rear view is more useful for judging star spacing. These are illustrative cameras, not measured eye positions.

## Assembly and open work

The [assembly views](sheets/assembly.jpg) use R5-D, R6-B-refined, R7-C1, R8-E and R8-D at +X, R8-F and R8-C at −X. No R4 passenger switch cluster or alternative cognac. The render-only instances use the R8-F placement table and evaluated meshes. Each context record checks source, origin, yaw, maximum height and visibility against the approved assembly, with the listed visibility exceptions. The door backs obscure the seating in the exterior view; the labelled cutaway hides only the two near doors. The open sides admit studio light. The shell, pillars and side glazing are absent.

The [prior bounds](../R9-A-refined/renders/assembly.json) leave 26.7 mm over the bench and 50.7 mm over the front pair to the lowest global roof bound. These are **not headroom**. Keep the A/B/C returns on each side provisional. Carry forward [R8-F's issues](../R8-F/INSPECTION.md#4-carried-forward-discrepancies-and-classification): 16 pocket/paddle face pairs per side, 322 mm passenger trim and 304.5 mm driver register comparisons, 98.9 mm front/rear trim gaps, 66 mm seat-mount discrepancy, bench anchorage and unresolved hinge, sill, pillar, glass-line, window-head, door and roof mounting datums.

**Confidence and scope:** high for the recorded geometry and control checks; lighting, tint and pile response are visual studies. No installed fit, occupant clearance, certified transmission, hardware functionality, manufacturing or device performance conclusion. No shell construction, GLB, runtime bindings, optimisation or merge. Earlier checkpoint files remain the fallback; no app rollout or rollback is involved.
