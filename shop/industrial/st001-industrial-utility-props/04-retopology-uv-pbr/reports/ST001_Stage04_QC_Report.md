# Stage 04 pilot QC

Status: **awaiting review**. 6 of 30 assets. Stage 05 not started.

| Asset | Dimensions unchanged | Sockets | GLB objects | GLB triangles | GLB max dim error mm |
|---|---|---|---|---|---|
| A05 | True | 0 | True | True | 0.0 |
| B04 | True | 0 | True | True | 0.0 |
| C01 | True | 3 | True | True | 0.0 |
| D04 | True | 1 | True | True | 0.0 |
| E04 | True | 2 | True | True | 0.0 |
| F03 | True | 0 | True | True | 0.0 |

## Visual findings
- D04 dial has ticks and needle but no numerals or unit text. F03 triangle has no symbol.
- Edge wear looks speckled on powder-coated and painted edges at close range.
- D04 hex nut shows strong horizontal brushing bands.

## Not done
- Hand retopology; 4K hero tests; the other 24 assets.
- GLB is checked by Blender re-import only. **Unity and Unreal are not tested.** Sockets are not exported in the GLB.
- Stage 03 moving-part clearance is covered in `03-primary-modeling/reports/ST001_Stage03_Gate_Closure.md`; it was not rerun on the pilot meshes (vertex positions are unchanged).
