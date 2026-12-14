# R8-E · materials and editable regions

R8-E keeps R4's nine independent procedural finish materials (plus the review-only studio background), unchanged: names, node graphs, input values and per-face material indices are identical, and [audit.json](audit.json) checks `materialGraphsIdenticalToR4` on every run. They are cognac padded leather, black padded leather, cognac thread, walnut trim, satin aluminium, perforated speaker metal, textured structural plastic, soft black recess and the courtesy diffuser.

Leather, walnut, speaker metal and structural plastic read UV coordinates (`Surface_Metres`/`UVMap`); thread, aluminium, recess and diffuser read none. `flip_normals` reverses each face's corner order without changing any vertex/UV pairing, so each UV-mapped finish lands on the reflected surface exactly: grain scale, direction, roughness and figure are R4's, mirrored. No image textures are used.

**Consistency with R5, R7-C1 and R8-C.** R8-E does not adopt the R8-C/R7-C1 cognac graph: doing so would make the two front doors differ and would redesign R4's approved finish. [coupons/coupons.json](coupons/coupons.json) renders R8-E's, R4's, R8-C's, R8-D's, both approved seat masters' and both R7-C1 hides on R8-C's identical 96 mm test pad; see [INSPECTION.md](INSPECTION.md) for the result.

The editable regions (upholstery primary/secondary, trim, stitching, structure, metal, speaker, switchgear, recess and lens) stay independently editable as separate materials and objects. No live binding, treatment, loader or application file was changed.
