# R8-A · inspection

All views are actual CPU Cycles renders (Blender 5.2.2, 96 samples, AgX Medium High Contrast) of the saved master, using one fixed rig per view. The material and clay versions of each view use the same camera and lights. Clay uses one neutral albedo to separate form from finish. Sheets label every reference image as a reference; the 50% overlay is only an alignment check, not model evidence. The owner makes the visual decision; this report does not certify acceptance.

## Matches the primary

- The silhouette follows the traced carrier: front flange, upper cap with rounded front return, rear flange with its notch, and the rear wheel-arch cut. In the 50% overlay, outer edges coincide within a few reference pixels.
- The upper band has a separate padded cap and welt, an integrated fascia, a satin release bezel over a real recess (≈ 31 mm deep) with a separate lever, and a proud walnut insert outlined by a thin reveal.
- The cognac insert has a rolled top seam and two projected stitch rows (222 stitches each, none skipped). The grip rises from the insert and runs into a broad armrest with asymmetric sections and an open under-grip return. The armrest has two upper stitch rows (177 each).
- Rear-specific architecture: one passenger window switch in a recessed tray set into the armrest top, with no memory buttons or driver cluster. The upper and lower carrier edges follow the rear-arch clearance contour.
- The speaker has a shoulder swept into the carrier, a satin ring, seal, acoustic backing and a domed screen. The pocket has a real back, a floor about 62 mm deep, a moulded front wall with a rolled lip, both end walls, a bottle divider and a trailing return. The courtesy lamp sits in its own recess.

## Visible differences and limitations (proposed for R8-B)

1. **Pocket ends:** the leading and trailing end walls read as thin double lines at the mouth. The trailing return forms a vertical crease in the edge view (`lower`, `edge`).
2. **Armrest rear end:** a pinched fold remains where the rear support meets the sweep end cap (`edge`, `edge_clay`).
3. **Walnut reveal:** the reveal meets the release bezel at a sharp junction (`upper`).
4. **Insert front:** the lower front tip is slightly broader and sits a little lower than in the primary.
5. **Speaker:** the screen is smooth. Perforation is deferred to the finish stage.
6. **Finishes:** all materials are flat zoning placeholders without grain or texture (R8-C).
7. **Camera:** the primary has slight perspective, so the orthographic front is a silhouette check only. The alternate comparison uses a stronger three-quarter angle than the alternate.

The pocket zone reached the three-round render-review cap, so items 1–2 are reported rather than iterated further.

## Provisional dimensions and interface assumptions

- The scale is 0.00120 m per analytical reference pixel, isotropic, with no OEM measurement. That gives a panel about 1.01 m long and 0.70 m tall; all depths are inferred.
- The context transform places the front edge at y = 0.560 m (121 mm from the R4 door) and the rear edge at y = 1.574 m. The armrest inner face is at x = −0.770 m, 53.3 mm from the bench, and the cap top is at z = 1.065 m. There are no mesh intersections with the bench, front pair, R4 door or cockpit ([checks_context.json](checks_context.json)).
- Undefined: B/C-pillar and hinge lines, sill height, glass line, seal and opening clearances. This is not an installed fit, ergonomic check or manufacturing fit.
- Carried forward unchanged: the 322 mm dashboard-to-door-trim gap, the 66 mm front-seat mounting discrepancy and the rear-bench anchorage.

## Validation

[audit.json](audit.json) is a fresh-open audit of the saved file. It covers 40 meshes in 8 collections, with finite geometry, UVs, region-tagged materials and provenance on every component. The primary is packed with the matching SHA-256, and the R4, R5-D, R6-B-refined and R7-C1 hashes are unchanged. An unsaved rebuild from `build.py` reproduced every component cage. [checks.json](checks.json) summarises the results.
