# R9-B · Graphite headliner and optical fibres

**Owner visual review pending.** [R9-A-refined is approved for geometry](../handover/R9-A-refined-APPROVAL.md). This copy changes finishes, fibre response and studio lighting, not the roof shape, opening, fittings, fibre layout or cabin positions.

## Review

1. [Canopy against the PRIMARY](sheets/canopy.jpg) and [entire underside](sheets/roof.jpg). Day is off, night is medium. The PRIMARY camera hides the rear bench for visibility.
2. [Off, low, medium and high](sheets/levels.jpg) under identical night lighting and exposure. The bottom row isolates the small effect of lens glow. These are emitting surfaces, not the placement markers from the geometry study.
3. [Optical ends, fabric, grip and visor](sheets/materials.jpg) and [moonroof, console and test samples](sheets/glass.jpg). Check small points at native size in the [original renders](renders).
4. [Driver, front passenger and rear passenger](sheets/sightlines.jpg) and [five seats with all four doors](sheets/assembly.jpg). Only the last assembly row hides the two driver-side doors.
5. [Neutral comparison with the approved roof](sheets/clay.jpg). The clay override hides the optical ends on both sides; the [audit](audit.json) checks their coordinates separately.

[Inspection and limitations](INSPECTION.md) · [Materials, controls, exposures and future interfaces](FINISHES.md) · [Evidence checks](checks.json) · [Checksums](SHA256SUMS)

## Edit a copy

Open [R9-B-headliner.blend](R9-B-headliner.blend) in Blender 5.2.2 LTS. The existing `R9_A_HEADLINER_MASTER` collection retains its name. The roof, disabled guides and studio are saved; no cabin component is embedded. Use the `R9B •` materials. To light the stars, select **Fibre tips • edit loose islands**, then **Object Properties → Custom Properties → enabled**. Set `intensity` between 0 and 10; start at 3. Use Cycles rendered shading. The switch does not change the upholstery or the day studio. Night lighting and optical glow are review presets, not stored in the material.

## Independent retrieval and rebuild

Use the repository, not a GitHub source ZIP. The [review packet](R9-B-review.zip) includes the editable copy and review files. It depends on the repository for earlier masters, original design references, shared tools, [geometry construction](../R9-A/build.py) and [approved refinement](../R9-A-refined/derive.py). The three input ledgers pin those dependencies. Use Python 3 with assertions enabled, NumPy 2.2.6, Pillow 12.3.0, DejaVu Sans for sheets and Blender 5.2.2 LTS on Linux. Use a new path for every output.

```bash
set -eu
GIT_LFS_SKIP_SMUDGE=1 git clone --single-branch --depth 1 \
  --branch devin/r5-a-front-seat-form https://github.com/Suyanka21/Auto-lab-digital-ui.git r9b-check
cd r9b-check
git lfs pull --include="3d/workspace/working_models/R4-front-door-refined.blend,3d/R*/*.blend,3d/R9-B/R9-B-review.zip"
sha256sum -c 3d/R9-A/inputs.sha256 3d/R9-A-refined/inputs.sha256 3d/R9-B/inputs.sha256 3d/R9-B/SHA256SUMS
cd 3d/R9-B
export BLENDER="${BLENDER:-blender}"
work=$(mktemp -d)
python3 packet.py --verify-only
"$BLENDER" -b R9-B-headliner.blend --python-exit-code 1 -P validate.py -- "$work/open.json" audit.json
"$BLENDER" -b --factory-startup --python-exit-code 1 -P finish.py -- "$work/rebuilt.blend"
"$BLENDER" -b "$work/rebuilt.blend" --python-exit-code 1 -P validate.py -- "$work/rebuilt.json" audit.json
cmp "$work/open.json" "$work/rebuilt.json"
```

The published files are checked by SHA-256. Compare a new Blender save by its audit, **not** binary identity. The archive's `MANIFEST.sha256` is relative to its extraction root. `packet.py --verify-only` also compares the ZIP to the checkout, including decoded PNG pixels. This is not a claim that other machines will produce identical noise, denoising, render times or metadata.

Optional serial CPU replay, without modifying the checkout:

```bash
bash render.sh "$work/renders"
python3 sheets.py "$work/renders" "$work/sheets"
python3 ../workspace/build_pipeline/original/.agents/skills/realistic-3d-craft/scripts/compare_to_reference.py \
  "$work/renders/primary-night-medium.png" \
  ../../AUTOLAB_INTERIOR_3D_REFERENCE_PACK/07_STARLIGHT_HEADLINER/PRIMARY/AUTOLAB_STARLIGHT_HEADLINER_CABIN_VIEW_01.jpg \
  --out "$work/comparison.json"
```

For a new packet use a separate staging copy with the same repository structure, new `renders/` and `sheets/`, saved and rebuilt audit reports, comparison and no existing archive. Run `python3 packet.py` there. Do not overwrite this checkpoint.
