# ST001 B05 - Cabinet door swing clearance (tested in Blender, bpy 5.0.1)

Method: each door rotated 0-120 deg about its hinge axis (world Z through the hinge origin),
opening outward. At each 1 deg step the rotated door mesh is tested for overlap (BVH) against
every other B05 part except the door's own handle and the hinge pins (hinge contact at closed
position is the pivot and is expected). Script: `scripts/motion_door_sweep.py`.

| Door   | Before (front conduits + clamp rail) | After (conduits and clamp rail at rear) |
|--------|--------------------------------------|------------------------------------------|
| Door_L | blocked at 0 deg (ConduitClamps), conduits at 1 deg | clear 0-120 deg |
| Door_R | blocked at 0 deg (ConduitClamps), conduits at 1 deg | clear 0-120 deg |

Changes: CableConduits y +0.245 m (was -0.245), ConduitClamps rail y +0.212 m, end brackets y +0.206 m,
clamp bands y +0.245 m. Cabinet body (0.9 x 0.4 x 1.8 m), doors, hinges and handles unchanged.
Conduits keep bottom entry (z 0-0.62 m) and the six-conduit spacing.

Limitations: the sweep tests rigid rotation only, with no handle or latch geometry beyond the
handle box, and no check for a user's hand or a door stop. Door-to-door interaction when both
open together was not tested. Hinge pivot contact at 0 deg is intentional.

Side effect for the dimension report: B05 pivot is re-centred by the Stage 01 rule for assets
without sockets, so the B05 world origin moved about 64 mm in Y. The local envelope change is
reported in ST001_Geometry_Dimensions_Report (to be updated).
