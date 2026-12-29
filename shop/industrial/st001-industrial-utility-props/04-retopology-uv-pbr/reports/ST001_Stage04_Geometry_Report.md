# Topology and geometry report (pilot revision 3)

| Asset | Triangles (v1 -> now) | Quads | Tri faces | N-gons | Non-manifold | Zero area | Envelope unchanged | Guided retopo parts |
|---|---|---|---|---|---|---|---|---|
| A05 | 11336 -> 16776 | 7877 | 1022 | 0 | 0 | 0 | pass | Blades, Frame |
| B04 | 2708 -> 2708 | 1129 | 450 | 0 | 0 | 0 | pass | - |
| C01 | 8704 -> 14380 | 6789 | 802 | 0 | 0 | 0 | pass | Flange_P1, Flange_P2, GaugeBoss, PipeBody |
| D04 | 2912 -> 3198 | 1256 | 686 | 0 | 0 | 0 | pass | - |
| E04 | 13832 -> 25796 | 12304 | 1188 | 0 | 0 | 0 | pass | Flange_In, Flange_Out, Nozzle_In, Nozzle_Out, Shell |
| F03 | 580 -> 940 | 391 | 158 | 0 | 0 | 0 | pass | - |

![Topology](../renders/revision3/ST001_Stage04_Pilot_Topology.jpg)

## Method
- **Guided retopology** is scripted and parametric (`scripts/retopo.py`), built from the Stage 03 dimensions. It is not hand retopology.
  Parts: fan housing and blades (A05), pipe, gauge boss and flanges (C01), shell, nozzles and flanges (E04). Bolts and the fan hub ring are separate shells.
- **Automated cleanup** (limited dissolve, n-gon triangulation, tri-to-quad, sharp-edge normals) for all other parts, including the revolved
  A05 hub, D04 case, E04 lid and clamp ring, which keep their Stage 03 layout.
- D04 DialPlate is a new plain disc (printed dial instead of raised ticks). F03 gains `WarningMarking` (border and bolt), a part not in the Stage 02 manifest.
- Revision 3: F03 `WarningMarking` receives a controlled 0.08 mm, two-segment bevel; dimensions and warning-face layout are unchanged.
- High-poly / recovery source: the Stage 03 blend, unchanged.
- Triangle counts went up on A05, C01 and E04 because the quad flow adds edge loops. No LODs or polygon budget have been applied.

## Volume difference of retopologized parts against Stage 03
| Asset | Part: volume difference % |
|---|---|
| A05 | Blades -0.86, Frame -0.01 |
| C01 | Flange_P1 -0.1, Flange_P2 -0.1, GaugeBoss -0.33, PipeBody 0.13 |
| E04 | Flange_In -0.1, Flange_Out -0.1, Nozzle_In -0.11, Nozzle_Out -0.11, Shell 0.08 |

## Known limits
- Edges converge around the four A05 screw holes (visible in the wire view); shading is clean in the renders.
- C01 GaugeBoss is the manifest-specified mid-span G1/2 gauge connection at (500, 0, 92.2) mm; the plug is a separate removable child. The Stage 03 manifest describes the body as solid in blockout, while the Stage 04 guided retopo creates a 3.6 mm wall and opens the boss port. The DN100/PN16 interface remains provisional and is not claimed to meet EN 1092-1.
- C01 GaugeBoss and PipeBody intersect by 56 mm3 at the saddle (different segment counts, hidden inside the joint).
