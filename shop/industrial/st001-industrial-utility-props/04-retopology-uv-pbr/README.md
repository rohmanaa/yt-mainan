# ST001 - Stage 04: Retopology, UV and PBR (pilot, awaiting review)

![Pilot](renders/ST001_Stage04_Pilot_Overview.jpg)

One asset per category: A05, B04, C01, D04, E04, F03.

- `source/` optimized blend per asset (high-poly source = Stage 03 blend)
- `glb/`, `textures/`, `uv/`, `materials/`, `renders/`
- `reports/` start with `ST001_Stage04_QC_Report.md`

Rebuild (Python 3.11, `bpy` 5.0.1, `numpy`, `Pillow`), one asset per run:

    python scripts/pilot_stage04.py D04
    python scripts/write_reports.py
