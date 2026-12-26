# ST001 Stage 03 - QC Report

Status: **awaiting review**. Stage 04 not started. Blender (bpy) 5.3.1.

## Executed checks (on the saved .blend)

| Check | Result |
|---|---|
| Assets / mesh objects | 30 / 217 |
| Open edges / non-manifold / inverted / zero-area faces | 0 / 0 / 0 / 0 |
| Closed-solid errors | 0 |
| Assets with all pieces connected (gap <= 0.05 mm and contact area) | 30/30 |
| Component overlaps inside assets | 0 (plus 2 contacts with sub-micron float overlap, listed in collision report) |
| Connection corrections (25 findings + 1 new bracket-to-shell check) | 26/26 |
| Modular joint collision tests | 10/10; extra DN80 C04-A01: pass |
| Non-adjacent interference in assembled line | 0 |
| Sockets vs Stage 01 | 33; max position dev 0.0 mm, axis dev 6e-08 |
| Flanges | 31/31 with 8 holes; max face-plane offset 0.0002 mm |
| Pivot rule errors > 1 mm | 0 |
| Faces total | 133932 |

## Manifest status (226 entries)

- Modeled: 217 separate objects (179 from the blockout list, 38 previously planned)
- 1 feature: A05 MountingHoles (holes in Frame)
- 8 still planned (internal parts): B01 TerminalRails, B02 TerminalStrip, B04 TerminalBlock, B05 BusbarTerminals, D03 SpringAndDisc, E04 FilterCartridge, F03 Sockets, F05 Shelves

## Dimension changes vs Stage 02 (> 1 mm) - need approval

| ID | Change X,Y,Z mm | Cause |
|---|---|---|
| A03 | [0.0, 15.0, 0.0] | door handles |
| A04 | [0.0, 0.0, 11.0] | fan guards on shrouds |
| A05 | [0.0, -3.0, 0.0] | guard/frame depth |
| B02 | [0.0, -1.0, 62.0] | mounting lugs + cable glands |
| B03 | [0.0, 4.0, 45.0] | terminal caps on bushings |
| B04 | [0.0, -5.0, 0.0] | cover/screws depth |
| B05 | [5.0, 7.0, -0.0] | conduit clamp rail |
| E03 | [0.0, 10.0, -0.0] | drain valve |
| F01 | [0.0, 50.0, -10.0] | crank handle; floor contact recomputed |
| F02 | [0.0, 25.0, 9.0] | power cable, lamp yokes, foot pads |
| F03 | [0.0, -9.0, -30.0] | warning symbol moved from below the box onto the door |
| F04 | [3.0, 55.0, 0.0] | crank handle |

For assets without sockets the pivot was re-centred on the new geometry; assets with sockets keep the Stage 01 offset.

## Open issues

- **B05:** the front conduits and new clamp rail stand in front of both doors, so the doors cannot swing open. The conduit position comes from the approved blockout; moving it is a design decision.
- **D02:** the body (radius 85 mm) reaches past the inner edge of the rear bolt heads (78 mm); heads sit in pockets with no wrench access.
- **D04:** the lens is opaque in the clay review and hides dial and needle (see the blend).
- Topology is boolean-derived (triangles and n-gons), watertight but not quad retopology; edge flow needs a pass before UV work.
- Flange pairs touch on the raised face only; the 3 mm gap outside it is intended (no gasket).

## Not executed

- Bolt installation space; swept clearance of handwheel, lever, doors, fans, reels
- glTF/FBX export and Unity/Unreal import
- UV, PBR textures, final 20-image preview set (out of scope)
- DN/PN16 values remain provisional; no EN 1092-1 compliance claimed
