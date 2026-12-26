# QC Report — Stage 04
| Cek (geometri dengan modifier) | Hasil |
|---|---|
| Objek / triangle | 345 / 58.492 |
| Quad / ngon | 94,9% / 354 |
| Non-manifold, normal terbalik, duplikat | 0 / 0 / 0 |
| Skala belum di-apply, tanpa material, mengambang (1,5 cm) | 0 / 0 / 0 |
| Siluet vs Stage 3 (IoU) | depan 95,6 · kiri 97,0 · kanan 95,5 · belakang 91,9 · atas 98,0 |
| Panjang total / fuselage / tinggi | 15,978 / 12,977 / 3,400 m |
| Rotor / lebar badan / gear span | 14,001 / 3,224 / 3,806 m |
| Persilangan mesh | 527 pasang (qc.json) |

Persilangan berasal dari sambungan dan detail yang ditanam ke permukaan. Ditinjau sekilas lewat daftar dan render, tidak satu per satu.
Sweep rotor hanya mengenai mast–fairing (sambungan poros). Sweep fan hanya mengenai hub/spinner–stator (dudukan bearing).

## Perubahan terverifikasi
Fuselage_Main di bawah kaca diberi rongga kokpit (sebelumnya pejal).

## Belum selesai / catatan
- Belum ada UV dan tekstur; material prosedural polos.
- Celah panel berupa strip gelap tipis, bukan potongan mesh.
- Bevel masih berupa modifier (belum di-apply).
- Ngon berasal dari boolean kokpit dan bevel; perlu dirapikan sebelum jual.
- Dome di atas hub (seperti referensi) tidak dibuat agar tinggi tetap 3,40 m.
- Interior sederhana: 2 kursi, dashboard, konsol, cyclic; tanpa pedal, collective, sabuk.
- Ban tanpa alur tapak. Intake/exhaust berupa ceruk, bukan saluran tembus.
- Diameter tail fan tetap 1,286 m (sheet 1,60 m), masih menunggu keputusan.
- 109 dari 169 nama di manifest Stage 2 tidak ada di model (lihat manifest_name_gaps.json); penamaan sudah berbeda sejak Stage 3. Manifest baru mengikuti nama di model.
- Kualitas render dan kemiripan dengan mockup masih di bawah gambar referensi; perlu persetujuan visual Anda.
