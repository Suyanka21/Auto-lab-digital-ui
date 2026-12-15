# R8-F · modification record

Only switchgear changed. R4 has 48 meshes; R8-F has 41. **35 meshes and all 8 empties are R4's, unchanged**: same transform, base and evaluated geometry, face corners, UVs, material indices, materials, modifiers and properties ([audit.json](audit.json), `changedUnaffected: []`). The upholstery, insert, stitching, grab handle, walnut, release lever and bezel, speaker, pocket, courtesy lamp, upper cap and leather `Switch_deck` are untouched.

| R4 part | R8-F | Change |
|---|---|---|
| `Window_switch_1…4`, `Window_switch_mark_1…4` | `Passenger_window_switch`, `Passenger_window_switch_mark` | four switches and marks replaced by one, built with R4's `slab`/`sweep` at R4's switch section, depth, bevel and finishes |
| `Driver_switch_tray` (x 492–631 px) | `Passenger_switch_tray` (x 492–561 px) | same front end, section, depth, 4 mm bevel and soft-black finish; rear end brought forward 70 px (about 110 mm) to suit one switch |
| `Switch_deck` | unchanged | kept as R4's: a shortened deck exposed the slot between insert and armrest in the first draft, so it was not shortened |
| `Memory_control_recess` (3 keys) | `Lock_control_recess` | same outline, depth, bevel and finish; upper 30 % removed so the strip ends just above the lock key |
| `Memory_button_1` (seat memory) | removed | driver-only control; no passenger-memory evidence |
| `Memory_button_2`, `Memory_button_3` | `Lock_button`, `Unlock_button` | renamed only; geometry identical to R4 |

**No new contacts.** The rebuilt tray touches only the armrest upholstery and its switch, and the strip only its two keys, as their R4 originals did ([audit.json](audit.json) `rebuilt.*.contacts`).

**Cognac.** No master material changed. The reversible front-door variant is a separate material created only at render time by [variant.py](variant.py); see [MATERIALS.md](MATERIALS.md).

**Assembly.** No master was moved, scaled or distorted. R8-F takes R4's context transform; the other masters keep theirs.
