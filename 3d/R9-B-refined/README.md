# R9-B-refined · corrected headliner lighting and smoked glass

**Waiting for owner visual approval.** This is a separate copy of [R9-B](../R9-B/README.md), which is unchanged. Roof geometry, upholstery, fittings, star positions and star controls are identical to R9-B.

## Review

1. [Against the PRIMARY](sheets/primary.jpg), with R9-B below it.
2. [Star brightness levels](sheets/levels.jpg) in the same crop.
3. [Smoked glass, inside and outside](sheets/glass.jpg).
4. [Driver, passenger and rear views](sheets/sightlines.jpg), before and after.
5. [Fittings](sheets/details.jpg), [five-seat cabin](sheets/cabin.jpg) and [neutral geometry check](sheets/clay.jpg).

[Findings, corrections and limits](INSPECTION.md) · [Phase A assessment](ASSESSMENT.md) · [Measured checks](checks.json) · [Checksums](SHA256SUMS)

## Edit

Open [R9-B-refined-headliner.blend](R9-B-refined-headliner.blend) in Blender 5.2.2 LTS. Star controls are as described in [R9-B](../R9-B/README.md#edit-a-copy). The file opens with the day lighting and stars off. The night lighting is in [refine.py](refine.py) and is applied by [shots.py](shots.py).

## Rebuild from a fresh clone

Requires Linux, Git LFS, Blender 5.2.2 LTS, Python 3, NumPy 2.2.6 and Pillow 12.3.0.

```bash
set -eu
GIT_LFS_SKIP_SMUDGE=1 git clone --single-branch --depth 1 \
  --branch devin/r5-a-front-seat-form https://github.com/Suyanka21/Auto-lab-digital-ui.git r9b-refined-check
cd r9b-refined-check
git lfs pull --include="3d/workspace/working_models/R4-front-door-refined.blend,3d/R*/*.blend,3d/R9-B-refined/*.zip"
sha256sum -c 3d/R9-B-refined/SHA256SUMS 3d/R9-B-refined/inputs.sha256
cd 3d/R9-B-refined
export BLENDER="${BLENDER:-blender}"
work=$(mktemp -d)
python3 packet.py --verify-only
"$BLENDER" -b R9-B-refined-headliner.blend --python-exit-code 1 -P verify.py -- "$work/open.json" audit.json
"$BLENDER" -b --factory-startup --python-exit-code 1 -P refine.py -- "$work/rebuilt.blend"
"$BLENDER" -b "$work/rebuilt.blend" --python-exit-code 1 -P verify.py -- "$work/rebuilt.json" audit.json
```

Compare rebuilds by audit, not by `.blend` checksum. `bash render.sh /new/absolute/path` repeats all 30 renders.
