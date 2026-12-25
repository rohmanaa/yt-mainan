# Design Decision Document — Stage 1

## Identitas yang dipertahankan
Bulu putih + aksen biru, kepala besar, mata biru besar, telinga besar berbagian dalam peach, 2 tanduk kristal, inlay dahi emas, kalung emas berpermata, 4 gelang emas, jari biru tua, ekor kristal besar berpangkal bulu.

## Keputusan
| Keputusan | Alasan |
|---|---|
| Panjang 65 cm, bukan 110 cm | 110 cm mengharuskan badan/ekor ditarik sehingga desain berubah |
| Rest pose simetris, ekor di tengah | mirror dan skinning quadruped lebih mudah; lengkungan ekor ke samping dibuat lewat pose |
| Tanduk 2 buah, segi enam, flat shading | bisa dibuat sebagai geometri nyata dan murah |
| Ekor: 1 kristal utama + 4 pecahan + 5 jumbai | silhouette mirip api, tiap kristal rigid pada tulang ekor |
| Kristal opaque + emissive, tanpa transmission | ringan untuk game |
| Bulu berupa jumbai geometri, tanpa particle hair | bisa diekspor ke GLB/FBX |
| Mata berupa lapisan cakram, kelopak dan rahang terpisah | bahan awal 5 ekspresi |
| Varian A (sesuai ukuran mockup) dipilih | B (chibi) kepala terlalu dominan, C (ramping) kehilangan kesan imut |

## Kesiapan rig quadruped
Kaki depan dan belakang terpisah, kaki belakang punya tekukan hock, leher terpisah dari kepala dan badan, ekor satu rantai, aksesori punya induk jelas.

## Keterbatasan blockout (dikerjakan di tahap berikutnya)
- Komponen masih saling menembus sebagai mesh terpisah; perlu penyatuan dan retopology.
- Sekitar 111 ribu segitiga; jauh di atas target game (±20 ribu). Belum dioptimasi.
- Tepi corak biru bergerigi karena warna per-face; diganti tekstur setelah UV.
- Jumbai bulu masih runcing dan kaku dibanding mockup; wajah belum semanis mockup.
- Mulut dan kelopak masih berupa garis, belum punya rongga atau deformasi.
- Kemiripan siluet (IoU) sekitar 0,77 depan dan samping. Selisih terbesar: ekor di mockup melengkung ke samping dan lebih bulat, bentuk bulu dan posisi kaki. Angka ini indikatif karena mockup berperspektif.
