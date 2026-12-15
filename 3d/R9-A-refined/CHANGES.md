# R9-A → R9-A-refined · changed-component register

All coordinates in millimetres; +X driver, −X passenger, +Y aft, +Z up. These are local design decisions, not measured hard points. [Full numeric register](audit.json) → `delta` includes evaluated bounds centres before/after for each of the ten grip parts, projected centres, edge margins and affected fibre centres. The objects still have identity transforms; the coordinates changed in the cages.

| Mesh or family | Count | Change |
|---|---:|---|
| `Rear Driver • swept grip`, `Rear Passenger • swept grip` | 2 | New stations (±604, 855) from (±649, 945). Retain the original path, cross-sections, 178 foot pitch, elbow radii and smoothing. Orient the local frame to the new transverse tangent and fore-aft slope. |
| `Rear Driver` and `Rear Passenger` × `foot -1`, `foot 1` | 4 | Nominal foot rows 856/1034 → 766/944. Refit the back of each pad to the liner with the original 5 engagement target. |
| Same prefixes × `hinge -1`, `hinge 1` | 4 | Reseat individual pivot covers on the new frame; retain separate plastic materials and the existing fillets. |
| `Canopy • wrapped aperture and returns` | 1 | Subtract old rear reliefs and add both new ones. Z only; identical offsets on face and back. Preserve 16 relief depth, blend, shoulder fall, outer boundary, front pockets and original UV layer. No additional patches. |
| `Fibre tips • edit loose islands` | 1 | Reproject only where the evaluated surface or normal changed, preserving each tip’s orientation relative to the surface, size, UVs and identity. No new point generation. |

**Tip changes.** Zero-based island indices in original vertex order. These are centres of the exposed middle rings, not raw ray hits. Dimensions rounded to 0.001. The traced point keeps its PRIMARY ray; inferred points keep their vertical projection. A normal change can slightly shift the exposed centre even where the surface anchor keeps X/Y.

| Index | Source | R9-A XYZ | Refined XYZ |
|---:|---|---|---|
| 251 | PRIMARY | −548.491, 699.455, 1557.143 | −548.663, 699.077, 1557.249 |
| 277 | Inferred | 506.296, 832.907, 1555.271 | 506.297, 832.907, 1555.277 |
| 285 | Inferred | −559.474, 776.556, 1550.922 | −559.515, 776.556, 1562.495 |
| 317 | Inferred | −544.389, 1002.044, 1547.187 | −544.394, 1002.035, 1547.628 |

The passenger-side macro shows 285 closest to the forward foot. Its roughly 11.57 mm height change is almost along the plan camera ray. A similar-looking plan image does not mean the tip stayed on the old surface.

**Frozen within the derivative.** The remaining 80 meshes retain R9-A’s base and evaluated signatures, including front grips, visors, command pod, gasket, lip, seal and inset panel. The liner is one mesh, so the opening is additionally checked by constraining all changed vertices to the two rear regions and comparing the opening probes. The six provisional A/B/C markers, saved camera positions and light rig remain in place. No material, upholstery or driver logic was redesigned. No cabin transforms, production assets or runtime files are part of this delta.
