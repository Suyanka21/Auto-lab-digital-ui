# R8-C · inspection

All model images are actual Blender 5.2.2 Cycles renders (CPU, 96 samples, AgX Medium High Contrast) of the R8-B and R8-C masters. Before/after pairs use R8-B's `review.py` cameras, lights and clay unchanged: the re-rendered R8-B front, armrest-rear and pocket clay views are pixel-identical to the archived R8-B renders; the bezel, handle and speaker cameras are new and rendered for both masters. Finish views use exposure −1.3 for both masters (R8-B's placeholder finishes are shown at the same exposure). Reference images are labelled as references and never presented as model output. The owner makes the visual decision; this report does not certify acceptance.

Sheets (inside [R8-C-review.zip](R8-C-review.zip), with every source render under `renders/R8-B`, `renders/R8-C` and `renders/coupons`): [primary_vs_R8C](sheets/primary_vs_R8C.jpg) · [R8B_vs_R8C_finish](sheets/R8B_vs_R8C_finish.jpg) · [clay_localized](sheets/clay_localized.jpg) · [closeups](sheets/closeups.jpg) · [threequarter_edge](sheets/threequarter_edge.jpg) · [context](sheets/context.jpg) · [cognac_pads](sheets/cognac_pads.jpg)

## Localized construction changes (neutral clay)

| Region | Cause in R8-B | R8-C change | Visible result in clay |
|---|---|---|---|
| Walnut reveal / bezel lower rail | The reveal was a separate slab starting under the rail, so its leading end stood proud as a step | Separate reveal removed; the bezel mesh now continues its own rear-bottom rail into a tapered tail | One satin rail with no overlap; a slight pinch remains where the rail and tail meet the diagonal arm |
| Release housing and lever | Shallow recess with a stepped, faceted inner edge; oval paddle lever | Filleted bowl recess; sculpted lever thickening toward the finger end; separate dark pivot boss | Smooth recess rim and a blade-like lever; at close range the lever reads broader than the PRIMARY's |
| Armrest rear termination | Notch where the upper roll ended before the body; visible seam under the nose | Last sweep sections converge; support sinks into the lower panel; stitches re-projected | Single rounded end, notch gone; a soft line remains where the support meets the underside |
| Speaker to pocket | Speaker surround showed inside the pocket's leading arm | Pocket arm moved clear of the ring; shoulder foot re-surfaced from neighbouring depths | Ring sits on its own shoulder; the arm's lower turn has a small kink beside the speaker |
| Bottle divider | Rectangular block | Tapered fin, rounded top, flared base | Reads moulded, not added |
| Pocket raised lip | Thin roll | Roll 6.8 → 9 mm along the moved arm | Continuous lip matching the PRIMARY's rolled mouth |

Normals and modifiers: every face remains smooth-shaded with no custom split normals; rebuilt components keep the Subdivision Surface → Solidify stack and settings recorded per object in [delta.json](delta.json). The 22 untouched components, including the courtesy-lamp recess and lens, have identical geometry; only their materials changed.

## Finishes

| Finish | Observation at normal distance | Close range |
|---|---|---|
| Cognac hide | Reads as the same leather as the R4 door and R5-D seats in the door-pair view | Grain crisp; at extreme close range the pebble cells are visible, as on the approved seat graph |
| Double stitching | Tonal, fine, not oversized | Even pitch on both rows |
| Walnut | Directional, satin; lighter and less figured than the PRIMARY's dark walnut | Long grain reads soft/streaky rather than pored |
| Satin metal | Bezel, rail, lever and speaker ring read as one family | Bright under the key light; no mirror reflections |
| Structural plastics | Grained graphite, distinct from black hide cap | Fine relief visible |
| Speaker | Credible staggered perforation inside satin ring | Ring shows a small seam at 3 o'clock |
| Window switch / housing | Satin switch distinguishable from gloss housing | Metallic mark visible |
| Courtesy lens | Frosted, unlit | — |
| Pocket lining | Near-black, matte; inner wall at the trailing end catches a glossy edge highlight from the moulding | — |

Cognac pads: R8-C door, R5-C-refined, R5-D, R7-C1 dashboard and R7-C1 console hides render identically on the matched 96 mm pad (centre mean RGB 173.6, 124.3, 83.8). The assembled door can still look lighter or darker than a seat where it is lit differently.

## Remaining differences against the PRIMARY

- Walnut is lighter and less figured than the PRIMARY; changing it would break parity with the approved R7-C1 cockpit walnut, so it is left for owner decision.
- The release lever reads broader at close range; the PRIMARY's lever is a slimmer handle.
- Small residual pinch at the rail/arm junction, a soft line under the armrest end, and a kink in the pocket arm beside the speaker.
- Lower structural panel reads flatter than the PRIMARY's moulded surfaces at normal distance.

## Assembly

Same provisional context placement as R8-B (yaw 90°, `(−0.905, 1.056, 0.361)` m); see [checks_context.json](checks_context.json). No intersecting face pairs with the R6-B-refined bench, R5-D front pair, R4 door or R7-C1 cockpit. Minimum distances: bench 54.4 mm (R8-B 54.5 mm), front pair 270.0 mm, R4 door 121.3 mm, cockpit 765.0 mm. These are scene checks, not installed fit. Hinge, pillar, sill, glass-line and mounting datums remain undefined; the 322 mm door-trim gap, 66 mm front-seat mount discrepancy and rear-bench anchorage remain open.

## Validation

See [checks.json](checks.json): fresh-open audit and unsaved source rebuild, finite coordinates, UVs on every mesh, 10 regions and 13 finish keys assigned, no image textures in finishes, packed PRIMARY (`70531b1e…f728`), frozen R8-B and R5-C-refined hashes, and the measured delta equal to the recorded change list.
