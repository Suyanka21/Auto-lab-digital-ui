# R8-D · materials and editable regions

R8-D keeps R8-C's 13 independent procedural finish materials, unchanged. The names, node graphs, input values, R8C_region and R8C_finish tags, and per-face material indices are all identical; [audit.json](audit.json) checks `materialGraphsIdenticalToR8C` on every run. The specification in [R8-C MATERIALS.md](../R8-C/MATERIALS.md) applies without exception, including the approved cognac dye `[0.15, 0.066, 0.023]`, the R7-C1 walnut treatment (not darkened), tonal double stitching, satin nickel, graphite moulding, speaker cloth and grille, switch elastomer and housing, frosted lamp lens and flocked pocket lining.

All shaders use object-space coordinates and no image textures. Because R8-D's mesh data is reflected, each finish reads a different area of the same procedural field. Grain scale, direction and roughness match R8-C, but the figure is not a mirror copy (see [INSPECTION.md](INSPECTION.md)). The UV layer `Surface_Metres` keeps each corner's value; flip_normals reverses corner order within each face without changing any vertex/UV pairing.

The 10 authoring regions stay independently editable: upholstery primary/secondary, trim, stitching, structure, metal, speaker, switchgear, recess and lens. Their future runtime mapping is the one recorded for R8-C. No live binding, treatment, loader or application file was changed.
