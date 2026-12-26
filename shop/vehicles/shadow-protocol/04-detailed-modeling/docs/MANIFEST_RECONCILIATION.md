# Manifest Reconciliation — Stage 2 → Stage 4 revisi
Manifest Stage 2 tidak diubah. Tidak ada objek yang di-rename. Pencocokan berdasarkan nama, fungsi dan posisi; perlu tinjauan Anda untuk baris partial.

| Status | Baris |
|---|---|
| exact | 71 |
| partial | 47 |
| merged | 26 |
| split | 2 |
| missing | 23 |
| new | 175 |

| ID | Stage 2 | Objek sekarang | Fungsi | Collection | Status | Nama final disarankan |
|---|---|---|---|---|---|---|
| SP-001 | Fuselage_Body | Fuselage_Main<br>Lower_Fuselage | hull shell | 01_Fuselage | split | Fuselage_Main<br>Lower_Fuselage |
| SP-002 | Nose_Assembly | Nose_Assembly | nose shell | 01_Fuselage | exact | Nose_Assembly |
| SP-003 | Canopy_Frame_A_L | Frame_A_L | canopy frame | 02_Cockpit | partial | Frame_A_L |
| SP-004 | Canopy_Frame_A_R | Frame_A_R | canopy frame | 02_Cockpit | partial | Frame_A_R |
| SP-005 | Canopy_Frame_B_L | Frame_B_L | canopy frame | 02_Cockpit | partial | Frame_B_L |
| SP-006 | Canopy_Frame_B_R | Frame_B_R | canopy frame | 02_Cockpit | partial | Frame_B_R |
| SP-007 | Canopy_Frame_Center | Frame_Center | canopy frame | 02_Cockpit | partial | Frame_Center |
| SP-008 | Canopy_Frame_Lower_L | Frame_Lower_L | canopy frame | 02_Cockpit | partial | Frame_Lower_L |
| SP-009 | Canopy_Frame_Lower_R | Frame_Lower_R | canopy frame | 02_Cockpit | partial | Frame_Lower_R |
| SP-010 | Canopy_Frame_Rear_L | Frame_Rear_L | canopy frame | 02_Cockpit | partial | Frame_Rear_L |
| SP-011 | Canopy_Frame_Rear_R | Frame_Rear_R | canopy frame | 02_Cockpit | partial | Frame_Rear_R |
| SP-012 | Side_Glass_L | Side_Glass_L | glazing | 02_Cockpit | exact | Side_Glass_L |
| SP-013 | Side_Glass_R | Side_Glass_R | glazing | 02_Cockpit | exact | Side_Glass_R |
| SP-014 | Windshield_L | Windshield_L | glazing | 02_Cockpit | exact | Windshield_L |
| SP-015 | Windshield_R | Windshield_R | glazing | 02_Cockpit | exact | Windshield_R |
| SP-016 | Armor_Aft_Shoulder_L | Armor_Aft_Shoulder_L | armor panel | 03_Armor_Panels | exact | Armor_Aft_Shoulder_L |
| SP-017 | Armor_Aft_Shoulder_R | Armor_Aft_Shoulder_R | armor panel | 03_Armor_Panels | exact | Armor_Aft_Shoulder_R |
| SP-018 | Armor_Belly_Skirt_L | Armor_Belly_Skirt_L | armor panel | 03_Armor_Panels | exact | Armor_Belly_Skirt_L |
| SP-019 | Armor_Belly_Skirt_R | Armor_Belly_Skirt_R | armor panel | 03_Armor_Panels | exact | Armor_Belly_Skirt_R |
| SP-020 | Armor_Door_Upper_L | Armor_Door_Upper_L | armor panel | 03_Armor_Panels | exact | Armor_Door_Upper_L |
| SP-021 | Armor_Door_Upper_R | Armor_Door_Upper_R | armor panel | 03_Armor_Panels | exact | Armor_Door_Upper_R |
| SP-022 | Armor_Keel_Carbon_L | Armor_Keel_L | armor panel | 03_Armor_Panels | partial | Armor_Keel_L |
| SP-023 | Armor_Keel_Carbon_R | Armor_Keel_R | armor panel | 03_Armor_Panels | partial | Armor_Keel_R |
| SP-024 | Armor_Lower_Aft_L | Armor_Lower_Aft_L | armor panel | 03_Armor_Panels | exact | Armor_Lower_Aft_L |
| SP-025 | Armor_Lower_Aft_R | Armor_Lower_Aft_R | armor panel | 03_Armor_Panels | exact | Armor_Lower_Aft_R |
| SP-026 | Armor_Nose_Cheek_L | Armor_Nose_Cheek_L | armor panel | 03_Armor_Panels | exact | Armor_Nose_Cheek_L |
| SP-027 | Armor_Nose_Cheek_R | Armor_Nose_Cheek_R | armor panel | 03_Armor_Panels | exact | Armor_Nose_Cheek_R |
| SP-028 | Armor_Side_Mid_L | Armor_Side_Mid_L | armor panel | 03_Armor_Panels | exact | Armor_Side_Mid_L |
| SP-029 | Armor_Side_Mid_R | Armor_Side_Mid_R | armor panel | 03_Armor_Panels | exact | Armor_Side_Mid_R |
| SP-030 | Blade_Grip_1 | Blade_Grip_01 | blade grip | 04_Main_Rotor | exact | Blade_Grip_01 |
| SP-031 | Blade_Grip_2 | Blade_Grip_02 | blade grip | 04_Main_Rotor | exact | Blade_Grip_02 |
| SP-032 | Blade_Grip_3 | Blade_Grip_03 | blade grip | 04_Main_Rotor | exact | Blade_Grip_03 |
| SP-033 | Blade_Grip_4 | Blade_Grip_04 | blade grip | 04_Main_Rotor | exact | Blade_Grip_04 |
| SP-034 | Rotor_Blade_1 | Rotor_Blade_01 | main rotor | 04_Main_Rotor | merged | Rotor_Blade_01 |
| SP-035 | Rotor_Blade_1_Tip | Rotor_Blade_01 | main rotor | 04_Main_Rotor | merged | Rotor_Blade_01 |
| SP-036 | Rotor_Blade_2 | Rotor_Blade_02 | main rotor | 04_Main_Rotor | merged | Rotor_Blade_02 |
| SP-037 | Rotor_Blade_2_Tip | Rotor_Blade_02 | main rotor | 04_Main_Rotor | merged | Rotor_Blade_02 |
| SP-038 | Rotor_Blade_3 | Rotor_Blade_03 | main rotor | 04_Main_Rotor | merged | Rotor_Blade_03 |
| SP-039 | Rotor_Blade_3_Tip | Rotor_Blade_03 | main rotor | 04_Main_Rotor | merged | Rotor_Blade_03 |
| SP-040 | Rotor_Blade_4 | Rotor_Blade_04 | main rotor | 04_Main_Rotor | merged | Rotor_Blade_04 |
| SP-041 | Rotor_Blade_4_Tip | Rotor_Blade_04 | main rotor | 04_Main_Rotor | merged | Rotor_Blade_04 |
| SP-042 | Rotor_Fairing | Rotor_Fairing | main rotor | 04_Main_Rotor | exact | Rotor_Fairing |
| SP-043 | Rotor_Hub | Rotor_Hub | main rotor | 04_Main_Rotor | exact | Rotor_Hub |
| SP-044 | Rotor_Hub_Cap | Hub_Cover | rotor hub | 04_Main_Rotor | partial | Hub_Cover |
| SP-045 | Rotor_Hub_Dome |  |  | 04_Main_Rotor | missing | Rotor_Hub_Dome (not modelled) |
| SP-046 | Rotor_Mast | Rotor_Mast | main rotor | 04_Main_Rotor | exact | Rotor_Mast |
| SP-047 | Fan_Duct | Fan_Duct | ducted tail fan | 05_Tail_Assembly | exact | Fan_Duct |
| SP-048 | Fan_Duct_Trim_L | Duct_Lip_L | fan duct trim | 05_Tail_Assembly | partial | Duct_Lip_L |
| SP-049 | Fan_Duct_Trim_R | Duct_Lip_R | fan duct trim | 05_Tail_Assembly | partial | Duct_Lip_R |
| SP-050 | Stabilizer_Endplate_L | Stabilizer_Endplate_L | stabilizer | 05_Tail_Assembly | exact | Stabilizer_Endplate_L |
| SP-051 | Stabilizer_Endplate_R | Stabilizer_Endplate_R | stabilizer | 05_Tail_Assembly | exact | Stabilizer_Endplate_R |
| SP-052 | Stabilizer_L | Stabilizer_L | stabilizer | 05_Tail_Assembly | exact | Stabilizer_L |
| SP-053 | Stabilizer_R | Stabilizer_R | stabilizer | 05_Tail_Assembly | exact | Stabilizer_R |
| SP-054 | Tail_Boom | Tail_Boom | tail structure | 05_Tail_Assembly | exact | Tail_Boom |
| SP-055 | Tail_Boom_Fairing | Tail_Boom_Fairing | tail structure | 05_Tail_Assembly | exact | Tail_Boom_Fairing |
| SP-056 | Tail_Fin | Tail_Fin | tail structure | 05_Tail_Assembly | exact | Tail_Fin |
| SP-057 | Tail_Fin_Leading_Armor |  |  | 05_Tail_Assembly | missing | Tail_Fin_Leading_Armor (not modelled) |
| SP-058 | Tail_Ventral_Skeg | Tail_Ventral_Skeg | tail structure | 05_Tail_Assembly | exact | Tail_Ventral_Skeg |
| SP-059 | Fan_Blade_01 | Fan_Blade_01 | ducted tail fan | 06_Tail_Fan | exact | Fan_Blade_01 |
| SP-060 | Fan_Blade_02 | Fan_Blade_02 | ducted tail fan | 06_Tail_Fan | exact | Fan_Blade_02 |
| SP-061 | Fan_Blade_03 | Fan_Blade_03 | ducted tail fan | 06_Tail_Fan | exact | Fan_Blade_03 |
| SP-062 | Fan_Blade_04 | Fan_Blade_04 | ducted tail fan | 06_Tail_Fan | exact | Fan_Blade_04 |
| SP-063 | Fan_Blade_05 | Fan_Blade_05 | ducted tail fan | 06_Tail_Fan | exact | Fan_Blade_05 |
| SP-064 | Fan_Blade_06 | Fan_Blade_06 | ducted tail fan | 06_Tail_Fan | exact | Fan_Blade_06 |
| SP-065 | Fan_Blade_07 | Fan_Blade_07 | ducted tail fan | 06_Tail_Fan | exact | Fan_Blade_07 |
| SP-066 | Fan_Blade_08 | Fan_Blade_08 | ducted tail fan | 06_Tail_Fan | exact | Fan_Blade_08 |
| SP-067 | Fan_Blade_09 | Fan_Blade_09 | ducted tail fan | 06_Tail_Fan | exact | Fan_Blade_09 |
| SP-068 | Fan_Blade_10 | Fan_Blade_10 | ducted tail fan | 06_Tail_Fan | exact | Fan_Blade_10 |
| SP-069 | Fan_Blade_11 | Fan_Blade_11 | ducted tail fan | 06_Tail_Fan | exact | Fan_Blade_11 |
| SP-070 | Fan_Hub | Fan_Hub | ducted tail fan | 06_Tail_Fan | exact | Fan_Hub |
| SP-071 | Fan_Stator_1 | Fan_Stator_01 | ducted tail fan | 05_Tail_Assembly | exact | Fan_Stator_01 |
| SP-072 | Fan_Stator_2 | Fan_Stator_02 | ducted tail fan | 05_Tail_Assembly | exact | Fan_Stator_02 |
| SP-073 | Fan_Stator_3 | Fan_Stator_03 | ducted tail fan | 05_Tail_Assembly | exact | Fan_Stator_03 |
| SP-074 | Gear_Sponson_L | Gear_Sponson_L | gear sponson | 07_Landing_Gear | exact | Gear_Sponson_L |
| SP-075 | Gear_Sponson_R | Gear_Sponson_R | gear sponson | 07_Landing_Gear | exact | Gear_Sponson_R |
| SP-076 | Main_Axle_L | Main_Axle_L | main landing gear | 07_Landing_Gear | exact | Main_Axle_L |
| SP-077 | Main_Axle_R | Main_Axle_R | main landing gear | 07_Landing_Gear | exact | Main_Axle_R |
| SP-078 | Main_Drag_Brace_L | Main_Drag_Brace_L | main landing gear | 07_Landing_Gear | exact | Main_Drag_Brace_L |
| SP-079 | Main_Drag_Brace_R | Main_Drag_Brace_R | main landing gear | 07_Landing_Gear | exact | Main_Drag_Brace_R |
| SP-080 | Main_Strut_Lower_L | Main_Strut_Lower_L | main landing gear | 07_Landing_Gear | exact | Main_Strut_Lower_L |
| SP-081 | Main_Strut_Lower_R | Main_Strut_Lower_R | main landing gear | 07_Landing_Gear | exact | Main_Strut_Lower_R |
| SP-082 | Main_Strut_Upper_L | Main_Strut_Upper_L | main landing gear | 07_Landing_Gear | exact | Main_Strut_Upper_L |
| SP-083 | Main_Strut_Upper_R | Main_Strut_Upper_R | main landing gear | 07_Landing_Gear | exact | Main_Strut_Upper_R |
| SP-084 | Nose_Axle | Nose_Axle | nose landing gear | 07_Landing_Gear | exact | Nose_Axle |
| SP-085 | Nose_Strut_Lower | Nose_Strut_Lower | nose landing gear | 07_Landing_Gear | exact | Nose_Strut_Lower |
| SP-086 | Nose_Strut_Upper | Nose_Strut_Upper | nose landing gear | 07_Landing_Gear | exact | Nose_Strut_Upper |
| SP-087 | Wheel_Main_L_1_Cap |  |  | 07_Landing_Gear | missing | Wheel_Main_L_1_Cap (not modelled) |
| SP-088 | Wheel_Main_L_1_Rim |  |  | 07_Landing_Gear | missing | Wheel_Main_L_1_Rim (not modelled) |
| SP-089 | Wheel_Main_L_1_Tyre | Wheel_Main_L_Inner | wheel | 07_Landing_Gear | merged | Wheel_Main_L_Inner |
| SP-090 | Wheel_Main_L_2_Cap | Wheel_Main_L_Cap | wheel | 07_Landing_Gear | partial | Wheel_Main_L_Cap |
| SP-091 | Wheel_Main_L_2_Rim | Wheel_Main_L_Rim | wheel | 07_Landing_Gear | partial | Wheel_Main_L_Rim |
| SP-092 | Wheel_Main_L_2_Tyre | Wheel_Main_L_Outer | wheel | 07_Landing_Gear | merged | Wheel_Main_L_Outer |
| SP-093 | Wheel_Main_R_1_Cap |  |  | 07_Landing_Gear | missing | Wheel_Main_R_1_Cap (not modelled) |
| SP-094 | Wheel_Main_R_1_Rim |  |  | 07_Landing_Gear | missing | Wheel_Main_R_1_Rim (not modelled) |
| SP-095 | Wheel_Main_R_1_Tyre | Wheel_Main_R_Inner | wheel | 07_Landing_Gear | merged | Wheel_Main_R_Inner |
| SP-096 | Wheel_Main_R_2_Cap | Wheel_Main_R_Cap | wheel | 07_Landing_Gear | partial | Wheel_Main_R_Cap |
| SP-097 | Wheel_Main_R_2_Rim | Wheel_Main_R_Rim | wheel | 07_Landing_Gear | partial | Wheel_Main_R_Rim |
| SP-098 | Wheel_Main_R_2_Tyre | Wheel_Main_R_Outer | wheel | 07_Landing_Gear | merged | Wheel_Main_R_Outer |
| SP-099 | Wheel_Nose_L_Cap | Wheel_Nose_L_Cap | wheel | 07_Landing_Gear | exact | Wheel_Nose_L_Cap |
| SP-100 | Wheel_Nose_L_Rim | Wheel_Nose_L_Rim | wheel | 07_Landing_Gear | exact | Wheel_Nose_L_Rim |
| SP-101 | Wheel_Nose_L_Tyre | Wheel_Nose_L | wheel | 07_Landing_Gear | merged | Wheel_Nose_L |
| SP-102 | Wheel_Nose_R_Cap | Wheel_Nose_R_Cap | wheel | 07_Landing_Gear | exact | Wheel_Nose_R_Cap |
| SP-103 | Wheel_Nose_R_Rim | Wheel_Nose_R_Rim | wheel | 07_Landing_Gear | exact | Wheel_Nose_R_Rim |
| SP-104 | Wheel_Nose_R_Tyre | Wheel_Nose_R | wheel | 07_Landing_Gear | merged | Wheel_Nose_R |
| SP-105 | Engine_Housing | Engine_Housing | engine housing | 08_Engine_Housing | exact | Engine_Housing |
| SP-106 | Engine_TopCover | Engine_TopCover | engine housing | 08_Engine_Housing | exact | Engine_TopCover |
| SP-107 | Intake_Side_Frame_L | Air_Intake_Side_L | side intake | 08_Engine_Housing | partial | Air_Intake_Side_L |
| SP-108 | Intake_Side_Frame_R | Air_Intake_Side_R | side intake | 08_Engine_Housing | partial | Air_Intake_Side_R |
| SP-109 | Intake_Side_Louver_L_0 |  |  | 09_Air_Intakes | missing | Intake_Side_Louver_L_0 (not modelled) |
| SP-110 | Intake_Side_Louver_L_1 | Intake_Louver_L_1 | ventilation louver | 08_Engine_Housing | partial | Intake_Louver_L_1 |
| SP-111 | Intake_Side_Louver_L_2 | Intake_Louver_L_2 | ventilation louver | 08_Engine_Housing | partial | Intake_Louver_L_2 |
| SP-112 | Intake_Side_Louver_L_3 | Intake_Louver_L_3 | ventilation louver | 08_Engine_Housing | partial | Intake_Louver_L_3 |
| SP-113 | Intake_Side_Louver_R_0 |  |  | 09_Air_Intakes | missing | Intake_Side_Louver_R_0 (not modelled) |
| SP-114 | Intake_Side_Louver_R_1 | Intake_Louver_R_1 | ventilation louver | 08_Engine_Housing | partial | Intake_Louver_R_1 |
| SP-115 | Intake_Side_Louver_R_2 | Intake_Louver_R_2 | ventilation louver | 08_Engine_Housing | partial | Intake_Louver_R_2 |
| SP-116 | Intake_Side_Louver_R_3 | Intake_Louver_R_3 | ventilation louver | 08_Engine_Housing | partial | Intake_Louver_R_3 |
| SP-117 | Intake_Upper_L | Engine_Grille_Mid_Back_L | recessed vent backing | 08_Engine_Housing | partial | Engine_Grille_Mid_Back_L |
| SP-118 | Intake_Upper_Louver_L_0 |  |  | 09_Air_Intakes | missing | Intake_Upper_Louver_L_0 (not modelled) |
| SP-119 | Intake_Upper_Louver_L_1 | Engine_Louver_Mid_L_1 | ventilation louver | 08_Engine_Housing | partial | Engine_Louver_Mid_L_1 |
| SP-120 | Intake_Upper_Louver_L_2 | Engine_Louver_Mid_L_2 | ventilation louver | 08_Engine_Housing | partial | Engine_Louver_Mid_L_2 |
| SP-121 | Intake_Upper_Louver_L_3 | Engine_Louver_Mid_L_3 | ventilation louver | 08_Engine_Housing | partial | Engine_Louver_Mid_L_3 |
| SP-122 | Intake_Upper_Louver_R_0 |  |  | 09_Air_Intakes | missing | Intake_Upper_Louver_R_0 (not modelled) |
| SP-123 | Intake_Upper_Louver_R_1 | Engine_Louver_Mid_R_1 | ventilation louver | 08_Engine_Housing | partial | Engine_Louver_Mid_R_1 |
| SP-124 | Intake_Upper_Louver_R_2 | Engine_Louver_Mid_R_2 | ventilation louver | 08_Engine_Housing | partial | Engine_Louver_Mid_R_2 |
| SP-125 | Intake_Upper_Louver_R_3 | Engine_Louver_Mid_R_3 | ventilation louver | 08_Engine_Housing | partial | Engine_Louver_Mid_R_3 |
| SP-126 | Intake_Upper_R | Engine_Grille_Mid_Back_R | recessed vent backing | 08_Engine_Housing | partial | Engine_Grille_Mid_Back_R |
| SP-127 | Fan_Light_Ring_L | Duct_Cyan_Ring_L | fan duct trim | 05_Tail_Assembly | partial | Duct_Cyan_Ring_L |
| SP-128 | Fan_Light_Ring_R | Duct_Cyan_Ring_R | fan duct trim | 05_Tail_Assembly | partial | Duct_Cyan_Ring_R |
| SP-129 | Light_Belly_Amber_L | Light_Amber_Belly_L | navigation / accent light | 03_Armor_Panels | partial | Light_Amber_Belly_L |
| SP-130 | Light_Belly_Amber_R | Light_Amber_Belly_R | navigation / accent light | 03_Armor_Panels | partial | Light_Amber_Belly_R |
| SP-131 | Light_Chin_Amber_L | Light_Amber_Nose_L | navigation / accent light | 01_Fuselage | partial | Light_Amber_Nose_L |
| SP-132 | Light_Chin_Amber_R | Light_Amber_Nose_R | navigation / accent light | 01_Fuselage | partial | Light_Amber_Nose_R |
| SP-133 | Light_Duct_Amber_L |  |  | 10_Lighting | missing | Light_Duct_Amber_L (not modelled) |
| SP-134 | Light_Duct_Amber_R |  |  | 10_Lighting | missing | Light_Duct_Amber_R (not modelled) |
| SP-135 | Light_Fin_Amber |  |  | 10_Lighting | missing | Light_Fin_Amber (not modelled) |
| SP-136 | Light_Nose_Cyan_L | Light_Cyan_Nose_L | navigation / accent light | 03_Armor_Panels | partial | Light_Cyan_Nose_L |
| SP-137 | Light_Nose_Cyan_R | Light_Cyan_Nose_R | navigation / accent light | 03_Armor_Panels | partial | Light_Cyan_Nose_R |
| SP-138 | Light_Shoulder_Amber_L |  |  | 10_Lighting | missing | Light_Shoulder_Amber_L (not modelled) |
| SP-139 | Light_Shoulder_Amber_R |  |  | 10_Lighting | missing | Light_Shoulder_Amber_R (not modelled) |
| SP-140 | Light_Sponson_L | Light_Amber_Sponson_L | navigation / accent light | 07_Landing_Gear | partial | Light_Amber_Sponson_L |
| SP-141 | Light_Sponson_R | Light_Amber_Sponson_R | navigation / accent light | 07_Landing_Gear | partial | Light_Amber_Sponson_R |
| SP-142 | Rotor_Hub_Light | Hub_Cyan_Ring | rotor hub | 04_Main_Rotor | partial | Hub_Cyan_Ring |
| SP-143 | Armor_Seam_A_L |  |  | 11_Mechanical_Details | missing | Armor_Seam_A_L (not modelled) |
| SP-144 | Armor_Seam_A_R |  |  | 11_Mechanical_Details | missing | Armor_Seam_A_R (not modelled) |
| SP-145 | Armor_Seam_B_L |  |  | 11_Mechanical_Details | missing | Armor_Seam_B_L (not modelled) |
| SP-146 | Armor_Seam_B_R |  |  | 11_Mechanical_Details | missing | Armor_Seam_B_R (not modelled) |
| SP-147 | Fastener_L_0 | Fasteners_Aft_Shoulder_L<br>Fasteners_Belly_Skirt_L<br>Fasteners_Boom_L<br>Fasteners_Nose_Cheek_L<br>Fasteners_Panel_Chin_Aft_L<br>Fasteners_Panel_Chin_Fwd_L<br>Fasteners_Panel_Lower_Mid_L<br>Fasteners_Panel_Tailcone_L<br>Fasteners_Panel_Upper_Aft_L<br>Fasteners_Panel_Upper_Fwd_L<br>Fasteners_Side_Mid_L | grouped fasteners | 03_Armor_Panels<br>05_Tail_Assembly | merged | Fasteners_Aft_Shoulder_L<br>Fasteners_Belly_Skirt_L<br>Fasteners_Boom_L<br>Fasteners_Nose_Cheek_L<br>Fasteners_Panel_Chin_Aft_L<br>Fasteners_Panel_Chin_Fwd_L<br>Fasteners_Panel_Lower_Mid_L<br>Fasteners_Panel_Tailcone_L<br>Fasteners_Panel_Upper_Aft_L<br>Fasteners_Panel_Upper_Fwd_L<br>Fasteners_Side_Mid_L |
| SP-148 | Fastener_L_1 | Fasteners_Aft_Shoulder_L<br>Fasteners_Belly_Skirt_L<br>Fasteners_Boom_L<br>Fasteners_Nose_Cheek_L<br>Fasteners_Panel_Chin_Aft_L<br>Fasteners_Panel_Chin_Fwd_L<br>Fasteners_Panel_Lower_Mid_L<br>Fasteners_Panel_Tailcone_L<br>Fasteners_Panel_Upper_Aft_L<br>Fasteners_Panel_Upper_Fwd_L<br>Fasteners_Side_Mid_L | grouped fasteners | 03_Armor_Panels<br>05_Tail_Assembly | merged | Fasteners_Aft_Shoulder_L<br>Fasteners_Belly_Skirt_L<br>Fasteners_Boom_L<br>Fasteners_Nose_Cheek_L<br>Fasteners_Panel_Chin_Aft_L<br>Fasteners_Panel_Chin_Fwd_L<br>Fasteners_Panel_Lower_Mid_L<br>Fasteners_Panel_Tailcone_L<br>Fasteners_Panel_Upper_Aft_L<br>Fasteners_Panel_Upper_Fwd_L<br>Fasteners_Side_Mid_L |
| SP-149 | Fastener_L_2 | Fasteners_Aft_Shoulder_L<br>Fasteners_Belly_Skirt_L<br>Fasteners_Boom_L<br>Fasteners_Nose_Cheek_L<br>Fasteners_Panel_Chin_Aft_L<br>Fasteners_Panel_Chin_Fwd_L<br>Fasteners_Panel_Lower_Mid_L<br>Fasteners_Panel_Tailcone_L<br>Fasteners_Panel_Upper_Aft_L<br>Fasteners_Panel_Upper_Fwd_L<br>Fasteners_Side_Mid_L | grouped fasteners | 03_Armor_Panels<br>05_Tail_Assembly | merged | Fasteners_Aft_Shoulder_L<br>Fasteners_Belly_Skirt_L<br>Fasteners_Boom_L<br>Fasteners_Nose_Cheek_L<br>Fasteners_Panel_Chin_Aft_L<br>Fasteners_Panel_Chin_Fwd_L<br>Fasteners_Panel_Lower_Mid_L<br>Fasteners_Panel_Tailcone_L<br>Fasteners_Panel_Upper_Aft_L<br>Fasteners_Panel_Upper_Fwd_L<br>Fasteners_Side_Mid_L |
| SP-150 | Fastener_L_3 | Fasteners_Aft_Shoulder_L<br>Fasteners_Belly_Skirt_L<br>Fasteners_Boom_L<br>Fasteners_Nose_Cheek_L<br>Fasteners_Panel_Chin_Aft_L<br>Fasteners_Panel_Chin_Fwd_L<br>Fasteners_Panel_Lower_Mid_L<br>Fasteners_Panel_Tailcone_L<br>Fasteners_Panel_Upper_Aft_L<br>Fasteners_Panel_Upper_Fwd_L<br>Fasteners_Side_Mid_L | grouped fasteners | 03_Armor_Panels<br>05_Tail_Assembly | merged | Fasteners_Aft_Shoulder_L<br>Fasteners_Belly_Skirt_L<br>Fasteners_Boom_L<br>Fasteners_Nose_Cheek_L<br>Fasteners_Panel_Chin_Aft_L<br>Fasteners_Panel_Chin_Fwd_L<br>Fasteners_Panel_Lower_Mid_L<br>Fasteners_Panel_Tailcone_L<br>Fasteners_Panel_Upper_Aft_L<br>Fasteners_Panel_Upper_Fwd_L<br>Fasteners_Side_Mid_L |
| SP-151 | Fastener_L_4 | Fasteners_Aft_Shoulder_L<br>Fasteners_Belly_Skirt_L<br>Fasteners_Boom_L<br>Fasteners_Nose_Cheek_L<br>Fasteners_Panel_Chin_Aft_L<br>Fasteners_Panel_Chin_Fwd_L<br>Fasteners_Panel_Lower_Mid_L<br>Fasteners_Panel_Tailcone_L<br>Fasteners_Panel_Upper_Aft_L<br>Fasteners_Panel_Upper_Fwd_L<br>Fasteners_Side_Mid_L | grouped fasteners | 03_Armor_Panels<br>05_Tail_Assembly | merged | Fasteners_Aft_Shoulder_L<br>Fasteners_Belly_Skirt_L<br>Fasteners_Boom_L<br>Fasteners_Nose_Cheek_L<br>Fasteners_Panel_Chin_Aft_L<br>Fasteners_Panel_Chin_Fwd_L<br>Fasteners_Panel_Lower_Mid_L<br>Fasteners_Panel_Tailcone_L<br>Fasteners_Panel_Upper_Aft_L<br>Fasteners_Panel_Upper_Fwd_L<br>Fasteners_Side_Mid_L |
| SP-152 | Fastener_L_5 | Fasteners_Aft_Shoulder_L<br>Fasteners_Belly_Skirt_L<br>Fasteners_Boom_L<br>Fasteners_Nose_Cheek_L<br>Fasteners_Panel_Chin_Aft_L<br>Fasteners_Panel_Chin_Fwd_L<br>Fasteners_Panel_Lower_Mid_L<br>Fasteners_Panel_Tailcone_L<br>Fasteners_Panel_Upper_Aft_L<br>Fasteners_Panel_Upper_Fwd_L<br>Fasteners_Side_Mid_L | grouped fasteners | 03_Armor_Panels<br>05_Tail_Assembly | merged | Fasteners_Aft_Shoulder_L<br>Fasteners_Belly_Skirt_L<br>Fasteners_Boom_L<br>Fasteners_Nose_Cheek_L<br>Fasteners_Panel_Chin_Aft_L<br>Fasteners_Panel_Chin_Fwd_L<br>Fasteners_Panel_Lower_Mid_L<br>Fasteners_Panel_Tailcone_L<br>Fasteners_Panel_Upper_Aft_L<br>Fasteners_Panel_Upper_Fwd_L<br>Fasteners_Side_Mid_L |
| SP-153 | Fastener_R_0 | Fasteners_Aft_Shoulder_R<br>Fasteners_Belly_Skirt_R<br>Fasteners_Boom_R<br>Fasteners_Nose_Cheek_R<br>Fasteners_Panel_Chin_Aft_R<br>Fasteners_Panel_Chin_Fwd_R<br>Fasteners_Panel_Lower_Mid_R<br>Fasteners_Panel_Tailcone_R<br>Fasteners_Panel_Upper_Aft_R<br>Fasteners_Panel_Upper_Fwd_R<br>Fasteners_Side_Mid_R | grouped fasteners | 03_Armor_Panels<br>05_Tail_Assembly | merged | Fasteners_Aft_Shoulder_R<br>Fasteners_Belly_Skirt_R<br>Fasteners_Boom_R<br>Fasteners_Nose_Cheek_R<br>Fasteners_Panel_Chin_Aft_R<br>Fasteners_Panel_Chin_Fwd_R<br>Fasteners_Panel_Lower_Mid_R<br>Fasteners_Panel_Tailcone_R<br>Fasteners_Panel_Upper_Aft_R<br>Fasteners_Panel_Upper_Fwd_R<br>Fasteners_Side_Mid_R |
| SP-154 | Fastener_R_1 | Fasteners_Aft_Shoulder_R<br>Fasteners_Belly_Skirt_R<br>Fasteners_Boom_R<br>Fasteners_Nose_Cheek_R<br>Fasteners_Panel_Chin_Aft_R<br>Fasteners_Panel_Chin_Fwd_R<br>Fasteners_Panel_Lower_Mid_R<br>Fasteners_Panel_Tailcone_R<br>Fasteners_Panel_Upper_Aft_R<br>Fasteners_Panel_Upper_Fwd_R<br>Fasteners_Side_Mid_R | grouped fasteners | 03_Armor_Panels<br>05_Tail_Assembly | merged | Fasteners_Aft_Shoulder_R<br>Fasteners_Belly_Skirt_R<br>Fasteners_Boom_R<br>Fasteners_Nose_Cheek_R<br>Fasteners_Panel_Chin_Aft_R<br>Fasteners_Panel_Chin_Fwd_R<br>Fasteners_Panel_Lower_Mid_R<br>Fasteners_Panel_Tailcone_R<br>Fasteners_Panel_Upper_Aft_R<br>Fasteners_Panel_Upper_Fwd_R<br>Fasteners_Side_Mid_R |
| SP-155 | Fastener_R_2 | Fasteners_Aft_Shoulder_R<br>Fasteners_Belly_Skirt_R<br>Fasteners_Boom_R<br>Fasteners_Nose_Cheek_R<br>Fasteners_Panel_Chin_Aft_R<br>Fasteners_Panel_Chin_Fwd_R<br>Fasteners_Panel_Lower_Mid_R<br>Fasteners_Panel_Tailcone_R<br>Fasteners_Panel_Upper_Aft_R<br>Fasteners_Panel_Upper_Fwd_R<br>Fasteners_Side_Mid_R | grouped fasteners | 03_Armor_Panels<br>05_Tail_Assembly | merged | Fasteners_Aft_Shoulder_R<br>Fasteners_Belly_Skirt_R<br>Fasteners_Boom_R<br>Fasteners_Nose_Cheek_R<br>Fasteners_Panel_Chin_Aft_R<br>Fasteners_Panel_Chin_Fwd_R<br>Fasteners_Panel_Lower_Mid_R<br>Fasteners_Panel_Tailcone_R<br>Fasteners_Panel_Upper_Aft_R<br>Fasteners_Panel_Upper_Fwd_R<br>Fasteners_Side_Mid_R |
| SP-156 | Fastener_R_3 | Fasteners_Aft_Shoulder_R<br>Fasteners_Belly_Skirt_R<br>Fasteners_Boom_R<br>Fasteners_Nose_Cheek_R<br>Fasteners_Panel_Chin_Aft_R<br>Fasteners_Panel_Chin_Fwd_R<br>Fasteners_Panel_Lower_Mid_R<br>Fasteners_Panel_Tailcone_R<br>Fasteners_Panel_Upper_Aft_R<br>Fasteners_Panel_Upper_Fwd_R<br>Fasteners_Side_Mid_R | grouped fasteners | 03_Armor_Panels<br>05_Tail_Assembly | merged | Fasteners_Aft_Shoulder_R<br>Fasteners_Belly_Skirt_R<br>Fasteners_Boom_R<br>Fasteners_Nose_Cheek_R<br>Fasteners_Panel_Chin_Aft_R<br>Fasteners_Panel_Chin_Fwd_R<br>Fasteners_Panel_Lower_Mid_R<br>Fasteners_Panel_Tailcone_R<br>Fasteners_Panel_Upper_Aft_R<br>Fasteners_Panel_Upper_Fwd_R<br>Fasteners_Side_Mid_R |
| SP-157 | Fastener_R_4 | Fasteners_Aft_Shoulder_R<br>Fasteners_Belly_Skirt_R<br>Fasteners_Boom_R<br>Fasteners_Nose_Cheek_R<br>Fasteners_Panel_Chin_Aft_R<br>Fasteners_Panel_Chin_Fwd_R<br>Fasteners_Panel_Lower_Mid_R<br>Fasteners_Panel_Tailcone_R<br>Fasteners_Panel_Upper_Aft_R<br>Fasteners_Panel_Upper_Fwd_R<br>Fasteners_Side_Mid_R | grouped fasteners | 03_Armor_Panels<br>05_Tail_Assembly | merged | Fasteners_Aft_Shoulder_R<br>Fasteners_Belly_Skirt_R<br>Fasteners_Boom_R<br>Fasteners_Nose_Cheek_R<br>Fasteners_Panel_Chin_Aft_R<br>Fasteners_Panel_Chin_Fwd_R<br>Fasteners_Panel_Lower_Mid_R<br>Fasteners_Panel_Tailcone_R<br>Fasteners_Panel_Upper_Aft_R<br>Fasteners_Panel_Upper_Fwd_R<br>Fasteners_Side_Mid_R |
| SP-158 | Fastener_R_5 | Fasteners_Aft_Shoulder_R<br>Fasteners_Belly_Skirt_R<br>Fasteners_Boom_R<br>Fasteners_Nose_Cheek_R<br>Fasteners_Panel_Chin_Aft_R<br>Fasteners_Panel_Chin_Fwd_R<br>Fasteners_Panel_Lower_Mid_R<br>Fasteners_Panel_Tailcone_R<br>Fasteners_Panel_Upper_Aft_R<br>Fasteners_Panel_Upper_Fwd_R<br>Fasteners_Side_Mid_R | grouped fasteners | 03_Armor_Panels<br>05_Tail_Assembly | merged | Fasteners_Aft_Shoulder_R<br>Fasteners_Belly_Skirt_R<br>Fasteners_Boom_R<br>Fasteners_Nose_Cheek_R<br>Fasteners_Panel_Chin_Aft_R<br>Fasteners_Panel_Chin_Fwd_R<br>Fasteners_Panel_Lower_Mid_R<br>Fasteners_Panel_Tailcone_R<br>Fasteners_Panel_Upper_Aft_R<br>Fasteners_Panel_Upper_Fwd_R<br>Fasteners_Side_Mid_R |
| SP-159 | Pitch_Link_1 | Pitch_Link_01 | pitch control | 04_Main_Rotor | exact | Pitch_Link_01 |
| SP-160 | Pitch_Link_2 | Pitch_Link_02 | pitch control | 04_Main_Rotor | exact | Pitch_Link_02 |
| SP-161 | Pitch_Link_3 | Pitch_Link_03 | pitch control | 04_Main_Rotor | exact | Pitch_Link_03 |
| SP-162 | Pitch_Link_4 | Pitch_Link_04 | pitch control | 04_Main_Rotor | exact | Pitch_Link_04 |
| SP-163 | Cockpit_Structural_Frame | Cockpit_Bulkhead | cockpit structure | 02_Cockpit | partial | Cockpit_Bulkhead |
| SP-164 | Maintenance_Panel_Side_L/R |  |  | 03_Armor_Panels | missing | Maintenance_Panel_Side_L/R (not modelled) |
| SP-165 | Engine_Access_Panel_L/R |  |  | 08_Engine_Housing | missing | Engine_Access_Panel_L/R (not modelled) |
| SP-166 | Exhaust_Outlet_L/R |  |  | 08_Engine_Housing | missing | Exhaust_Outlet_L/R (not modelled) |
| SP-167 | Tail_Exhaust_Detail |  |  | 05_Tail_Assembly | missing | Tail_Exhaust_Detail (not modelled) |
| SP-168 | Light_Housing_Set | Light_Amber_Belly_L_Bezel<br>Light_Amber_Belly_R_Bezel<br>Light_Amber_Endplate_L_Bezel<br>Light_Amber_Endplate_R_Bezel<br>Light_Amber_Nose_L_Bezel<br>Light_Amber_Nose_R_Bezel<br>Light_Amber_Skeg_L_Bezel<br>Light_Amber_Skeg_R_Bezel<br>Light_Amber_Sponson_L_Bezel<br>Light_Amber_Sponson_R_Bezel<br>Light_Cyan_Nose_L_Bezel<br>Light_Cyan_Nose_R_Bezel | light housing | 01_Fuselage<br>03_Armor_Panels<br>05_Tail_Assembly<br>07_Landing_Gear | split | Light_Amber_Belly_L_Bezel<br>Light_Amber_Belly_R_Bezel<br>Light_Amber_Endplate_L_Bezel<br>Light_Amber_Endplate_R_Bezel<br>Light_Amber_Nose_L_Bezel<br>Light_Amber_Nose_R_Bezel<br>Light_Amber_Skeg_L_Bezel<br>Light_Amber_Skeg_R_Bezel<br>Light_Amber_Sponson_L_Bezel<br>Light_Amber_Sponson_R_Bezel<br>Light_Cyan_Nose_L_Bezel<br>Light_Cyan_Nose_R_Bezel |
| SP-169 | Bracket_And_Connector_Set | Main_Bracket_L<br>Main_Bracket_R | main landing gear | 07_Landing_Gear | partial | Main_Bracket_L<br>Main_Bracket_R |
|  |  | Center_Console | center console | 02_Cockpit | new | Center_Console |
|  |  | Console_Switch_1 | center console | 02_Cockpit | new | Console_Switch_1 |
|  |  | Console_Switch_2 | center console | 02_Cockpit | new | Console_Switch_2 |
|  |  | Console_Switch_3 | center console | 02_Cockpit | new | Console_Switch_3 |
|  |  | Console_Switch_4 | center console | 02_Cockpit | new | Console_Switch_4 |
|  |  | Cover_Aft_L | service cover | 03_Armor_Panels | new | Cover_Aft_L |
|  |  | Cover_Aft_L_Hinge_1 | hatch hinge | 03_Armor_Panels | new | Cover_Aft_L_Hinge_1 |
|  |  | Cover_Aft_L_Hinge_2 | hatch hinge | 03_Armor_Panels | new | Cover_Aft_L_Hinge_2 |
|  |  | Cover_Aft_L_Latch | hatch latch | 03_Armor_Panels | new | Cover_Aft_L_Latch |
|  |  | Cover_Aft_L_Screws | hatch screws | 03_Armor_Panels | new | Cover_Aft_L_Screws |
|  |  | Cover_Aft_R | service cover | 03_Armor_Panels | new | Cover_Aft_R |
|  |  | Cover_Aft_R_Hinge_1 | hatch hinge | 03_Armor_Panels | new | Cover_Aft_R_Hinge_1 |
|  |  | Cover_Aft_R_Hinge_2 | hatch hinge | 03_Armor_Panels | new | Cover_Aft_R_Hinge_2 |
|  |  | Cover_Aft_R_Latch | hatch latch | 03_Armor_Panels | new | Cover_Aft_R_Latch |
|  |  | Cover_Aft_R_Screws | hatch screws | 03_Armor_Panels | new | Cover_Aft_R_Screws |
|  |  | Cover_Boom_L | service cover | 05_Tail_Assembly | new | Cover_Boom_L |
|  |  | Cover_Boom_L_Hinge_1 | hatch hinge | 05_Tail_Assembly | new | Cover_Boom_L_Hinge_1 |
|  |  | Cover_Boom_L_Hinge_2 | hatch hinge | 05_Tail_Assembly | new | Cover_Boom_L_Hinge_2 |
|  |  | Cover_Boom_L_Latch | hatch latch | 05_Tail_Assembly | new | Cover_Boom_L_Latch |
|  |  | Cover_Boom_L_Screws | hatch screws | 05_Tail_Assembly | new | Cover_Boom_L_Screws |
|  |  | Cover_Boom_R | service cover | 05_Tail_Assembly | new | Cover_Boom_R |
|  |  | Cover_Boom_R_Hinge_1 | hatch hinge | 05_Tail_Assembly | new | Cover_Boom_R_Hinge_1 |
|  |  | Cover_Boom_R_Hinge_2 | hatch hinge | 05_Tail_Assembly | new | Cover_Boom_R_Hinge_2 |
|  |  | Cover_Boom_R_Latch | hatch latch | 05_Tail_Assembly | new | Cover_Boom_R_Latch |
|  |  | Cover_Boom_R_Screws | hatch screws | 05_Tail_Assembly | new | Cover_Boom_R_Screws |
|  |  | Cover_Mid_L | service cover | 03_Armor_Panels | new | Cover_Mid_L |
|  |  | Cover_Mid_L_Hinge_1 | hatch hinge | 03_Armor_Panels | new | Cover_Mid_L_Hinge_1 |
|  |  | Cover_Mid_L_Hinge_2 | hatch hinge | 03_Armor_Panels | new | Cover_Mid_L_Hinge_2 |
|  |  | Cover_Mid_L_Latch | hatch latch | 03_Armor_Panels | new | Cover_Mid_L_Latch |
|  |  | Cover_Mid_L_Screws | hatch screws | 03_Armor_Panels | new | Cover_Mid_L_Screws |
|  |  | Cover_Mid_R | service cover | 03_Armor_Panels | new | Cover_Mid_R |
|  |  | Cover_Mid_R_Hinge_1 | hatch hinge | 03_Armor_Panels | new | Cover_Mid_R_Hinge_1 |
|  |  | Cover_Mid_R_Hinge_2 | hatch hinge | 03_Armor_Panels | new | Cover_Mid_R_Hinge_2 |
|  |  | Cover_Mid_R_Latch | hatch latch | 03_Armor_Panels | new | Cover_Mid_R_Latch |
|  |  | Cover_Mid_R_Screws | hatch screws | 03_Armor_Panels | new | Cover_Mid_R_Screws |
|  |  | Cyclic_Grip_L | flight control | 02_Cockpit | new | Cyclic_Grip_L |
|  |  | Cyclic_Grip_R | flight control | 02_Cockpit | new | Cyclic_Grip_R |
|  |  | Cyclic_L | flight control | 02_Cockpit | new | Cyclic_L |
|  |  | Cyclic_R | flight control | 02_Cockpit | new | Cyclic_R |
|  |  | Dash_Bezel_L | light housing | 02_Cockpit | new | Dash_Bezel_L |
|  |  | Dash_Bezel_R | light housing | 02_Cockpit | new | Dash_Bezel_R |
|  |  | Dash_Glareshield | instrument panel | 02_Cockpit | new | Dash_Glareshield |
|  |  | Dash_Screen_L | instrument panel | 02_Cockpit | new | Dash_Screen_L |
|  |  | Dash_Screen_R | instrument panel | 02_Cockpit | new | Dash_Screen_R |
|  |  | Dashboard | instrument panel | 02_Cockpit | new | Dashboard |
|  |  | Duct_Bolts_L | fan duct trim | 05_Tail_Assembly | new | Duct_Bolts_L |
|  |  | Duct_Bolts_R | fan duct trim | 05_Tail_Assembly | new | Duct_Bolts_R |
|  |  | Engine_Grille_Aft_Back_L | recessed vent backing | 08_Engine_Housing | new | Engine_Grille_Aft_Back_L |
|  |  | Engine_Grille_Aft_Back_R | recessed vent backing | 08_Engine_Housing | new | Engine_Grille_Aft_Back_R |
|  |  | Engine_Louver_Aft_L_1 | ventilation louver | 08_Engine_Housing | new | Engine_Louver_Aft_L_1 |
|  |  | Engine_Louver_Aft_L_2 | ventilation louver | 08_Engine_Housing | new | Engine_Louver_Aft_L_2 |
|  |  | Engine_Louver_Aft_L_3 | ventilation louver | 08_Engine_Housing | new | Engine_Louver_Aft_L_3 |
|  |  | Engine_Louver_Aft_R_1 | ventilation louver | 08_Engine_Housing | new | Engine_Louver_Aft_R_1 |
|  |  | Engine_Louver_Aft_R_2 | ventilation louver | 08_Engine_Housing | new | Engine_Louver_Aft_R_2 |
|  |  | Engine_Louver_Aft_R_3 | ventilation louver | 08_Engine_Housing | new | Engine_Louver_Aft_R_3 |
|  |  | Engine_Louver_Mid_L_4 | ventilation louver | 08_Engine_Housing | new | Engine_Louver_Mid_L_4 |
|  |  | Engine_Louver_Mid_R_4 | ventilation louver | 08_Engine_Housing | new | Engine_Louver_Mid_R_4 |
|  |  | Engine_Top_Vent_1 | engine housing | 08_Engine_Housing | new | Engine_Top_Vent_1 |
|  |  | Engine_Top_Vent_2 | engine housing | 08_Engine_Housing | new | Engine_Top_Vent_2 |
|  |  | Engine_Top_Vent_3 | engine housing | 08_Engine_Housing | new | Engine_Top_Vent_3 |
|  |  | Engine_Top_Vent_4 | engine housing | 08_Engine_Housing | new | Engine_Top_Vent_4 |
|  |  | Fan_Spinner_L | ducted tail fan | 06_Tail_Fan | new | Fan_Spinner_L |
|  |  | Fan_Spinner_R | ducted tail fan | 06_Tail_Fan | new | Fan_Spinner_R |
|  |  | Grip_Collar_01_1 | grip collar | 04_Main_Rotor | new | Grip_Collar_01_1 |
|  |  | Grip_Collar_01_2 | grip collar | 04_Main_Rotor | new | Grip_Collar_01_2 |
|  |  | Grip_Collar_02_1 | grip collar | 04_Main_Rotor | new | Grip_Collar_02_1 |
|  |  | Grip_Collar_02_2 | grip collar | 04_Main_Rotor | new | Grip_Collar_02_2 |
|  |  | Grip_Collar_03_1 | grip collar | 04_Main_Rotor | new | Grip_Collar_03_1 |
|  |  | Grip_Collar_03_2 | grip collar | 04_Main_Rotor | new | Grip_Collar_03_2 |
|  |  | Grip_Collar_04_1 | grip collar | 04_Main_Rotor | new | Grip_Collar_04_1 |
|  |  | Grip_Collar_04_2 | grip collar | 04_Main_Rotor | new | Grip_Collar_04_2 |
|  |  | Hatch_Belly_A | access hatch | 01_Fuselage | new | Hatch_Belly_A |
|  |  | Hatch_Belly_A_Hinge_1 | hatch hinge | 01_Fuselage | new | Hatch_Belly_A_Hinge_1 |
|  |  | Hatch_Belly_A_Hinge_2 | hatch hinge | 01_Fuselage | new | Hatch_Belly_A_Hinge_2 |
|  |  | Hatch_Belly_A_Latch | hatch latch | 01_Fuselage | new | Hatch_Belly_A_Latch |
|  |  | Hatch_Belly_A_Screws | hatch screws | 01_Fuselage | new | Hatch_Belly_A_Screws |
|  |  | Hatch_Belly_B | access hatch | 01_Fuselage | new | Hatch_Belly_B |
|  |  | Hatch_Belly_B_Hinge_1 | hatch hinge | 01_Fuselage | new | Hatch_Belly_B_Hinge_1 |
|  |  | Hatch_Belly_B_Hinge_2 | hatch hinge | 01_Fuselage | new | Hatch_Belly_B_Hinge_2 |
|  |  | Hatch_Belly_B_Latch | hatch latch | 01_Fuselage | new | Hatch_Belly_B_Latch |
|  |  | Hatch_Belly_B_Screws | hatch screws | 01_Fuselage | new | Hatch_Belly_B_Screws |
|  |  | Hatch_Boom_Top | access hatch | 05_Tail_Assembly | new | Hatch_Boom_Top |
|  |  | Hatch_Boom_Top_Hinge_1 | hatch hinge | 05_Tail_Assembly | new | Hatch_Boom_Top_Hinge_1 |
|  |  | Hatch_Boom_Top_Hinge_2 | hatch hinge | 05_Tail_Assembly | new | Hatch_Boom_Top_Hinge_2 |
|  |  | Hatch_Boom_Top_Latch | hatch latch | 05_Tail_Assembly | new | Hatch_Boom_Top_Latch |
|  |  | Hatch_Boom_Top_Screws | hatch screws | 05_Tail_Assembly | new | Hatch_Boom_Top_Screws |
|  |  | Hatch_Cheek_L | access hatch | 03_Armor_Panels | new | Hatch_Cheek_L |
|  |  | Hatch_Cheek_L_Hinge_1 | hatch hinge | 03_Armor_Panels | new | Hatch_Cheek_L_Hinge_1 |
|  |  | Hatch_Cheek_L_Hinge_2 | hatch hinge | 03_Armor_Panels | new | Hatch_Cheek_L_Hinge_2 |
|  |  | Hatch_Cheek_L_Latch | hatch latch | 03_Armor_Panels | new | Hatch_Cheek_L_Latch |
|  |  | Hatch_Cheek_L_Screws | hatch screws | 03_Armor_Panels | new | Hatch_Cheek_L_Screws |
|  |  | Hatch_Cheek_R | access hatch | 03_Armor_Panels | new | Hatch_Cheek_R |
|  |  | Hatch_Cheek_R_Hinge_1 | hatch hinge | 03_Armor_Panels | new | Hatch_Cheek_R_Hinge_1 |
|  |  | Hatch_Cheek_R_Hinge_2 | hatch hinge | 03_Armor_Panels | new | Hatch_Cheek_R_Hinge_2 |
|  |  | Hatch_Cheek_R_Latch | hatch latch | 03_Armor_Panels | new | Hatch_Cheek_R_Latch |
|  |  | Hatch_Cheek_R_Screws | hatch screws | 03_Armor_Panels | new | Hatch_Cheek_R_Screws |
|  |  | Hatch_Door_L | access hatch | 03_Armor_Panels | new | Hatch_Door_L |
|  |  | Hatch_Door_L_Hinge_1 | hatch hinge | 03_Armor_Panels | new | Hatch_Door_L_Hinge_1 |
|  |  | Hatch_Door_L_Hinge_2 | hatch hinge | 03_Armor_Panels | new | Hatch_Door_L_Hinge_2 |
|  |  | Hatch_Door_L_Latch | hatch latch | 03_Armor_Panels | new | Hatch_Door_L_Latch |
|  |  | Hatch_Door_L_Screws | hatch screws | 03_Armor_Panels | new | Hatch_Door_L_Screws |
|  |  | Hatch_Door_R | access hatch | 03_Armor_Panels | new | Hatch_Door_R |
|  |  | Hatch_Door_R_Hinge_1 | hatch hinge | 03_Armor_Panels | new | Hatch_Door_R_Hinge_1 |
|  |  | Hatch_Door_R_Hinge_2 | hatch hinge | 03_Armor_Panels | new | Hatch_Door_R_Hinge_2 |
|  |  | Hatch_Door_R_Latch | hatch latch | 03_Armor_Panels | new | Hatch_Door_R_Latch |
|  |  | Hatch_Door_R_Screws | hatch screws | 03_Armor_Panels | new | Hatch_Door_R_Screws |
|  |  | Hatch_Engine_L | access hatch | 08_Engine_Housing | new | Hatch_Engine_L |
|  |  | Hatch_Engine_L_Latch | hatch latch | 08_Engine_Housing | new | Hatch_Engine_L_Latch |
|  |  | Hatch_Engine_L_Screws | hatch screws | 08_Engine_Housing | new | Hatch_Engine_L_Screws |
|  |  | Hatch_Engine_R | access hatch | 08_Engine_Housing | new | Hatch_Engine_R |
|  |  | Hatch_Engine_R_Latch | hatch latch | 08_Engine_Housing | new | Hatch_Engine_R_Latch |
|  |  | Hatch_Engine_R_Screws | hatch screws | 08_Engine_Housing | new | Hatch_Engine_R_Screws |
|  |  | Hub_Cover_Screws | hatch screws | 04_Main_Rotor | new | Hub_Cover_Screws |
|  |  | Intake_Dark_L | side intake | 08_Engine_Housing | new | Intake_Dark_L |
|  |  | Intake_Dark_R | side intake | 08_Engine_Housing | new | Intake_Dark_R |
|  |  | Intake_Louver_L_4 | ventilation louver | 08_Engine_Housing | new | Intake_Louver_L_4 |
|  |  | Intake_Louver_L_5 | ventilation louver | 08_Engine_Housing | new | Intake_Louver_L_5 |
|  |  | Intake_Louver_R_4 | ventilation louver | 08_Engine_Housing | new | Intake_Louver_R_4 |
|  |  | Intake_Louver_R_5 | ventilation louver | 08_Engine_Housing | new | Intake_Louver_R_5 |
|  |  | Light_Amber_Endplate_L | navigation / accent light | 05_Tail_Assembly | new | Light_Amber_Endplate_L |
|  |  | Light_Amber_Endplate_R | navigation / accent light | 05_Tail_Assembly | new | Light_Amber_Endplate_R |
|  |  | Light_Amber_Skeg_L | navigation / accent light | 05_Tail_Assembly | new | Light_Amber_Skeg_L |
|  |  | Light_Amber_Skeg_R | navigation / accent light | 05_Tail_Assembly | new | Light_Amber_Skeg_R |
|  |  | Main_Damper_Body_L | main landing gear | 07_Landing_Gear | new | Main_Damper_Body_L |
|  |  | Main_Damper_Body_R | main landing gear | 07_Landing_Gear | new | Main_Damper_Body_R |
|  |  | Main_Damper_Clevis_L | main landing gear | 07_Landing_Gear | new | Main_Damper_Clevis_L |
|  |  | Main_Damper_Clevis_R | main landing gear | 07_Landing_Gear | new | Main_Damper_Clevis_R |
|  |  | Main_Damper_Rod_L | main landing gear | 07_Landing_Gear | new | Main_Damper_Rod_L |
|  |  | Main_Damper_Rod_R | main landing gear | 07_Landing_Gear | new | Main_Damper_Rod_R |
|  |  | Main_Shock_Collar_L_1 | main landing gear | 07_Landing_Gear | new | Main_Shock_Collar_L_1 |
|  |  | Main_Shock_Collar_L_2 | main landing gear | 07_Landing_Gear | new | Main_Shock_Collar_L_2 |
|  |  | Main_Shock_Collar_L_3 | main landing gear | 07_Landing_Gear | new | Main_Shock_Collar_L_3 |
|  |  | Main_Shock_Collar_R_1 | main landing gear | 07_Landing_Gear | new | Main_Shock_Collar_R_1 |
|  |  | Main_Shock_Collar_R_2 | main landing gear | 07_Landing_Gear | new | Main_Shock_Collar_R_2 |
|  |  | Main_Shock_Collar_R_3 | main landing gear | 07_Landing_Gear | new | Main_Shock_Collar_R_3 |
|  |  | Nose_Shock_Collar_1 | nose landing gear | 07_Landing_Gear | new | Nose_Shock_Collar_1 |
|  |  | Nose_Shock_Collar_2 | nose landing gear | 07_Landing_Gear | new | Nose_Shock_Collar_2 |
|  |  | Nose_Torque_Link_A | nose landing gear | 07_Landing_Gear | new | Nose_Torque_Link_A |
|  |  | Nose_Torque_Link_B | nose landing gear | 07_Landing_Gear | new | Nose_Torque_Link_B |
|  |  | Panel_Chin_Aft_L | skin armor panel | 03_Armor_Panels | new | Panel_Chin_Aft_L |
|  |  | Panel_Chin_Aft_R | skin armor panel | 03_Armor_Panels | new | Panel_Chin_Aft_R |
|  |  | Panel_Chin_Fwd_L | skin armor panel | 03_Armor_Panels | new | Panel_Chin_Fwd_L |
|  |  | Panel_Chin_Fwd_R | skin armor panel | 03_Armor_Panels | new | Panel_Chin_Fwd_R |
|  |  | Panel_Lower_Mid_L | skin armor panel | 03_Armor_Panels | new | Panel_Lower_Mid_L |
|  |  | Panel_Lower_Mid_R | skin armor panel | 03_Armor_Panels | new | Panel_Lower_Mid_R |
|  |  | Panel_Tailcone_L | skin armor panel | 03_Armor_Panels | new | Panel_Tailcone_L |
|  |  | Panel_Tailcone_R | skin armor panel | 03_Armor_Panels | new | Panel_Tailcone_R |
|  |  | Panel_Upper_Aft_L | skin armor panel | 03_Armor_Panels | new | Panel_Upper_Aft_L |
|  |  | Panel_Upper_Aft_R | skin armor panel | 03_Armor_Panels | new | Panel_Upper_Aft_R |
|  |  | Panel_Upper_Fwd_L | skin armor panel | 03_Armor_Panels | new | Panel_Upper_Fwd_L |
|  |  | Panel_Upper_Fwd_R | skin armor panel | 03_Armor_Panels | new | Panel_Upper_Fwd_R |
|  |  | Pitch_Horn_01 | pitch control | 04_Main_Rotor | new | Pitch_Horn_01 |
|  |  | Pitch_Horn_02 | pitch control | 04_Main_Rotor | new | Pitch_Horn_02 |
|  |  | Pitch_Horn_03 | pitch control | 04_Main_Rotor | new | Pitch_Horn_03 |
|  |  | Pitch_Horn_04 | pitch control | 04_Main_Rotor | new | Pitch_Horn_04 |
|  |  | Seat_Back_L | crew seat | 02_Cockpit | new | Seat_Back_L |
|  |  | Seat_Back_R | crew seat | 02_Cockpit | new | Seat_Back_R |
|  |  | Seat_Base_L | crew seat | 02_Cockpit | new | Seat_Base_L |
|  |  | Seat_Base_R | crew seat | 02_Cockpit | new | Seat_Base_R |
|  |  | Seat_Bolster_L_1 | crew seat | 02_Cockpit | new | Seat_Bolster_L_1 |
|  |  | Seat_Bolster_L_2 | crew seat | 02_Cockpit | new | Seat_Bolster_L_2 |
|  |  | Seat_Bolster_R_1 | crew seat | 02_Cockpit | new | Seat_Bolster_R_1 |
|  |  | Seat_Bolster_R_2 | crew seat | 02_Cockpit | new | Seat_Bolster_R_2 |
|  |  | Seat_Headrest_L | crew seat | 02_Cockpit | new | Seat_Headrest_L |
|  |  | Seat_Headrest_R | crew seat | 02_Cockpit | new | Seat_Headrest_R |
|  |  | Seat_Pan_L | crew seat | 02_Cockpit | new | Seat_Pan_L |
|  |  | Seat_Pan_R | crew seat | 02_Cockpit | new | Seat_Pan_R |
|  |  | Sensor_Housing | enclosed nose sensor | 01_Fuselage | new | Sensor_Housing |
|  |  | Sensor_Lens | enclosed nose sensor | 01_Fuselage | new | Sensor_Lens |
|  |  | Swashplate_Lower | swashplate | 04_Main_Rotor | new | Swashplate_Lower |
|  |  | Swashplate_Upper | swashplate | 04_Main_Rotor | new | Swashplate_Upper |
|  |  | Wheel_Main_L_Lugs | wheel | 07_Landing_Gear | new | Wheel_Main_L_Lugs |
|  |  | Wheel_Main_R_Lugs | wheel | 07_Landing_Gear | new | Wheel_Main_R_Lugs |
|  |  | Wheel_Nose_L_Lugs | wheel | 07_Landing_Gear | new | Wheel_Nose_L_Lugs |
|  |  | Wheel_Nose_R_Lugs | wheel | 07_Landing_Gear | new | Wheel_Nose_R_Lugs |
