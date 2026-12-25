# Struktur Collection dan Hierarki Objek

## Collections
```
Scene Collection (0 objek)
  CF_Character (1 objek)
    CF_Body (11 objek)
    CF_Head (16 objek)
    CF_Face (13 objek)
    CF_Ears (4 objek)
    CF_Horns (2 objek)
    CF_Legs (4 objek)
    CF_Paws (16 objek)
    CF_Tail (11 objek)
    CF_Accessories (7 objek)
  CF_Cameras (5 objek)
  CF_Lights (4 objek)
  CF_Studio (1 objek)
  CF_Exploration (255 objek)
```

## Object hierarchy
```
CF_ROOT
  CF_GEO_Torso
    CF_GEO_Body_HipMark.L
    CF_GEO_Body_HipMark.R
    CF_GEO_Leg_Front.L
      CF_GEO_Acc_Anklet_Front.L
      CF_GEO_Paw_Front.L
        CF_GEO_Paw_Front_Toe1.L
        CF_GEO_Paw_Front_Toe2.L
        CF_GEO_Paw_Front_Toe3.L
    CF_GEO_Leg_Front.R
      CF_GEO_Acc_Anklet_Front.R
      CF_GEO_Paw_Front.R
        CF_GEO_Paw_Front_Toe1.R
        CF_GEO_Paw_Front_Toe2.R
        CF_GEO_Paw_Front_Toe3.R
    CF_GEO_Leg_Hind.L
      CF_GEO_Acc_Anklet_Hind.L
      CF_GEO_Paw_Hind.L
        CF_GEO_Paw_Hind_Toe1.L
        CF_GEO_Paw_Hind_Toe2.L
        CF_GEO_Paw_Hind_Toe3.L
    CF_GEO_Leg_Hind.R
      CF_GEO_Acc_Anklet_Hind.R
      CF_GEO_Paw_Hind.R
        CF_GEO_Paw_Hind_Toe1.R
        CF_GEO_Paw_Hind_Toe2.R
        CF_GEO_Paw_Hind_Toe3.R
    CF_GEO_Neck
      CF_GEO_Acc_NeckStrap
        CF_GEO_Acc_Gem
        CF_GEO_Acc_GemFrame
      CF_GEO_Fur_Chest1
      CF_GEO_Fur_Chest2
      CF_GEO_Fur_Chest3
      CF_GEO_Fur_Chest4
      CF_GEO_Fur_Chest5
      CF_GEO_Fur_Chest6
      CF_GEO_Fur_Chest7
      CF_GEO_Head_Main
        CF_GEO_Ear_Inner.L
        CF_GEO_Ear_Inner.R
        CF_GEO_Ear_Outer.L
        CF_GEO_Ear_Outer.R
        CF_GEO_Face_EyeWhite.L
        CF_GEO_Face_EyeWhite.R
        CF_GEO_Face_Eyelid.L
        CF_GEO_Face_Eyelid.R
        CF_GEO_Face_ForeheadInlay
        CF_GEO_Face_Glint.L
        CF_GEO_Face_Glint.R
        CF_GEO_Face_Iris.L
        CF_GEO_Face_Iris.R
        CF_GEO_Face_Mouth
        CF_GEO_Face_Nose
        CF_GEO_Face_Pupil.L
        CF_GEO_Face_Pupil.R
        CF_GEO_Fur_Cheek1.L
        CF_GEO_Fur_Cheek1.R
        CF_GEO_Fur_Cheek2.L
        CF_GEO_Fur_Cheek2.R
        CF_GEO_Fur_Cheek3.L
        CF_GEO_Fur_Cheek3.R
        CF_GEO_Fur_HeadBack1
        CF_GEO_Fur_HeadBack2
        CF_GEO_Fur_HeadBack3
        CF_GEO_Fur_HeadBack4
        CF_GEO_Fur_HeadBack5
        CF_GEO_Fur_HeadBack6
        CF_GEO_Fur_HeadBack7
        CF_GEO_Head_Jaw
        CF_GEO_Head_Muzzle
        CF_GEO_Horn.L
        CF_GEO_Horn.R
    CF_GEO_Tail_FurRoot
      CF_GEO_Tail_CrystalFront
      CF_GEO_Tail_CrystalMain
      CF_GEO_Tail_CrystalRear
      CF_GEO_Tail_CrystalSideL
      CF_GEO_Tail_CrystalSideR
      CF_GEO_Tail_Tuft1
      CF_GEO_Tail_Tuft2
      CF_GEO_Tail_Tuft3
      CF_GEO_Tail_Tuft4
      CF_GEO_Tail_Tuft5
```

## Penamaan
`CF_<TIPE>_<Bagian>[.L|.R]`: GEO (mesh), MAT, CAM, LGT, STUDIO, EXP (eksplorasi). `.L` = sisi kiri karakter (+X). Karakter menghadap -Y, Z ke atas.
