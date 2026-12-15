# Full-cabin expansion roadmap

Date: 2026-11-15. Status: long-term direction. Not authorised for implementation; each phase needs owner approval.

Prerequisite: the front-cabin plan through stage 3D-5 and the multi-part loading decision in `3D_MIGRATION_AND_COMPATIBILITY.md`.

## Required enclosed-cabin reconstruction — owner clarification, 2026-12-02

The deliverable is a **complete, enclosed, premium five-seat SUV interior**. This is future master-work scope, not permission to begin it during R7-C1. R7-C is technically accepted; cockpit visual approval is conditional on owner review of R7-C1. Earlier runtime concepts and cost estimates below are not master construction instructions, binding approvals or performance claims.

| Future work | Required checkpoints / exit evidence |
|---|---|
| Both rear doors | The approved rear-door PRIMARY governs (no new research unless a construction issue requires it); rear-specific form and construction, openings and interfaces on both sides; material development; matched close-ups and five-seat views for owner review. Use the approved R4 front door as the design and craftsmanship benchmark, not a scaled front-door mesh. |
| Complete roof and premium starlight headliner | Dedicated roof/headliner reference research and primary; editable roof, lining and overhead console, sun visors, grab handles and associated roof details; distinct construction and material/illumination checkpoints. Keep lining finish, fibre-point layout and emission independently editable. Submit lit **and** unlit studies and day/night cabin views for owner review. |
| Pillars, floor and shell integration | Construct A/B/C pillars, carpeting, floor and door sills. Establish shared shell datums before deciding any fit correction. Verify seat mounts, rear-bench anchorage, trim joins, door openings and pillar/headliner transitions against the assembled geometry. |
| Final cabin validation | Account for **all** logged assembly discrepancies, including the 322 mm door-trim separation, 66 mm front-seat mount discrepancy and undetermined rear-bench anchorage. Document the supporting datum and before/after measurement for each resolution; never distort a frozen master to close a gap. Review the enclosed five-seat cabin from both rows by day and by night, with fixed cameras and starlight off/on. |

Preserve separate upholstery, decorative trim and starlight-lighting regions through every master checkpoint. Future selection of finishes and star illumination requires a separately authorised runtime mapping, budget and validation pass. These requirements add **no** application controls or production assets. Rear doors and starlight headliner each require their **own** owner-review decision; cockpit approval would not authorise either build.

## Roof geometry — owner decision, 2026-12-15

[R8-F approved](../../3d/handover/R8-F-APPROVAL.md) completes all four component masters. Keep R4 cognac, not the optional variant. Installation issues remain open. **R9-A** now denotes [roof and starlight headliner geometry](../../3d/R9-A/README.md), including the single moonroof and separate fibre positions from the approved headliner PRIMARY. No new research. Final illumination, night studies, shell integration and runtime mapping are later, separately authorised work. The earlier sequences and options below are historical.

## Four-door completion — owner clarification, 2026-12-02

AUTOLAB is a **four-door**, five-seat premium SUV interior. Only one door (R4, approved benchmark) is complete. The door stage is **not complete** until all four doors are individually validated and then inspected together in the five-seat cabin.

| Door | Basis | Checkpoints |
|---|---|---|
| R4 front door (complete) | Approved front-door PRIMARY; frozen `15bb8cec…` | None; benchmark only |
| Rear door, primary handing | Approved rear-door PRIMARY; alternate supports depth only | **R8-A** geometry master → **R8-B** detailed construction and refinement → **R8-C** premium materials and stitching |
| Opposite rear door | Handed derivative of the approved R8-C rear-door master, with handed geometry and switch/release placement | **R8-D** opposite rear door |
| Opposite front door | Handed derivative of approved R4. It is the driver's door (+X), so it keeps R4's mirrored four-switch cluster and memory buttons (owner decision, 2026-12-14) | **R8-E**; R4 itself remains frozen |
| Passenger front door switchgear | R4 is on the passenger side (−X) but carries the driver cluster: a known functional mismatch. A separate, visually reviewed passenger-side derivative of R4 replaces only the switchgear with appropriate passenger controls | **R8-F** passenger derivative (one window switch, lock/unlock strip, seat-memory key removed), published for owner review 2026-12-14; R4 itself remains frozen |
| All four doors | Shared shell datums, matched cameras, both sides of the five-seat cabin; the assembly must be functionally coherent, not merely symmetrical | **R8-F** complete four-door assembly validation before shell integration: R8-E +X / R8-F −X front, R8-D +X / R8-C −X rear; open items classified for shell integration in `3d/R8-F/INSPECTION.md` |

