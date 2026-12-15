# R9-A · reference and camera ledger

[Source names, landmarks and design decisions](INSPECTION.md#design-evidence) · [exact file paths and SHA-256](inputs.sha256) · [paired comparisons](sheets/references.jpg).

The two headliner images are packed as disabled camera backgrounds. The master-cabin and cabin-shell images inform spatial context only. All four are checked before the build. None are composited into a render. The only image-derived data used for geometry is the PRIMARY highlight list. `trace.py` thresholds masked highlights, groups adjoining pixels and stores centroids in the original 2752 × 1536 frame, measured from the upper left. These candidates include possible false highlights; side and hidden returns cannot be reliably recovered from a single view.

`review.py` holds the lens, positions and targets for every shot, in metres and millimetres of focal length. Negative lens entries denote orthographic scale in metres. The script moves the same camera object (PNG metadata name **PRIMARY**) to those coordinates. Use the **filename** to identify the view. Fixed CPU Cycles rig, 24 sample limit, adaptive threshold 0.032, denoising, four bounces, AgX Medium High Contrast, exposure −1.13. White margins and labels are on the comparison sheets only.

| PNG stem | Evidence and visibility |
|---|---|
| `primary`, `primary-points` | Same camera and cabin, except rear bench hidden in both to reproduce the unobstructed forward sightline. Only marker state changes. |
| `secondary-points` | Isolated canopy. The SECONDARY supports hardware details, not a change of layout. |
| `plan-clay`, `plan-points` | Orthographic underside, front at bottom. No tips in clay. |
| `quarter-clay`, `quarter`, `opening-clay`, `opening` | Matched neutral and finish views of returns and opening. |
| `reveal`, `console`, `visor`, `grip` | Close-ups, without cabin occluders. |
| `assembly`, `forward`, `side`, `cabin` | Full seven-source context plus roof, unaltered R8-F placements. Open windows and missing structure are intentional. |
| `cutdriver`, `cutpassenger` | Cutaways viewed from each side with that side’s two doors hidden for the render only. The opposite door interiors, seats, cockpit and roof remain in place. |
| `driver-points`, `passenger-points`, `rear-points` | Provisional upward viewpoints, not calibrated human eye positions. All context sources present. |

Each cabin rendering has a JSON sidecar with source filenames, transforms, visibility and vertical bounds. `checks.json` records render dimensions and timings, the master and audit digests and a diagnostic count of brighter pixels when the markers are enabled. The count is neither a number of stars nor a visual score.
