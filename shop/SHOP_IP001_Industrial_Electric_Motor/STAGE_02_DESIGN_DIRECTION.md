# IP001 — Stage 02 Master Design Direction

**Approved visual source:** `01_MASTER_VISUAL.png`

**Direction date:** 2026-12-29

## Design lock

Create one foot-mounted, blue-painted industrial three-phase induction motor with:

- a cylindrical cast-metal stator housing;
- longitudinal cooling fins;
- circular front end shield and rear end shield;
- an exposed metallic shaft on the front axis;
- rear cooling fan visible through a dark protective grille;
- a large top-mounted terminal box with lid screws and cable entry;
- integrated mounting feet and bolt holes;
- a restrained lifting eye/lug if confirmed by reference;
- a restrained nameplate area with no invented ratings or logo.

## Silhouette priorities

1. Shaft and housing axis must read clearly.
2. Front/rear end-shield diameters must match the selected visual hierarchy.
3. Cooling fins must create longitudinal rhythm without becoming an overly dense normal-map-only effect.
4. Mounting feet must remain visually substantial and structurally readable.
5. The terminal box must remain the dominant upper secondary volume.
6. Fasteners and seams must support scale cues, not dominate the silhouette.

## Component separation

- `MOTOR_HOUSING`
- `MOTOR_BODY_CASTING`
- `COOLING_FINS`
- `FRONT_END_SHIELD`
- `REAR_END_SHIELD`
- `ROTOR_SHAFT`
- `SHAFT_SHOULDERS`
- `BEARING_CAP`
- `TERMINAL_BOX`
- `TERMINAL_BOX_LID`
- `TERMINAL_BOX_GLAND`
- `MOUNTING_FEET`
- `MOUNTING_HOLE_BORES`
- `FAN_COWL`
- `COOLING_FAN_GRILLE`
- `FASTENERS`
- `LIFTING_EYE`
- `NAMEPLATE`

## Target use

- primary: real-time game and industrial visualization;
- viewing distances: hero close-up plus medium and in-engine inspection;
- scale: real-world meters;
- coordinate convention: Z-up;
- shaft axis: local X;
- root: center of mounting-foot contact plane unless a Stage 03 clearance decision changes it.

## Material specification

| Slot | Material | Visual purpose |
|---|---|---|
| `M_BLUE_PAINTED_CAST_METAL` | satin blue PBR coating | housing, fins and terminal box |
| `M_DARK_COATED_METAL` | low-reflectance dark metal | fan grille and rear cover |
| `M_STAINLESS_STEEL` | brushed steel | exposed shaft and shaft details |
| `M_GALVANIZED_STEEL` | restrained galvanized metal | verified mounting hardware |
| `M_BLACK_POLYMER` | rough polymer/rubber | cable gland and seals |
| `M_NAMEPLATE` | brushed metal or blank coated plate | verified or blank text only |

Avoid excessive rust, dirt, gloss, procedural noise and invented compliance marks.

## Detail hierarchy

### Hero details

- fin spacing and casting transitions;
- shaft shoulder and chamfer;
- end-shield-to-housing seam;
- mounting feet and bolt holes;
- terminal box proportions.

### Secondary details

- bolt heads;
- fan grille spacing;
- lid gasket seam;
- restrained edge wear;
- nameplate frame and fastening screws.

### Omit unless verified

- exact dimensions, keyway, and shaft flat;
- lifting eye;
- cable gland type;
- nameplate values and ratings;
- manufacturer logos;
- IP, IE, voltage, RPM or certification claims.

## Reference log

| Reference | Purpose | Status | Access date |
|---|---|---|---|
| [01_MASTER_VISUAL.png](01_MASTER_VISUAL.png) | Only visual source of truth | Illustrative image; not a dimensioned or authoritative drawing | 2026-12-29 |
| [02_TECHNICAL_BLUEPRINT.md](02_TECHNICAL_BLUEPRINT.md) | Preliminary hierarchy, coordinate and export conventions | Concept only | 2026-12-29 |
| [ABB IEC low-voltage motors](https://new.abb.com/products/motors-generators/iec-low-voltage-motors) | Manufacturer frame, mounting and dimensional reference source | Pending documented dimensioned PDF/DXF verification | 2026-12-29 |
| [WEG low-voltage general-purpose motors](https://www.weg.net/catalog/weg/US/en/Electric-Motors/Induction-Motors/Low-Voltage-General-Purpose-Motors/c/INDUCTION-MOTORS_2297) | Manufacturer catalog and drawing reference source | Pending documented dimensioned PDF/DXF verification | 2026-12-29 |

## Stage gate

**APPROVED:** the design direction is locked to the master visual. Detailed modeling may proceed only after Stage 03 records critical dimensions or explicitly labels all unsupported measurements as provisional.
