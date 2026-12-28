# R10 · assembly hierarchy

`R10-assembly.blend` links the approved files read-only by relative path. Keep the repository folder structure when moving it. The headliner is a local copy, checked identical to R9-B-refined, so its star controls can be edited here.

```
R10 • Five-seat cabin
├─ Shell                                    R10-shell.blend
│  ├─ floor, tunnel, mounts
│  ├─ left side / right side                pillars, sill, seals, quarter glass, front belts
│  ├─ screens and tailgate                  windscreen, rear glass, cowl, mirror
│  └─ roof skin
├─ Cockpit • dash, steering, console        R7-C1
├─ Front seats                              R10-front-seats.blend (R5-D, two paddles changed)
├─ Rear bench                               R6-B-refined
├─ Headliner • R9-B-refined copy            liner, moonroof, overhead controls, 321 star tips
├─ Door • front left • driver    (+X)       R8-E trim + R10 door body and glass
├─ Door • front right • passenger (-X)      R8-F trim + R10 door body and glass
├─ Door • rear left              (+X)       R8-D trim + R10 door body and glass
└─ Door • rear right             (-X)       R8-C trim + R10 door body and glass
```

- **Open a door:** select its empty and change the custom property `open_deg` from 0 to 65.
- **Stars:** select `Fibre tips • edit loose islands` and change `enabled` and `intensity` (medium is 3.0).
- **Edit the shell:** change `form.py` or `shell.py` and rebuild, or edit `R10-shell.blend` directly.

| Component | Approved file | SHA-256 | Yaw | Location (mm) |
|---|---|---|---:|---|
| pair | `3d/R5-D/R5-D-front-seat-pair.blend` | `821b2a5695caad7dc71e7e80124c8984f77ac5298f912d4c11c524dae2d1d619` | 0° | 0, 0, 0 |
| bench | `3d/R6-B-refined/R6-B-refined-rear-bench.blend` | `ba624e0c43720c2d842ad62b7432686eaca6d233fe487ac115b5b5fdf0b10434` | 0° | 0, 0, 0 |
| cockpit | `3d/R7-C1/R7-C1-cockpit.blend` | `02a308194b0c52bbf49451dafd7a15defae87b0fabd2ade13d9566459d186250` | 0° | 0, 0, 0 |
| frontF | `3d/R8-F/R8-F-passenger-front-door.blend` | `03171f86cf65a764766198a34b06d36dcdf9bb9522875fa6c7551516b37f82ae` | 90° | -848, -117, 190 |
| frontE | `3d/R8-E/R8-E-front-door.blend` | `d51c73c89607c32a56052277c37d4832aab6d4563c9c3ff5de41d5b0bbb27631` | -90° | 848, -117, 190 |
| rearC | `3d/R8-C/R8-C-rear-door.blend` | `13e524eccf0d95f13d1fc7af1823d93c13370b0f0a3dd25ffbed2e429d2c9a1d` | 90° | -905, 1056, 361 |
| rearD | `3d/R8-D/R8-D-rear-door.blend` | `76696abbd6251fdc64e2b0af6f0a4d83ba29f3b84d20da6b0a263c9b3cc41071` | -90° | 905, 1056, 361 |
| roof | `3d/R9-B-refined/R9-B-refined-headliner.blend` | `8bcc1e46aa5a4245abd8a52ff36f3a3614c35742416adc49b9ea3c0e23e7d2d3` | 0° | 0, 0, 0 |
