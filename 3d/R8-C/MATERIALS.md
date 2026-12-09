# R8-C · material specification and future runtime mapping

All R8-C finishes are procedural Cycles node graphs evaluated in object-space metres ([finishes.py](finishes.py)). No colour, grain or perforation is baked into geometry, vertex colours, UVs or image textures; the only packed images in the master are the reference images. Each finish key is one independent material, tagged `R8C_finish` (key) and `R8C_region` (authoring region). [audit.json](audit.json) (`finishKeys`, `componentsDetail[*].finishes`) lists every assignment.

| Key · material | Region | Components | Source and controls |
|---|---|---|---|
| `cognac` · Door / cognac hide | upholstery_primary | Insert, insert top seam, grip and armrest, under-grip return, armrest support | Copy of the approved R5-C-refined `Cognac • surrounds` graph (SHA-256 `c2674a42…00f8`). Same `Hide tone` (0.150, 0.066, 0.023) as the R5-D seats and R7-C1 cockpit hides; perforation off. Edit **Cognac finish → Hide tone**. |
| `black_hide` · Door upper / black hide | upholstery_secondary | Upper padded cap, cap welt, fascia base | Same R5 leather graph, independent `Hide tone` (0.019, 0.018, 0.018). |
| `thread` · Door / tonal double stitch | stitching | Insert and armrest double stitches (separate meshes, A/B rows) | Copy of the approved R5 `Topstitch • warm tonal thread`. Stitch meshes can be hidden or recoloured without touching the hide. |
| `walnut` · Door / walnut along the door | trim | Walnut insert | R7-C `veneer` graph; figure runs along the door length (object X); satin clear coat 0.20 as in the cockpit. Edit **Heartwood / latewood** and **Satin varnish**. |
| `moulding` · Door carrier / graphite moulding | structure | Carrier, lower panel, pocket wall and lip, divider, speaker shoulder, flanges, arch return, leading moulding | R7-C `textured`; roughness 0.43–0.54, fine relief 0.16 mm. |
| `recess` · Cavities / door charcoal lining | recess | Release recess, pivot boss, lamp recess, speaker seal | R7-C cavity lining; roughness 0.62–0.75, low specular. |
| `pocket` · Pocket / flocked lining | recess | Pocket inner skin and floor | Near-black fibre with sheen 0.55. |
| `metal` · Door trim / satin nickel | metal | Release bezel and reveal tail, sculpted lever, speaker ring, switch mark | R7-C satin nickel; metallic 0.90, roughness 0.33–0.42. |
| `grille` · Speaker / perforated graphite grille | speaker | Speaker screen | Staggered 2.1 mm pitch, 0.74 mm-radius holes driven by object X/Z into Alpha; no image. |
| `acoustic` · Speaker / black acoustic cloth | speaker | Acoustic backing behind the grille | Black cloth with sheen 0.35. |
| `switch` · Window switch / satin elastomer | switchgear | Window switch | Roughness 0.53–0.64. |
| `switch_housing` · Switch housing / gloss black | switchgear | Switch tray | Gloss black, roughness 0.12–0.17, coat 0.55; differentiated from the switch. |
| `lens` · Courtesy lamp / frosted diffuser | lens | Lamp lens | Transmission 0.50, IOR 1.49, frosted micro-bump; unlit (no emission). |

Two R8-A zoning tags changed because the finish family differs from the placeholder zoning: listed in `retagged` in the root property `R8C_finishes`.

## Cognac consistency

[coupons.py](coupons.py) renders the same bevelled 96 mm pad, camera, lights and exposure with five materials: R8-C door hide, R5-C-refined surround, R5-D surround, R7-C1 dashboard hide, R7-C1 console hide. All five rendered the same centre mean, RGB (173.6, 124.3, 83.8) on 8-bit output ([checks.json](checks.json)). This shows the shader and dye are the same; the assembled door can still look lighter or darker than a seat where it is lit differently.

## Future mapping to the existing runtime (not applied)

The runtime has seven live bindings (`MAT_Seat_Primary`, `MAT_Seat_Secondary`, `MAT_Seat_Stitching`, `MAT_Steering_Leather`, `MAT_Dashboard_Trim`, `MAT_Cockpit_Accent`, `MAT_Cockpit_Black`) and ten slots ([RUNTIME_CONTRACT](../handover/RUNTIME_CONTRACT.md)). R8-C changes none of them. A future, separately approved door derivative could map:

| R8-C key | Candidate existing binding | Limit |
|---|---|---|
| `cognac` | `MAT_Seat_Primary` if the door insert should follow the seat colour | No door-specific binding exists; independent door colour is master-only |
| `black_hide` | `MAT_Seat_Secondary`, or fixed | Same limit |
| `thread` | `MAT_Seat_Stitching` | Only if door thread follows seat thread |
| `walnut` | `MAT_Dashboard_Trim` (the one shared trim selector) | Door and dashboard wood could not differ at runtime |
| `metal` | `MAT_Cockpit_Accent` | Fixed finish |
| `moulding`, `recess`, `pocket`, `switch`, `switch_housing`, `grille`, `acoustic`, `lens` | `MAT_Cockpit_Black` family, fixed | Local differences would need baking or an atlas in a runtime derivative |

Door-specific runtime bindings are not approved. No GLB was exported.
