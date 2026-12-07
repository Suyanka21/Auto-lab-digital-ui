# R8-B · inspection

All model images are actual Blender 5.2.2 Cycles renders (CPU, 96 samples, AgX Medium High Contrast) of the R8-A and R8-B masters. Before/after pairs use R8-A's `review.py` camera, lights, exposure and clay unchanged: the re-rendered R8-A front view is pixel-identical to the archived R8-A render. Reference images are labelled as references and never presented as model output. The owner makes the visual decision; this report does not certify acceptance.

Sheets (inside [R8-B-review.zip](R8-B-review.zip), with all 39 source renders under `renders/R8-A` and `renders/R8-B`): [primary_vs_R8A_R8B](sheets/primary_vs_R8A_R8B.jpg) · [corrected_regions](sheets/corrected_regions.jpg) · [clay_pocket_armrest](sheets/clay_pocket_armrest.jpg) · [threequarter_edge](sheets/threequarter_edge.jpg) · [details](sheets/details.jpg) · [context](sheets/context.jpg)

## Corrections and their causes

| Region | Cause in R8-A | R8-B change | Visible result |
|---|---|---|---|
| Pocket end walls and mouth | Two separate end-wall meshes and a trailing-return strip met the front wall and back plate at open edges; their solidified rims rendered as thin double lines, and the return's last row folded into a crease. The back plate read as a separate board | Removed the end walls, trailing return, back plate and lower rear panel. One lower door panel now carries a recessed back; the front wall's depth rises tangentially from the panel (`d = 30 mm + H·E(u)·(1−t)²(1+2t)`) and fades at both arms; one inner skin joins floor and front return | The mouth reads as one moulded wall with a single lip; no double lines or trailing crease in the clay pocket view |
| Armrest rear end | The sweep's section collapsed over its last two samples while the support ended abruptly, forming a pinched fold under the nose | Back face held at 26 mm; the projection tapers over x 885–948 px with a quarter-round end; the support tapers in step over its last 24% | Rounded end in clay and finish; sweep, projection and grip junction unchanged |
| Walnut reveal at release bezel | The reveal turned up a diagonal leg beside the bezel and met its rear corner at a sharp point | Bezel rear corner squared to (597, 199) px; the reveal now starts under the bezel's lower rail and tapers out by x 640 px; walnut outline follows the bezel's rear diagonal | The reveal continues the rail instead of meeting it at a point; walnut grain direction unchanged |
| Insert lower front tip | Tip sat lower and broader than the PRIMARY, with a notch where the seam ended | Front boundary moved to the PRIMARY tip (x ≈ 346–352, y 348–361 px); relief 55% at the tip, full by 22% of the length | Blunter, narrower and thinner tip; seam and both stitch rows reprojected (224 hits each, none skipped) |

Normals and modifiers: every face in both masters is smooth-shaded, and neither has custom split normals or sharp-edge marks. Rebuilt components keep their R8-A modifier stacks (Subdivision Surface, then Solidify) and settings, except `Pocket_front_moulded_wall`, whose Solidify thickness rose from 3 mm to 4 mm so the wall's lip and shell stay closed where it fades into the panel. The two added meshes use the same stack. Per-object settings are in [delta.json](delta.json). Lighting, materials and the 18 unchanged components are identical to R8-A.

## Remaining differences (close range)

- A short vertical seam remains where the armrest support meets the underside of the rounded nose.
- The reveal's start under the bezel rail shows a small step in the satin close-up.
- The speaker shoulder is visible inside the pocket's leading arm; the PRIMARY shows a similar overlap, but the transition is less refined.
- The bezel's pointed top-rear corner and the block-like bottle divider are unchanged from R8-A.
- Evaluated triangles rose from 940,500 to 1,131,420, mainly in the rebuilt pocket wall (master level; runtime ceilings do not apply).

## Assembly

Same provisional context placement as R8-A (yaw 90°, `(−0.905, 1.056, 0.361)` m). No intersecting face pairs with the R6-B-refined bench, R5-D front pair, R4 door or R7-C1 cockpit. Minimum distances: bench 54.5 mm, front pair 270.0 mm, R4 door 121.3 mm, cockpit 765.0 mm. These are scene checks, not installed fit. Hinge, pillar, sill, glass-line and mounting datums remain undefined; the 322 mm door-trim gap, 66 mm front-seat mount discrepancy and rear-bench anchorage remain open.

## Validation

Fresh-open audit and an unsaved rebuild from `refine.py` both pass and produce identical component cages: 36 components, 61,412 base vertices, 1,131,420 evaluated triangles, finite coordinates, UVs on every mesh, all ten material regions, provenance on every component, packed PRIMARY (`70531b1e…f728`), and R4, R5-D, R6-B-refined, R7-C1 and R8-A hashes unchanged. The measured delta against R8-A equals the recorded change list.
