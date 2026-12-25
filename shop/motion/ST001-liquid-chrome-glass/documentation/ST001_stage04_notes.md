# ST001 · Stage 04 · Animation & Motion Design

## Menjalankan
    blender -b --python scripts/ST001_stage04_animation.py -- --check --stills --preview
Sumber: `blender/ST001_stage03.blend`. Hasil: `blender/ST001_stage04.blend` (ditimpa).
`--preview` butuh ffmpeg.

## Animasi (300 frame, 30 FPS, 10 detik)
- Ribbon: gelombang periodik bergerak pada titik kontrol Bezier (satu siklus).
  Amplitudo utama 0.30, sekunder 0.26, garis emas 0.16.
- Bola: melayang dengan amplitudo dan fase berbeda, plus rotasi. Rotasi hampir
  tidak terlihat karena bola seragam. Bola utama naik maksimum 0.22.
- Kamera: animasi Stage 02 dipertahankan (dolly-in dan orbit ringan).
- Keyframe tiap 10 frame, handle Bezier dihitung dari turunan gerak, plus Cycles.

## Perubahan dari Stage 03 (permintaan arah seni)
- Empat bola kecil digeser supaya tidak menimpa ribbon di layar.
- Garis emas digambar ulang menjadi satu kurva S, penampang bulat 0.13
  (sebelumnya pita berpuntir).
- Material, lampu, ribbon utama dan sekunder tidak diubah.

## Preview
MP4 640x360, 30 FPS, 300 frame, 24 sample, H.264 tanpa audio.
PNG frame pertama dan terakhir 1920x1080, 96 sample.
Render 4K final belum dilakukan.

## Pemeriksaan
| Uji | Hasil |
|---|---|
| Tabrakan antar ribbon (300 frame) | 0 |
| Jarak minimum bola-ribbon / bola-bola | 1.368 / 1.504 |
| Margin minimum bola ke tepi frame | 1.8% |
| Frame 301 dibanding frame 1 (geometri) | selisih 0.000001 |
| Beda piksel 300>1 | 1.174 |
| Beda piksel 1>2 / 299>300 | 1.164 / 1.219 |
| Lonjakan beda piksel terbesar antar frame | 0.088 |

Uji loop dilakukan pada geometri dan frame hasil render. Pemutaran berulang
secara visual belum ditonton.

## Masalah terbuka
1. Laporan "masih patah" setelah perbaikan garis emas: bagian tepatnya belum
   dipastikan. Kandidat: pinch puntiran ribbon sekunder, lipatan ribbon utama
   dekat bola besar, atau pembiasan di dalam bola besar.
2. Garis emas terputus di dalam bola besar karena pembiasan kaca.
3. Pantulan lantai lembut dan belum ada garis cahaya emas di horizon.
