# R8-F · reference and derivation record

**Design authority:** the FRONT DOOR [PRIMARY](../../AUTOLAB_INTERIOR_3D_REFERENCE_PACK/01_FRONT_DOOR_PANELS/PRIMARY/AUTOLAB_SUV_FRONT_DOOR_PANEL_PRIMARY_01.jpg) (SHA-256 `3b7e1262…8bc5`, packed into the master) that governed R4. R8-F has R4's handedness, so it is compared with the PRIMARY unflipped. The PRIMARY shows driver equipment: a four-switch window tray on the armrest deck and, ahead of the release, a strip of three keys (seat memory, lock, unlock). Its design language (soft-black recessed tray on the cognac deck, rounded textured-plastic keys with a satin mark, black strip in the bezel) is kept; only the number of controls is adapted.

**Supplementary only:** the front-door [ALTERNATE 02](../../AUTOLAB_INTERIOR_3D_REFERENCE_PACK/01_FRONT_DOOR_PANELS/ALTERNATES/AUTOLAB_SUV_FRONT_DOOR_PANEL_ALTERNATE_02.jpg) shows a single window switch in a short tray, consistent with a passenger door. It confirmed that a single switch can sit in a shortened version of the same tray; it did not set any form. No new research, replacement reference, Lexus image, logo or emblem was used.

**Geometry and craftsmanship authority:** the approved R4 refined master, `workspace/working_models/R4-front-door-refined.blend` (SHA-256 `15bb8cec…5e2`), opened read-only and never saved.

**Method.** `build.py` reuses R4's own construction functions (`linkmesh`, `slab`, `sweep`, `strip`, copied verbatim from `build_front_door_r4.py`), R4's materials and R4's 1200×670 analytical image frame. Before anything is replaced, the same functions regenerate R4's original tray, deck, first switch, first mark and memory strip and are compared with the saved R4 objects (vertex positions within 1 µm and identical modifier stacks); the build stops if any differs. The rebuilt parts therefore use the validated R4 method, not an approximation of it.

**Passenger interpretation.**
- *Window control:* one switch for the passenger window, at R4's first-switch position (moved 6 px rearward to centre it in the shortened tray).
- *Seat memory:* the PRIMARY and R4 give no evidence of passenger memory seats, so the memory key is removed.
- *Lock / unlock:* a central-locking switch on each front door is ordinary, and the PRIMARY's strip already carries these two keys. R4's own lock and unlock keys are kept unchanged (renamed only), and the strip is shortened to finish just above them.

**Placement.** Context only: R4's own transform, yaw 90° at `(−0.848, −0.117, 0.190)` m (−X, the passenger side). R8-E, R8-C, R8-D, the seats, bench and cockpit keep their frozen transforms. This is not an installed fit: there is no A/B pillar, sill, hinge line, glass line or shell datum.
