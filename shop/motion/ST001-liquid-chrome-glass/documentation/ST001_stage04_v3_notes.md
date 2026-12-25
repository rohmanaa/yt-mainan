# ST001 · Stage 04 v3 · Koreksi ribbon dan kaca

**Status QC: BELUM LOLOS, menunggu persetujuan visual. Stage 05 terkunci.**

## Menjalankan (dari folder ST001, Python 3.11 + bpy 4.5)
    python scripts/ST001_stage04_v3_build.py -- --still NAMA.png --frame 1 --samples 64
    python scripts/ST001_stage04_v3_check.py
Sumber: blender/ST001_stage04_v2.blend (hanya dibaca). Hasil: blender/ST001_stage04_v3.blend.

## Perubahan
- Penampang ribbon lebih tebal, membulat, dan halus.
- Emas melebur sebagai pantulan hangat di chrome; aksen emas terpisah tinggal dua, rail chrome dihapus.
- Bola kaca: tengah gelap, tepi tajam, pantulan softbox (shader art-directed, tidak akurat fisik).
- Lantai lebih gelap, kilau dikurangi; kontras dinaikkan, bloom diperketat.

## Pemeriksaan (300 frame)
- Tabrakan antar ribbon dan aksen emas: 0 (filamen dalam bola tidak ikut diuji; tabrakan diri tidak diuji).
- Jarak minimum bola-ribbon 1.002; kamera statis; loop mulus (langkah 300->1 = 0.0044).

## Sisa perbedaan dari Master
- Pantulan ribbon di lantai masih kabur.
- Ribbon belum setebal dan sepadat Master; urutan over-under belum didokumentasikan per titik silang.
- Sabit bawah bola kecil masih terlalu terang; highlight bola besar kurang tegas.

Animasi 480p dan 4K belum dirender.
