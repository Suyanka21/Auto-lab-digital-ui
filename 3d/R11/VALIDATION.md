# R11 · validation report

R10 and R10-refined were tested with the same script, [validate.py](validate.py). Units are mm. These are checks on our own model. No vehicle drawing, scan or load data exists, so they do not show manufacturing fit, strength, crash safety or regulatory compliance.

## Results

| Check | R10 | R10-refined |
|---|---|---|
| Surfaces crossing between components, doors shut | 0 | 0 |
| Parts buried inside another | 0 | 0 |
| Coincident duplicates | 0 | 0 |
| Unsupported groups | 16 | 0 |
| Front doors, every whole degree to 70 | Clip the B-pillar cover from 4 | Clear to 69; hinge arm touches the body at 70 |
| Rear doors, every whole degree to 70 | Clear | Clear |
| Both doors on one side open together | Clear | Clear |
| Front seats at 48 trial positions | 42 hit the door trim | 0 hit; smallest clearance 17.0 |
| Front seat to door, normal position | 2.6 | 26.5 |
| Rear bench to door | 54.3 | 26.4 |
| Dash to front door | 32.5 | 60.3 |
| Light-leak rays, of 360,000 | 7 | 8 |
| Shell faces with collapsed UVs | 3 parts | 0 |
| Rebuild from scripts | Matches | Matches |

The door opening limit is set to 65. Seat trial positions are 30, 60, 90 and 120 forward and back, each at 0, 20 and 40 up. The real seat track range is unknown, so this range is assumed.

Support means touching within 1 mm. It proves nothing floats. It does not prove a fastener or strength. Each approved master counts as one unit.

The remaining light-leak rays are at the windscreen base and the door edges. They are not closed.

Evidence: [R10-refined](../R10-refined/validation.json), [R10](validation-r10.json), [light leaks](../R10-refined/leaks.json).

## Engineering items from the R10 decision

| Item | Finding | Status |
|---|---|---|
| Rear bench mounting | Four mounts under the approved feet, now with bolts and underfloor plates | Modelled. Strength **unverified** |
| ISOFIX | Four guides show the location, 280 apart in each outer seat. They rest against the upholstery. The approved bench is solid behind them, so a bracket to the body cannot pass without changing the bench. No top-tether points | **Not solved.** Needs a bench derivative |
| Rear seatbelts | Outer belts run from a pillar guide to a floor anchor, clear of the bench and door. No retractor. The Cabin PRIMARY drapes the belt across the seat; here it hangs beside it. No centre belt webbing | Partly modelled. Path and anchors **unverified** |
| Door latches | Jaws in the doors, striker loops on the body. They clear through the whole door travel | Modelled, positions assumed. Latching action **unverified** |
| 2.6 mm seat clearance | True only at one seat position. R10 failed under movement | Corrected by the door line |
| 57 mm door step | My placement error. The door masters share one depth layout but were placed at different distances | Corrected. Trim backs level at 883; walnut 2 apart; padded tops 5 apart |
| Hinges and opening limits | Two hinges per door on assumed vertical axes | Clear to 65. Real axes **unverified** |

## Source details left unchanged

These are inside approved masters and were not edited:

- The R8-F passenger switch tray has 96 zero-area faces. Not visible in the review renders; must be cleaned for R12.
- 102 parts in approved masters have some faces with collapsed UVs, mostly on thin edges.
- Some pieces inside approved masters sit slightly apart from their neighbours. The largest gap is 9.6 at the front window weatherseal; others include door acoustic backing, speaker screens, armrest releases and the glovebox.

## Corrections to my R10 report

- "No collisions with any door opened to 65 degrees" was wrong. Seven angles were tested and the clash fell between them.
- "2.6 mm clear" did not mention that seat movement was untested.
- The 57 step was described as something the door bodies take up. It was a placement error.
