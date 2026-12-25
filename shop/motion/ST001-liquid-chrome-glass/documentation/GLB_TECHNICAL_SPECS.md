# ST001 GLB Technical Specifications

## Asset

- Product: Liquid Chrome & Glass
- Product ID: ST001
- Format: Binary glTF 2.0 (`.glb`)
- Filename: `ST001_Liquid_Chrome_Glass_Static.glb`
- Asset type: Static 3D model
- Exported with Blender 4.5.3
- Coordinate orientation: glTF Y-up
- Animation: None

## Geometry

- 11 purchasable mesh objects
- 5 interwoven chrome/finished ribbon objects
- 1 champagne-gold filament object
- 5 complete sphere objects
- Mesh normals checked and corrected on export copy
- Unused render cameras, lights, cards, floor, horizon elements, and preview geometry excluded

## Materials

The export uses four glTF-compatible Principled PBR materials:

- `MAT_LiquidChrome`: metallic 1.0, roughness 0.21
- `MAT_DarkChrome`: metallic 1.0, roughness 0.10
- `MAT_ChampagneGold`: metallic 1.0, roughness 0.18
- `MAT_OpticalGlass`: metallic 0.0, roughness 0.0, transmission 1.0, IOR 1.45

No texture images are embedded. The GLB contains embedded material definitions and mesh data.

## Compatibility Notes

GLB transmission and optical-refraction behavior can vary across marketplace viewers and engines. The glass uses glTF transmission/IOR properties where supported. Complex Blender-only shader effects present in the original render scene were replaced with compatible PBR materials and are not claimed as perfect optical reproduction.
