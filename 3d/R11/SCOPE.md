# R11 · validation scope

Set on 28 December 2026 from the repository at `a33d9ef`, the approved masters, the [R10 decision](../handover/R10-DECISION.md) and a fresh validation of R10.

## Starting state, checked and not assumed

| Item | State found |
|---|---|
| Approved masters | Eight component files match their recorded SHA-256 |
| R10 | Published and rebuildable, but not technically closed |
| R10 door check | **Wrong.** It tested seven angles. At one-degree steps both front doors clip the B-pillar cover at 4 degrees |
| R10 seat travel | **Not tested in R10.** Front seats hit the door trims at 42 of 48 trial positions |
| R10 support | 16 groups touched nothing: pedals, tailgate trim, dash, headliner, doors, rear belt guides |
| R10 door line | Front and rear trims 57 mm out of line, hidden behind the skins |
| Application tests | Typecheck and lint pass; 58 of 58 tests pass. They test the old web app, not this cabin |
| Web configurator | Still shows the older front-cabin assets. Nothing from R5 to R10 is in it |

## In scope

1. Close the R10 engineering items on a separate copy, [R10-refined](../R10-refined/README.md).
2. Change the pillar trim to warm taupe.
3. Validate R10 and R10-refined with one stricter validator, [validate.py](validate.py): crossings between components, buried parts, support, duplicates, meshes, UVs, materials, every whole degree of door travel, both doors on a side open together, front-seat travel, light gaps, rebuild.
4. Compare with the Cabin and Starlight PRIMARYs by day and night.

## Out of scope

Runtime assets, configurator changes, production export and merging (R12). Structural strength, crash, regulatory and manufacturing approval: no data exists in this project to support them.

## Acceptance

Every finding is reported. A check that cannot be made is marked unverified. The owner decides visual approval.
