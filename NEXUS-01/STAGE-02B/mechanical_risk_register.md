# Mechanical risk register

## Main risks

1. HIGH: no chassis, suspension or internal structure. Every mount ends on a thin shell.
2. HIGH: all panels and glass have zero thickness, so hinges and fasteners have no material to sit in.
3. HIGH: the door only opens well as a top (gullwing) hinge below a fixed window. Other hinge types clash almost at once.
4. MEDIUM: tyres already intersect the splitter (front) and diffuser (rear) in the baseline. Not changed.
5. MEDIUM: motion tests ignore seam areas, so real opening clearance is unproven.
6. MEDIUM: connector proxies are placeholders, not sized for load; some pass through body surfaces.

## Gaps at mounts

| Part | Parent | Gap mm | Surfaces cross elsewhere | Proposed fix |
|---|---|---|---|---|
| P07 Front_Splitter | Front_Bumper | 41.1 | yes | 2 brackets |
| P10 Rear_Diffuser | Floor | 46.5 | yes | 2 brackets |
| P17 Mirror_L | Door_L | 22.7 | yes | pivot + bracket |
| P18 Mirror_R | Door_R | 22.7 | yes | pivot + bracket |
| P30 Wheel_FL | Wheel_Well_FL | 34.9 | no | hub + axle |
| P31 Wheel_FR | Wheel_Well_FR | 34.9 | no | hub + axle |
| P32 Wheel_RL | Wheel_Well_RL | 34.9 | no | hub + axle |
| P33 Wheel_RR | Wheel_Well_RR | 34.9 | no | hub + axle |

## Movement results

| Assembly | Option | Clear deg | Blocked by |
|---|---|---|---|
| Door_L | front vertical hinge (swing out) | 9 | Side_Window_L |
| Door_L | scissor (rear rises) | 3 | Front_Fender_L |
| Door_L | butterfly (tilted axis) | 0 | Roof_Panel, Side_Window_L |
| Door_L | gullwing (top hinge) | 75 | - |
| Door_R | front vertical hinge (swing out) | 9 | Side_Window_R |
| Door_R | scissor (rear rises) | 3 | Front_Fender_R |
| Door_R | butterfly (tilted axis) | 0 | Roof_Panel, Side_Window_R |
| Door_R | gullwing (top hinge) | 75 | - |
| Hood | rear-edge hinge (front rises) | 60 | - |
| Hood | front-edge hinge (rear rises) | 60 | - |
| Engine_Deck | front-edge hinge (rear rises) | 27 | Roof_Panel |
| Engine_Deck | rear-edge hinge (front rises) | 60 | - |

## Connector proxies touching other parts

- AXLE_FL: Wheel_Well_FL
- AXLE_FR: Wheel_Well_FR
- AXLE_RL: Wheel_Well_RL
- AXLE_RR: Wheel_Well_RR
- BRACKET_P07_0: Front_Bumper
- BRACKET_P07_1: Front_Bumper
- BRACKET_P10_0: Floor
- BRACKET_P10_1: Floor
- BRACKET_P14_0: Rear_Fascia
- BRACKET_P14_1: Rear_Fascia
- BRACKET_P17: Door_L
- PIVOT_P17: Door_L
- BRACKET_P18: Door_R
- PIVOT_P18: Door_R
- LATCH_P15: Rear_Fender_L, Side_Skirt_L
- LATCH_P16: Rear_Fender_R, Side_Skirt_R
- LATCH_P08: Front_Bumper, Front_Fender_L
- HINGE_P09_0: Rear_Fascia, Rear_Glass
- HINGE_P09_1: Rear_Fascia, Rear_Glass
- LATCH_P09: Roof_Panel

## Intersections in the assembled pose

91 part pairs intersect. These include seams created by the glass split and overlaps already in the baseline:

