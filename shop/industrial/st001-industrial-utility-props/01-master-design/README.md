# ST001 Industrial Utility Props Pack - Stage 01: Master Design Foundation
Status: **menunggu review**. Semua model masih proxy blockout.

![Katalog](renders/ST001_Catalog_8K.jpg)

- `ST001_Master_Design.blend` - 30 aset + scene katalog (Blender 5.1.2)
- `ST001_Material_Library.blend` - 11 material dasar (ditandai asset)
- `ST001_Asset_Manifest_Draft.csv` / `.json`
- `docs/TECHNICAL_SPECIFICATION.md`, `docs/validation.json`
- `renders/` - katalog 8K (7680x4320, 300 DPI, sRGB), ortho per grup, uji modular

## Verifikasi
- Ekspor GLB lalu impor ulang per aset: 30/30 (jumlah mesh, socket, origin, dimensi).
- Sambungan C/D berbasis socket: 10/10 (celah, arah, standar). Ini bukan uji interpenetrasi.

## Build ulang
`python scripts/build_st001.py`, `python scripts/validate_st001.py`, lalu `python scripts/render_st001.py catalog|ortho|fit` (modul `bpy` 5.1 + Pillow).
