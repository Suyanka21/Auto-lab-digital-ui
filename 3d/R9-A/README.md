# R9-A · roof and starlight headliner

**Geometry checkpoint · awaiting owner visual review.** Start with [PRIMARY and SECONDARY](sheets/references.jpg), [liner and opening](sheets/construction.jpg), [overhead fittings](sheets/details.jpg), [layout](sheets/layout.jpg), [independent markers](sheets/markers.jpg), [sightlines](sheets/occupants.jpg) and [assembly](sheets/assembly.jpg). [Inspection and open datums](INSPECTION.md) distinguish measured scene results from design assumptions.

`R9-A-headliner.blend` is a new, editable interior roof assembly, not an exterior body shell. `R9_A_HEADLINER_MASTER` contains the lining with its back and returns, one inset moonroof, command pod, sun visors, four assist grips, fibre tips and six non-rendering interface markers. Cameras and review lights are separate. No pillar, floor, exterior panel, load-bearing structure or mounting system. Both camera guides are packed, off by default. The provisional graphite nap, smoked panel, plastics and lens colours help read the geometry; they are not final material or optical specifications.

[Reference and camera ledger](REFERENCE.md) · [Study materials](MATERIALS.md) · [Construction changes](MODIFICATIONS.md) · [Audit](audit.json) · [Render checks](checks.json) · [Checksums](SHA256SUMS)

## Edit and inspect

* Use Blender 5.2.2 LTS. Work on a copy. In the Outliner, select **R9A • Fibre tips → Fibre tips • edit loose islands**. In Edit Mode, hover a tip and press **L** to select its island. Each tip is geometry, not pixels on the lining. Reproject after changes to the liner; there is no automatic surface constraint.
* In Object Properties → Custom Properties, `enabled` starts false. `intensity` is a separate scalar (default 6). A simple driver multiplies the two at **only** the fibre material’s Emission Strength. Inspect in Cycles. The off state leaves physical tips in place. `-points` views switch on camera markers to locate them, not a night environment or simulated fibre-optic lighting. No configurator control or binding was added.
* The driver side remains +X. The four-door assembly is reconstructed on demand in memory from the [accepted R8-F setup](../handover/R8-F-APPROVAL.md). No cabin meshes are duplicated into the master. `review.py` imports only the pinned R8-F source, transform and assembly tables and its mesh realization function, never the variant. No changes to master files. No GLBs.

## Reproduce

Use Git LFS, not a source ZIP. From the repository root, with Blender on PATH or `BLENDER` set to its absolute path, and Python 3 with Pillow (tested 12.3) and DejaVu Sans:

```bash
git lfs pull --include="3d/workspace/working_models/R4-front-door-refined.blend,3d/R*/*.blend,3d/R9-A/R9-A-review.zip"
sha256sum -c 3d/R9-A/inputs.sha256 3d/R9-A/SHA256SUMS
cd 3d/R9-A
export BLENDER="${BLENDER:-blender}"
work=$(mktemp -d)
"$BLENDER" -b R9-A-headliner.blend --python-exit-code 1 -P audit.py -- "$work/open.json" audit.json
"$BLENDER" -b --factory-startup --python-exit-code 1 -P build.py -- "$work/rebuilt.blend"
"$BLENDER" -b "$work/rebuilt.blend" --python-exit-code 1 -P audit.py -- "$work/rebuilt.json" audit.json
python3 packet.py --verify-only
bash render.sh "$work/renders"
python3 sheets.py "$work/renders" "$work/sheets"
```

The master builder refuses to overwrite existing files. The optional upstream step `python3 trace.py` regenerates the committed image landmarks from the unchanged PRIMARY; run it in a scratch checkout. `audit.py` uses the repository modelling skill's data checker, then checks both packed images, geometry/UV digests, selected contacts, aperture rays and the fibre controls. `packet.py` builds the review ZIP beside the master from the checkpoint evidence, then verifies its manifest and compares all PNG pixels against the separate originals. Use `--verify-only` on an existing packet. Scripts use one CPU Blender process at a time; full context views share one in-memory scene. For a single render use e.g.:

```bash
"$BLENDER" -b R9-A-headliner.blend --python-exit-code 1 -P review.py -- "$work" 24 100 --isolated reveal
"$BLENDER" -b R9-A-headliner.blend --python-exit-code 1 -P review.py -- "$work" 24 100 assembly
```

All PNGs are direct Cycles renders. Sheets resize and label only. Geometry and audit equality, not byte identity of re-saved Blender files or cross-platform identity of fresh renders, is the rebuild criterion. Earlier inputs, including all four reference JPEGs and R4 refined through R8-F, are pinned in [inputs.sha256](inputs.sha256). Output SHA-256 entries are relative to the repository root. The review ZIP includes the editable roof and scripts, but a rebuild still requires these earlier inputs and the audit helper in the repository.
