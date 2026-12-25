# Missing connections and mechanical risks (R2)

## Method
Proposed parent for each part, then the minimum distance from the part's vertices to the parent surface in the assembled pose. 10 mm or less is SURFACE_CONTACT. Contact shows adjacency only; it is not an attachment point, hinge or fastener. Parent choices are proposals.

## Connections

| Part | Name | Proposed parent | Min gap (mm) | Status |
|---|---|---|---|---|
| P01 | Roof_Panel | P09 Engine_Deck | 0.0 | SURFACE_CONTACT |
| P02 | Canard_L | P04 Front_Bumper | 0.2 | SURFACE_CONTACT |
| P03 | Canard_R | P04 Front_Bumper | 0.2 | SURFACE_CONTACT |
| P04 | Front_Bumper | P21 Floor | 0.0 | SURFACE_CONTACT |
| P05 | Front_Fender_L | P21 Floor | 0.0 | SURFACE_CONTACT |
| P06 | Front_Fender_R | P21 Floor | 0.0 | SURFACE_CONTACT |
| P07 | Front_Splitter | P04 Front_Bumper | 41.1 | GAP_NO_CONNECTOR |
| P08 | Hood | P04 Front_Bumper | 0.0 | SURFACE_CONTACT |
| P09 | Engine_Deck | P12 Rear_Fender_L | 0.0 | SURFACE_CONTACT |
| P10 | Rear_Diffuser | P21 Floor | 46.5 | GAP_NO_CONNECTOR |
| P11 | Rear_Fascia | P21 Floor | 0.0 | SURFACE_CONTACT |
| P12 | Rear_Fender_L | P21 Floor | 0.0 | SURFACE_CONTACT |
| P13 | Rear_Fender_R | P21 Floor | 0.0 | SURFACE_CONTACT |
| P14 | Rear_Wing | P11 Rear_Fascia | 5.1 | SURFACE_CONTACT |
| P15 | Door_L | P05 Front_Fender_L | 0.0 | SURFACE_CONTACT |
| P16 | Door_R | P06 Front_Fender_R | 0.0 | SURFACE_CONTACT |
| P17 | Mirror_L | P15 Door_L | 22.7 | GAP_NO_CONNECTOR |
| P18 | Mirror_R | P16 Door_R | 22.7 | GAP_NO_CONNECTOR |
| P19 | Side_Skirt_L | P21 Floor | 0.0 | SURFACE_CONTACT |
| P20 | Side_Skirt_R | P21 Floor | 0.0 | SURFACE_CONTACT |
| P22 | Wheel_Well_FL | P21 Floor | 1.0 | SURFACE_CONTACT |
| P23 | Wheel_Well_FR | P21 Floor | 1.0 | SURFACE_CONTACT |
| P24 | Wheel_Well_RL | P21 Floor | 0.0 | SURFACE_CONTACT |
| P25 | Wheel_Well_RR | P21 Floor | 0.0 | SURFACE_CONTACT |
| P26 | Arch_Trim_FL | P05 Front_Fender_L | 0.0 | SURFACE_CONTACT |
| P27 | Arch_Trim_FR | P06 Front_Fender_R | 0.0 | SURFACE_CONTACT |
| P28 | Arch_Trim_RL | P12 Rear_Fender_L | 0.1 | SURFACE_CONTACT |
| P29 | Arch_Trim_RR | P13 Rear_Fender_R | 0.1 | SURFACE_CONTACT |
| P30 | Wheel_FL | P22 Wheel_Well_FL | 34.9 | GAP_NO_CONNECTOR |
| P31 | Wheel_FR | P23 Wheel_Well_FR | 34.9 | GAP_NO_CONNECTOR |
| P32 | Wheel_RL | P24 Wheel_Well_RL | 34.9 | GAP_NO_CONNECTOR |
| P33 | Wheel_RR | P25 Wheel_Well_RR | 34.9 | GAP_NO_CONNECTOR |

## Missing mechanisms (none are modelled; none were invented)

- Wheels: no hub, axle, upright or suspension link between wheel and body.
- Doors: no hinge or latch.
- Hood: no hinge or latch.
- Roof shell, engine deck, bumpers, fascia: no mounts.
- Mirrors: stalk does not reach the door within 10 mm.
- Splitter and diffuser: no brackets. Rear wing: no struts.
- No chassis to receive any mount.

## Mesh split versus real part

The 59 meshes form 33 parts. Extra meshes are material splits or centreline halves. These surfaces are split at X=0 with every seam vertex matched, so they stay together:

- Roof_Panel: 221/221 seam vertices match
- Front_Bumper: 52/52 seam vertices match
- Hood: 113/113 seam vertices match
- Engine_Deck: 92/92 seam vertices match
- Rear_Fascia: 46/46 seam vertices match
- Floor: 520/520 seam vertices match

## Uncertain relationships

- Engine deck, roof, rear fender and floor attachment order is unknown.
- Arch trim is assumed to belong to its fender; wheel well to the floor in the car and to the wheel in the robot.
- Glass, lamps, brakes and intakes are texture only and cannot be separated.

## Risks

1. HIGH: Floor is one continuous 4.59 m surface. It stays whole and unassigned.
2. HIGH: no skeleton, hinges or mounts exist.
3. HIGH: panels are zero-thickness surfaces.
4. MEDIUM: chest, back and pelvis parts are about as wide as the car, so robot proportions may not accept them.
5. MEDIUM: fender plus door makes a long arm group, and its parts may need separate carriers.

## Changes from V1

- Withdrawn: the suggestion that Hood, Roof or Engine_Deck halves can open separately. The halves are mesh splits.
- Withdrawn: segmenting the Floor. It is now unassigned.
- Mirrors moved from shoulder accent to the head / upper body group.
- transformation, pivot and rig drafts from V1 are superseded on these points and were not reissued.

## Validation

Original mesh coordinate and transform mismatches: 0. Surface intersections between parts in the exploded layout: 0. V1 .blend and source GLB checksums unchanged.