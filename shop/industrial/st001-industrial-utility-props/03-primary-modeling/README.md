# ST001 - Stage 03: Primary Modeling
Status: **awaiting review**. Stage 04 not started. Stage 01 and 02 unchanged.

![Overview](renders/ST001_Overview_30_Assets.jpg)

- `ST001_Stage03_Primary_Modeling.blend` - 30 assets, one collection each, neutral clay, sockets preserved
- `ST001_Stage03_Component_Manifest.csv` / `.json`
- `reports/` - **start with `ST001_Stage03_QC_Report.md`**; dimensions, connectivity, collision, build log
- `renders/` - `categories/`, `three_quarter/`, `orthographic/`, `exploded/`, `closeups/`, `assembly/`

## Rebuild
Needs `bpy` 5.x, `manifold3d`, `numpy`, `Pillow`.

    python scripts/build_stage03.py
    python scripts/validate_stage03.py
    python scripts/render_stage03.py views      # then: sheets, exploded, closeups, assembly
