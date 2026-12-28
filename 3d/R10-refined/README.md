# R10-refined · engineering closure copy of R10

**Waiting for owner visual and technical approval.** A separate copy. R10 and every approved master are unchanged. The [R11 scope](../R11/SCOPE.md) sets what was checked; the [R11 validation report](../R11/VALIDATION.md) gives results and open issues.

## What changed from R10

| Item | R10 | R10-refined |
|---|---|---|
| A, B and C-pillar trim | Graphite suede | Warm taupe suede. Lower B-pillar stays black plastic |
| Door trims | Front X ±848, rear ±905 | All four at ±877. Fore-aft position and height unchanged |
| Front seats | Copy with shallower recline paddles | Approved R5-D, unmodified |
| Side glass, body skin, B-pillar cover | Fitted to the stepped doors | Refitted to the common line |
| Hinges, latches and strikers | Not modelled | Modelled, assumed positions |
| Rear outer belts | Two loose guides | Webbing, guide, tongue and floor anchor, assumed path |
| Bench mounts | Four plastic mounts | Bolts and underfloor plates added |
| ISOFIX | None | Four guides marking the location only |
| Loose shell parts | 16 unsupported groups | Brackets, clips and stops added |

## Review

1. [Pillars](sheets/pillars.jpg)
2. [Door line](sheets/doorline.jpg)
3. [Provisional hardware](sheets/hardware.jpg)
4. [Cabin views, day and night](sheets/cabin.jpg)

## Rebuild from a fresh clone

Requires Linux, Git LFS, Blender 5.2.2 LTS, Python 3 and Pillow 12.3.0. The realized cache needs about 4 GB of memory.

```bash
set -eu
GIT_LFS_SKIP_SMUDGE=1 git clone --single-branch --depth 1 \
  --branch devin/r5-a-front-seat-form https://github.com/Suyanka21/Auto-lab-digital-ui.git r10-refined-check
cd r10-refined-check
git lfs pull --include="3d/R*/*.blend,3d/R10-refined/*.zip"
sha256sum -c 3d/R10-refined/SHA256SUMS
cd 3d/R10-refined
export BLENDER="${BLENDER:-blender}"
python3 packet.py --verify-only
"$BLENDER" -b R10-refined-assembly.blend --python-exit-code 1 -P verify.py -- /tmp/open.json audit.json
bash build.sh ../R10-refined-rebuild
"$BLENDER" -b ../R10-refined-rebuild/R10-refined-assembly.blend --python-exit-code 1 -P verify.py -- /tmp/rebuilt.json audit.json
```

Compare rebuilds by audit, not by `.blend` checksum. `bash render.sh /new/absolute/path` repeats the validation, light-leak test and renders.
