# R10 · cabin shell and five-seat assembly

**Waiting for owner visual and technical approval.** This stage puts every approved component into one enclosed cabin. No approved master was edited or moved.

## Review

1. [Against the references](sheets/references.jpg)
2. [Occupant views, day and night](sheets/occupants.jpg)
3. [Exterior and cutaways](sheets/cutaways.jpg)
4. [Joints and mounts](sheets/joints.jpg)
5. [Neutral geometry](sheets/clay.jpg)

[Dimensional reconciliation](RECONCILIATION.md) · [Assembly hierarchy](ASSEMBLY.md) · [Technical audit and limits](INSPECTION.md) · [Checksums](SHA256SUMS)

## Files

| File | Content |
|---|---|
| [R10-assembly.blend](R10-assembly.blend) | The whole cabin. Links the approved masters by relative path |
| [R10-shell.blend](R10-shell.blend) | Editable shell, door bodies and glass |
| [R10-front-seats.blend](R10-front-seats.blend) | R5-D copy with two shallower recline paddles |
| [form.py](form.py), [shell.py](shell.py), [seats.py](seats.py), [assemble.py](assemble.py) | Build scripts |

## Rebuild from a fresh clone

Requires Linux, Git LFS, Blender 5.2.2 LTS, Python 3 and Pillow 12.3.0. The realized audit cache needs about 4 GB of memory.

```bash
set -eu
GIT_LFS_SKIP_SMUDGE=1 git clone --single-branch --depth 1 \
  --branch devin/r5-a-front-seat-form https://github.com/Suyanka21/Auto-lab-digital-ui.git r10-check
cd r10-check
git lfs pull --include="3d/R*/*.blend,3d/R10/*.zip"
sha256sum -c 3d/R10/SHA256SUMS
cd 3d/R10
export BLENDER="${BLENDER:-blender}"
python3 packet.py --verify-only
"$BLENDER" -b R10-assembly.blend --python-exit-code 1 -P verify.py -- /tmp/r10-open.json audit.json
bash build.sh ../R10-rebuild
"$BLENDER" -b ../R10-rebuild/R10-assembly.blend --python-exit-code 1 -P verify.py -- /tmp/r10-rebuilt.json audit.json
```

Compare rebuilds by audit, not by `.blend` checksum. `bash render.sh /new/absolute/path` repeats the interference and light-leak audits and all 27 renders.
