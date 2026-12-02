# R7-C cockpit · owner visual decision pending

**Review question:** at normal cabin distance, do the cognac shelf and console belong with the approved seats, without the wood or metal dominating? Start with the primary, driver-eye and five-seat views; then inspect the console deck beside the controller. This is an offline, editable material checkpoint, not a showroom release.

## What the renders show

| Look at | Observed change | Difference or limitation |
|---|---|---|
| Primary and driver eye | Cognac connects the shelf, passenger lower dash, rails and split lids. The upper cowl and instrument well stay dark. Grain and fitted thread are visible in the shelf close-up rather than reading as bands across the cabin. | The lit shelf and lids read lighter and more uniform than the reference. The upper cowl has more visible mottling, especially from above. The reference camera and lighting are not calibrated. |
| Corrected wheel centre, same clay | The radial pinch visible in R7-B is absent from the centre of the corrected pad. The outer pad, three spokes and buttons stay in place. The finished rim has an inner thread line; the airbag has its own grained skin. | The lower satin spoke reads brighter than the primary. The smooth, unbranded pad and unlettered keys deliberately have less visual contrast. |
| Corrected forward deck, same clay | The two angular patches directly below the stack storage opening no longer show. The adjoining rails still have their original parting lines. | **Separate residual:** a sharply bounded highlight remains on the walnut **aft of the touch controller, toward the armrest** in the controls close-up. It is not the corrected forward joint. Judge its visibility in the driver view as well as the macro. |
| Passenger vent and console controls | The dashboard walnut runs cross-car; the deck grain follows the console. The cavities stay dark, with a satin edge at the mouth. The switch faces scatter highlights more broadly than the surrounds or display. | The passenger veneer is less figured in the full view than the primary; the broad console highlight reduces local grain contrast. Blank glass reflects the studio but does not simulate an active screen. |
| Armrest, rear outlet and seating context | Each lid has its own fitted thread path. The rear register remains black with a satin surround; the cognac stops at the padded surfaces. The five-seat view retains the approved front pair, bench and provisional door. | The lid-edge thread is deliberately subtle; inspect the native view to see it. The rear outlet is a construction interpretation, not a verified production part. |

## Preservation and measurements

The fresh-open checker found only **two changed R7-B source meshes**, the airbag pad and deck. All **161** existing object transforms and component collections are unchanged. The deck's replacement patch shares **48** welded boundary edges with its neighbour. The six additional meshes are fitted stitching on the shelf, split lids and inner wheel rim. The master uses **21** material regions, including separate dashboard/console hides, veneers and threads. A changed hide-colour input altered only its own material graph in each of the four mutation tests.

All R7-B static assembly results reproduced, including **1.83 mm** rail joints and **31.7 mm** of armrest clearance to each front-seat envelope. Ten sampled driver-eye rays hit the intended dial dishes. No cockpit mesh intersections were found with the frozen seat pair, rear bench or provisionally placed door. The two documented column-shroud interfaces remain; these are not collision-free or moving-part clearance claims.

The **322 mm fore–aft door-trim gap**, **66 mm seat-mount discrepancy** and rear-bench anchorage remain unresolved. The shell and floor are absent by design. No geometry was moved to force alignment. No runtime GLB, live binding, application, earlier master or pull-request merge is part of this checkpoint.

## Evidence

- [Fresh-open checks](checks.json): assignments, graph signatures, source identities, stitch counts and static measurements. The independently downloaded master and a separate rebuild from the retrieved sources reproduced this report byte for byte.
- [Blender audit](audit.json): 167 mesh components, 87,768 base vertices, 963,916 evaluated triangles; no reported integrity errors. This is **not** the runtime mesh budget or visual approval.
- [Material and binding map](MATERIALS.md): what can be edited separately, what an existing runtime slot would couple, and what requires later authorisation.
- [Review packet](R7-C-review.zip): six labelled comparison sheets and 19 lossless native views (12 from the finished master, two corrected construction-clay macros, one material lab and four frozen R7-B baselines). [Reproduction and verification](README.md).