- P26 Arch_Trim_FL / P02 Canard_L
- P26 Arch_Trim_FL / P05 Front_Fender_L
- P26 Arch_Trim_FL / P22 Wheel_Well_FL
- P27 Arch_Trim_FR / P03 Canard_R
- P27 Arch_Trim_FR / P06 Front_Fender_R
- P27 Arch_Trim_FR / P23 Wheel_Well_FR
- P28 Arch_Trim_RL / P11 Rear_Fascia
- P28 Arch_Trim_RL / P12 Rear_Fender_L
- P28 Arch_Trim_RL / P24 Wheel_Well_RL
- P29 Arch_Trim_RR / P11 Rear_Fascia
- P29 Arch_Trim_RR / P13 Rear_Fender_R
- P29 Arch_Trim_RR / P25 Wheel_Well_RR
- P02 Canard_L / P04 Front_Bumper
- P02 Canard_L / P05 Front_Fender_L
- P03 Canard_R / P04 Front_Bumper
- P03 Canard_R / P06 Front_Fender_R
- P15 Door_L / P17 Mirror_L
- P15 Door_L / P12 Rear_Fender_L
- P15 Door_L / P01 Roof_Panel
- P15 Door_L / P19 Side_Skirt_L
- P15 Door_L / P35 Side_Window_L
- P15 Door_L / P40 Taillight_Lens
- P16 Door_R / P18 Mirror_R
- P16 Door_R / P13 Rear_Fender_R
- P16 Door_R / P01 Roof_Panel
- P16 Door_R / P20 Side_Skirt_R
- P16 Door_R / P36 Side_Window_R
- P16 Door_R / P40 Taillight_Lens
- P09 Engine_Deck / P12 Rear_Fender_L
- P09 Engine_Deck / P13 Rear_Fender_R
- P09 Engine_Deck / P37 Rear_Glass
- P09 Engine_Deck / P01 Roof_Panel
- P21 Floor / P04 Front_Bumper
- P21 Floor / P05 Front_Fender_L
- P21 Floor / P06 Front_Fender_R
- P21 Floor / P07 Front_Splitter
- P21 Floor / P10 Rear_Diffuser
- P21 Floor / P11 Rear_Fascia
- P21 Floor / P12 Rear_Fender_L
- P21 Floor / P13 Rear_Fender_R
- P21 Floor / P19 Side_Skirt_L
- P21 Floor / P20 Side_Skirt_R
- P21 Floor / P40 Taillight_Lens
- P21 Floor / P22 Wheel_Well_FL
- P21 Floor / P23 Wheel_Well_FR
- P21 Floor / P24 Wheel_Well_RL
- P21 Floor / P25 Wheel_Well_RR
- P04 Front_Bumper / P05 Front_Fender_L
- P04 Front_Bumper / P06 Front_Fender_R
- P04 Front_Bumper / P07 Front_Splitter
- P04 Front_Bumper / P38 Headlight_Lens_L
- P04 Front_Bumper / P39 Headlight_Lens_R
- P05 Front_Fender_L / P07 Front_Splitter
- P05 Front_Fender_L / P38 Headlight_Lens_L
- P05 Front_Fender_L / P08 Hood
- P05 Front_Fender_L / P01 Roof_Panel
- P05 Front_Fender_L / P22 Wheel_Well_FL
- P06 Front_Fender_R / P07 Front_Splitter
- P06 Front_Fender_R / P39 Headlight_Lens_R
- P06 Front_Fender_R / P08 Hood
- P06 Front_Fender_R / P01 Roof_Panel
- P06 Front_Fender_R / P23 Wheel_Well_FR
- P07 Front_Splitter / P30 Wheel_FL
- P07 Front_Splitter / P31 Wheel_FR
- P38 Headlight_Lens_L / P22 Wheel_Well_FL
- P39 Headlight_Lens_R / P23 Wheel_Well_FR
- P08 Hood / P01 Roof_Panel
- P08 Hood / P34 Windshield
- P10 Rear_Diffuser / P32 Wheel_RL
- P10 Rear_Diffuser / P33 Wheel_RR
- P11 Rear_Fascia / P14 Rear_Wing
- P11 Rear_Fascia / P40 Taillight_Lens
- P11 Rear_Fascia / P24 Wheel_Well_RL
- P11 Rear_Fascia / P25 Wheel_Well_RR
- P12 Rear_Fender_L / P01 Roof_Panel
- P12 Rear_Fender_L / P19 Side_Skirt_L
- P12 Rear_Fender_L / P35 Side_Window_L
- P12 Rear_Fender_L / P40 Taillight_Lens
- P12 Rear_Fender_L / P24 Wheel_Well_RL
- P13 Rear_Fender_R / P01 Roof_Panel
- P13 Rear_Fender_R / P20 Side_Skirt_R
- P13 Rear_Fender_R / P36 Side_Window_R
- P13 Rear_Fender_R / P40 Taillight_Lens
- P13 Rear_Fender_R / P25 Wheel_Well_RR
- P37 Rear_Glass / P01 Roof_Panel
- P14 Rear_Wing / P40 Taillight_Lens
- P01 Roof_Panel / P35 Side_Window_L
- P01 Roof_Panel / P36 Side_Window_R
- P01 Roof_Panel / P34 Windshield
- P40 Taillight_Lens / P24 Wheel_Well_RL
- P40 Taillight_Lens / P25 Wheel_Well_RR

## Validation

- 33 original IDs preserved (P01-P33); 7 new (P34-P40).
- Source GLB SHA-256: bb81c2168966c8b8e7158ed3c029d922e567ef74a8bfdac9818da0148d1753f7
- Assembled render before vs after split: mean pixel difference 0.13 of 255.
