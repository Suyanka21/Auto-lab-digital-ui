# R8-F inspection — passenger front door and four-door assembly

Status: **awaiting owner review.** Blender scene evidence only; no installed fit, manufacturing fit, runtime equivalence or production readiness is claimed.

## 1. Passenger derivative (R8-F) against R4

| Check | Result | Evidence |
|---|---|---|
| R4, R8-C, R8-D, R8-E unchanged | SHA-256 match before and after build | `audit.json` → `frozenMasters` |
| Unaffected components | 35 meshes + 8 empties identical to R4 (geometry, modifiers, materials, UVs, normals) | `audit.json` → `unchangedComponents`, `changedUnaffected: []` |
| Removed | `Driver_switch_tray`, `Window_switch_1..4`, `Window_switch_mark_1..4`, `Memory_control_recess`, `Memory_button_1` | `MODIFICATIONS.md` |
| Rebuilt (R4 helpers, R4 materials) | `Passenger_switch_tray`, `Passenger_window_switch`, `Passenger_window_switch_mark`, `Lock_control_recess` | `build.py` |
| Renamed, geometry identical | `Memory_button_2` → `Lock_button`, `Memory_button_3` → `Unlock_button` | `audit.json` |
| Rebuild from scripts | same geometry as saved master | `audit_rebuild.json` |
| Visual change footprint | every changed pixel (max channel Δ > 24) lies inside one box around the armrest switch area and lock strip in all five matched door views; 0.13–0.26 % of the frame | `change_masks.json`, `sheets/R4_vs_R8F_matched.jpg`, `sheets/change_masks.jpg` |

Switchgear interpretation: the FRONT DOOR PRIMARY shows a driver cluster. A passenger door carries one window switch for its own glass. No approved reference shows passenger seat-memory controls, so the memory key is removed; the PRIMARY's two lock/unlock keys are kept on a shorter strip.

Visible consequence, recorded for review: R4's leather `Switch_deck` is kept unchanged (a shortened deck exposed a slot between insert and armrest in draft), so behind the shorter tray a strip of padded leather deck remains visible (see `F_switch-wide`).

## 2. Four-door assembly (provisional context placement)

| Position | Master | Yaw | Location (m) |
|---|---|---|---|
| Driver front (+X) | R8-E | −90° | (0.848, −0.117, 0.190) |
| Passenger front (−X) | R8-F | +90° | (−0.848, −0.117, 0.190) — R4's placement |
| Driver rear (+X) | R8-D | −90° | (0.905, 1.056, 0.361) |
| Passenger rear (−X) | R8-C | +90° | (−0.905, 1.056, 0.361) |

Seats R5-D, bench R6-B-refined and cockpit R7-C1 at their own master origins. Nothing was moved to remove a contact.

Probe results (intersecting face pairs / minimum vertex-to-surface distance):

| Pair | Faces | Min mm |
|---|---|---|
| R8-F ↔ front seats | **16** | 0.3 |
| R8-E ↔ front seats | **16** | 0.5 |
| R8-F / R8-E ↔ cockpit | 0 | 32.5 / 32.4 |
| R8-F / R8-E ↔ bench | 0 | 432.1 |
| R8-F ↔ R8-C, R8-E ↔ R8-D (same side) | 0 | 121.0 / 121.3 |
| R8-C / R8-D ↔ bench | 0 | 54.4 |
| R8-C / R8-D ↔ front seats | 0 | 270.0 |
| R8-C / R8-D ↔ cockpit | 0 | 765.0 |
| Opposite-side doors | 0 | > 1350 |

## 3. Front-door pocket lip ↔ seat recline paddle (16 face pairs per side)

| Side | Door part | Seat part | World point (m) | Overlap |
|---|---|---|---|---|
| −X | R8-F `Pocket_open_mouth_lip` | `P • Recline paddle` | (−0.7046, 0.0351, 0.3526) | seat 0.28 mm into door; door 0.02 mm into seat; 31 door vertices within 3 mm |
| +X | R8-E `Pocket_open_mouth_lip` | `Recline paddle` | (0.7046, 0.0351, 0.3526) | same, mirrored |

Cause: the door inboard face (pocket lip x = ±0.7009 m) sits inside the seat pair's outer bound (paddle x = ±0.707 m). Both come from R4's provisional placement, not from R8-F's switchgear change. Integration datums needed: seat-track lateral position and paddle clearance envelope; door trim inboard surface in the closed position; B-pillar/hinge axis.

## 4. Carried-forward discrepancies and classification

| Issue | Measured | Needs |
|---|---|---|
| Pocket lip ↔ recline paddle, both sides | 16 face pairs, ≈0.3 mm | **Coordinate alignment** (seat lateral / door closed-position datums), then a clearance check |
| Dashboard trim blade → door walnut, passenger side | 322.0 mm fore-aft (311.0 mm to the dashboard end cap) | **Cabin-shell geometry** (A-pillar trim, dash end panel and door forward edge fill the zone) |
| Driver side equivalent | 304.5 mm to the driver outer register; no trim blade on that side | **Cabin-shell geometry**; not directly comparable to the 322 mm datum |
| Front-seat mounting | 66 mm discrepancy (carried) | **Mounting correction** (floor/rail datums) |
| Rear-bench anchorage | unresolved (carried) | **Mounting correction** |
| Front-door to rear-door joint | 98.9 mm fore-aft gap; front bottom z 0.194 m vs rear 0.365 m | **Cabin-shell geometry** (B-pillar, sill, shut lines) |
| Hinge, pillar, sill, glass-line, door mounting | undefined | **Cabin-shell geometry** + mounting datums |

## 5. Cognac assessment

Test pad (96 mm, R8-C rig): R4/R8-E/R8-F 168.7 / 121.0 / 80.6 against 173.6 / 124.3 / 83.8 for R8-C, R8-D, both seat surrounds and both R7-C1 hides (≈3 %). Variant: 173.5 / 124.3 / 84.0.

Matched cabin renders, approved vs variant (`sheets/cognac_cabin_variant.jpg`): the variant changes 0.7–3.9 % of each frame (the front-door leather only), by a mean of 5–6 levels and at most 8 levels per pixel (e.g. front row 97.9 / 62.2 / 32.3 → 102.9 / 64.4 / 33.2). In those single views the front doors already read as the same leather as the seats and cockpit; the difference is only noticeable when the two renders are flipped between.

Recommendation: keep R4's cognac on both front doors. The variant is not visually needed at these viewing distances; it stays available as a reversible, render-time option (`--variant`) applied to both front doors together if the owner prefers exact pad agreement. Nothing was adopted.

Contact views (`renders/context_contact_*.png`, `sheets/issues.jpg` 1a/1b) show only the two touching parts, with every other part hidden from render, and an emissive annotation ring at the contacts.json point. Annotation only; it is not geometry in any master.
