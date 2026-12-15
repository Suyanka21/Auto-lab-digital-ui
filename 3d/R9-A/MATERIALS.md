# R9-A · editable study finishes

The dark canopy in the PRIMARY takes precedence over lighter context upholstery. This stage uses separate Principled materials to inspect form, not a final finish selection. Values below are scene-linear inputs, not sampled paint or colour standards. All names carry the `R9A •` prefix.

| Material | Region | Base RGB | Roughness / metallic |
|---|---|---|---|
| Graphite nap study | Roof lining, folded visors and vanity covers | Noise ramp 0.004/0.0035/0.005 to 0.022/0.020/0.028 | 0.83 / 0 |
| Light trap | Seals, sockets, deep recesses and feet | 0.004/0.004/0.005 | 0.65 / 0 |
| Soft carbon | Aperture step, housing, pulls and handles | 0.016/0.016/0.020 | 0.42 / 0 |
| Rocker | Switch faces, pivot covers and pull lands | 0.039/0.039/0.046 | 0.35 / 0 |
| Smoke • opaque study | Single inset panel | 0.012/0.026/0.031 | 0.16 / 0.35 |
| Satin edge | Lamp ribs and console reveal | 0.32/0.32/0.34 | 0.29 / 0.78 |
| Prismatic lens • unlit | Lens faces, key dashes and blank label stock | 0.46/0.47/0.49 | 0.28 / 0.21 |
| Passenger / Driver • ochre | Two independent visor label headers | 0.44/0.306/0.057 | 0.63 / 0 |
| Fibre • position markers | Loose islands on a separate mesh | 0.24/0.245/0.28 | 0.44 / 0 |
| Review clay | Neutral override, tips hidden | 0.32/0.32/0.32 | 0.58 / 0 |

The nap uses object coordinates, noise scales 16 and 2600, bump distance 0.12 mm at strength 0.22, sheen weight 0.018 and specular level 0.18. This approximates textile variation, not resolved strands. No texture contains fibre positions. The marker shader has its own emission colour (0.75, 0.79, 1) and driver. Tip diffuse, glossy and shadow ray visibility are disabled for the diagnostic views. This is not an optical model.

The seat, cockpit and door shaders come from the unchanged R8-F assembly, including R4 cognac on both fronts. No harmonization. A future runtime study would need to preserve separate lining and fibre regions, define its own intensity range and validate the mapping in the viewer. No runtime slot or budget is assigned here.
