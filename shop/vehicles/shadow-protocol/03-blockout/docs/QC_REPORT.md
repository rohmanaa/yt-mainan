# QC Report — Stage 03
| Cek | Hasil |
|---|---|
| Non-manifold edge | 0 |
| Normal terbalik | 0 |
| Komponen mengambang (toleransi 1.5 cm) | 0 |
| Asimetri pasangan L/R (bounding box) | 0 |
| Tabrakan putaran rotor (tiap 3°) / fan (tiap 2°) | 0 / 0 |
| Persilangan mesh | 146 pasang (daftar di qc.json), ditinjau sebagai sambungan/dudukan |
| Tumpang siluet dengan Stage 2 (IoU) | samping 93.1%, depan 85.7% |

Siluet dibandingkan dengan render garis Stage 2; tebal garis ikut mengurangi angka, terutama pada bilah tipis di tampak depan.
Kecocokan dengan mockup dinilai secara visual dan perlu persetujuan Anda.

## Diperbaiki dari Stage 2
- Engine housing mulai di belakang kaca (y 3.97), tidak lagi memotong canopy.
- Gear utama dipasang ke sponson; panel armor ditata ulang agar tidak menembus strut, intake, dan sponson.

## Catatan
- Pivot tail fan memakai sumbu X (poros fan menyamping). Sheet menulis Z.
- Origin fuselage di pusat geometri, bukan (0,0,0).
- Triangle di bawah target sheet 50–80 ribu; geometri tidak digandakan hanya untuk mengejar angka.
- Lampu, fastener, seam, louver, pitch link sengaja tidak dibuat (tahap detail).
- Intake samping dan intake/exhaust engine berupa ceruk, bukan saluran tembus.
- Belum ada UV.

## Pemetaan ID sheet
SP-01 Fuselage, SP-02 Cockpit, SP-03 Nose, SP-04 Rotor, SP-05 Tail boom, SP-06 Engine & Tail fan (sheet memakai SP-06 dua kali), SP-07 Landing gear.
