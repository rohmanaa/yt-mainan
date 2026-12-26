# Material specification (pilot)

Library: `materials/ST001_PBR_Material_Library.blend` (flat factory values; wear is baked into each asset atlas).

| Family | sRGB | Metallic | Roughness | Used in pilot |
|---|---|---|---|---|
| Stainless_Brushed | 168,170,172 | 1 | 0.36 | yes |
| Painted_Blue | 28,78,150 | 0 | 0.42 | yes |
| PowderCoat_Neutral | 138,142,144 | 0 | 0.55 | yes |
| Rubber_Dark | 34,34,36 | 0 | 0.80 | B04 glands |
| GaugeGlass | 235,242,245 | 0 | 0.05 | D04 (transmission, alpha 0.12, IOR 1.02, no texture) |
| Plastic_Insulation | 28,29,32 | 0 | 0.48 | yes |
| ContactPad | 62,62,60 | 0 | 0.90 | not yet |
| DialFace_White | 225,225,218 | 0 | 0.55 | D04 (added) |
| SafetyYellow | 232,180,20 | 0 | 0.50 | F03 (added) |

Maps: BaseColor, Metallic, Roughness, Normal (OpenGL, +Y), AO. Wear: convex-edge chips within 2.5 mm, faint scratches,
roughness mottling, very shallow normal grain. No rust or dirt.
