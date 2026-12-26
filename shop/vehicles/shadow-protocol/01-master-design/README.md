# SHADOW PROTOCOL — Stage 01: Master Design Foundation
Blender 5.0.1. Buka `SHADOW_PROTOCOL_Master.blend`.

![Hero](renders/SP_01_Hero.png)

## Laporan
- 160 objek, ±22.6k triangles (setelah modifier). Target LOD0 blueprint 250k–400k baru dikejar di stage detailing.
- Cek otomatis jarak 6 cm: tidak ada komponen terpisah dari fuselage (docs/validation.json). Ini bukan cek interpenetrasi atau kesiapan mekanis.
- Dimensi: docs/DIMENSION_SPEC.md.

## Belum setara mockup
- Panel line, vent, dan detail mekanis masih jauh lebih sederhana.
- Strut/suspensi dan rotor hub masih bentuk dasar.
- Belum ada UV, interior kokpit, LOD, atau pembersihan topologi.

## Rencana preview CGTrader (belum diproduksi, total 20)
1 hero; 6 ortho; 6 close-up (hub, kokpit, fan, intake, gear, armor); 3 wireframe; 1 exploded; 1 clay; 2 technical breakdown. Turntable video terpisah.

## Build ulang
`python scripts/build_shadow_protocol.py` lalu `render_views.py` dan `validate_and_overview.py` (perlu modul bpy 5.0 dan Pillow).
