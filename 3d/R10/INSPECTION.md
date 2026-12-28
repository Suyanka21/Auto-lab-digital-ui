# R10 · technical audit and limits

## Checks

| Check | Result | Evidence |
|---|---|---|
| Approved masters unchanged | All eight sources match their recorded SHA-256 | [audit.json](audit.json), [inventory.json](inventory.json) |
| Placement | The seven linked components sit exactly in the R8-F frame; the headliner is at its own origin | audit.json |
| Headliner copy | 92 meshes identical to R9-B-refined, star controls editable | audit.json |
| Front seat derivative | Only the two recline paddles differ from R5-D | audit.json |
| Shell against approved parts | No surface intersections | [clearance.json](clearance.json) |
| Approved parts against each other | No surface intersections. The 16-face-pair overlap per side is gone | clearance.json |
| Door swing | No surface intersections for any door at 2, 5, 10, 20, 35, 50 and 65 degrees, other doors closed | clearance.json |
| Openings to the outside | 7 of 360,000 test rays from six cabin points escape between parts | [leaks.json](leaks.json) |
| Duplicates | No duplicated shell part names | clearance.json |
| Rebuild from scripts | Same audit as the published files | [audit_rebuild.json](audit_rebuild.json) |

The intersection test compares surfaces. It does not prove clearance between checked door angles, and it ignores parts of the shell that are meant to overlap each other, such as trim over pillars.

## Smallest clearances (mm)

| Between | Clearance |
|---|---:|
| Floor mounts and seat or bench feet | 0.05, intended contact |
| Recline paddle and front-door pocket lip | 2.6 |
| Rear door trim and its seal | 2.6 |
| Front door trim and its seal | 3.7 |
| Headliner and roof side rail | 4.0 |
| Console bin and floor | 4.3 |
| Cowl shelf and dash | 7.4 |
| Hinge pillar trim and dash end | 21.2 |
| Sill and front seat feet | 38.5 |

## Defects found and fixed during R10

| Defect | Fix |
|---|---|
| Door edges first estimated from sparse points, so seals and sills cut into the trims | Edges now measured along every mesh edge and offset by an exact gap |
| Rear door edge would strike the front door and sill when opening | Rear hinge axis moved within the assumed zone |
| Light visible between liner and window frames, at the C-pillar and at the windscreen base | Stop lips and seals added; ray test added |
| Tailgate corners showed inner trim through the skin | Skin moved out |
| Fill lights left a hard line on the seat backs and a disc in the rear glass | Review lighting changed. No model change |

## Limits

- **No vehicle data.** Hinges, glass planes, sills and exterior shape are assumed. See [the datum table](RECONCILIATION.md#datums).
- **Exterior is a plain cabin body.** There is no bonnet, wheels, lamps, bumpers or door mirrors. The PRIMARY's exposed metal is deliberately not modelled, as the reference manifest requires.
- **Not modelled:** rear seat belts, door latches, hinges as hardware, fasteners, ISOFIX, sun-blind and cargo fittings. The bench keeps its own belt receivers.
- **Assumed additions:** two plain pedals, front belts and an unbranded mirror. The mirror and front belts follow the references; the pedals follow only the SECONDARY shell image.
- **Pillar trim is graphite suede,** following the starlight PRIMARY. The cabin PRIMARY shows beige, which conflicts with the approved headliner.
- **Carpet is charcoal,** following the shell PRIMARY. The cabin PRIMARY shows taupe.
- **Weight:** detailed review geometry, not a runtime asset. The limit for runtime work is unchanged.
