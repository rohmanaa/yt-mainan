# Topology and geometry report (pilot revision 2)

| Asset | Triangles (v1 -> now) | Quads | Tri faces | N-gons | Non-manifold | Zero area | Envelope unchanged | Guided retopo parts |
|---|---|---|---|---|---|---|---|---|
| A05 | 11336 -> 16776 | 7877 | 1022 | 0 | 0 | 0 | pass | Blades, Frame |
| B04 | 2708 -> 2708 | 1129 | 450 | 0 | 0 | 0 | pass | - |
| C01 | 8704 -> 14380 | 6789 | 802 | 0 | 0 | 0 | pass | Flange_P1, Flange_P2, GaugeBoss, PipeBody |
| D04 | 2912 -> 3198 | 1256 | 686 | 0 | 0 | 0 | pass | - |
| E04 | 13832 -> 25796 | 12304 | 1188 | 0 | 0 | 0 | pass | Flange_In, Flange_Out, Nozzle_In, Nozzle_Out, Shell |
| F03 | 580 -> 628 | 235 | 158 | 0 | 0 | 0 | pass | - |

![Topology](../renders/ST001_Stage04_Pilot_Topology.jpg)

## Method
- **Guided retopology** is scripted and parametric (`scripts/retopo.py`), built from the Stage 03 dimensions. It is not hand retopology.
  Parts: fan housing and blades (A05), pipe, gauge boss and flanges (C01), shell, nozzles and flanges (E04). Bolts and the fan hub ring are separate shells.
- **Automated cleanup** (limited dissolve, n-gon triangulation, tri-to-quad, sharp-edge normals) for all other parts, including the revolved
  A05 hub, D04 case, E04 lid and clamp ring, which keep their Stage 03 layout.
- D04 DialPlate is a new plain disc (printed dial instead of raised ticks). F03 gains `WarningMarking` (border and bolt), a part not in the Stage 02 manifest.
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
- C01 GaugeBoss and PipeBody intersect by 56 mm3 at the saddle (different segment counts, hidden inside the joint).
