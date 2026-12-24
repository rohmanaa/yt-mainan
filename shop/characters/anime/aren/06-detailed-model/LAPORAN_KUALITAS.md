# AREN — Stage 5: Detailed Modeling (v03)

**Status: menunggu pemeriksaan.** Acuan: reference sheet Stage 5. Basis: AREN_Anatomy_v02.

## Ditambahkan
- Rambut 3 lapis, kelopak atas, pantulan mata, heliks telinga, rivet dan pantulan goggles.
- Gigi resleting, buckle tali, tali hoodie, strap lengan, jahitan, lipatan jaket dan lengan.
- Celana baggy berlipat, seam emas, jahitan kantong, ring dan loop belt.
- Emblem belakang, plat buku jari, seam jari, tread, heel, bumper dan tali sepatu.

## Geometri
| Cek | Hasil |
|---|---|
| Objek | 279 |
| Segitiga LOD0 / LOD1 / LOD2 | 82430 / 48192 / 32496 |
| Face quad | 88% |
| Boundary / non-manifold edge | 0 / 0 |
| Loose vertex / face nol | 0 / 0 |
| Vertex tanpa bobot | 0 |
| Bagian berjarak >=4 mm | tidak ada |

Bagian-bagian berupa mesh terpisah yang saling menumpuk (bukan satu kulit menyatu).

## Kesiapan rigging: BELUM SIAP rig final
- Panel biru masih menembus paha kanan saat jongkok (lihat pose_check.json). Perlu rantai tulang kain.
- Celana tidak lagi saling tembus di selangkangan pada pose netral, jongkok, dan lari.
- Tabrakan lengan-rambut (angkat tangan) dari Stage 4 belum diuji ulang.
- Objek masih banyak; gabungkan per material/bagian saat retopology untuk menekan draw call.
- Jari belum bertulang; bobot masih bobot uji.

## Selisih dengan konsep
- Rambut masih bersudut, belum selembut konsep.
- Wajah lebih sederhana, ekspresi belum ada (belum ada shape key).
- Sepatu masih kotak; emblem disederhanakan.
- Belum ada UV dan tekstur PBR (tahap 08). Render memakai warna material polos.
- LOD1/LOD2 dibuat dengan decimate otomatis, belum diperiksa visual.

![Tampak](previews/sheet_views.png)
![Detail](previews/sheet_closeups.png)
![Wireframe](previews/wireframe_34.png)
