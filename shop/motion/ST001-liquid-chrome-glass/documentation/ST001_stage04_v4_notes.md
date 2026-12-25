# ST001 · Stage 04 v4 · Cahaya lebih terarah

**Status QC: BELUM LOLOS, menunggu persetujuan visual. Stage 05 terkunci.**

## Menjalankan (dari folder ST001, Python 3.11 + bpy 4.5)
    python scripts/ST001_stage04_v4_build.py -- --still NAMA.png --frame 1 --samples 64
    python scripts/ST001_stage04_v4_check.py
Sumber: blender/ST001_stage04_v2.blend (hanya dibaca). Hasil: blender/ST001_stage04_v4.blend.

## Perubahan dari v3
- Bola kaca: tengah lebih gelap, softbox bertepi tegas, sabit putih bola kecil diredam.
- Ribbon: lebih tebal, penampang membulat dengan alur; kawat emas terpisah dihapus.
- Emas: hanya sebagai pantulan hangat di chrome dan filamen di bola besar.
- Lantai: lebih memantulkan objek; garis kilau buatan dihapus.
- Kontras dan bloom diperketat.

## Pemeriksaan (300 frame)
Tabrakan antar ribbon: 0. Jarak minimum bola-ribbon: 0.948. Kamera statis. Loop mulus.
Filamen dalam bola dan tabrakan diri tidak diuji.

## Sisa perbedaan dari Master
- Ribbon belum menyatu seperti cairan tebal; pantulannya masih berbintik/bergelombang.
- Pendar emas dan kilau lantai lebih lemah; latar atas belum selembut Master.
- Pantulan bola besar masih kurang jernih dan berlapis.

Animasi 480p dan 4K belum dirender.
