# R9-B · finish and lighting specifications

## Material authority and boundaries

The synthetic [starlight PRIMARY](../../AUTOLAB_INTERIOR_3D_REFERENCE_PACK/07_STARLIGHT_HEADLINER/PRIMARY/AUTOLAB_STARLIGHT_HEADLINER_CABIN_VIEW_01.jpg) governs the dark graphite field, subdued fittings, nearly black opening and cool white points. The [SECONDARY](../../AUTOLAB_INTERIOR_3D_REFERENCE_PACK/07_STARLIGHT_HEADLINER/SECONDARY/AUTOLAB_STARLIGHT_HEADLINER_DETAIL_02.jpg) is construction context only. No new seams, grille, mirror, logos or labels were inferred from it. The master-cabin and shell references remain the context guides in the [original ledger](../R9-A/REFERENCE.md). The two headliner guides stay packed and disabled. No outside textures, images or HDRIs were introduced.

This is a visual study, not a sample of a particular branded textile, glazing certification or measured light output. The very dark soft-touch parts, low-contrast grain and satin accents follow the approved cockpit and door material hierarchy; they do not reuse a leather shader for the liner. The existing cabin remains on its own materials, including the two original front-door cognac finishes. Compare the [material test](renders/lab.png) before interpreting the full roof:

| From image left | 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| Top | Liner | Visor | Grip | Hinge |
| Bottom | Outer seal | Smoked glass | Reading lens | Satin |

These are separate 81 × 73 × 5 mm samples, not new master objects. Two diffuse patches (linear grey 0.065 and 0.78) behind the glass show transmission at fixed thickness; the split is in the backing, not the pane. This is not a visible-light transmission measurement.

## Editable surfaces

`finish.py` opens the exact approved source, assigns one named `R9B • …` material per mesh and adds two shading attributes to the existing tip mesh. `audit.json → assignments` lists old and new slots by object. No edit to mesh coordinates, normals, UVs, subdivision, positions or camera guides is required. Values below are Blender Principled inputs, RGB in linear space. Noise uses object coordinates in metres on identity-transformed meshes. Size estimates are procedural scales, not measured fibre lengths. All relief is normal shading, not displacement.

| Slot | Response |
|---|---|
| Nap / Visor / Vanity | Linear centres (0.015, 0.014, 0.019), (0.018, 0.017, 0.022), (0.012, 0.0115, 0.015). Object axes scaled 1.8 / 0.83 / 1.15, stretching the lay fore-aft. Noise scales 11 and 1490, fine mix 0.54. Tone ramp from 48% to 152% of centre; roughness 0.73–0.92, diffuse roughness 0.62, sheen weight 0.044, specular level 0.16. Bump strength 0.32, distance 0.21 mm. |
| Grip / Hinge / Carrier | Rounded grip, cap and mounting pad retain separate responses: roughness centres 0.43 / 0.38 / 0.54. Hinge finish also serves the visor caps and pulls. |
| Pod / Hatch / Rockers / Sockets | Housing, hatch and switch plate, controls and dark recesses: roughness centres 0.32 / 0.39 / 0.36 / 0.62. Index, Label and Ochre separate inert markings from the lamps. The unlettered visor cards are not safety artwork. |
| Seal / Gasket / Reveal | Black elastomer edge, recessed inner gasket and harder stepped cassette lip: roughness centres 0.64 / 0.55 / 0.37. Plastics and elastomers above use ±0.05 roughness variation, scale 1850, 22–70 µm bump distance at strength 0.32. |
| Glass | Approved curved solid, approximately 5 mm nominal thickness. Nonmetal dielectric, IOR 1.51, roughness 0.066, transmission weight 1.0 and surface tint (0.245, 0.348, 0.39). Both faces contribute. Not alpha transparency, measured absorption or a moving roof. |
| Lens / Flutes / Satin | Lens IOR 1.49, transmission 0.64, wave reeds, roughness 0.14–0.29, coat 0.32. Independent fluting transmits 0.40. Cup and reveal use satin metal, metallic 0.91 and roughness 0.27–0.37. Reading lamps are unlit and not coupled to the stars. |

