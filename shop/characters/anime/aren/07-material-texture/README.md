# AREN — Stage 6: Material & Texture (v04)

**Status: menunggu pemeriksaan.** Jangan lanjut ke Stage 7 sebelum disetujui.
Basis: `06-detailed-model/AREN_Detail_v03_LOD0.glb` (geometri tidak diubah).

![Studio](previews/sheet_studio.png)
![Close-up](previews/sheet_closeups.png)
![Pencahayaan](previews/sheet_lighting.png)

## Isi
| File | Keterangan |
|---|---|
| `AREN_Textured_v04.glb` | Tekstur 2K (mata dan metal 1K), skin/armature dari Stage 5 |
| `AREN_Textured_v04_1K.glb` | Versi ringan, semua tekstur setengah resolusi |
| `AREN_Textured_v04_static.fbx` | FBX pose A **tanpa rig**; merujuk `textures/` |
| `textures/` | BaseColor, Normal (OpenGL/glTF), Roughness, Metallic, AO, ORM per set |
| `uv-layout/` | Layout UV per set |
| `previews/` | Studio, close-up, uji 3 pencahayaan, lembar tekstur |
| `source/` | Pipeline: `python3 bake.py` (numpy, Pillow, g++) |
| `quality_data.json`, `verify_report.json` | Data pemeriksaan |

## Material
| Set | Isi | Karakter |
|---|---|---|
| Skin | wajah, telinga, leher, lengan, bibir | rona pipi/hidung, pori halus, roughness ±0.56 |
| Eyes | sclera, iris, pupil, pantulan | serat iris, gradasi, cincin luar |
| Hair | rambut, alis, bulu mata | hitam, highlight biru, alur helai pada normal |
| Cloth | jaket, hoodie, kaus, celana, panel biru | anyaman, lipatan, jahitan, roughness celana bervariasi |
| Gear | sepatu, sarung tangan, belt, pouch | kulit, karet, sintetis, aus di tepi |
| Metal | emas, lensa goggles, emblem | goresan halus, aus tepi, lensa licin |

## Hasil pemeriksaan
- 82.430 segitiga, 279 objek digabung menjadi 6 mesh / 6 material.
- Overlap UV tak disengaja: 0 texel (uji pusat texel). Overlap disengaja: benang jahitan 3D memakai satu swatch per set.
- GLB dibaca ulang: indeks, UV, bobot, joint, tangent, dan gambar lolos; render dari isi GLB identik dengan preview.

## Keterbatasan
- **Blender tidak tersedia.** Tidak ada `.blend` baru; `source/import_to_blender.py` disediakan tetapi belum diuji.
- Preview memakai ray tracer sendiri (`source/rt.cpp`), bukan Blender/engine. Tampilan di engine bisa sedikit beda.
- FBX hanya diperiksa strukturnya; **belum dibuka di aplikasi FBX apa pun**. Slot normal/roughness/metallic mungkin perlu disambung manual.
- GLB belum diuji di viewer/engine pihak ketiga.
- Kepadatan texel kain ±11 px/cm: cukup untuk jarak game, jahitan terlihat lunak pada close-up ekstrem. UV terdiri dari banyak island kecil (lihat `quality_data.json`).
- Lipatan hanya di normal map; siluet tidak berubah.
- LOD1/LOD2 belum diberi tekstur.
- Jika retopology mengubah topologi, UV dan bake harus diulang (skrip bisa dijalankan lagi).
- Selisih dengan konsep ada di geometri Stage 5: rambut masih bersudut, wajah dan sepatu lebih sederhana.

## Catatan folder
Folder `07-material-texture` sesuai instruksi; `07-retopology` dan `08-uv-texturing` yang lama tidak disentuh.
