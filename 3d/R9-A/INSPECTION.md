# R9-A · geometry inspection

Owner decision: **pending**. Review the opening, curvature, overhead proportions and point distribution, not night lighting or installed fit.

## Design evidence

Only the existing AI design images from `AUTOLAB_INTERIOR_3D_REFERENCE_PACK` were used. All four are 2752 × 1536; [actual hashes](inputs.sha256), not the older prose ledger, identify them. They are not calibrated projections or dimensioned drawings.

| Source | Role and limits |
|---|---|
| `07_STARLIGHT_HEADLINER/PRIMARY/AUTOLAB_STARLIGHT_HEADLINER_CABIN_VIEW_01.jpg` | Governs dark continuous canopy, side drop, transverse change in crown, two irregular star fields with a quieter strip, forward single aperture with dark reveal, central console, folded visors and two pairs of grips. |
| `07_STARLIGHT_HEADLINER/SECONDARY/AUTOLAB_STARLIGHT_HEADLINER_DETAIL_02.jpg` | Supports grip elbows and pivot covers, overhead control plate, lamp segmentation, visor pulls and mounts. The extra grilles and conspicuous stitched outlines are not evident in the PRIMARY; not added. |
| `00_MASTER_CABIN/PRIMARY/AUTOLAB_SUV_MASTER_CABIN_3Q_SIDE_VIEW_01.jpg` | Uses roof-to-seat hierarchy, forward opening and handle positions, not the light headlining or seat geometry. |
| `06_CABIN_SHELL/PRIMARY/AUTOLAB_SUV_CABIN_SHELL_3Q_CUTAWAY_01.jpg` | Uses roof sweep, narrowing ends and indicative pillar junctions. No bodywork, exposed structure or hidden mechanisms reconstructed. |

At 1400 px analytical width the PRIMARY's opening runs approximately from (500,405)–(920,405) to (540,462)–(878,462); the visor rail spans about x=475–947 at y=490–520. The rear grip centres are around x=285/1136 at y=340. These are framing cues only. The comparison camera looks forward and up from (0,1.94,1.21) m, 20.8 mm lens on 36 mm width. It is **not** an eye point. Only the bench is hidden for the matched PRIMARY pair; otherwise the head restraints obstruct this virtual viewpoint. The overhead comparison uses a steeper, lower roof-only camera. Neither guide is projected as a texture. Seat and steering positions follow the existing masters, not the AI camera or handedness.

## Inferred design dimensions

Millimetres below are modelling choices unless marked measured. +X driver, −Y forward, +Z up. Roof origin, rotation and scale are identity in the R8-F assembly. No adjustment to other components.

| Region | Construction and assumption |
|---|---|
| Envelope | Front centre −630 to rear centre +1710 Y; widest span 1496. The width narrows over the dash and again aft of row two. Transverse fall increases at the glass line; longitudinal crown rolls into header and rear return. 14 vertical build-up over the main field, not a material gauge. |
| Single moonroof | 880 × 590 nominal liner throat centred on (0,−10) with 56 corner radius. Continuous quad shoulder rolls upward into separate seal, stepped surround and inner gasket. Inset 842 × 552 curved smoke panel, 5 thick. Opaque proxy, no sliding mechanism, optical stack, shade or drainage. |
| Header | Paired 404 × 168 padded visor cages centred at (±348,−493), 26 deep, in formed relief with pivot and keeper pads. Separate pull, vanity inset and unlettered placard. Console centre (0,−501), approximately 216 × 216, shaped upper land, recessed plate, four rocker regions and three unlit fluted lens zones. No invented functions, warnings, controls artwork or mirror system. |
| Grip returns | Four contoured recesses at Y −120 and +945. 178 nominal foot spacing, bent sweep with varying section and separate hinge covers. Stowed geometry only. |
| Fibres | Read `landmarks.json` as image coordinates of isolated highlights in canopy masks. Raycast from the PRIMARY camera onto the evaluated liner; exclude rim, glass, header, steep shoulders and near duplicates. 271 transferred positions from 297 candidates, plus 50 seeded infill positions (seed 9051). The two fields and side strips are design approximations, not a measured pattern. Each 30-vertex tip straddles the surface with a shallow exposed cap. Marker radii 1.22–2.03 are for review legibility, not fibre gauges. |

## Construction checks

The [Blender audit](audit.json) contains each part's source and evaluated digests, UV and material names, counts, six interface centres, seven sections, nine opening rays and all tip coordinates. It checks 92 mesh objects (157,850 base vertices, 1,364,584 evaluated triangles), finite data, contiguous two-sided edge adjacency and positive signed volume per evaluated object. Individual parts are separate closed forms, not a Boolean union. Metre-scale dominant-axis UVs are authoring coordinates, not a non-overlapping bake atlas. The finish study uses object-space noise.

