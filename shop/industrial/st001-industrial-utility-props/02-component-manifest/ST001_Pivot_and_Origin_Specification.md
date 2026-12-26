# ST001 Pivot and Origin Specification

Metres, Z up, asset front = -Y. Socket local **+X = outward**, +Z = up reference. Positions relative to the root origin (mm). Checked against the Stage 01 geometry. glTF/FBX axis conversion in Unity/Unreal is **not tested**.

| ID | Pivot |
|---|---|
| A01 | Centre of footprint on floor (Z=0); front faces -Y |
| A02 | Centre of footprint on floor (Z=0); front faces -Y |
| A03 | Centre of footprint on floor (Z=0); front faces -Y |
| A04 | Centre of footprint on floor (Z=0); front faces -Y |
| A05 | Centre of rear mounting face (Y=0); front faces -Y |
| B01 | Centre of footprint on floor (Z=0); front faces -Y |
| B02 | Centre of rear mounting face (Y=0); front faces -Y |
| B03 | Centre of footprint on floor (Z=0); front faces -Y |
| B04 | Centre of rear mounting face (Y=0); front faces -Y |
| B05 | Centre of footprint on floor (Z=0); front faces -Y |
| C01 | Centre of inlet flange face (port P1); run along +X |
| C02 | Centre of inlet flange face (port P1); run along +X |
| C03 | Centre of inlet flange face (port P1); run along +X |
| C04 | Centre of inlet flange face (port P1); run along +X |
| C05 | Centre of inlet flange face (port P1); run along +X |
| D01 | Centre of inlet flange face (port P1); run along +X |
| D02 | Centre of inlet flange face (port P1); run along +X |
| D03 | Centre of inlet flange face (port INLET); inlet faces -Z, outlet faces +X |
| D04 | Thread seating face; stem along -Z |
| D05 | Centre of inlet flange face (port P1); run along +X |
| E01 | Centre of footprint on floor (Z=0); front faces -Y |
| E02 | Centre of footprint on floor (Z=0); front faces -Y |
| E03 | Centre of footprint on floor (Z=0); front faces -Y |
| E04 | Centre of footprint on floor (Z=0); front faces -Y |
| E05 | Centre of footprint on floor (Z=0); front faces -Y |
| F01 | Centre of footprint on floor (Z=0); front faces -Y |
| F02 | Centre of footprint on floor (Z=0); front faces -Y |
| F03 | Centre of rear mounting face (Y=0); front faces -Y |
| F04 | Centre of rear mounting face (Y=0); front faces -Y |
| F05 | Centre of footprint on floor (Z=0); front faces -Y |

## Sockets

