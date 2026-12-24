# R9-B-refined · inspection

All colour values are display values from 0 to 255, measured at fixed regions in matched views. They are not physical light measurements.

## Defects and corrections

| # | Region and symptom | Cause, and how it was isolated | Correction | Result |
|---|---|---|---|---|
| 1 | Forward liner too dark at night | Lighting. The seats were dark in the same view, and the day view of the same material was readable. The material was not changed in any test, and changing the lights alone raised the liner | New night light powers and near-neutral colours. Exposure unchanged at +2.48 EV | Liner above the glass: 28/27/34 to 55/53/60. PRIMARY 64/62/68 |
| 2 | Rectangle in the glass | The two side studio lights reflect off both glass faces. Hiding their reflections alone left part of it; excluding the glass from both lights removed it | The glass ignores those two lights. All other parts still receive them | Same patch: 165/173/179 to 63/76/87. Trim beside it unchanged within 0.3 |
| 3 | Glass looks blue | The tint let through much more blue than red | Tint 0.245/0.348/0.39 to 0.315/0.333/0.335 | Reads as neutral smoke from inside and outside. A blue cast remains by day because the studio sky is blue |
| 4 | Liner leans violet at night | Night light colour. Neutral lights removed most of it with the base colour unchanged | Included in 1 | Blue minus red above the glass: 6 to 5. PRIMARY 4 |

Exposure, normals and camera were ruled out for defect 1: exposure and camera are the same before and after, and the surface normals come from unchanged geometry.

## Star brightness against the PRIMARY

297 traced star positions in the same frame. "Near white" is the share of stars peaking above 245.

| | Median peak | Near white | Median bright area, pixels |
|---|---:|---:|---:|
| PRIMARY | 255 | 73% | 4 |
| Low | 155 | 0% | 1 |
| **Medium** | 231 | 41% | 5 |
| High | 254 | 66% | 7 |

No level matches both properties. Medium is closest in star size; high is closest in peak brightness but its stars are larger than the PRIMARY's. Medium stays the recommended default.

## Preservation

- [Audit](audit.json): all 92 meshes, UVs, transforms, material assignments, 321 star positions, eight control tests and every shader except the glass equal the published R9-B audit. This rules out duplicated parts and misplaced materials. A [rebuild](audit_rebuild.json) gives the same audit.
- [Neutral views](sheets/clay.jpg) match R9-B; differences are recorded in [checks.json](checks.json).
- All 321 stars land on separate pixels in the night plan, with a dimmest peak of 208.
- Overhead controls, vanity inserts, grab handles, seals and reveals were inspected by day in the [fittings sheet](sheets/details.jpg). No defect needing correction was found.

## Remaining differences for owner judgement

- **Rear liner is brighter than the PRIMARY** at night: 51 against 30. The PRIMARY falls into shadow behind the bright forward zone; this roof is lit more evenly. The approved geometry has no matching change in curvature, and the missing pillars and side glass would block some of this light. Recheck in the enclosed cabin.
- **Night now reads as a dim lit cabin,** like the PRIMARY, not as full darkness. In the view from the dash, the front seats look about as bright at night as by day.
- **Cognac is more orange than the PRIMARY** in this light: headrest 141/87/41 against 150/100/69. The approved leather was not changed.
- **Nap is smoother than the PRIMARY** at cabin distance. This was already so in R9-B and is not one of the listed defects.
- The PRIMARY's pillars, side glass and mirror are absent. The shell belongs to R10.

The glass remains a visual study, not certified glazing. All open fit issues recorded in [R9-B](../R9-B/INSPECTION.md#assembly-and-open-work) carry forward unchanged.
