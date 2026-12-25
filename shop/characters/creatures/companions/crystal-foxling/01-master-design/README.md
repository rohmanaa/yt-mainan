# Stage 1 — Master Design & Blender Foundation

Status: **menunggu pemeriksaan**. Ini blockout, belum detailed modeling.

| File | Isi |
|---|---|
| CF_MasterDesign_v001.blend | project Blender (dibuat dan diuji dengan bpy 5.3.1) |
| renders/CF_master_perspective.png | render master |
| renders/CF_view_front, side, back, top | view ortografik, skala sama (0,8 m) |
| renders/CF_preview_clay.png | bentuk tanpa warna |
| silhouettes/comparison_reference_vs_model.png | siluet mockup vs model |
| silhouettes/exploration_variants.png | 3 variasi proporsi |
| docs/ | keputusan desain, dimensi, hierarki, validasi |
| scripts/ | pembangun ulang project |

Bangun ulang: `python scripts/crystal_foxling_stage1.py <folder_output>` (perlu `pip install bpy`).
Siluet: `python scripts/compare_silhouettes.py <folder_output> ../01-concept/master-design-mockup.png`
