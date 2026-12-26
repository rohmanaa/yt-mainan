# Stage 04 pilot revision 2 QC

Status: **submitted, awaiting approval**. 6 of 30 assets. The other 24 are not started. Stage 04 is not complete.

| Asset | UV overlap | GLB objects | GLB triangles | Max dim error mm | Images embedded | All 4 texture slots | Blend paths relative | Validator errors / warnings |
|---|---|---|---|---|---|---|---|---|
| A05 | pass | pass | pass | 0.0 | pass | pass | pass | 0 / 5 |
| B04 | pass | pass | pass | 0.0 | pass | pass | pass | 0 / 5 |
| C01 | pass | pass | pass | 0.0 | pass | pass | pass | 0 / 5 |
| D04 | pass | pass | pass | 0.0 | pass | pass | pass | 0 / 6 |
| E04 | pass | pass | pass | 0.0 | pass | pass | pass | 0 / 9 |
| F03 | pass | pass | pass | 0.0 | pass | pass | pass | 0 / 6 |

Validator warnings: tangents are not stored in the GLB, so the engine generates them; D04 also has unused UVs on the untextured glass.

## Moving parts
- A05 fan, retopologized mesh, 0-355 deg in 5 deg steps: clear (hub excluded as the coaxial mate).
- F01 crank and reel (Stage 03 geometry), 0-360 in 1 deg steps (covers the required 90 deg): 0 collisions.

## F01 cable reel
| Item | Value |
|---|---|
| Crank position | shaft end, outside the frame (approved, unchanged) |
| Minimum crank-to-frame gap | 2.5 mm (tight; check manufacturing tolerance) |
| Lowest crank point over the turn | 186.4 mm above ground |
| Cable corridor / crank, across the axle | [-150.0, 150.0] / [-310.0, -250.0] mm; margin 100.0 mm |
| Overall envelope (X, Y, Z) | [600.0, 560.0, 660.0] mm |
| Main body, drum and side discs | [600.0, 364.0, 600.0] mm |

The model has only the wound cable. Routing is checked as a straight payout between the side discs; a specific cable path or guide is not modelled.

## Not verified
- **Unity and Unreal are not tested.** Re-import is Blender only.
- Sockets are not exported in the GLB.
- No LODs, collision meshes or FBX.
