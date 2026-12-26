# ST001 - Spesifikasi Teknis (DRAFT, menunggu review)

Semua angka di bawah berstatus **usulan**.

## 1. Scene
- Blender 5.1.2, metric, meter, 1 unit = 1 m. Z ke atas, depan aset = -Y.
- `ST001_Assets`: 30 aset ukuran asli, satu collection per aset di dalam 6 collection grup.
- `ST001_Catalog`: instance berskala tampilan (tidak skala asli).
- Kamera: `CAM_Hero`, `CAM_Catalog`, `CAM_Ortho_{Front,Back,Side,Top}`, `CAM_Detail_{A-F}`.
- Render: Cycles + denoise, view transform Standard, 3 sun light (key, fill, rim).

## 2. Penamaan
| Jenis | Pola |
|---|---|
| Mesh/objek | `SM_ST001_<ID>_<Nama>` |
| Collection | `ST001_<ID>_<Nama>` |
| Socket | `SOCKET_<ID>_<Port>` |
| Material | `M_ST001_<Nama>` |
| Tekstur (stage nanti) | `T_ST001_<ID>_<BaseColor\|Roughness\|Metallic\|Normal>` |

Normal map: OpenGL (+Y). BaseColor sRGB, sisanya Non-Color.

## 3. Standar flange dan pipa
**Status: antarmuka sementara (provisional). Tidak ada klaim kepatuhan EN 1092-1 atau standar lain.** Nilai tabel meniru ukuran nominal DN/PN16 dari pengetahuan umum dan belum diverifikasi terhadap dokumen standar resmi.

| Jenis dimensi | Isi | Status |
|---|---|---|
| Label antarmuka | DN100 PN16 (utama), DN80 PN16 (sisi kecil C04), G1/2 (gauge) | Sementara, belum diverifikasi |
| Ukuran flange dan pipa | Tabel di bawah | Sementara, belum diverifikasi |
| Face-to-face valve dan flow meter 250 | D01, D02, D05 | **Custom**, bukan standar industri |
| Centre-to-face 250 dan panjang pipa | C01-C05, D03 | **Custom** modular |
| Boss gauge G1/2 di tengah C01 | C01 + D04 | **Custom** |

| mm | DN100 | DN80 |
|---|---|---|
| OD flange | 220 | 200 |
| PCD baut | 180 | 160 |
| Lubang | 8 x 18 (M16) | 8 x 18 (M16) |
| Tebal flange | 20 | 20 |
| Raised face (dia. x tinggi) | 158 x 3 | 138 x 3 |
| Pipa OD x dinding | 114.3 x 3.6 | 88.9 x 3.2 |
| Lubang pertama | 22.5 derajat dari sumbu atas | sama |

- Modul panjang 250 mm: elbow/tee/cross centre-to-face 250; reducer dan valve inline face-to-face 250; pipa lurus 1000.
- Face-to-face valve dan flow meter diseragamkan demi modularitas, **bukan** mengikuti seri EN 558.
- Gauge: port G1/2 pada boss di tengah C01. Plug adalah objek anak terpisah (`SM_ST001_C01_GaugePlug`): sembunyikan atau hapus saat D04 dipasang. Ulir masuk 14 mm ke boss (disengaja).
- Di blockout, lubang baut diwakili kepala baut di sisi belakang flange. Boss gauge dan flange masih solid tanpa lubang tembus atau ulir.
- Raised face berbentuk cincin; penanda lubang berada 3 mm di dalam muka sambung.
- Tidak ada gasket: dua raised face bersentuhan langsung.

## 4. Socket dan sambungan
- Origin socket di pusat bidang sambung, **+X lokal = arah keluar**, +Z lokal = referensi atas.
- Dua port tersambung bila posisinya berimpit, sumbu X berlawanan, dan roll kelipatan 45 derajat.
- Hanya port dengan standar sama yang boleh dipasangkan.
- Konversi sumbu di engine (glTF/FBX) belum diuji di Unity/Unreal.

## 5. Pivot
| Tipe | Aturan |
|---|---|
| Berdiri di lantai | Pusat tapak di Z=0 |
| Menempel dinding | Pusat bidang belakang (Y=0) |
| Inline (C, D01-D03, D05) | Pusat muka flange inlet; jalur ke +X |
| Gauge D04 | Bidang dudukan ulir |

Di master scene objek digeser untuk tata letak; set lokasi ke 0 saat ekspor per aset.

## 6. Tekstur yang direncanakan
4096 untuk mesin/tangki besar, 2048 untuk aset sedang, 1024 untuk aset kecil (lihat manifest). Belum ada UV maupun tekstur.
Material saat ini hanya nilai PBR datar. Foto referensi tidak dipakai sebagai tekstur karena lisensinya belum diketahui.

## 7. Temuan pada mockup
- Label yang benar: **E05** = Water Treatment Vessel, **B05** = Cable Distribution Cabinet. Gambar mockup salah melabeli Water Treatment Vessel sebagai B05. Manifest, script, katalog, ortho, dan dokumen sudah diperiksa: semuanya memakai E05.
- Contoh ortho Elbow (tampak Top) perlu digambar ulang dari model, bukan dari mockup.

## 8. Hasil audit Stage 01 (detail di `validation.json`)
Uji irisan boolean pada mesh blockout (manifold3d), ambang derau 1 mm3.

| Uji | Hasil |
|---|---|
| 10 sambungan modular | 10/10 tanpa penetrasi tak disengaja |
| Kontak disengaja, sambungan flange | raised face bersentuhan, sekitar 10.570 mm2 (DN100) |
| Kontak disengaja, D04 pada C01 | ulir masuk boss sekitar 4.818 mm3, dudukan menempel |
| D04 bila plug tidak dilepas | bertabrakan sekitar 12.799 mm3 (memang harus dilepas) |
| C04 ujung DN80 ke A01 discharge | lolos |
| Aset tak bersebelahan di jalur uji | 0 tabrakan |

Temuan yang diperbaiki: penanda lubang menonjol 0,2 mm per flange (penetrasi 0,4 mm di semua sambungan), dan plug C01 menyatu sehingga menembus D04.

Batasan: hasil hanya berlaku untuk blockout dan konfigurasi jalur uji; harus diulang setelah detailed modeling. Ruang untuk memasang baut dan memutar handwheel belum diuji.

Masalah blockout yang diketahui: tangga E02 tidak menempel ke tangki.

## 9. Belum dikerjakan
Detailed modeling, part bergerak terpisah (handwheel, tuas, kipas), UV, tekstur, LOD, collision, ekspor FBX/OBJ, minimal 20 preview 8K, wireframe, turntable.
