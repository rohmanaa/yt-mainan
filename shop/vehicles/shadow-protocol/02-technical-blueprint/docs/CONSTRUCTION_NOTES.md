# Construction & Connection Plan

## Batas mesh dan sambungan
- Badan: Fuselage_Body (utama, lower, transisi belakang jadi satu mesh) + Nose_Assembly, sambungan di y≈0.85.
- Kokpit: Windshield (y 1.05–2.0) dan Side_Glass (y 2.0–3.9), dipisah di frame A.
- Armor: shell terpisah ±4.5–7 cm di atas badan; batas panel = tepi shell + Armor_Seam. Gap antarpanel target Stage 4: 1–2 cm.

## Mounting point dan joint (m)
| Joint | Posisi | Parent |
|---|---|---|
| Rotor mast → fairing/engine | 0, 4.0, 2.9 | PIVOT_Main_Rotor (putar Z); Rotor_Fairing diam di PIVOT_Body |
| Blade root (grip) | r 0.36–1.05, z 3.22 | rotor |
| Tail boom → fuselage | y 7.9–8.5 (overlap) | PIVOT_Tail |
| Fan hub → 3 stator → duct | 0, 11.9, 1.95 | PIVOT_Tail_Fan (putar X) |
| Nose gear | 0, 2.02, 0.82 | PIVOT_Gear_Nose |
| Main gear strut + brace | ±0.95, 5.55, 1.30 | PIVOT_Gear_Main_L/R |

Gear belum dirancang retraktabel; origin roda ada di pusat masing-masing roda.

## Perubahan dari Stage 1 (bukan desain)
- Ujung bilah fan diperpendek (r 0.674 → 0.645) karena menembus duct.
- Canopy dipecah menjadi windshield dan side glass.
- Collection, parent, origin, ID diperbarui.

## Cek otomatis
Komponen terpisah: 0. Tabrakan saat rotor diputar (tiap 5°): 0. Fan (tiap 3°): 0.
Batas: hanya persilangan antar-assembly yang dicek, bukan di dalam satu assembly.

## Persilangan antar-assembly
| A | B | Penilaian |
|---|---|---|
| Fuselage_Body | Windshield_L | disengaja (sambungan/dudukan) |
| Fuselage_Body | Canopy_Frame_Lower_L | disengaja (sambungan/dudukan) |
| Fuselage_Body | Canopy_Frame_Rear_L | disengaja (sambungan/dudukan) |
| Fuselage_Body | Windshield_R | disengaja (sambungan/dudukan) |
| Fuselage_Body | Canopy_Frame_Lower_R | disengaja (sambungan/dudukan) |
| Fuselage_Body | Canopy_Frame_Rear_R | disengaja (sambungan/dudukan) |
| Fuselage_Body | Side_Glass_L | disengaja (sambungan/dudukan) |
| Fuselage_Body | Side_Glass_R | disengaja (sambungan/dudukan) |
| Fuselage_Body | Tail_Boom | disengaja (sambungan/dudukan) |
| Fuselage_Body | Nose_Strut_Upper | disengaja (sambungan/dudukan) |
| Fuselage_Body | Main_Strut_Upper_L | disengaja (sambungan/dudukan) |
| Fuselage_Body | Main_Drag_Brace_L | disengaja (sambungan/dudukan) |
| Fuselage_Body | Main_Strut_Upper_R | disengaja (sambungan/dudukan) |
| Fuselage_Body | Main_Drag_Brace_R | disengaja (sambungan/dudukan) |
| Canopy_Frame_Rear_L | Engine_Housing | PERLU DIPERBAIKI (Stage 3): engine housing memotong tepi belakang kaca |
| Canopy_Frame_Rear_R | Engine_Housing | PERLU DIPERBAIKI (Stage 3): engine housing memotong tepi belakang kaca |
| Canopy_Frame_Center | Engine_Housing | PERLU DIPERBAIKI (Stage 3): engine housing memotong tepi belakang kaca |
| Side_Glass_L | Engine_Housing | PERLU DIPERBAIKI (Stage 3): engine housing memotong tepi belakang kaca |
| Side_Glass_R | Engine_Housing | PERLU DIPERBAIKI (Stage 3): engine housing memotong tepi belakang kaca |
| Armor_Side_Mid_L | Main_Strut_Upper_L | PERLU DIPERBAIKI (Stage 4): buat potongan wheel well |
| Armor_Keel_Carbon_L | Nose_Strut_Upper | PERLU DIPERBAIKI (Stage 4): buat potongan wheel well |
| Armor_Lower_Aft_L | Main_Strut_Upper_L | PERLU DIPERBAIKI (Stage 4): buat potongan wheel well |
| Armor_Lower_Aft_L | Main_Drag_Brace_L | PERLU DIPERBAIKI (Stage 4): buat potongan wheel well |
| Armor_Side_Mid_R | Main_Strut_Upper_R | PERLU DIPERBAIKI (Stage 4): buat potongan wheel well |
| Armor_Keel_Carbon_R | Nose_Strut_Upper | PERLU DIPERBAIKI (Stage 4): buat potongan wheel well |
| Armor_Lower_Aft_R | Main_Strut_Upper_R | PERLU DIPERBAIKI (Stage 4): buat potongan wheel well |
| Armor_Lower_Aft_R | Main_Drag_Brace_R | PERLU DIPERBAIKI (Stage 4): buat potongan wheel well |
| Rotor_Fairing | Rotor_Mast | disengaja (sambungan/dudukan) |
| Fan_Duct | Fan_Stator_1 | disengaja (sambungan/dudukan) |
| Fan_Duct | Fan_Stator_2 | disengaja (sambungan/dudukan) |
| Fan_Duct | Fan_Stator_3 | disengaja (sambungan/dudukan) |
| Main_Strut_Upper_L | Gear_Sponson_L | disengaja (sambungan/dudukan) |
| Main_Strut_Upper_L | Armor_Seam_B_L | PERLU DIPERBAIKI (Stage 4): geser seam |
| Main_Strut_Upper_R | Gear_Sponson_R | disengaja (sambungan/dudukan) |
| Main_Strut_Upper_R | Armor_Seam_B_R | PERLU DIPERBAIKI (Stage 4): geser seam |
