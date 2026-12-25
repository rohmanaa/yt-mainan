# Asset audit report: NEXUS-01 Stage 2

## Source
- File supplied as `DESIGN-V4/NEXUS01_V4_Hypercar.glb` in github.com/rohmanaa/yt-mainan (commit abe5d5c). No file named V4_3 exists in the branch folders; the V4 backlog calls this design V4.3 and its counts match your figures.
- Copied byte for byte to `NEXUS01_V4_3_Hypercar.glb`. SHA-256 `bb81c2168966c8b8e7158ed3c029d922e567ef74a8bfdac9818da0148d1753f7`.

## Counts
- Inspected: 59 mesh objects (122,030 vertices, 228,944 faces), in 33 groups
- Classified into assemblies: 59
- Unclassified: 0
- Function only partly resolved: 2 (Floor__bodyL, Floor__bodyR: underbody and side surfaces in one mesh each)
- Watertight after welding: 24; not watertight: 35
- Missing or not separate: see missing_components_report.md

## Validation
- Objects before and after saving the .blend: 59 / 59
- Geometry, transform and material-slot hash mismatches: 0
- Unique IDs: 59; textures packed: 11

## Limits
- Visual checks used Blender renders of groups and assemblies; small sub-meshes were judged within their group.
- Destinations are proposals. Their mechanical feasibility is not proven without a robot envelope.
- Only the four wheel axles are geometry-supported pivots. All others are PENDING_GEOMETRY_VALIDATION.
- Mesh origins are all at the world origin; they were not moved.
- Nothing was modelled, rigged or animated.
