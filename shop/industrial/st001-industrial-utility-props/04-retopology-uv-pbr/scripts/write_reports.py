"""Writes the Stage 04 pilot reports from reports/pilot_metrics.json."""
import json, os
OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); R = f"{OUT}/reports"
M = json.load(open(f"{R}/pilot_metrics.json")); ids = sorted(M)
def table(head, rows): return "| " + " | ".join(head) + " |\n|" + "---|" * len(head) + "\n" + "".join("| " + " | ".join(map(str, r)) + " |\n" for r in rows)
open(f"{R}/ST001_Stage04_Geometry_Report.md", "w").write("# Geometry and polygon report (pilot)\n\n" + table(
    ["Asset", "Triangles", "Faces before/after", "N-gons before/after", "Quads after", "Tri faces after", "Non-manifold", "Zero area"],
    [[a, m["optimized"]["triangles"], f'{m["source"]["faces"]}/{m["optimized"]["faces"]}', f'{m["source"]["ngons"]}/{m["optimized"]["ngons"]}',
      m["optimized"]["quads"], m["optimized"]["tris_faces"], m["optimized"]["non_manifold_edges"], m["optimized"]["zero_area"]] for a in ids for m in [M[a]]]) +
    "\nMethod: automated limited dissolve, n-gon triangulation and triangle-to-quad joining, plus sharp-edge normals. "
    "This is topology cleanup, **not** hand retopology: edge flow around holes is still boolean-derived and triangle counts are unchanged. "
    "The high-poly source is the untouched Stage 03 blend. No new bevels were added (existing chamfers kept).\n")
open(f"{R}/ST001_Stage04_UV_Texel_Report.md", "w").write("# UV and texel density report (pilot)\n\n" + table(
    ["Asset", "Map size", "px/m", "Density CV %", "Mean stretch", "Area >1.5 stretch %", "Fill %", "Overlap texels"],
    [[a, m["resolution"], u["texel_density_px_per_m"], u["density_cv_pct"], u["stretch_mean"], u["area_pct_stretch_over_1_5"], u["uv_fill_pct"], u["overlap_texels"]] for a in ids for m in [M[a]] for u in [m["uv"]]]) +
    "\nOne 0-1 atlas per asset, no UDIM. Smart-projected islands (curved parts are split into several islands). "
    "Overlap is counted at texel centres. Size rule used: smallest of 512/1024/2048 reaching 900 px/m, capped at 2048, "
    "so A05 and E04 stay below that target. Density is not yet equal across assets; a pack-wide target needs your decision.\n")
open(f"{R}/ST001_Stage04_Material_Specification.md", "w").write("""# Material specification (pilot)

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
""")
open(f"{R}/ST001_Stage04_QC_Report.md", "w").write("# Stage 04 pilot QC\n\nStatus: **awaiting review**. 6 of 30 assets. Stage 05 not started.\n\n" + table(
    ["Asset", "Dimensions unchanged", "Sockets", "GLB objects", "GLB triangles", "GLB max dim error mm"],
    [[a, m["dims_source_mm"] == m["dims_optimized_mm"], m["sockets"], m["glb"]["objects_match"], m["glb"]["triangles_match"], m["glb"]["max_dim_error_mm"]] for a in ids for m in [M[a]]]) + """
## Visual findings
- D04 dial has ticks and needle but no numerals or unit text. F03 triangle has no symbol.
- Edge wear looks speckled on powder-coated and painted edges at close range.
- D04 hex nut shows strong horizontal brushing bands.

## Not done
- Hand retopology; 4K hero tests; the other 24 assets.
- GLB is checked by Blender re-import only. **Unity and Unreal are not tested.** Sockets are not exported in the GLB.
- Stage 03 moving-part clearance is covered in `03-primary-modeling/reports/ST001_Stage03_Gate_Closure.md`; it was not rerun on the pilot meshes (vertex positions are unchanged).
""")
