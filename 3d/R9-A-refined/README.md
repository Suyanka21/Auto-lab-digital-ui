# R9-A-refined · rear grips and moonroof proportions

**Awaiting owner visual review.** [R9-A was accepted as a technical foundation only](../handover/R9-A-CONDITIONAL.md). This is an editable derivative of that master, not a replacement for it.

1. [Rear grips against PRIMARY](sheets/grips.jpg) and [all four stations in plan](sheets/plan.jpg). The rear pair moved together, including their moulded pockets.
2. [Moonroof against PRIMARY and camera test](sheets/moonroof.jpg). Same geometry in every opening view. Only the explicitly labelled camera test changes the viewpoint.
3. [Clay roof and reveal](sheets/clay.jpg), [tip placement](sheets/fibres.jpg), [occupant sightlines](sheets/sightlines.jpg) and [five-seat context](sheets/assembly.jpg).

[Inspection](INSPECTION.md) · [Changed components](CHANGES.md) · [Geometry checks](audit.json) · [Render checks](checks.json) · [SHA-256](SHA256SUMS)

## Editable source

Open `R9-A-refined-headliner.blend` in Blender 5.2.2 LTS. The collection name remains `R9_A_HEADLINER_MASTER` for the existing tools. Edit a copy. In `R9A • Assist grips`, each rear sweep, foot and hinge remains distinct. Both reliefs are part of the continuous `R9A • Lining` mesh. In `R9A • Fibre tips`, select a loose tip in Edit Mode with **L**. Positions are not automatically constrained. `enabled` (off) and `intensity` (6) drive only the fibre material, not the [graphite study](../R9-A/MATERIALS.md). `-points` means markers on, not night lighting.

Only the roof, its review rig and guides are saved. The render script loads the [R8-F assembly](../R8-F/INSPECTION.md) in memory with original front-door cognac. The PRIMARY sightline hides only the rear bench. `cutdriver` hides only the two driver-side doors; the other cabin views include all seven cabin sources. The sightlines are illustrative, not eye ellipses.

## Reproduce from the branch

Use a Git LFS checkout, not just the review ZIP. The ZIP includes the master, code, evidence and comparison originals; the frozen parent, original references, earlier inputs and shared tools are repository dependencies. Run from the root with Python 3, Pillow (tested 12.3), DejaVu Sans and Blender 5.2.2 LTS. Do not disable Python assertions.

```bash
set -eu
git lfs pull --include="3d/workspace/working_models/R4-front-door-refined.blend,3d/R*/*.blend,3d/R9-A-refined/R9-A-refined-review.zip"
sha256sum -c 3d/R9-A/inputs.sha256 3d/R9-A-refined/inputs.sha256 3d/R9-A-refined/SHA256SUMS
cd 3d/R9-A-refined
export BLENDER="${BLENDER:-blender}"
work=$(mktemp -d)
python3 packet.py --verify-only
"$BLENDER" -b ../R9-A/R9-A-headliner.blend --python-exit-code 1 -P projection.py -- "$work/projection.json"
cmp projection.json "$work/projection.json"
"$BLENDER" -b R9-A-refined-headliner.blend --python-exit-code 1 -P verify.py -- "$work/open.json" audit.json
"$BLENDER" -b --factory-startup --python-exit-code 1 -P derive.py -- "$work/rebuilt.blend"
"$BLENDER" -b "$work/rebuilt.blend" --python-exit-code 1 -P verify.py -- "$work/rebuilt.json" audit.json
```

Optional render replay, one Blender process at a time:

```bash
bash render.sh "$work/renders"
python3 sheets.py "$work/renders" "$work/sheets"
```

The baseline uses ten [pinned R9-A PNGs](inputs.sha256) plus two new R9-A close-ups in `renders/before`. The derivative contributes twelve matched views and one camera sensitivity view. The ZIP collects all before PNGs under `renders/before`. Run `python3 packet.py` only in a staging copy without an existing ZIP. The manifest is relative to the ZIP root; publication checksums are relative to repository root. Verify published bytes by hash, reconstructed geometry by matching audits, not by hashing a re-saved Blender binary. Render timings and denoising may differ on other hardware.
