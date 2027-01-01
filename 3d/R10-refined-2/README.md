# R10-refined-2 · pillar, dash gap, light-leak and ISOFIX corrections

**Waiting for owner review. R12 must not start before it.** A separate copy of [R10-refined](../R10-refined/README.md), made under the [1 January 2027 decision](../handover/R10-refined-DECISION.md). R10-refined and every approved master are unchanged.

## What changed from R10-refined

| Item | R10-refined | R10-refined-2 |
|---|---|---|
| Door alignment | One line at X ±877 | Same |
| Pillars | Taupe A, B and C | Taupe A. Graphite B and C, with black plastic belt guides |
| Space beside the dash | 60 to 65 mm open | Dark finisher fixed to the body, clear of the swinging door |
| Light leaks | 98 of 3.6 million rays | 0 |
| Rear bench | Approved R6-B-refined | [ISOFIX derivative](bench.py): four slots with sleeves |
| ISOFIX | Guides only | Floor-bolted brackets, anchor bars and two top-tether loops |

## Review

1. [Pillars](sheets/pillars.jpg)
2. [Dash to door](sheets/dashgap.jpg)
3. [ISOFIX](sheets/isofix.jpg)
4. [Cabin, day and night](sheets/cabin.jpg)

Results and limits: [R11 validation, second run](../R11/VALIDATION-2.md). Source defects for later: [R12 cleanup register](../handover/R12-CLEANUP-REGISTER.md).

## Rebuild from a fresh clone

Requires Linux, Git LFS, Blender 5.2.2 LTS, Python 3 and Pillow 12.3.0. The realized cache needs about 5 GB of memory; run one Blender process at a time.

```bash
set -eu
GIT_LFS_SKIP_SMUDGE=1 git clone --single-branch --depth 1 \
  --branch devin/r5-a-front-seat-form https://github.com/Suyanka21/Auto-lab-digital-ui.git r10-refined-2-check
cd r10-refined-2-check
git lfs pull --include="3d/R*/*.blend,3d/R10-refined-2/*.zip"
sha256sum -c 3d/R10-refined-2/SHA256SUMS
cd 3d/R10-refined-2
export BLENDER="${BLENDER:-blender}"
python3 packet.py --verify-only
"$BLENDER" -b R10-refined-2-assembly.blend --python-exit-code 1 -P verify.py -- /tmp/open.json audit.json
bash build.sh ../R10-refined-2-rebuild
"$BLENDER" -b ../R10-refined-2-rebuild/R10-refined-2-assembly.blend --python-exit-code 1 -P verify.py -- /tmp/rebuilt.json audit.json
```

Compare rebuilds by audit, not by `.blend` checksum. `bash render.sh /new/absolute/path` repeats the validation, both light-leak tests and the renders.
