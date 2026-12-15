# R8-F · materials, cognac assessment and editable regions

R8-F keeps R4's nine independent procedural finishes unchanged (cognac padded leather, black padded leather, cognac thread, walnut trim, satin aluminium, perforated speaker metal, textured structural plastic, soft black recess, courtesy diffuser); [audit.json](audit.json) checks `materialGraphsIdenticalToR4`. The rebuilt switchgear uses R4's own soft-black recess, textured plastic and satin aluminium, so the switch, tray and strip keep their separate regions. No image textures are used and no finish is baked.

## Cognac assessment

On R8-C's 96 mm test pad and lights ([coupons/coupons.json](coupons/coupons.json)), R4, R8-E and R8-F render at centre RGB 168.7 / 121.0 / 80.6, and R8-C, R8-D, both seat surrounds and both R7-C1 hides at 173.6 / 124.3 / 83.8. The difference is about 3 %. Its visibility in the cabin is reviewed in `sheets/cognac_cabin_variant.jpg`: barely noticeable, only when flipping between matched renders (mean 5–6 levels on front-door leather). Recommendation: keep R4's cognac; details in [INSPECTION.md](INSPECTION.md) §5.

**Reversible variant** ([variant.py](variant.py)). R4's cognac takes its colour from one ColorRamp (0.90× and 1.04× linear `#75431E`) feeding Base Color. `variant.make()` copies that material as `R8F_VARIANT_Front_Door_Cognac_Matched` and scales both ramp stops per channel by `K = (1.100, 1.074, 1.112)`. Grain, bump, sheen, roughness and UVs are untouched. `variant.apply()` swaps the slots on both front doors only (`context.py render VIEW OUT --variant`). On the test pad the variant renders at 173.5 / 124.3 / 84.0, within 0.2 levels of the approved cabin cognac.

The variant is applied only in render-time scenes. R4, R8-E and the saved R8-F master keep R4's material. Removing the flag restores it. Adopting it would need the owner's decision, and it would apply to both front doors together. It is not a new cabin-wide standard: it matches the front doors to the existing R5/R7-C1/R8-C cognac.

## Configurator mapping (documentation only)

The regions map as in R8-E: upholstery primary/secondary → seat-leather binding family, walnut → trim binding, stitching → thread, structure/recess/switchgear → fixed black plastics, metal and speaker → fixed satin metal. No live binding, treatment, loader or application file was changed.
