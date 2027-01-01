# R11 · validation report, second run

R10-refined-2 was tested with the same [validate.py](validate.py) as the [first run](VALIDATION.md). No check was removed or loosened. One was added: a light-leak test with ten times more rays. Units are mm. These are checks on our own model. No vehicle drawing, scan or load data exists, so they do not show manufacturing fit, strength, crash safety or regulatory compliance.

## Results

| Check | R10-refined | R10-refined-2 |
|---|---|---|
| Surfaces crossing between components, doors shut | 0 | 0 |
| Parts buried inside another; coincident duplicates | 0 | 0 |
| Unsupported groups | 0 | 0 |
| Front doors, every whole degree to 70 | Clear to 69; hinge arm touches the body at 70 | Same |
| Rear doors, every whole degree to 70 | Clear | Clear |
| Both doors on one side open together | Clear | Clear |
| Front seats at 48 trial positions | 0 hit; smallest clearance 17.0 | 0 hit; 17.0 |
| Front seat to door; rear bench to door | 26.5; 26.4 | 26.5; 26.4 |
| Front door trim to nearest body part | 3.7 | 2.4, at a new light baffle |
| Light leaks, standard test, 360,000 rays | 8 | 0 |
| Light leaks, dense test, 3,600,000 rays | 98 | 0 |
| Shell faces with zero area or collapsed UVs | 0 | 0 |
| Rebuild from scripts | Matches | Matches |

Doors are limited to 65. Seat travel range is assumed.

Evidence: [validation](../R10-refined-2/validation.json), [standard leaks](../R10-refined-2/leaks.json), [dense leaks](../R10-refined-2/leaks-dense.json), [bench changes](../R10-refined-2/bench-changes.json), [dash and door measurements](../R10-refined-2/dashend.json).

## Dash to front door

**Finding.** The approved dash ends at X 770. The approved door trim's innermost face is at X 831. The gap was 32 in R10 because I had placed the front doors 29 too far inboard. Correcting that exposed the full width. Neither master is wrong, and no dimension exists to say which width is intended.

**Correction.** A finisher fixed to the body covers the dash end and stops at X 816. It follows the measured outline of the dash end cap. It clears the closed door by 15.1, and the clearance grows as the door opens. The distance between the two masters is still 60.3.

## Light leaks

My first test was too coarse: it found 8 rays where a denser one found 98. The slits were at the windscreen header and lower corners, the quarter-light post, the door shut lines at the belt, the C-pillar top, the front sill and the rear roof corner. Each now has an overlapping seal, baffle or lip. Zero open rays at this density from six points does not prove that light cannot enter; nothing was tested with doors or seals under load.

## ISOFIX

**Bench derivative.** 64 of the 80 approved bench parts are identical. 16 are cut only inside the four slots; elsewhere their surface has not moved by more than 0.01. Two of those 16, the plinths, had their smoothing applied so they could be cut. Four sleeves line the slots.

**Anchors.** Two 6 mm bars in each outer seat, 280 apart. Steel strips carry them through the slots to plates bolted on the floor. At the outer anchors the strip runs inboard of its bar to miss the approved bench feet. A tube ties each pair. Two top-tether loops sit on the cargo floor.

**Unverified:** strength, bolt and floor capacity, bar depth and angle for a real child seat, child-seat fit, top-tether position and strap route, and whether the seatback still folds past the brackets. This is modelled geometry, not an approved child-seat anchorage, and must not be described to customers as working ISOFIX.

## Rear seatbelts and anchorage: limits still open

- Only the two outer belts have webbing. The centre belt has none.
- No retractors are modelled.
- The outer belt hangs beside the seat. The Cabin PRIMARY drapes it across the backrest.
- Guide, path and floor anchor positions are assumed.
- Anchor strength, belt angles and fit on an occupant are **unverified**.
- Rear-bench mounts, bolts and underfloor plates are modelled. Their strength is **unverified**.

## Other limits carried forward

- Hinge axes, latch positions and latching action are assumed or unverified.
- Front-door hinge arms touch the body at 70, five degrees past the 65 limit.
- The R8-F switch tray still has 96 zero-area faces. It and the other source defects are in the [R12 cleanup register](../handover/R12-CLEANUP-REGISTER.md).
- The web application was not changed. Its typecheck and lint report no errors and its 58 tests pass. They do not test this cabin.
