# IP001 — Stage 03 Technical Specification

**Specification date:** 2026-12-29
**Status:** blocked on authoritative dimensioned manufacturer documentation

## Coordinate and export contract

- Units: meters
- Up axis: Z
- Forward/shaft axis: local +X
- Root origin: center of mounting-foot contact plane
- Applied transforms required before export
- Primary deliverable: GLB
- Optional formats: FBX/OBJ only after validation
- Source deliverable: Blender `.blend`

## Provisional dimensions

The values below appear in the illustrative master visual and are **not engineering specifications**. They must not be presented as verified model dimensions.

| Interface | Illustrative value | Status |
|---|---:|---|
| Overall body length | 438 mm | Provisional |
| Body diameter | 260 mm | Provisional |
| Overall height | 476 mm | Provisional |
| Bottom mounting length | 216 mm | Provisional |
| Mounting foot height | 140 mm | Provisional |
| Shaft diameter | 28 mm | Provisional |
| Shaft keyway | 8 mm x 7 mm | Provisional |
| Mounting-hole diameter | 4 x 12 mm | Provisional |

## Critical verification set

Before modeling blockout:

1. Select a credible manufacturer frame and obtain its dimensioned catalog drawing.
2. Verify overall length, housing diameter and overall height.
3. Verify foot spacing, mounting-hole dimensions and foot-contact plane.
4. Verify shaft diameter, exposed length and keyway.
5. Verify end-shield bolt circles and cover geometry.
6. Verify terminal-box location and cable-entry interface.
7. Verify fan-cowl diameter/depth and opening layout.
8. Verify whether a lifting lug belongs to the selected frame.

## Component manifest

| Object/name | Part role | Required by blockout |
|---|---|---|
| `IP001_MOTOR_ROOT` | Empty parent/root | Yes |
| `MOTOR_HOUSING` | Main cast-metal body | Yes |
| `COOLING_FINS` | Housing longitudinal fins | Yes |
| `FRONT_END_SHIELD` | Front cover and shaft side | Yes |
| `REAR_END_SHIELD` | Rear cover | Yes |
| `ROTOR_SHAFT` | Exposed shaft | Yes |
| `SHAFT_SHOULDERS` | Shaft bearing/step surfaces | Yes |
| `BEARING_CAP` | Front bearing cover | Yes |
| `TERMINAL_BOX` | Upper terminal enclosure | Yes |
| `TERMINAL_BOX_LID` | Lid and gasket interface | Yes |
| `TERMINAL_BOX_GLAND` | Cable entry | Provisional |
| `MOUNTING_FEET` | Four integrated feet | Yes |
| `MOUNTING_HOLE_BORES` | Mounting openings | Yes |
| `FAN_COWL` | Rear fan support cover | Yes |
| `COOLING_FAN_GRILLE` | Rear grille/openings | Yes |
| `FASTENERS` | End-shield and terminal-box fasteners | Yes |
| `LIFTING_EYE` | Verified lifting feature | Conditional |
| `NAMEPLATE` | Blank or verified plate | Yes |

## Naming and hierarchy rules

- root prefix: `IP001`
- no manufacturer trademark or unverified rating text;
- all exported component names should be stable and unique;
- moving parts remain separate only if justified by animation or inspection use;
- hidden internals are out of scope for the assembled listing.

## Initial polygon target

No final triangle budget is assigned until Stage 03 is released and target use is confirmed. The final blockout remains a geometry check, not a polygon-budget claim.
