# QC Report — Stage 04 Revisi
Status: menunggu review. Stage 5 belum dimulai.

| Cek (file export) | Hasil |
|---|---|
| Objek / triangle / quad | 340 / 69892 / 92.3% |
| Non-manifold, normal terbalik, duplikat, mengambang | 0 / 0 / 0 / 0 |
| Skala belum di-apply, tanpa material, tanpa UV | 0 / 0 / 0 |
| Bilah rotor utama | 4 |
| Tabrakan bilah rotor (tiap 3°) / bilah fan (tiap 2°) | 0 / 0 |
| Persilangan mesh (sambungan dan detail tertanam, tidak ditinjau satu per satu) | 498 pasang |
| Siluet vs Stage 3 (IoU %) | {'Front': 95.5, 'Left': 91.4, 'Right': 90.1, 'Rear': 91.9, 'Top': 97.6} |

## Topologi
Ngon di versi evaluasi: 887. Ditriangulasi: 52 (fuselage) + 64 (non-planar).
Dipertahankan 771 ngon planar (mayoritas tutup baut dan permukaan datar). Ngon sebelumnya 354; bertambah karena boolean hatch/celah.

## Bevel
Editable: 148 modifier aktif, urutan setelah boolean (boolean sudah di-apply). Export: semua di-apply.
(lebar m, segmen) → jumlah: {(0.006, 2): 1, (0.003, 2): 85, (0.025, 2): 17, (0.008, 2): 32, (0.06, 2): 1, (0.004, 2): 12}

## UV dan tekstur
| Set | Tekstur px | px/m | Overlap % | Tri luas UV nol |
|---|---|---|---|---|
| SP_Amber_Emit | konstanta | 958 | 0.0 | 0 |
| SP_Cyan_Emit | konstanta | 233 | 0.0 | 0 |
| SP_Dark_Alloy | 2048 | 166 | 0.0 | 4 |
| SP_Glass_Blue | konstanta | 223 | 0.0 | 0 |
| SP_Graphite | 2048 | 162 | 0.031 | 8 |
| SP_Interior | 1024 | 231 | 0.0 | 18 |
| SP_Rubber | 512 | 158 | 0.0 | 0 |
| SP_Tip_Amber | 512 | 442 | 0.0 | 0 |
| SP_Titanium | 2048 | 186 | 0.019 | 11 |

Semua UV di dalam 0–1. Reload kedua .blend: 24/24 tekstur termuat, path relatif.

## Keterbatasan
- Tekstur PBR prosedural dasar (variasi halus). Normal map hanya grain, bukan bake detail; belum ada wear/decal.
- Texel density set utama 158–231 px/m; Tip_Amber 442, set emissive berbeda jauh.
- Ada sedikit segitiga dengan luas UV nol (lihat tabel).
- Glass, Cyan, Amber memakai nilai konstan tanpa tekstur.
- Shading halus masih sedikit tidak rata di sekitar sebagian hatch.
- Interior tetap sederhana; ban tanpa alur; intake/exhaust berupa ceruk.
- Format export: .blend saja; FBX/OBJ/glTF belum dibuat.
