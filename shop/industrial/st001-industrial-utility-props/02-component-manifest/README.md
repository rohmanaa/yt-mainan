# ST001 - Stage 02: Final Component Manifest & Technical Blueprint
Status: **awaiting review**. No detailed modeling; Stage 01 unchanged. Stage 03 not started.

![Overview](blueprints/ST001_Overview_30_Assets.png)

## Contents
- `ST001_Final_Component_Manifest.csv` / `.json` (226 components, 47 of them planned and not yet in geometry; 33 sockets)
- `ST001_Component_Hierarchy.md`, `ST001_Connection_Specification.md`, `ST001_Pivot_and_Origin_Specification.md`, `ST001_Material_Assignment.md`
- `ST001_Blockout_Findings.md` - gaps found in the Stage 01 geometry
- `blueprints/` - overview, `category/` (6), `ortho/` (30), `exploded/`, `dimensions/` (6), modular pipe/valve, pivot/socket diagram
- `qc_report.json`, `scripts/` (bpy 5.1.2, manifold3d, numpy, matplotlib)

## QC (executed)
- 30 IDs, 0 duplicate IDs or component names, CSV and JSON rows match.
- Dimensions 30/30 match the measured geometry (1 mm tolerance); pivots 30/30.
- Stage 01 collision audit rerun: 10/10 joints, DN80 reducer pass, 0 non-adjacent interferences.
- **Internal connectivity: 10 assets have floating parts** (see findings).

## Not executed
- Collision test after detailed modeling
- Unity/Unreal import
- GLB export round-trip (not rerun in Stage 02)
- Bolt installation and handwheel/lever clearance

## Review points
- The mockup is direction only: D05 is mislabeled D04, E05 appears as B05 in places, and it shows gaskets that Stage 01 does not have.
- Gaskets yes/no; sockets for A02/A03/E03 outlets and cable entries.
- DN/PN16 values are provisional; no EN 1092-1 compliance is claimed.
