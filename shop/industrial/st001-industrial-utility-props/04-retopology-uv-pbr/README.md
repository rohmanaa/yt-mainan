# ST001 - Stage 04: Retopology, UV and PBR (pilot revision 3, awaiting approval)

![Pilot](renders/revision3/ST001_Stage04_Pilot_Overview.jpg)

Assets: A05, B04, C01, D04, E04, F03. The other 24 wait for approval.

- Start with `reports/ST001_Stage04_QC_Report.md`
- Renders: `renders/` (overview, close-ups, topology)
- Material maps: `textures/<ID>/`; UV layouts: `uv/`
- `source/` optimized blends (high-poly source = Stage 03 blend), `glb/`, `materials/`

Rebuild with Blender 5.0.1 and the project dependencies (`numpy`, `Pillow`, `scipy`, `manifold3d`), one asset per run:

    blender --background --python scripts/pilot_stage04.py -- D04
    blender --background --python scripts/f01_check.py
    blender --background --python scripts/stage04_visual_qc.py
    python scripts/write_reports.py

Set `ST001_BLENDER_DEPS` to the dependency directory for Blender's embedded Python when those packages are not installed in Blender. The visual QC script renders seven views per pilot asset at 1600 x 1200 with denoising, creates overview/close-up/topology sheets, and writes `reports/ST001_Stage04_Visual_QC.json`. `reports/ST001_Stage04_GLB_Validator.json` is the Khronos `gltf-validator` result; rerun the validator after changing any GLB.
