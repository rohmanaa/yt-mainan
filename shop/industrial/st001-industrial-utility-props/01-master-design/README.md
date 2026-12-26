# ST001 Industrial Utility Props Pack - Stage 01: Master Design Foundation
Status: **conditional approval; koreksi audit selesai, menunggu konfirmasi**. Stage 02 belum dimulai. Semua model masih proxy blockout.

![Katalog](renders/ST001_Catalog_8K.jpg)

- `ST001_Master_Design.blend` - 30 aset + scene katalog (Blender 5.1.2)
- `ST001_Material_Library.blend` - 11 material dasar (ditandai asset)
- `ST001_Asset_Manifest_Draft.csv` / `.json`
- `docs/TECHNICAL_SPECIFICATION.md`, `docs/validation.json`
- `renders/` - katalog 8K (7680x4320, 300 DPI, sRGB), ortho per grup, uji modular

## Verifikasi
- Ekspor GLB lalu impor ulang per aset: 30/30 (jumlah mesh, socket, origin, dimensi).
- Sambungan C/D berbasis socket: 10/10 (celah, arah, standar).
- Irisan mesh pada 10 sambungan: 10/10 tanpa penetrasi tak disengaja; C04 DN80 lolos.
- Buka ulang master dan material library: 30 aset, 33 socket, 11 material, 12 kamera; tidak ada file eksternal yang hilang.
- DN/PN16 bersifat sementara; **tidak ada klaim kepatuhan EN 1092-1**. Panjang modular 250 mm adalah custom.

## Build ulang
`python scripts/build_st001.py`, `python scripts/validate_st001.py`, `python scripts/audit_st001.py`, lalu `python scripts/render_st001.py catalog|ortho|fit` (modul `bpy` 5.1, Pillow, numpy, manifold3d).
