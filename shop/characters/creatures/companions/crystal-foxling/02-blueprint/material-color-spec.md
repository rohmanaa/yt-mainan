# Material dan Warna (draft)

Albedo di bawah adalah usulan untuk tekstur (tanpa bayangan render). Sampel piksel mockup ada di `../01-concept/palette.json`.

| Material | Komponen | Albedo | Roughness | Metallic | Emissive |
|---|---|---|---|---|---|
| fur_white | wajah, badan, kaki, jumbai | #F2EEF2 | 0.80 | 0 | - |
| marking_blue | dahi, pelana, pinggul | #416CD6 | 0.75 | 0 | - |
| ear_back_blue | punggung telinga | #2450B0 | 0.75 | 0 | - |
| ear_inner | telinga dalam | #E4A082 | 0.70 | 0 | - |
| crystal | tanduk, ekor | gradasi #0B5BDD → #C2F3FE | 0.15 | 0 | #169DFB, kekuatan 0.6 |
| gold | kalung, gelang, inlay | #E0A52E | 0.30 | 1 | - |
| gem | permata kalung | #3FD6FF | 0.08 | 0 | #3FD6FF, 0.8 |
| eye | iris / pupil / sklera | #109BF0 / #0A1A5A / #F4F6FA | 0.05 | 0 | - |
| nose_toe | hidung, jari | #363E93 | 0.45 | 0 | - |

Game-ready: kristal dibuat opaque dengan gradasi + emissive (tanpa transmission) agar ringan. PBR 2048×2048: base color, normal, roughness, metallic, AO, emissive.
