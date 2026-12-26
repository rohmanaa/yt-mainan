"""Writes the Stage 04 pilot (revision 2) reports from reports/*.json."""
import json, os
OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); R = f"{OUT}/reports"
load = lambda f: json.load(open(f"{R}/{f}"))
M = load("pilot_metrics.json"); F = load("ST001_Stage04_F01_Check.json"); V = load("ST001_Stage04_GLB_Validator.json"); ids = sorted(M)
TIER = {"A05": ("Hero", "1500-2000"), "B04": ("Standard", "1000-1500"), "C01": ("Hero", "1500-2000"),
        "D04": ("Small, 2K requested", "800-1200"), "E04": ("Hero", "1500-2000"), "F03": ("Standard", "1000-1500")}
V1 = {"A05": (685, 11336), "B04": (1637, 2708), "C01": (1671, 8704), "D04": (1482, 2912), "E04": (803, 13832), "F03": (1085, 580)}
yn = lambda b: "pass" if b else "FAIL"
def table(head, rows): return "| " + " | ".join(head) + " |\n|" + "---|" * len(head) + "\n" + "".join("| " + " | ".join(map(str, r)) + " |\n" for r in rows)
def write(name, text): open(f"{R}/{name}", "w").write(text)

write("ST001_Stage04_Geometry_Report.md", "# Topology and geometry report (pilot revision 2)\n\n" + table(
    ["Asset", "Triangles (v1 -> now)", "Quads", "Tri faces", "N-gons", "Non-manifold", "Zero area", "Envelope unchanged", "Guided retopo parts"],
    [[a, f'{V1[a][1]} -> {m["optimized"]["triangles"]}', m["optimized"]["quads"], m["optimized"]["tris_faces"], m["optimized"]["ngons"], m["optimized"]["non_manifold_edges"],
      m["optimized"]["zero_area"], yn(m["dims_source_mm"] == m["dims_optimized_mm"]), ", ".join(m["guided_retopo"]) or "-"] for a in ids for m in [M[a]]]) + """
![Topology](../renders/ST001_Stage04_Pilot_Topology.jpg)

## Method
- **Guided retopology** is scripted and parametric (`scripts/retopo.py`), built from the Stage 03 dimensions. It is not hand retopology.
  Parts: fan housing and blades (A05), pipe, gauge boss and flanges (C01), shell, nozzles and flanges (E04). Bolts and the fan hub ring are separate shells.
- **Automated cleanup** (limited dissolve, n-gon triangulation, tri-to-quad, sharp-edge normals) for all other parts, including the revolved
  A05 hub, D04 case, E04 lid and clamp ring, which keep their Stage 03 layout.
- D04 DialPlate is a new plain disc (printed dial instead of raised ticks). F03 gains `WarningMarking` (border and bolt), a part not in the Stage 02 manifest.
- High-poly / recovery source: the Stage 03 blend, unchanged.
- Triangle counts went up on A05, C01 and E04 because the quad flow adds edge loops. No LODs or polygon budget have been applied.

## Volume difference of retopologized parts against Stage 03
""" + table(["Asset", "Part: volume difference %"], [[a, ", ".join(f"{k} {v}" for k, v in M[a]["volume_vs_highpoly_pct"].items())] for a in ids if M[a]["volume_vs_highpoly_pct"]]) + """
## Known limits
- Edges converge around the four A05 screw holes (visible in the wire view); shading is clean in the renders.
- C01 GaugeBoss and PipeBody intersect by 56 mm3 at the saddle (different segment counts, hidden inside the joint).
""")

write("ST001_Stage04_UV_Texel_Report.md", "# UV, stretch and texel density report (pilot revision 2)\n\n" + table(
    ["Asset", "Tier", "Target px/m", "v1 px/m", "Now px/m", "Map", "Fill %", "Density CV %", "Mean stretch", "Area >1.5 stretch %", "Overlap texels"],
    [[a, TIER[a][0], TIER[a][1], V1[a][0], u["texel_density_px_per_m"], m["resolution"], u["uv_fill_pct"], u["density_cv_pct"], u["stretch_mean"],
      u["area_pct_stretch_over_1_5"], u["overlap_texels"]] for a in ids for m in [M[a]] for u in [m["uv"]]]) + """
- B04 and C01 were accepted at their v1 density and remain at or above it.
- D04 is far above its accessory tier because a 2K map was requested for the dial. Its lens has no atlas space (untextured glass).
- A05 and E04: 4K maps, rebaked from geometry (not upscaled) with tighter concave packing. A05 housing UVs are cut into 8 sectors.
- Overlap is tested at texel centres at the final map size. AO is baked at half the map size (48 samples) to avoid grain.
""")

