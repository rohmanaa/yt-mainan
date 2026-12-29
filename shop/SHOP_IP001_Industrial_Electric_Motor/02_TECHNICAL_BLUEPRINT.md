# IP001 — Industrial Electric Motor
## Technical Blueprint & Modeling Specification

**Visual source of truth:** `01_MASTER_VISUAL.png` (the selected third image).  
**Status:** concept direction only. All engineering dimensions and nameplate data must be verified before final modeling.

## 1. Asset definition
- Asset ID: `IP001`
- Product: industrial three-phase induction electric motor
- Listing concept: Industrial Three-Phase Electric Motor — Game-Ready 3D Asset
- Product scope: one complete motor assembly, no bundle
- Visual language: blue painted cast-metal body, dark ventilation grille, metallic shaft, steel fasteners, terminal box, lifting eye, cooling fins and mounting feet.

## 2. Major component hierarchy
Root: `IP001_MOTOR_ROOT`

1. `MOTOR_HOUSING`
   - Main stator housing / cast body
   - Longitudinal cooling fins
   - Front and rear end-bell covers
   - Housing joint seam and fasteners
2. `ROTOR_SHAFT`
   - Exposed output shaft
   - Shaft shoulder and end chamfer
   - Keyway only if supported by reference
3. `FRONT_END`
   - Front end shield
   - Bearing cap / bearing cover
   - Shaft seal detail
4. `REAR_COOLING`
   - Cooling fan (internal/external as appropriate)
   - Fan cowl / protective grille
   - Rear cover fasteners
5. `TERMINAL_BOX`
   - Terminal box body and lid
   - Lid screws
   - Cable gland / conduit entry
   - Warning symbol only if visually and legally appropriate; no invented certification marks
6. `MOUNTING`
   - Integrated mounting feet
   - Mounting slots/holes
   - Bolts and washers
7. `LIFTING_FEATURE`
   - Lifting eye / lug only if confirmed by reference
8. `NAMEPLATE`
   - Blank or accurately sourced nameplate
   - Do not invent manufacturer, serial, ratings or certification.

## 3. Geometry and proportions
The selected visual is the proportion and appearance reference, not a dimensioned drawing. Stage 01–03 must establish:
- Frame size and motor body length
- Housing diameter / height
- Shaft diameter, exposed length and keyway
- Foot spacing, hole sizes and mounting plane
- Terminal box dimensions and location
- Fan cowl diameter, depth and grille layout
- Cooling fin count, pitch and thickness
- End-shield geometry and bolt-circle layout

Use a credible manufacturer drawing or dimensioned product sheet as the source. Record URLs/document names and access date. Do not treat text embedded in the generated visual as factual specifications.

## 4. Coordinate and pivot convention
- Blender units: meters, real-world scale.
- Z-up.
- Root origin: center of mounting-foot contact plane, unless the project standard requires another documented convention.
- Shaft axis: local X (recommended) and clearly documented.
- Keep shaft, fan and other moving parts as separate objects only if animation or inspection use requires it.
- Apply transforms consistently before export.

## 5. Material direction
- `M_BLUE_PAINTED_CAST_METAL`: motor housing and terminal box; satin industrial coating, subtle orange-peel/roughness variation.
- `M_DARK_COATED_METAL`: fan cowl and selected covers.
- `M_STAINLESS_STEEL`: exposed shaft and selected fasteners only where appropriate.
- `M_GALVANIZED_STEEL`: mounting hardware where supported.
- `M_BLACK_POLYMER`: cable gland and rubber seals.
- `M_NAMEPLATE`: brushed metal or coated label with verified/blank content.

Avoid overdone rust, random dirt, excessive gloss and plastic-looking metal. Use restrained edge wear.

## 6. Modeling priorities
1. Silhouette and housing proportions.
2. Cooling fins and end-shield transitions.
3. Mounting feet and accurate hole/slot geometry.
4. Shaft shoulder, chamfer and optional keyway.
5. Rear fan cowl and grille.
6. Terminal box and cable entry.
7. Fasteners, seams, lifting eye and nameplate.
8. Small casting details only when supported by reference.

Do not model hidden rotor/stator internals unless the product scope explicitly requires an exploded/animated variant. This listing is one assembled asset.

## 7. Game-ready requirements
- Clean topology and sensible bevel widths.
- No non-manifold edges, inverted normals, zero-area faces or accidental intersections.
- UVs non-overlapping with adequate padding.
- PBR maps: Base Color, Metallic, Roughness, Normal and AO as appropriate.
- Efficient geometry; set polygon budget after target use and reference quality are established.
- Correct real-world scale, origin, hierarchy and GLB export.
- Measure final polygon/triangle counts; never invent them.

## 8. Required model-derived presentation
Create these from the actual finished model:
- Three-quarter hero view
- Front, rear, left, right, top and bottom views
- Shaft close-up
- Cooling fin and fan grille close-up
- Terminal box close-up
- Mounting feet and bolt-hole close-up
- Wireframe/topology
- UV layout
- PBR texture maps
- Turntable video

## 9. Verification and risk controls
- Validate all dimensions and nameplate values from reliable manufacturer documentation.
- Do not copy illustrative ratings from the concept image without evidence.
- Do not use a real manufacturer logo unless licensed/authorized.
- Avoid unsupported IP, IE efficiency, voltage, frequency, RPM or protection-class claims.
- Test GLB export and clean re-import.
- Claim Unity/Unreal compatibility only after actual engine import tests.
