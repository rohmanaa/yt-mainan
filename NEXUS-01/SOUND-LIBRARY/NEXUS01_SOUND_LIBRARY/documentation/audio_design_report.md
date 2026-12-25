# NEXUS-01 Sound Design

## Hasil
59 WAV 48 kHz / 24-bit, semuanya sintesis prosedural (source_audio/synth_nexus01.py). Tidak ada rekaman,
pustaka pihak ketiga, atau audio AI generatif.

## Identitas
- Energy core: dengung 55 Hz dengan kelima, dan motif D-A-E (naik saat aktif/selesai, turun saat mati).
- Robot: servo bergigi, hidrolik, logam modal, sub pada benturan.
- Hypercar: inti rendah halus + dengung motor listrik + turbo; sengaja bukan nada tinggi F1/motor.

## Sinkronisasi
Waktu diambil dari gerak lokal tiap komponen di clip NEXUS_Car_To_Robot dan NEXUS_Robot_To_Car
(468 frame, 24 fps). Gerakan yang mulai berdekatan (<= 6 frame) digabung per kategori.
Marker: unreal/audio_events/transformation_events.json.

## QC
- Diperiksa otomatis: semua file terbuka, 48 kHz PCM_24, tanpa clipping.
- Track transformasi sekitar -15 LUFS, puncak di bawah -0,9 dBFS.
- BELUM diperiksa dengan telinga. Kesan "premium" mesin dan kebersihan bunyi perlu Anda nilai.

## Sumber yang dievaluasi (tidak diunduh; cek ulang lisensi saat mengunduh)
- Sonniss GameAudioGDC: bebas royalti dan boleh komersial; lisensi punya versi (2.0 berlaku 27 Agu 2026),
  yang mengikat adalah versi pada hari unduh. https://sonniss.com/gdc-bundle-license/
  Kandidat terbaik untuk menambah lapisan rekaman asli.
- Pixabay: boleh komersial tanpa atribusi, dengan larangan tertentu (mis. dipakai ulang sebagai file mentah).
  https://pixabay.com/service/terms/
- Freesound, OpenGameArt: lisensi berbeda per aset; belum diperiksa per file. Pilih CC0, hindari NC.
- ProductionCrate, FFmpeg, Audacity, JUCE: belum diteliti; FFmpeg hanya dipakai sebagai alat.
