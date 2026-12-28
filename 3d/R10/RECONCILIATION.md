# R10 · dimensional reconciliation

Units are mm. "Measured" means taken from evaluated approved geometry in the R8-F placement ([inventory.json](inventory.json), [profiles.json](profiles.json)) or from the assembled cabin ([clearance.json](clearance.json)). "Assumed" means a design choice: no vehicle drawing or scan exists. These are scene checks, not manufacturing or installed-fit claims.

## Previously open issues

| Issue | Original | Measured now | Source of the original | Resolution | Resulting fit |
|---|---|---|---|---|---|
| Front seat mounting | 66 | Feet undersides at Z 244.0, all eight | R5-D compared its feet with the lowest point of the old production seat, about Z 310 | It was a difference between two seat models, not a gap. Eight floor mounts now sit at the feet. Seats not moved | Feet rest on the mounts (0.05 modelling gap) |
| Passenger dash trim to door walnut | 322 | 322.0 | R8-F: fore-aft distance from the walnut's front end to the dash trim blade | It is the distance between two trim features. The door trim itself spans it and runs 184 past the dash end cap. No geometry added or moved | No open gap: the space is door trim, then the hinge pillar trim |
| Driver outer vent to door walnut | 304.5 | 304.5 | R8-F: same distance on the driver side, to the outer vent | Same finding | Same |
| Front to rear door separation | 98.9 | 98.9, Y 460.8 to 559.7 | R8-F | Filled by the B-pillar, which the roof master already marked at Y 510 | 13 designed shut gap each side with a seal inside it |
| Front door pocket and seat recline paddle | About 0.3 overlap, 16 face pairs per side | Reproduced from the frozen masters | R8-F | Corrected seat derivative, [R10-front-seats.blend](R10-front-seats.blend): both recline paddles are 4 shallower on the outboard side. R5-D unchanged | 2.6 clear, both sides |
| Rear bench anchorage | Undefined | Four feet at Z 255.0 | R6-B-refined | Four floor mounts at the feet, floor stepped up 11 to suit. Bench not moved | Feet rest on the mounts (0.05 modelling gap). Fasteners, ISOFIX and belt anchors not designed |

## Datums

| Datum | Value | Basis |
|---|---|---|
| Front floor / rear floor / cargo floor | Z 236 / 247 / 580 | Assumed carpet surface, set from the measured feet planes |
| Front / rear mounting plane | Z 244 / 255 | Measured |
| B-pillar | Y 510 | Measured (doors and roof marker agree) |
| A and C pillar heads | Y -477, 1440 | Measured roof markers; the trims follow the liner edge there |
| Belt line | Z about 1066 | Measured door tops |
| Front / rear trim backs | X ±854 / ±911 | Measured. **New finding: a 57 sideways step between front and rear doors.** The door bodies take it up behind one continuous outer skin |
| Front / rear door lower edges | Z 193.6 / 365.0 | Measured. The sill steps up behind the front door to suit |
| Side glass plane | Bowed at the belt, leaning in to 34 outside the liner edge | Assumed; it must clear both trim backs |
| Front hinge axes | X ±903, Y -700, vertical | Assumed |
| Rear hinge axes | X ±930, Y 521, vertical | Assumed |
| Latches | Not positioned | No evidence. Reserved at the rear edge of each door |
| Sill outer face, rocker, wheel opening | See `form.py` | Assumed |
| Windscreen | Roof edge Y -658, base Y -1258, about 42° from horizontal at centre | Assumed; clears the dash |
| Rear glass and tailgate | Roof edge Y 1726, glass base Y 2094 | Assumed |

All assumed curves and values are in [form.py](form.py) and [shell.py](shell.py). A measured vehicle drawing or scan would replace them.