| Socket | Standard | Position | +X outward | +Z ref |
|---|---|---|---|---|
| `SOCKET_A01_DISCHARGE` | DN80 PN16 | [-220.0, 0.0, 610.0] | [0.0, 0.0, 1.0] | [1.0, 0.0, 0.0] |
| `SOCKET_A01_SUCTION` | DN100 PN16 | [-550.0, 0.0, 300.0] | [-1.0, 0.0, 0.0] | [0.0, 0.0, 1.0] |
| `SOCKET_C01_GAUGE` | G1/2 | [500.0, 0.0, 92.2] | [0.0, 0.0, 1.0] | [1.0, 0.0, 0.0] |
| `SOCKET_C01_P1` | DN100 PN16 | [0.0, 0.0, 0.0] | [-1.0, 0.0, 0.0] | [0.0, 0.0, 1.0] |
| `SOCKET_C01_P2` | DN100 PN16 | [1000.0, 0.0, 0.0] | [1.0, 0.0, 0.0] | [0.0, 0.0, 1.0] |
| `SOCKET_C02_P1` | DN100 PN16 | [0.0, 0.0, 0.0] | [-1.0, 0.0, 0.0] | [0.0, 0.0, 1.0] |
| `SOCKET_C02_P2` | DN100 PN16 | [250.0, 0.0, 250.0] | [0.0, 0.0, 1.0] | [1.0, 0.0, 0.0] |
| `SOCKET_C03_P1` | DN100 PN16 | [0.0, 0.0, 0.0] | [-1.0, 0.0, 0.0] | [0.0, 0.0, 1.0] |
| `SOCKET_C03_P2` | DN100 PN16 | [500.0, 0.0, 0.0] | [1.0, 0.0, 0.0] | [0.0, 0.0, 1.0] |
| `SOCKET_C03_P3` | DN100 PN16 | [250.0, 0.0, 250.0] | [0.0, 0.0, 1.0] | [1.0, 0.0, 0.0] |
| `SOCKET_C04_P1` | DN100 PN16 | [0.0, 0.0, 0.0] | [-1.0, 0.0, 0.0] | [0.0, 0.0, 1.0] |
| `SOCKET_C04_P2` | DN80 PN16 | [250.0, 0.0, 0.0] | [1.0, 0.0, 0.0] | [0.0, 0.0, 1.0] |
| `SOCKET_C05_P1` | DN100 PN16 | [0.0, 0.0, 0.0] | [-1.0, 0.0, 0.0] | [0.0, 0.0, 1.0] |
| `SOCKET_C05_P2` | DN100 PN16 | [500.0, 0.0, 0.0] | [1.0, 0.0, 0.0] | [0.0, 0.0, 1.0] |
| `SOCKET_C05_P3` | DN100 PN16 | [250.0, 0.0, 250.0] | [0.0, 0.0, 1.0] | [1.0, 0.0, 0.0] |
| `SOCKET_C05_P4` | DN100 PN16 | [250.0, 0.0, -250.0] | [0.0, 0.0, -1.0] | [1.0, 0.0, 0.0] |
| `SOCKET_D01_P1` | DN100 PN16 | [0.0, 0.0, 0.0] | [-1.0, 0.0, 0.0] | [0.0, 0.0, 1.0] |
| `SOCKET_D01_P2` | DN100 PN16 | [250.0, 0.0, 0.0] | [1.0, 0.0, 0.0] | [0.0, 0.0, 1.0] |
| `SOCKET_D02_P1` | DN100 PN16 | [0.0, 0.0, 0.0] | [-1.0, 0.0, 0.0] | [0.0, 0.0, 1.0] |
| `SOCKET_D02_P2` | DN100 PN16 | [250.0, 0.0, 0.0] | [1.0, 0.0, 0.0] | [0.0, 0.0, 1.0] |
| `SOCKET_D03_INLET` | DN100 PN16 | [0.0, 0.0, 0.0] | [0.0, 0.0, -1.0] | [1.0, 0.0, 0.0] |
| `SOCKET_D03_OUTLET` | DN100 PN16 | [250.0, 0.0, 250.0] | [1.0, 0.0, 0.0] | [0.0, 0.0, 1.0] |
| `SOCKET_D04_STEM` | G1/2 | [0.0, 0.0, 0.0] | [0.0, 0.0, -1.0] | [1.0, 0.0, 0.0] |
| `SOCKET_D05_P1` | DN100 PN16 | [0.0, 0.0, 0.0] | [-1.0, 0.0, 0.0] | [0.0, 0.0, 1.0] |
| `SOCKET_D05_P2` | DN100 PN16 | [250.0, 0.0, 0.0] | [1.0, 0.0, 0.0] | [0.0, 0.0, 1.0] |
| `SOCKET_E01_SIDE` | DN100 PN16 | [-515.0, 0.0, 750.0] | [-1.0, 0.0, 0.0] | [0.0, 0.0, 1.0] |
| `SOCKET_E01_TOP` | DN100 PN16 | [65.0, 0.0, 2230.0] | [0.0, 0.0, 1.0] | [1.0, 0.0, 0.0] |
| `SOCKET_E02_END` | DN100 PN16 | [1196.2, 43.0, 650.0] | [1.0, 0.0, 0.0] | [0.0, 0.0, 1.0] |
| `SOCKET_E02_TOP` | DN100 PN16 | [-53.8, 43.0, 1580.0] | [0.0, 0.0, 1.0] | [1.0, 0.0, 0.0] |
| `SOCKET_E04_IN` | DN100 PN16 | [-330.0, 0.0, 550.0] | [-1.0, 0.0, 0.0] | [0.0, 0.0, 1.0] |
| `SOCKET_E04_OUT` | DN100 PN16 | [330.0, 0.0, 1050.0] | [1.0, 0.0, 0.0] | [0.0, 0.0, 1.0] |
| `SOCKET_E05_IN` | DN100 PN16 | [-800.0, -5.0, 1660.0] | [-1.0, 0.0, 0.0] | [0.0, 0.0, 1.0] |
| `SOCKET_E05_OUT` | DN100 PN16 | [-800.0, 245.0, 300.0] | [-1.0, 0.0, 0.0] | [0.0, 0.0, 1.0] |

## Placement rules
- Two ports mate when positions coincide, +X axes are opposed, roll differs by a multiple of 45°, and standards match.
- Moving parts (Stage 3+): origin at the rotation axis or hinge line; local Z (handwheel, stem) or the hinge edge as axis.
