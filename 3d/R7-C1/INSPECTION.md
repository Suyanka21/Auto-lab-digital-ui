# R7-C1 · owner visual inspection

**Decision requested:** does the walnut now read as a continuous satin surface, and do the shelf, console rails and split lids belong with the approved seating at normal cabin distance? This report documents a technical correction; it does not record owner visual approval.

## Walnut: cause, test, correction

The sharply bounded patch was a **corner-normal discontinuity introduced at the deck's Solidify rim**, not an abrupt change in wood pigment, clearcoat, or lamp output. The deck is a pierced sheet with a 2.5 mm generated underside. Its top already had custom normals; when the modifier generated the rim, the unsplit smoothing fan at the perimeter tilted some evaluated corner normals into the sidewall. Long triangles carried that tilt across the walnut. Adjacent flat faces had matching geometric normals but different shading.

| Evidence | R7-C | R7-C1 |
|---|---|---|
| Same evaluated face, local XY `(0.0806, −0.0238)` m | Z `0.561215` m; two corners 45° off its face normal | Identical hit point and face normal; all three corners 0.00° off to reported precision |
| Neighbour at `(0.0775, −0.0268)` | One corner deviates 45.24° | No measurable cross-deck tilt at printed angular precision |
| Constant-grey control, same studio and controls camera | Angular patch remains with the entire walnut graph removed | Continuous falloff; the narrow streak near the lid is absent too |
| Original walnut, same studio and controls camera | Polygon outline crosses the broad reflection | Grain and broad reflection remain; no triangular cutoff at the identified location |

**Actual edit:** mark all **336 existing external boundary edges** of `Console deck • paired cup well floors and selector seat` sharp for shading. This separates the top from the generated rim; it does not bevel, move, weld or duplicate mesh vertices. A partial split left a streak at its endpoint, so the split follows the complete outer perimeter. No aperture edge, modifier setting, joint, or topology changed. The fore–aft console grain, transverse dashboard grain, roughness, bump, coat, camera, lights and exposure are untouched.

The grey control uses one constant non-metallic Principled material, roughness 0.32, no normal input, no coat or grain. In its 480 × 312 native crop, median RGB on either side of the boundary (6 × 10 px patches at upper-left `(163,145)` and `(184,145)`) changes from `(163,162,162)` / `(182,182,182)` to `(180,180,180)` / `(182,182,182)`. This is local display-space evidence under one studio, not a measured material property. [`checks.json`](checks.json) lists every changed edge index, sampled face and corner angle.

## Cognac: what changed and what did not

Directly append **Cognac • surrounds** from each hash-checked R5-C-refined and R5-D seat master. Render the actual materials on the *same* 96 mm test pad at the same position, object scale, exposure, camera and illumination. The dashboard and console samples were consistently a little lighter. Their approved seat shader already had the right grain spacing, pores, roughness and specular response; rebuilding it would have been unwarranted.

| Editable region | Exact delta relative to R7-C |
|---|---|
| `Dashboard / cognac hide` (shelf and dashboard upholstery) | `Cognac finish → Hide tone` linear RGBA `(0.168, 0.077, 0.029, 1)` → `(0.150, 0.066, 0.023, 1)`. Match material viewport diffuse colour to that socket. |
| `Console / cognac hide` (rails, returns and lids) | Same two value edits, on a **separate material**. |
| Other 19 regions, including both walnuts, wheel and selector hides and all three threads | No parameter or graph changes. No node or link added or removed from either cognac shader. Slots and per-face assignments unchanged. |

On the test pad the native RGB output from each corrected cockpit material is **pixel-identical** to both seat surrounds. The central 90 × 24 px median fell from `(209,182,165)` to `(206,178,161)`. This verifies the finish under like conditions, not identical brightness on differently oriented cabin parts. The broad lit lids and narrow rails still read differently from padded, perforated seat inserts. Reverting either `Hide tone` in memory reproduces its previous graph signature without affecting the other 20 regions. The [R7-C authoring and runtime contract](../R7-C/MATERIALS.md) remains applicable; these are not live dashboard/console selectors.

## Read the evidence at two distances

| Sheet in review packet | What to judge | Limit |
|---|---|---|
| `walnut` / `console` | Matched crop and complete console. Upper diagnostic row retains the real finish; lower row isolates shading. | A broad softbox reflection still reduces local grain contrast. Removing all reflection would misrepresent satin walnut. |
| `leather` / `cabin` | Controlled reference pads, then the actual cockpit with the frozen front pair and rear bench, and the fixed driver eye. | Dye coherence is not uniform brightness. The open studio is not a finished day/night cabin. |
| `details` | Stack heel meets the rail across a deliberate parting line. The isolated wheel-centre images match pixel-for-pixel. | The neutral, unbranded wheel centre and unlettered controls remain deliberate. The lower satin spoke is still bright. |
| `cockpit` | Full premium view above, same architecture under one neutral material below. | No production fit, runtime fidelity, screen UI or vehicle-specific accuracy claim. |

## Preservation and open work

All **167** component stations and material assignments match R7-C. Its evaluated position/topology/material-index digest and all static assembly measurements reproduce. The Blender data audit counts 87,768 base vertices and 963,916 evaluated triangles with no reported errors. Both rail parting gaps remain 1.83 mm, lid-to-front-seat lateral envelope gaps remain 31.7 mm, and the ten driver-eye samples hit the intended instruments. The original shroud interfaces remain.

**Still unresolved:** 322 mm dashboard-to-door trim fore–aft separation, 66 mm front-seat mount discrepancy, rear-bench anchorage. Earlier checkpoints, app code, live bindings and production GLBs are unchanged. No roof, doors, pillars, sills or floor were started: the [enclosed-cabin roadmap](../../docs/3d-roadmap/FULL_CABIN_EXPANSION_ROADMAP.md) records that future work and its separate owner decisions.
