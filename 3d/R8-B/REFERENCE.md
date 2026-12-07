# R8-B · reference mapping

**Design authority:** [`02_REAR_DOOR_PANELS/PRIMARY/AUTOLAB_SUV_REAR_DOOR_PANEL_PRIMARY_01.jpg`](../../AUTOLAB_INTERIOR_3D_REFERENCE_PACK/02_REAR_DOOR_PANELS/PRIMARY/AUTOLAB_SUV_REAR_DOOR_PANEL_PRIMARY_01.jpg) (SHA-256 `70531b1e…f728`, packed into the master). The [alternate](../../AUTOLAB_INTERIOR_3D_REFERENCE_PACK/02_REAR_DOOR_PANELS/ALTERNATES/AUTOLAB_SUV_REAR_DOOR_PANEL_ALTERNATE_02.jpg) (`d9235957…2e69`) was used only to judge depth and hidden returns. The master-cabin and cabin-shell primaries were used only for the side of the cabin the door occupies. R4 supplied construction methods (section strips, asymmetric sweeps, real recess backs, projected stitches), not outlines, dimensions or topology. No Lexus library image, logo or emblem was used.

R8-B uses the same PRIMARY, packed into the master, and the same frame. No new research or reference was used. The alternate was consulted only for the pocket's hidden depth and the armrest's underside.

## R8-B corrections against the PRIMARY

| Defect | PRIMARY evidence (px) | R8-B change |
|---|---|---|
| Pocket end walls and mouth | One moulded front wall from (402, 432) to (716, 526); arms fade into the lower panel; no separate end plates | Separate end walls, trailing return and back plate removed; one lower panel with a recessed back; front wall rises tangentially from it and fades at both arms; one inner skin joins floor and front return |
| Armrest rear end | Upper roll and lower body end together at ≈ (947, 356) as one rounded volume | Back face held at 26 mm; end tapers over x 885–948; the support tapers in step over its last 24% |
| Walnut reveal at release bezel | Bezel rear diagonal runs parallel to the walnut front edge; the reveal continues the bezel's lower rail | Bezel rear corner at (597, 199); reveal starts under the rail at (588, 198) and tapers out by x 640 |
| Insert lower front tip | Blunt front end at x ≈ 346–352, y 348–361; low relief near the tip | Front boundary moved to the tip; relief 55% near the tip, rising to full by 22% of the length |

## Frame and scale

Outlines were traced on a 1200 × 670 resize of the primary. Door-local metres: `loc(px, py, depth) = ((px − 620) · 0.00120, −depth, (632 − py) · 0.00120)`. The **0.00120 m/px isotropic scale is provisional**; it makes the panel about 1.01 m long and 0.70 m tall. All depths are **inferred**, since the primary is a straight-on image.

The context-only placement (yaw 90°, location `(−0.905, 1.056, 0.361)` m) puts the front edge at y ≈ 0.56 m, the rear edge at y ≈ 1.57 m and the cap top at z ≈ 1.065 m, close to the R4 cap top. The armrest's inner face is at x ≈ −0.770 m, beside the bench's outer face at x = −0.719 m. This is not an installed fit: there is no B/C pillar, sill, hinge line or shell datum yet.

## Feature evidence inherited from R8-A

Rows for the four corrected regions are superseded by the table above.

| Component | Primary evidence (px, analytical frame) | Inferred |
|---|---|---|
| Carrier silhouette, front flange, rear flange notch, wheel-arch cut | Outline traced (front flange ≈ x 207–245; notch ≈ (1003, 284–307); arch from (1016, 309) to (770, 625)) | Carrier thickness 24 mm; arch return section |
| Upper padded cap and welt | Top ≈ y 46–70, lower edge ≈ y 128–139, rounded front return | Crown height 26 mm |
| Release surround, lever, recess | Bezel (350–582, 143–206); lever (460–558, 170–189) | Recess depth ≈ 31 mm |
| Walnut insert and reveal | (553–946, 145–192), rear taper | Proud height and reveal section |
| Cognac insert and rolled seam | Top seam (373, 356) → (1004, 226); front tip ≈ (366, 368) | Crown; end tapers into the carrier |
| Grip and armrest | Rises at (432, 262), joins the armrest at ≈ (533, 352), ends ≈ (935, 349) | Sections; inward projection 135 mm |
| Single passenger window switch | Tray (514–651, 328–345); one switch | Housing depth |
| Speaker | Centre (340, 512), ring radius ≈ 70 px | Shoulder sweep, cone and screen depth |
| Storage pocket | Mouth (402–716, 432–526), bottle divider (530–550) | Cavity depth ≈ 62 mm; floor; end walls; trailing return (R8-A; see corrections) |
| Courtesy lamp | (654–720, 600–618) | Recess depth |
| Stitching | Visible on the insert seam and armrest | Pitch 3.6 mm, 2.6 mm offset |