Owner naming, 2026-12-07: R8-D, R8-E and R8-F replace the earlier proposed R8-D pair validation, R9-A and R9-B. Each requires its own authorisation after R8-C approval. Cabin shell, roof and starlight headliner remain mandatory later stages governed by their approved PRIMARY references.

Repository convention: one letter per owner-reviewed stage, `-refined` for a refinement pass of the same stage, a new directory for every checkpoint, and no overwrites. Each checkpoint needs separate owner authorisation.

Every designated PRIMARY in `AUTOLAB_INTERIOR_3D_REFERENCE_PACK` is the mandatory design target for its component (form, silhouette, design language, material zoning and visible architecture). SECONDARY and ALTERNATE images support context only and never override it. The Lexus RX 350 library is supplementary technical evidence, not the governing design. No new design research or replacement references unless a specific unresolved construction issue needs evidence. The `autolab-premium-cabin-modeling` skill governs all remaining components.

## Phases

| Phase | Zone | Technique | Live configuration | Est. cost (inferred) |
|---|---|---|---|---|
| F1 | Door cards (front) | Blender, baked detail; armrest, pull, speaker grille, switch panel | Primary/secondary leather on inserts; trim strip on `MAT_Console_Carbon` or a new door-trim slot | 15–25 k tris, 3–4 calls |
| F2 | Pillars, floor, carpet edge, kick panels | Blender low-poly + tiling textures | Fixed finishes | 5–10 k tris, 2 calls |
| F3 | Rear bench (60/40), rear door cards, rear console | Blender; reuse seat panel kit from 3D-2 | Same seat slots as front | 25–40 k tris, 4–6 calls |
| F4 | Headliner, roof console, visors, grab handles | Blender; fabric or Alcantara-style material | New headliner slot | 5–10 k tris, 2 calls |
| F5 | Starlight headliner | Fibre points as one `InstancedMesh` or `Points` (500–1,500 points); twinkle in the vertex shader; brightness tied to a night-lighting mode | Star colour, density pattern, on/off | 1–2 calls; fill-rate cost if bloom is added |
| F6 | Full-cabin exploration | Zone-based loading, LOD per zone, camera presets per zone, guided tour | All zones share one colour state | Target under 15 MB total with progressive loading |

## Notes and risks

- **Starlight is aftermarket, not OEM.** Lexus did not offer a starlight headliner on the 2020 RX 350 to my knowledge (inferred; confirm). Present it as an AutoLab installation option. Cars with the panoramic moonroof limit headliner area; ask whether to model the moonroof variant.
- **Night illumination realism** needs a darker studio mode and possibly bloom post-processing, which adds a full-screen pass. Measure on the workshop PC before adopting; a baked glow sprite is the cheaper fallback.
- **Rear cabin accuracy** depends on component-specific references. The bespoke rear-bench primary and approved seat master inform the seating, not rear-door geometry or cabin-shell datums.
- **Loading time:** today's single GLB takes about 12–13 s cold in software rendering (inherited). Full cabin must load the front zone first and stream the rest.
- **Mobile:** expect a reduced LOD and no bloom on phones.

## Acceptance for each phase

Asset gate, binding tests for every new slot, fixed render set from new zone presets, measured frame time on the workshop PC, and owner visual acceptance.
