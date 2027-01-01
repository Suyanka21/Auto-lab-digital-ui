# R12 cleanup register

Defects found in approved masters during R11. The masters are frozen and stay unchanged. Each item must be fixed in the R12 runtime copies, not in the masters. R12 has not been authorised.

| # | Source | Defect | Needed in R12 | Status |
|---|---|---|---|---|
| 1 | R8-F passenger front door, `Passenger_switch_tray` | 96 of 674 faces have zero area; 3 faces have collapsed UVs. Not visible in the review renders | Rebuild or dissolve the faces; recheck normals, UVs and silhouette | Open |
| 2 | All eight masters except the headliner | 102 parts have some faces with collapsed UVs, mostly on thin edges | New UVs on the runtime meshes before baking | Open |
| 3 | R8-E and R8-F front doors | 7 parts on each door sit 1.4 to 9.6 mm from their neighbours. The largest is `Window_weatherseal` | Close or merge during retopology | Open |
| 4 | R8-C and R8-D rear doors | `Acoustic_backing` is 4.0 mm and `Speaker_perforated_screen` 1.3 mm from its neighbour | Merge or remove hidden parts | Open |
| 5 | R7-C1 cockpit | Three switch rockers, glovebox carrier and lid, and two armrest releases sit 1.9 to 5.4 mm from their neighbours | Merge during retopology | Open |
| 6 | All masters | About 3 million evaluated triangles before the headliner; the runtime limit for the whole cabin is 80,000 | Separate lightweight meshes with baked detail | Open |

Evidence: [R11 validation data](../R10-refined-2/validation.json), under `meshes` and `detachedInsideMasters`.
