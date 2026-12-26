# NEXUS-01 V4: technical specifications (measured)

| Item | Value |
|---|---|
| Triangles (all faces are triangles) | 227,612 |
| Vertices: Blender / FBX | 118,681 |
| Vertices: GLB / glTF (split at UV and hard edges) | 129,790 |
| Mesh objects / all objects | 59 / 92 |
| Materials / textures | 11 / 11 |
| Dimensions (width x length x height) | 2.42 x 4.74 x 1.21 m |
| Boundary (open) edges | 9,684 of 346,094 |
| Edges shared by more than 2 faces | 198 |
| Degenerate faces | 0 |
| Blender version | 4.5 LTS |

## Files
| File | Size |
|---|---|
| source/NEXUS01_V4_Hypercar.blend | 13.05 MB |
| models/glb/NEXUS01_V4_Hypercar.glb | 14.03 MB |
| models/gltf/ (gltf + bin + textures) | 14.07 MB |
| models/fbx/NEXUS01_V4_Hypercar.fbx | 14.26 MB |

## Textures (base color only)
- T_Black: 8 x 8
- T_Carbon: 8 x 8
- T_Cyan_Light: 8 x 8
- T_Front_Face: 1672 x 941
- T_Mirror_Blue: 8 x 8
- T_Paint_Left: 2600 x 1400
- T_Paint_Right: 2600 x 1400
- T_Rear_Face: 1672 x 941
- T_Silver: 8 x 8
- T_Tyre: 8 x 8
- T_Wheel_Face: 2172 x 724

No normal, roughness, metallic or AO maps. Metallic 0.2 and roughness 0.35 are constants.
UVs are projection-based, not a non-overlapping unwrap.

## Format differences
- GLB and glTF: same content. Materials are double-sided PBR with an emissive cyan accent.
- FBX: textures embedded. FBX has no true PBR model, so roughness and metallic can look different per application.
- BLEND: textures packed. Studio lights and floor are not saved; scripts/render.py builds them.

## Changes from the source GLB
- Added smooth normals with a 40 degree crease (the source stores none).
- Removed duplicate faces and welded coincident vertices (228,944 to 227,612 triangles).
- Renamed objects, materials and textures. Added emission to the cyan accent material.
- No shape, proportion or colour changes. The source file was not modified.
