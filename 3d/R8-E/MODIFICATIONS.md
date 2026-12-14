# R8-E · modification record

**Components changed relative to a pure reflection of R4: none.** All 48 meshes, 8 empties and the review rig are R4's, reflected as described in [REFERENCE.md](REFERENCE.md). [audit.json](audit.json) proves the base geometry is R4 reflected exactly (0 mm), the evaluated geometry within 0.003 mm, and the materials, modifiers and UVs unchanged.

## Switchgear — owner decision of 2026-12-14

The R8-E instruction asked for a passenger window control in place of the driver's multi-window cluster. The provisional cabin contradicted that assumption, and the owner approved the recommendation below before any switchgear was changed.

| | R4 (approved, frozen) | R8-E |
|---|---|---|
| Context side | −X, passenger side | +X, driver side (R7-C1 wheel and R5-D driver seat) |
| Switchgear | four window switches + three memory buttons (driver equipment, from the PRIMARY) | the same, mirrored |
| Status | **known functional mismatch**: driver switchgear on the passenger door; R4 stays unchanged | correct for the driver |

**R8-E keeps the mirrored four-switch cluster and three memory buttons.** The 13 switchgear parts are `Driver_switch_tray`, `Switch_deck`, `Window_switch_1…4`, `Window_switch_mark_1…4`, `Memory_control_recess` and `Memory_button_1…3`. On the driver's door they need no adaptation:
- The switch tray stays on the armrest's forward deck, mirrored with the door and within reach of the driver's arm on the armrest, and the memory buttons stay beside the release, in front of the driver's shoulder.
- Each switch keeps its upward pull/push face and centred satin mark; none carries a legend, arrow or window diagram that a reflection could reverse.
- The switches keep their relative order along the door, so the front-most switch remains nearest the front edge.

**R8-F (not started)** will include a separate, visually reviewed passenger-side derivative of R4 that replaces only these 13 parts with appropriate passenger switchgear, preserving R4's geometry, materials and craftsmanship everywhere else. The four-door assembly must be functionally coherent, not merely symmetrical.
