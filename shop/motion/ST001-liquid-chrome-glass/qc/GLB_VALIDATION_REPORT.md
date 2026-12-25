# ST001 GLB Validation Report

## Validation Result

Status: **Passed for structural loading and static-asset checks**

## File and Format

- File: `ST001_Liquid_Chrome_Glass_Static.glb`
- Size: 7,960,196 bytes (7.59 MiB)
- GLB magic: valid
- GLB version: 2
- Declared byte length: 7,960,196
- JSON chunk type: valid JSON

## GLB Contents

- Scenes: 1
- Nodes: 12
- Meshes: 11
- Materials: 4
- Textures: 0
- Images: 0
- Animations: 0

## Clean-Scene Import Test

The GLB was imported in a fresh Blender 4.5.3 scene using the glTF importer.

- Import completion: Successful
- Imported purchasable mesh objects: 11
- Ribbon objects: 5
- Gold objects: 1
- Sphere objects: 5
- Actions: 0
- Missing texture dependencies: None

Mesh vertices and polygons observed after import:

| Object | Vertices | Polygons |
|---|---:|---:|
| Gold filament | 2,652 | 5,300 |
| Back ribbon | 21,216 | 42,428 |
| Main ribbon | 63,456 | 126,908 |
| Right-high ribbon | 25,440 | 50,876 |
| Right-mid ribbon | 21,216 | 42,428 |
| Upper ribbon | 46,560 | 93,116 |
| Hero sphere | 8,066 | 16,128 |
| Medium sphere 1 | 8,066 | 16,128 |
| Medium sphere 2 | 8,066 | 16,128 |
| Small sphere 1 | 8,066 | 16,128 |
| Small sphere 2 | 8,066 | 16,128 |

## Checklist

- [x] Model loads
- [x] Intended objects present
- [x] Ribbon geometry present
- [x] Sphere geometry present
- [x] No missing texture dependencies
- [x] Scale and orientation retained as exported by glTF Y-up
- [x] No animation tracks
- [x] File size reasonable for the mesh density
- [x] No self-manifested geometry defects found in the structural import

## Limits

The GLB was independently imported through Blender's clean glTF importer, but not yet tested in Sketchfab's or a marketplace's browser viewer. Glass transmission and refraction appearance may differ from the Blender render scene and must be visually spot-checked after marketplace upload.

## Marketplace Preview

- File: `exports/preview/ST001_Liquid_Chrome_Glass_Preview_4K.jpg`
- Source: approved `assets/ST001_master_visual.png`
- Resolution: 3840 x 2160
- Format: JPEG, sRGB ICC profile embedded
- Size: 968,800 bytes (within the specified 0.5 MB to 80 MB limit)
- No new render or design variation was created; the approved visual was resized for marketplace preview use.
