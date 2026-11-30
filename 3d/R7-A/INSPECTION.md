# R7-A inspection · for owner review

**Decision requested:** judge the height and sweep of the driver brow, the breadth of the wheel centre and the dashboard-to-tunnel transition **before** detailed construction. Start with `sheets/primary.jpg`; use `sheets/change.jpg` for the existing and new shapes under identical single-clay conditions. Neither image is a fidelity score.

## What the Cycles views show

| Region | Compared with the approved design | Remaining discrepancy |
| --- | --- | --- |
| Upper dashboard | The continuous cowl crests over a separate, recessed two-dish binnacle. The raised blank display has a cased edge and saddle on the second shelf. | The brow rises more locally and its sides turn down more abruptly than the primary’s longer padded sweep. The near edge of the visor meets its vault with a visible crease. |
| Passenger and centre fascia | The padded shelf bridges the stack; the trim blade narrows towards the end outlet. The stack contains twin register wells, a central boss, controls on carriers and a lower storage bay. | The stack reads as horizontal bands. The passenger vent is more rectangular, the glovebox face flatter and the end cap fuller than the primary. No finished control legends, clock face or working vents. |
| Wheel | The three-spoke opening, wider lower spoke, flared side grips, separate control pods and unbranded pad are visible separately from both instruments. In profile the shroud extends back to the inclined dashboard interface. | The centre pad reads squarer than the primary; the thumb transitions are subdued. The buried column end shows radial pinching in the isolated rear view. No steering mechanism, final wrap or stitching. |
| Tunnel | The rail rises into both sides of the stack. The offset selector, controller, two wells, split padded lid and rear outlet reserve share one deck. Both wells have sidewalls and actual floors. | The selector boot is a smooth envelope, the two circular wells are separate rather than a linked opening, and the rotary station is partly screened in the low oblique. The sidewall lacks the primary’s sculpted storage relief. No assumed rear sockets or ducts. |
| Cabin | The rear perspective shows the wheel partly behind the driver headrest and the stack between the seats. The elevated context uses both frozen rows and the rigid door benchmark. | The eye view is closer to the front headrests than the cabin reference. Only one door is shown; no floor, roof or cabin shell was inferred. |

**Corrections during inspection.** The pilot showed daylight under the brow and an open-looking aft console. A recessed vault and a closed rear return were added. A first sightline test then found that the large instrument well obscured the blank dish faces despite their rims remaining visible. Moving the dishes 17 mm forward inside that well cleared both faces. The final packet contains only views of the corrected source, apart from the separately labelled production baseline.

## Model-space checks

| Question | Observation in the fixed pose |
| --- | --- |
| Dashboard meets tunnel | Six cross-group triangle-surface contacts: carrier against two deck lands and two rails, storage-bay toe against the same lands. These are deliberate form overlaps, not joined production seams. |
| Steering column meets dash | Column shroud meets binnacle and knee return. No rim/stack or wheel/tunnel intersection. Wheel centre X = +425 mm, on the provisional driver station. The complete asymmetrical driver-seat envelope midpoint lies 5.5 mm farther outboard. |
| Instrument visibility | Five rays per dish from (+425, +192, +1205) mm reach the intended face first: centre and four offsets. Not a regulatory field-of-view or readability check. |
| Console versus seats | No evaluated cockpit surfaces intersect either seat row. Full-width maximum of 338 mm is at the forward interface; the split lid clears each front-seat lateral envelope by 31.7 mm. The lid crest is 99.1 mm above the highest front cushion surface; the aft console and rear-bench envelopes have 334.8 mm fore–aft separation. |
| Cupholder depth | Vertical rays at the two well stations reach their respective floors 62.4 and 63.6 mm below local deck level. These are model depths, not fit tests for a particular cup. |
| Wheel and knee space | Rim and driver seat overlap in fore–aft projection by 40.2 mm but do not intersect in 3D. Horizontal forward rays at Y = −320, Z = 620 mm reach the driver knee return after 267.5 mm and the passenger lid after 263.9 mm. At Z = 740 mm the driver ray meets the lower spoke almost immediately. No surface was found within 800 mm at the lower 480 mm stations: the floor/firewall is absent, **not** verified clear. |
| Door-side interface | With the isolated R4 panel rotated +90° about Z and placed at (−848, −117, +190) mm, no cockpit triangles cross it. The dash blade lies at Z = 840–887 mm, inside the door veneer’s 826–902 mm range, but their fore–aft spans end **322 mm apart**. This does not establish a continuous trim line or door closure. |

A clean rebuild reproduced the evaluated geometry digest and complete measurement JSON. The fresh-open data audit checked 96 independently editable meshes (48 dashboard, 15 wheel, 33 console), material indices, UV presence and finite geometry; 593,364 evaluated triangles. The UVs are metre-scale inspection projections, not a non-overlapping bake atlas. Intersection tests compare evaluated surfaces across named groups, not every internal join, enclosed volumes or moving parts.

**Limits.** The 66 mm front mounting discrepancy and rear anchorage remain unresolved. No occupant clearance, exact equipment variant, production fit, runtime equivalence or visual approval is established. No seat or door geometry was changed. Stop at R7-A.
