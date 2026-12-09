# 3D cost log

| Date | Phase | Step | Wall-clock | Attempts | Failures |
|---|---|---|---|---|---|
| 2026-11-16 | 3D-0 | Download + checksum Blender 5.2.2, KTX 4.4.2 | ~5 min | 1 | 0 |
| 2026-11-16 | 3D-0 | Scratch rebuild (prepare, Blender, finalize) | ~27 s per run | 3 | 1: copied script still called `ktx.exe` (ENOENT), so Blender found no `source-render.glb` |
| 2026-11-16 | 3D-0 | Determinism rerun | ~27 s | 1 | 0 |
| 2026-11-16 | 3D-0 | Camera screenshots (SwiftShader) | ~1 min | 1 | 0 |
| 2026-12-09 | R8-C | Rear-door localized refinements, finishes, 41 Cycles views, 5 cognac pads, audits, packet | ~6 h incl. CPU Cycles (≈60–490 s per view) | 3 clay rounds; 2 audit runs | 1: audit flagged courtesy-lamp objects recorded as changed but geometry-identical; record corrected, lamp kept unchanged |
| 2026-12-09 | R8-D | Handed rear door from R8-C, handedness audit + rebuild, 14 Cycles door views, 6 context views, mirror diffs, packet | ~3.5 h incl. CPU Cycles (≈60–550 s per view) | 1 build; 5 audit runs; 1 context reframe | 3: normal-agreement test needed a 10 µm match window and sliver/fade handling (Solidify zero-thickness ends); combined 6-master probe OOM-killed, split per neighbour; front-row context view re-framed (front headrests hid both doors) |