## Optical ends and controls

Select **R9A • Fibre tips → Fibre tips • edit loose islands** in the Outliner. In Object Properties → Custom Properties, switch `enabled` on and adjust `intensity`. The saved copy opens in day lighting, disabled, with medium remembered. View in Cycles. In Edit Mode, hover an end and use **L** to select its island. There is no automatic reprojection. Keep attributes with each island.

| State | Enabled | Intensity | Emission strength before attenuation |
|---|---|---:|---:|
| Off | No | Any | 0 |
| Low | Yes | 0.65 | 0.65 |
| Medium | Yes | 3 | 3 |
| High | Yes | 10 | 10 |

The optical material alone uses `enabled * min(10, max(0, intensity))`. Zero while enabled is also dark. Ten is a visual ceiling in this rig, not lumens or an electrical limit. A neutral dark end face (roughness 0.31, IOR 1.49) remains when off. No star texture is baked into the cloth.

All 321 mesh islands remain: 271 traced and 50 inferred. Seed 902 gives each island a fixed `coupling` gain (0.484–0.999 observed) and a local core radius of 64–85% of its existing middle ring. `core_xy` is interpolated from the ring plane. Emission colour (0.78, 0.759, 1.0) rolls to black between normalized radii 0.63 and 1; the outer cutoff diameters are 1.62–3.43 mm, **not** the bright plateau or a measured cable gauge. No added spheres, point lights, moving seeds or resizing of the approved geometry. Front emission sampling, diffuse, glossy and shadow visibility are active. Stars emit in Cycles; side lighting, not fibre output, supplies most of the cabin illumination.

## Controlled studio, not installed conditions

Same AgX Medium High Contrast transform, CPU Cycles, 24 sample limit, denoising, adaptive threshold 0.032 for component views, filter width 1.35, seven total bounces and six transmission bounces. The table lists Blender area-light power, not installed fixtures. Area sizes and positions are fixed across presets; RGB values are in `studio.py`. The gradient world gives the glass something to transmit. A broad upward bounce replaces the close aisle light whose cutoff crossed the old roof. The aisle object remains at its original position, zero power for finished views. Header, hatch and bounce are excluded from glossy and transmission visibility to control softbox reflections.

| Preset | Exposure (EV) | World strength | Port / starboard (W) | Header / hatch / bounce (W) |
|---|---:|---:|---:|---:|
| Day | −1.13 | 1 | 141 / 112 | 76 / 71 / 85 |
| Night | +2.48 | 0.019 | 8.3 / 6.3 | 3.7 / 2.5 / 4.6 |

Night raises exposure to retain some texture under reduced, cooler side lights and warmer front fill. Day vs night is **not** an isolated emission test. All four `field-night-*` renders lock lighting, framing, sampling, exposure and compositor. The review-only Blender Fog Glow uses High quality, threshold 0.12, strength 0.23 and size 0.19. It affects bright pixels, not only stars. `field-raw-medium` has the same settings without glow; it is still denoised and display transformed. No compositor is needed for the material to emit. The neutral pair instead uses the previous checkpoint's clay, original studio, hidden tips and fixed framing. No marker views are presented as illumination.

## Future interface proposal only

Keep the liner finish independent of visor fabric, glazing, rubber, console shells, switches and lenses. Treat the optical system as a separate enabled flag and bounded scalar; preserve the last nonzero setting when toggling. Keep per-end attenuation and local emission masks separate from upholstery albedo and normal maps. Day/night exposure and lens scatter are presentation choices, not upholstery variants or a second brightness multiplier. A later runtime study must calibrate tone mapping, subpixel visibility, transmission, reflections, cost and fallback behaviour separately. No mapping to live shader slots, runtime code, GLB export, mesh optimisation or browser validation here.
