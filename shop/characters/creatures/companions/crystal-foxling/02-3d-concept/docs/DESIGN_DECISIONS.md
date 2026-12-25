# Keputusan Desain - Stage 2 (3D Concept)

## Alternatif (gambar di `../exploration/`)
| Bagian | A | B | C | Dipilih dan alasan |
|---|---|---|---|---|
| Kepala/moncong | moncong pendek runcing | moncong rubah panjang | pendek lebar (chibi) | **A**: tetap rubah, tetap imut, mata punya ruang. B terasa lebih dewasa, C mendekati kucing |
| Tanduk | lurus tegak | sapuan ke belakang + pecahan kecil | bercabang | **B**: sesuai sapuan 45° blueprint, profil samping khas |
| Telinga | tegak sempit | daun lebar | tinggi bertakik | **B**: siluet depan paling terbaca |
| Ekor | lidah api berlapis | pancaran radial | satu permata besar | **A**: arah gerak jelas, bilah terpisah bisa dianimasikan |
| Telapak | 3 jari | 4 jari | 2 jari besar | **A**: identitas Stage 1 |

Catatan: setelah dipilih, tanduk B dirapatkan dan telinga B digeser keluar agar tidak saling menembus.

## Perubahan dari Stage 1
- Bulu: kerucut terpisah diganti volume lancip yang dilebur (Remesh + Smooth + Decimate, non-destructive).
- Mata, mulut, inlay dahi: diproyeksikan ke permukaan wajah, tidak lagi menonjol sebagai bola.
- Corak biru: digambar oleh shader (tepi halus), bukan warna per-face.
- Ekor: pangkal bulu + 6 bilah kristal terpisah.
- Kalung V mengikuti permukaan dada; gelang kaki baru.
- Pivot kosong (`CF2_PIVOT_*`) di leher, kepala, rahang, telinga, kaki, telapak, ekor.

## Isi file .blend
`CF2_Character` (aktif), `CF2_Exploration` dan `CF_Archive_Stage01` (disimpan, tidak ditampilkan).

## Validasi (angka lengkap: `validation.json`)
- 70 objek mesh, sekitar 146 ribu segitiga, pasangan L/R lengkap, titik terendah 0 cm.
- Ukuran: lebar 47 cm, panjang 68 cm, tinggi 65 cm (acuan 44 / 65 / 65 cm).
- Tanduk vs telinga, kristal ekor vs kepala/kaki: tidak bersilangan.
- Persilangan yang tersisa adalah sambungan antarbagian: telinga-kepala, pangkal paha kiri-kanan di dalam torso,
  kalung-bulu, kalung-bingkai permata. Daftar lengkap pasangan ada di `validation.json` dan belum dicek satu per satu.
- Mesh terbuka: lapisan wajah (memang satu sisi), 4 edge di kepala dan di tiap jumbai telinga (perlu dibersihkan).

## Belum selesai / risiko tahap berikutnya
- Belum siap rigging: perlu penyatuan sambungan dan retopology (target game sekitar 20 ribu segitiga).
- Corak shader tidak ikut ke GLB/FBX; harus di-bake ke tekstur setelah UV.
- Bulu masih lebih halus-plastik dan runcing daripada mockup; corak wajah dan badan belum persis.
- Ekor lebih panjang ke belakang dan lurus di tengah; lengkung ke samping dibuat lewat pose.
- Belum ada sculpting tangan; bentuk dibuat dengan mesh script dan modifier.
- Diuji dengan modul bpy 5.3.1, belum dibuka di antarmuka Blender.
