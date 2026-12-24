# Revision Backlog, Tahap 10

## Wajib
1. Jalankan build_episode.py di UE 5.4+, perbaiki galat API (audio track, import_scene, offset level, play_rate).
2. Bangun VFX Niagara dan tambahkan ke sequence.
3. Impor FCPXML ke Resolve dan periksa relink.
4. Dengarkan seluruh episode: pelafalan, emosi, keseimbangan mix.

## Visual
- Environment tidak punya animasi (pintu, lengan ekstraksi, gerbang hanya terdengar lewat audio).
- Tidak ada model lengan ekstraksi aktif, retakan jalan, atau drone; momen itu disampaikan lewat cahaya, suara, dialog.
- Frame storyboard statis; animatic memakai zoom halus, bukan animasi karakter.
- Jendela gedung kota tidak menyala.
- Beberapa sudut mirip berulang di lab (robot medium/close); variasikan di UE.
- Sudut over-the-shoulder tertutup komponen punggung robot.

## Audio
- Musik dan SFX sintetis; ganti dengan komposisi/rekaman berlisensi bila ingin kualitas rilis.
- TTS tidak punya kontrol emosi sejati; emosi hanya lewat kecepatan dan efek.
- Loudness terukur sekitar -15 LUFS (target YouTube -14).
