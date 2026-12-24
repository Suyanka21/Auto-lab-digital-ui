# Phase A: engineering assessment

Historical record of the assessment completed on 24 December 2026, before R9-B-refined was built. It describes branch `devin/r5-a-front-seat-form` at `5b235cf`. No project file was changed during the assessment. For the current result, read [INSPECTION.md](INSPECTION.md).

## Verified in this pass

| Item | Evidence |
|---|---|
| All 21 checkpoints, R5-A to R9-B | Every published SHA-256 matches |
| 12 owner approval records, R4 to R9-A-refined | Each approved hash resolves to the Blender file now in the repository |
| Current remote | Branch head equals the local checkout; working tree clean |

R9-B geometry preservation, 321 fibre positions and the clean-clone rebuild were verified on 24 December before this assessment. They were not repeated here; they are repeated for any R9-B-refined file.

## Stage status

| Stage | Status |
|---|---|
| R4; R5-D seats; R6-B-refined bench; R7-C1 cockpit; R8-C, D, E, F doors; R9-A-refined roof geometry | Owner approved |
| R9-B finishes and starlight | Published, not approved, defects below |
| R10 shell, R11 validation, R12 runtime | Not started |

## R9-B defects found

| # | Finding | Evidence | Cause | Action |
|---|---|---|---|---|
| 1 | Forward liner too dark at night | Display RGB above the glass: PRIMARY 64/62/68, R9-B 28/27/34. The cognac headrest is also dark: 149/100/69 against 65/38/22 | Night lighting. The liner is not dark relative to the seat: linear ratio 0.48 against 0.32 in the PRIMARY | Correct the lights, not the liner material |
| 2 | Rectangular reflection in the glass | Same patch, day: R9-B 165/174/180. Hiding the two side lights from reflections alone left 89/117/134. Excluding the glass from those lights gave 51/78/96, equal to removing the lights fully, with the nearby trim highlight unchanged (25/25/25) | Two side studio lights reflecting off the lower and upper glass faces. A studio artefact; the glass and geometry behave correctly | Exclude the glass from those two lights only |
| 3 | Glass is blue, not smoked (previously described only as "blue-grey") | Day glass R23 / B45. PRIMARY glass is nearly neutral, R17 / B19 | Tint value 0.245/0.348/0.39 passes far more blue than red, under a blue sky | Correct the tint; check from inside and outside |
| 4 | Liner leans violet | Blue minus red: R9-B 6 to 9, PRIMARY 4 | Blue night lights and a slightly violet base colour | Separate the two causes, then correct |
| 5 | Brightness advice was not measured against the PRIMARY | Medium was recommended by eye | Missing test | Measure the traced points at each level |

## Reference ambiguity

- The PRIMARY dips to a dark band behind the bright forward zone. The approved roof has no matching change in curvature. Geometry stays frozen; this is recorded, not corrected.
- The PRIMARY is a dim lit studio image with stars on, not full night.
- The PRIMARY shows pillars, side glass and a mirror. Those belong to R10 or were never approved. Their absence changes the light on the roof, so final lighting must be rechecked in R11.

## Document and repository conflicts

| Conflict | Resolution |
|---|---|
| `DEVIN_START_HERE.md` still names the R4 handover branch and stage | Current owner directive governs; update the entry point with the next publication |
| `3d/STATE.md` says R6-B visual review is pending | R6-B-refined approval record governs; correct with the next publication |
| "322 mm" and "304.5 mm" read like a left/right pair | They use different features. The first is to a dash trim blade, the second to an air vent. Do not equalise them |
| Roadmap budget: 80,000 triangles, 24 primitives, 5,242,880 bytes per GLB. The roof master alone is 1,364,584 triangles | R12 needs separate lightweight assets. It cannot export the masters |
| Headliner, door and starlight controls are requested for R12 but have no live slots | R12 needs an approved slot and interface design first |
| `main` contains none of R5 to R9; all sit on one branch without a pull request | Published and recoverable, but unmerged. Owner decision at final handover or earlier |

## Execution sequence

1. **R9-B-refined.** Correct defects 1 to 5 in a new folder. Repeat the geometry, 321-point, brightness, glass, rebuild and download checks. Stop for approval.
2. **R10 shell.** Fix shared datums first: floor, sill, hinge, pillar, glass line and seat mounts. Resolve the 66 mm, 322 mm, 304.5 mm, 98.9 mm, 0.3 mm and bench-anchorage items by datum. Then build floor and sills, pillars, and joins to roof, doors and dash. Stop for approval.
3. **R11 validation.** Enclosed cabin, day and night, all rows, every logged discrepancy closed or explained. Stop for approval.
4. **R12 runtime.** Slot and budget design, lightweight assets, baking, asset gate, browser tests and measured performance. Stop for approval.
5. **Final audit and handover.**

R10 depends on approved R9-B finishes only for its roof trim match; its datums depend on the frozen masters. R12 depends on R11 approval.

## Main risks

- **Seat and shell datums (R10):** no approved source fixes them yet. Correct by placement, never by reshaping a master.
- **Runtime budget (R12):** current limits may not hold five seats, four doors, roof and shell at acceptable quality. Measure before promising a result.
- **Memory:** the machine has 7 GB. Full-cabin renders need the lighter instanced loading already used in R8-E onward.