write("ST001_Stage04_Material_Specification.md", """# Material specification (pilot revision 2)

Visual direction unchanged; base colours, metallic and base roughness are the same as v1. Library: `materials/ST001_PBR_Material_Library.blend`.

| Family | sRGB | Metallic | Roughness |
|---|---|---|---|
| Stainless_Brushed | 168,170,172 | 1 | 0.36 |
| Painted_Blue | 28,78,150 | 0 | 0.42 |
| PowderCoat_Neutral | 138,142,144 | 0 | 0.55 |
| Rubber_Dark | 34,34,36 | 0 | 0.80 |
| GaugeGlass | 235,242,245 | 0 | 0.05 (transmission, alpha 0.12) |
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
- **F03:** yellow triangle with black border and lightning bolt as controlled geometry, 0.3 mm proud.

![Close-ups](../renders/ST001_Stage04_Pilot_Closeups.jpg)
""")

def slots(m): return all(all(v.values()) for k, v in m["glb_check"]["textured_slots"].items() if k.startswith("MI_"))
write("ST001_Stage04_QC_Report.md", "# Stage 04 pilot revision 2 QC\n\nStatus: **submitted, awaiting approval**. 6 of 30 assets. The other 24 are not started. Stage 04 is not complete.\n\n" + table(
    ["Asset", "UV overlap", "GLB objects", "GLB triangles", "Max dim error mm", "Images embedded", "All 4 texture slots", "Blend paths relative", "Validator errors / warnings"],
    [[a, yn(m["uv"]["overlap_texels"] == 0), yn(m["glb"]["objects_match"]), yn(m["glb"]["triangles_match"]), m["glb"]["max_dim_error_mm"],
      yn(c["embedded_images"] >= 4 and not c["external_uris"] and c["reimported_images_loaded"]), yn(slots(m)), yn(c["source_blend_paths_relative_and_exist"]),
      f'{V[f"ST001_{a}.glb"]["errors"]} / {V[f"ST001_{a}.glb"]["warnings"]}'] for a in ids for m in [M[a]] for c in [m["glb_check"]]]) + f"""
Validator warnings: tangents are not stored in the GLB, so the engine generates them; D04 also has unused UVs on the untextured glass.

## Moving parts
- A05 fan, retopologized mesh, 0-355 deg in 5 deg steps: {"clear" if not M["A05"]["fan_sweep_hits_deg"] else M["A05"]["fan_sweep_hits_deg"]} (hub excluded as the coaxial mate).
- F01 crank and reel (Stage 03 geometry), {F["sweep_deg"]}: {F["collision_count"]} collisions.

## F01 cable reel
| Item | Value |
|---|---|
| Crank position | shaft end, outside the frame (approved, unchanged) |
| Minimum crank-to-frame gap | {F["min_gap_crank_to_frame_mm"]} mm (tight; check manufacturing tolerance) |
| Lowest crank point over the turn | {F["crank_lowest_point_mm"]} mm above ground |
| Cable corridor / crank, across the axle | {F["cable_corridor_y_mm"]} / {F["crank_y_mm"]} mm; margin {F["lateral_margin_cable_to_crank_mm"]} mm |
| Overall envelope (X, Y, Z) | {F["envelope_mm"]} mm |
| Main body, drum and side discs | {F["main_body_drum_and_discs_mm"]} mm |

The model has only the wound cable. Routing is checked as a straight payout between the side discs; a specific cable path or guide is not modelled.

## Not verified
- **Unity and Unreal are not tested.** Re-import is Blender only.
- Sockets are not exported in the GLB.
- No LODs, collision meshes or FBX.
""")
