# ST001 Blockout Geometry Findings

Measured on the Stage 01 mesh (manifold3d). A group is listed when it is not connected (gap > 0.5 mm) to the main cluster (most components); value = smallest gap in mm from its cluster to the nearest other cluster. **Fix in Stage 3+**; Stage 01 is unchanged.

| Asset | Component | Gap mm |
|---|---|---|
| A01 | Flange_Discharge | 7.0 |
| A01 | Flange_Suction | 7.0 |
| A05 | Blades | 54.1 |
| A05 | HubMotor | 42.0 |
| B05 | CableConduits | 3.0 |
| D05 | Flange_P1 | 5.0 |
| D05 | Flange_P2 | 5.0 |
| E01 | Flange_Side | 7.0 |
| E01 | Flange_Top | 7.0 |
| E02 | Flange_End | 7.0 |
| E02 | Flange_Top | 7.0 |
| E02 | Ladder | 54.0 |
| E04 | Flange_In | 7.0 |
| E04 | Flange_Out | 7.0 |
| E05 | ControlBox | 10.6 |
| E05 | Flange_In | 7.0 |
| E05 | Flange_Out | 7.0 |
| E05 | Header_Out | 2.9 |
| E05 | PanelPost | 110.0 |
| E05 | Skid | 25.0 |
| F02 | LampHousing_L | 12.0 |
| F02 | LampHousing_R | 12.0 |
| F02 | Lens_L | 52.5 |
| F02 | Lens_R | 52.5 |
| F03 | WarningSymbol | 3.0 |

Notes:
- E02 ladder must be physically attached with brackets (approved Stage 3+ correction).
- F03 warning symbol is a proud marker; it becomes a decal at texture stage.
- The Stage 01 joint tests covered mating between assets, not connectivity inside one asset.
