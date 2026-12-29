# Material specification (pilot revision 3)

Visual direction unchanged; base colours, metallic values and non-glass roughness are unchanged from revision 2. Library: `materials/ST001_PBR_Material_Library.blend`.

| Family | sRGB | Metallic | Roughness |
|---|---|---|---|
| Stainless_Brushed | 168,170,172 | 1 | 0.36 |
| Painted_Blue | 28,78,150 | 0 | 0.42 |
| PowderCoat_Neutral | 138,142,144 | 0 | 0.55 |
| Rubber_Dark | 34,34,36 | 0 | 0.80 |
| GaugeGlass | 235,242,245 | 0 | 0.05 |
| Plastic_Insulation | 28,29,32 | 0 | 0.48 |
| DialFace_White | 225,225,218 | 0 | 0.55 |
| SafetyYellow | 232,180,20 | 0 | 0.50 |

## Corrections
- **Edge wear:** one continuous band per sharp convex edge, 1.6-3.4 mm wide, from the true distance to that edge. Width and strength vary slowly.
  The thresholded noise that caused speckle is removed. Paint and powder coat lighten; stainless gets a slight polish. No bare-metal flecks.
- **Roughness:** low and mid frequency variation on paint, powder coat and stainless.
- **Brushing:** streaks follow each part's long axis at lower strength; the D04 banding is gone. Random scratches removed.
- No rust or dirt.
- **D04 dial:** 0-16 bar over 270 degrees, numerals every 2 bar, ticks every 0.5 bar, "bar" unit. Needle rest pose moved to 5 bar.
- **D04 glass:** IOR 1.45, transmission 1.0, alpha 1.0; only the glass parameters changed to use physically plausible reflections while keeping the dial unobscured.
- **F03:** yellow triangle with black border and lightning bolt as controlled geometry, 0.3 mm proud, with 0.08 mm two-segment edge bevel on the black marking.

![Close-ups](../renders/revision3/ST001_Stage04_Pilot_Closeups.jpg)
