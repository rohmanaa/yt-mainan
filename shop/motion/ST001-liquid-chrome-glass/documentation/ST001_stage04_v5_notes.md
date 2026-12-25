# ST001 · Stage 04 v5 · Komposisi disederhanakan

**Status QC: BELUM LOLOS, menunggu persetujuan. Stage 05 terkunci.**

## Menjalankan (dari folder ST001, Python 3.11 + bpy 4.5)
    python scripts/ST001_stage04_v5_build.py -- --still NAMA.png --frame 1 --samples 64
    python scripts/ST001_stage04_v5_check.py

## Perubahan dari v4
- Jalur ribbon ditata ulang mengikuti Master; persilangan dan garis tipis dikurangi.
- Bola utama diperkecil sekitar 4% (radius 229 -> 220 px Master), posisi tetap.
- Ribbon tidak lagi dibiaskan di dalam bola (pilihan art direction, tidak akurat fisik).
- Gelombang penampang dan pita emas diperhalus; filamen bola diperlebar; exposure diturunkan.

## Pemeriksaan (300 frame)
Tabrakan antar ribbon: 0. Jarak minimum bola-ribbon: 0.945. Kamera statis. Loop mulus.
Filamen dalam bola dan tabrakan diri tidak diuji.

## Sisa perbedaan dari Master
- Kaca bola utama lebih polos; lapisan pantulan dan cahaya bawah belum sekaya Master.
- Lantai: pantulan lebih lembut, kilau horizontal emas belum ada.
- Pendar emas pada ribbon lebih lemah; latar atas belum selembut Master.
