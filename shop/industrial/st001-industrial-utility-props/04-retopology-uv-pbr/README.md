# ST001 - Stage 04: Retopology, UV and PBR (pilot revision 2, awaiting approval)

![Pilot](renders/ST001_Stage04_Pilot_Overview.jpg)

Assets: A05, B04, C01, D04, E04, F03. The other 24 wait for approval.

- Start with `reports/ST001_Stage04_QC_Report.md`
- Renders: `renders/` (overview, close-ups, topology)
- Material maps: `textures/<ID>/`; UV layouts: `uv/`
- `source/` optimized blends (high-poly source = Stage 03 blend), `glb/`, `materials/`

Rebuild (Python 3.11, `bpy` 5.0.1, `numpy`, `Pillow`, `scipy`, `manifold3d`), one asset per run:

    python scripts/pilot_stage04.py D04
    python scripts/f01_check.py
    python scripts/sheets.py
    python scripts/write_reports.py

`reports/ST001_Stage04_GLB_Validator.json` comes from the Khronos `gltf-validator` npm package.
