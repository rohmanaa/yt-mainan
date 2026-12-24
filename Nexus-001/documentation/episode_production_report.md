# Laporan Produksi Tahap 10: PROJECT GENESIS

**Status: pra-produksi dan audio lengkap; integrasi Unreal Engine 5 BELUM terbukti. Tahap 10 belum selesai penuh.**

## Selesai
- Cerita, screenplay, scene breakdown: 8 scene, 100 shot, 15:00.
- Storyboard: 100 frame, manifest JSON, shot list CSV.
- Suara: 104 file WAV terpisah (Kokoro-82M v1.0, TTS sumber terbuka), metadata di data/dialogue_manifest.json.
- Musik per scene dan SFX/ambience: disintesis dengan kode (tanpa sampel atau lagu pihak ketiga).
- Stem A1-A5 dan master mix; subtitle ID dan EN (SRT, VTT).
- Preview: 4 klip bergerak (gerak 5 fps, output 24 fps) dan full animatic 15 menit.

## Belum / belum diuji
- Unreal Engine tidak tersedia. Skrip build_episode.py hanya diuji dengan modul tiruan (cek sintaks dan alur Python), bukan API Unreal sebenarnya.
- Tidak ada .umap/.uasset, VFX Niagara, atau render UE5.
- Timeline FCPXML hanya dicek sebagai XML yang valid, belum diimpor ke DaVinci Resolve.
- Sinkronisasi audio-visual diatur dari data waktu yang sama; belum ditinjau dengan telinga dan mata manusia.

## Keputusan yang diambil
- Dialog Bahasa Inggris, subtitle Indonesia: model suara Indonesia yang diperoleh bersuara perempuan dan kartu modelnya tidak cocok.
- Karakter manusia hanya suara; tidak ada model manusia baru.
- NEXUS mulai sebagai robot, menjadi hypercar (scene 6), lalu kembali menjadi robot (scene 7).

## Preview
Dirender dengan Blender Cycles dari GLB Tahap 9. Pencahayaan mendekati manifest, tidak identik dengan Tahap 9.

## Pihak ketiga
Kokoro-82M (Apache 2.0, periksa lisensi sebelum monetisasi), kokoro-onnx (MIT).