* The liner underside measures Z=1586.94 at (0,400), 1472.10 at (720,400) and 1496.63 at (0,1620). The seven vertical sections measure 14 through the main lining. Nine upward rays through the aperture miss the liner and reach the separate panel.
* All 92 meshes are connected to the liner through the evaluated face-contact graph. This is a seating check, **not** zero interference: stepped trims, pads, lenses, buttons and fibre ends intentionally enter adjoining pieces. Vertical rays from above at evaluated hardware vertices leave at least 8.05 to the back at the grips, 9.97 at the visors and 9.87 at the pod. These are not fastener or tolerance specifications.
* Every tip centre on the exposure ring is within 0.35 of the cabin face and clears the panel in plan. The control test changed emission strength to 2, 4 and back to 0 while the evaluated liner geometry/UV digest stayed fixed. No image maps carry stars. Sheet markers show locations only.
* Reopening a separately scripted rebuild gave the same audit, including topology, vertex and UV hashes before and after modifiers. The binary Blender checksum differs after re-saving; use the published sum to check download integrity.

## Visual inspection · 22 Cycles images

* **PRIMARY:** at 1400 px comparison width the opening spans roughly x=490–904 near y=404 and x=534–860 near y=450. The upper boundary tracks the design closely, but the opening reads slightly shallower and the visor rail a little higher. The exposed edge returns stop abruptly where the reference continues down the pillars. There is no mirror or glass surround in this scope.
* **Rear grips:** their centres project near x=192/1208 rather than 285/1136. They sit farther outboard, with a longer, flatter visible bar, particularly in the SECONDARY comparison. The pads follow the liner's side fall. Check the placement against the eventual window heads before treating this as final.
* **Transverse band:** a sharp brightness change between the rear handles is stronger than the PRIMARY’s soft transition. In the 1660 px clay plan the centre transition at row 560 corresponds to Y ≈ 966, where the aisle softbox plane crosses the liner. A 1 mm ray sweep at X=0 from Y=940–990 found at most 0.0536 mm change in height per step. This points to the studio light cutoff, not a split in the geometry. The same rig was kept throughout.
* **Moonroof and header:** the seal steps remain continuous around the corner in the detail and clay images. Side softboxes reflect as broad white patches on the opaque study panel in both front upward views. The unlit lenses and blank visor labels read brighter and simpler than the references. Keys, covers, elbows and visor pulls are separate shapes, not functional models.
* **Points:** the traced centres reproject to 271 distinct PRIMARY candidates within 0.389 px at source resolution, mean 0.208 px. This checks the transfer, not the inferred roof dimensions, or whether every candidate is a fibre. A few short rows are noticeable around the opening. Foreshortened tips look oval, and the nearest tips look larger than in the PRIMARY. The off view still shows pale discs. No bloom, variation in luminous output or night tuning.
* **Context:** the seat backs are wider in projection than the PRIMARY. The two cutaways expose the seating under the roof without repositioning anything. In the driver-side cutaway the rear restraint overlaps the far return in projection only. See the side elevation and separate bounds below. The cockpit and rear-door edges are dark under the overhead review rig; use R8-F for their finish assessment.

## Shell handoff — not installed fit

[Full context bounds](renders/assembly.json): the lowest roof assembly bound is at Z ≈ 1356. Subtracting each component’s highest Z gives 26.7 above the bench, 50.7 above the front pair, 238.8 above the cockpit, 289.6 above each front door and 290.4 above each rear door. These are conservative **global Z interval separations**: the extrema need not be at the same X/Y. They rule out roof overlap in this position but do not measure local head clearance. The bright strip above the liner in side elevation is the exposed inset panel seen without a body skin; the plain near door backs in the exterior views are not exterior body designs.

The six empty markers identify **100 mm provisional zones**, not bolts. At each side: A near (±689,−477,1395), B (±748,510,1440), C (±713,1440,1396). B corresponds to the midpoint of the existing front/rear trim break. Resolve the windshield header and rear closure, glass rake and belt-to-roof sections, seal depth, closed door sweeps, pillar trim overlaps, shell stack and attachment hard points before setting final edges. Occupant envelopes, movable visor/handle clearance and actual headroom are not established.

The [R8-F discrepancies](../R8-F/INSPECTION.md#4-carried-forward-discrepancies-and-classification) all remain:

| Integration responsibility | Outstanding item |
|---|---|
| Coordinate alignment | Pocket lip versus recline paddle: 16 intersecting face pairs per side around (±704.6,35.1,352.6), about 0.28 penetration on the seat vertex estimate. Need closed-door trim and seat-track datums. |
| Shell geometry | Passenger walnut to dash blade 322 fore-aft (311 to end cap); driver 304.5 to outer register, **not** an equivalent blade. Front/rear trim bounds separated 98.9 fore-aft; bottom heights 194 vs 365. Pillars, hinge positions, sills, apertures and glass lines undefined. |
| Mounting | Front rail/floor discrepancy 66; bench anchorage and door and roof mounts unresolved. Do not shift masters to disguise these gaps. |
