# ST001 Connection Specification

## Status of values
- **PROVISIONAL, unverified:** DN100/DN80 PN16 labels and flange/pipe sizes below. No EN 1092-1 compliance is claimed.
- **CUSTOM:** 250 mm face-to-face / centre-to-face, 1000 mm C01, G1/2 boss position.
- **Verified against a standard document:** none.

| mm | DN100 | DN80 |
|---|---|---|
| od | 220.0 | 200.0 |
| pcd | 180.0 | 160.0 |
| holes | 8 | 8 |
| hole | 18.0 | 18.0 |
| thk | 20.0 | 20.0 |
| rf | 158.0 | 138.0 |
| rfh | 3.0 | 3.0 |
| pipe_od | 114.3 | 88.9 |
| wall | 3.6 | 3.2 |
| bolt | M16 | M16 |
| first_hole_deg | 22.5 | 22.5 |

## Mating rules
- DN100 PN16 mates only DN100 PN16; DN80 PN16 only DN80 (A01 discharge ↔ C04 P2).
- G1/2: D04 STEM ↔ C01 GAUGE, 14 mm thread engagement. Remove `SM_ST001_C01_GaugePlug` first.
- Flange joints are face to face with **no gasket** (Stage 01 decision).

## Tested blockout joints (10)
C01.P2→D01.P1→C03.P1; C03.P3→D03.INLET; C03.P2→D02→D05→C05.P1; C05.P2→C04; C05.P3→C02→C01; C01.GAUGE→D04. The C04.P2→A01 check is an extra reducer test.
Must be repeated after detailed modeling. Bolt installation space and handwheel/lever clearance are **not tested**.

## Mechanical connections and detachable parts

### A01 Centrifugal Water Pump
External: Suction DN100 PN16; discharge DN80 PN16 (use C04 to step to DN100)
- BaseFrame: floor anchor (fixed)
- Motor: bolted to BaseFrame via MotorFoot (bolted/detachable)
- MotorFoot: welded to BaseFrame (fixed)
- DriveShaft: rotates on X, motor to volute (moving)
- VoluteCasing: bolted to VoluteFoot (bolted/detachable)
- VoluteFoot: on BaseFrame (fixed)
- SuctionNozzle: integral with casing (fixed)
- Flange_Suction: socket SUCTION (fixed)
- DischargeNeck: integral with casing (fixed)
- Flange_Discharge: socket DISCHARGE (fixed)
- CouplingGuard: covers DriveShaft (bolted/detachable)
- TerminalBox: on Motor (bolted/detachable)

### A02 Industrial Air Compressor
External: Compressed-air outlet, not part of DN pipe system
- ReceiverTank: shell and two heads (fixed)
- FootRollers: under ReceiverTank (contact to be designed) (bolted/detachable)
- DeckPlate: welded to tank (fixed)
- Motor: on DeckPlate (bolted/detachable)
- CompressorHeads: on DeckPlate (bolted/detachable)
- DischargeLine: tank to head (bolted/detachable)
- DriveBelt: motor to compressor (moving)
- BeltGuard: on DeckPlate (bolted/detachable)
- PressureSwitch: on tank (bolted/detachable)

### A03 Diesel Generator
External: Exhaust and power outlet, not part of DN pipe system
- SkidBase: floor contact (fixed)
- Enclosure: on SkidBase (fixed)
- AccessDoors: hinged to Enclosure (moving)
- Louvres: in left door (fixed)
- ControlPanel: front face (bolted/detachable)
- ExhaustStack: roof flange (bolted/detachable)
- DoorHinges: door to Enclosure (fixed)
- DoorHandles: on AccessDoors (bolted/detachable)
- PowerOutlet: cable interface (bolted/detachable)

### A04 Industrial Cooling Unit
External: No pipe ports proposed (review)
- BaseFrame: floor contact (fixed)
- Casing: on BaseFrame (fixed)
- FanShrouds: roof of Casing (bolted/detachable)
- FanDiscs: proxy for three rotors, rotate on Z (moving)
- CoilLouvres: front face (fixed)
- FanGuards: over shrouds (bolted/detachable)
- ServicePanel: removable side panel (bolted/detachable)

### A05 Ventilation Fan
External: Wall opening 1000 x 1000 mm
- Frame: wall opening 1000x1000 (fixed)
- HubMotor: held by GuardSpokes (bolted/detachable)
- Blades: rotate on Y about hub (moving)
- GuardRings: front of Frame (bolted/detachable)
- GuardSpokes: frame to hub (bolted/detachable)
- MountingHoles: frame corners (fixed)

### B01 Main Electrical Control Cabinet
External: Cable entry from below
- Plinth: floor anchor, cable entry below (fixed)
- CabinetBody: on Plinth (fixed)
- Door_L: hinge on left edge (moving)
- Handle_L: on Door_L (moving)
- Door_R: hinge on right edge (moving)
- Handle_R: on Door_R (moving)
- IndicatorLamps: through Door_L (bolted/detachable)
- HMIScreen: front of Door_L (bolted/detachable)
- Hinges: doors to body (fixed)
- TerminalRails: interior (bolted/detachable)
- CableGlandPlate: under body (bolted/detachable)

### B02 Distribution Panel
External: Wall mounted
- CabinetBody: wall back plane (fixed)
- Door: hinged to body (moving)
- Handle: on Door (moving)
- IndicatorLamps: through Door (bolted/detachable)
- Hinges: door to body (fixed)
- MountingLugs: back face (bolted/detachable)
- TerminalStrip: interior (bolted/detachable)
- CableGlands: bottom (bolted/detachable)

### B03 Transformer Unit
External: Three top bushings
- BaseFrame: floor contact (fixed)
- MainTank: on BaseFrame (fixed)
- RadiatorFins: front and rear of MainTank (fixed)
- Bushings: three, on tank lid (bolted/detachable)
- TerminalCaps: top of Bushings (bolted/detachable)
- LiftingLugs: tank lid (fixed)
- EarthTerminal: tank base (bolted/detachable)

### B04 Industrial Junction Box
External: Three bottom cable glands
- BoxBody: wall back plane (fixed)
- Cover: screwed to body (bolted/detachable)
- CoverLatch: on Cover (moving)
- CableGlands: bottom of body (bolted/detachable)
- TerminalBlock: interior (bolted/detachable)
- CoverScrews: cover corners (bolted/detachable)

### B05 Cable Distribution Cabinet
External: Front cable conduits
- Plinth: floor anchor (fixed)
- CabinetBody: on Plinth (fixed)
- Door_L: hinged (moving)
- Handle_L: on Door_L (moving)
- Door_R: hinged (moving)
- Handle_R: on Door_R (moving)
- CableConduits: floor to cabinet front (bolted/detachable)
- Hinges: doors to body (fixed)
- ConduitClamps: conduit to door frame (bolted/detachable)
- BusbarTerminals: interior (bolted/detachable)

### C01 Straight Flanged Pipe
External: 2 x DN100 PN16; face-to-face 1000; G1/2 gauge boss at mid-span; plug is a separate child object, remove it to fit D04
- PipeBody: OD 114.3 wall 3.6 (solid in blockout) (fixed)
- Flange_P1: socket P1 (fixed)
- Flange_P2: socket P2 (fixed)
- GaugeBoss: G1/2 at mid-span, socket GAUGE (fixed)
- GaugePlug: separate child object, remove to fit D04 (removable)

### C02 90 Degree Pipe Elbow
External: 2 x DN100 PN16; centre-to-face 250
- ElbowBody: 90 deg bend, centre-to-face 250 (fixed)
- Flange_P1: socket P1 (fixed)
- Flange_P2: socket P2 (fixed)

### C03 T-Junction Pipe
External: 3 x DN100 PN16; centre-to-face 250
- TeeRun: straight run (fixed)
- TeeBranch: welded to run (fixed)
- Flange_P1: socket P1 (fixed)
- Flange_P2: socket P2 (fixed)
- Flange_P3: socket P3 (fixed)

### C04 Pipe Reducer
External: DN100 to DN80 PN16 concentric; face-to-face 250
- ReducerBody: two necks and concentric cone (fixed)
- Flange_P1_DN100: socket P1 (fixed)
- Flange_P2_DN80: socket P2 (fixed)

### C05 Cross Connector
External: 4 x DN100 PN16; centre-to-face 250
- CrossRun: X run (fixed)
- CrossBranch: Z run (fixed)
- Flange_P1: socket P1 (fixed)
- Flange_P2: socket P2 (fixed)
- Flange_P3: socket P3 (fixed)
- Flange_P4: socket P4 (fixed)

### D01 Gate Valve
External: 2 x DN100 PN16; face-to-face 250
- Flange_P1: socket P1 (fixed)
- Flange_P2: socket P2 (fixed)
- ValveBody: body and gate chest (fixed)
- Bonnet: bolted to body (bolted/detachable)
- Yoke: on bonnet (bolted/detachable)
- Stem: translates on Z (moving)
- Handwheel: rotates about Z, on Stem (moving)
- Gate: internal wedge (moving)

### D02 Butterfly Valve
External: 2 x DN100 PN16 (double flanged); face-to-face 250
- Flange_P1: socket P1 (fixed)
- Flange_P2: socket P2 (fixed)
- ValveBody: between flanges (fixed)
- Neck: neck and actuator pad (fixed)
- Stem: rotates about Z (moving)
- Lever: fixed to Stem (moving)
- LeverGrip: on Lever (check attachment) (moving)
- Disc: internal, on Stem (moving)

### D03 Pressure Relief Valve
External: Inlet (bottom) and outlet DN100 PN16; centre-to-face 250
- Flange_Inlet: socket INLET (fixed)
- InletBody: inlet leg and chamber (fixed)
- OutletBranch: to outlet (fixed)
- Flange_Outlet: socket OUTLET (fixed)
- SpringBonnet: on chamber (bolted/detachable)
- Cap: on bonnet (removable)
- TestLever: on cap (moving)
- SpringAndDisc: internal (moving)

### D04 Pressure Gauge
External: G1/2 bottom stem; seats on C01 gauge boss; dial 100
- ThreadStem: G1/2, engages 14 mm into C01 boss (fixed)
- HexNut: wrench flat (fixed)
- Neck: hex to case (fixed)
- Case: dial 100 (fixed)
- Lens: front of case (bolted/detachable)
- Needle: pivot at dial centre (moving)
- DialPlate: inside case (fixed)

### D05 Flow Meter
External: 2 x DN100 PN16; face-to-face 250
- Flange_P1: socket P1 (fixed)
- Flange_P2: socket P2 (fixed)
- MeterBody: between flanges (fixed)
- TransmitterNeck: on body (fixed)
- MeterHousing: on neck (bolted/detachable)
- Display: front of housing (bolted/detachable)
- CableGland: housing side (bolted/detachable)

### E01 Vertical Pressure Tank
External: Top and side DN100 PN16
- Legs: welded to shell, floor contact (fixed)
- Shell: cylinder and two heads (fixed)
- Nozzle_Top: on top head (fixed)
- Flange_Top: socket TOP (fixed)
- Nozzle_Side: on shell (fixed)
- Flange_Side: socket SIDE (fixed)
- Manway: shell (bolted/detachable)
- DrainPlug: bottom head (removable)

### E02 Horizontal Storage Tank
External: Top and end DN100 PN16
- Saddles: floor contact (fixed)
- Shell: cylinder and two heads (fixed)
- Nozzle_Top: on shell (fixed)
- Flange_Top: socket TOP (fixed)
- Nozzle_End: on end head (fixed)
- Flange_End: socket END (fixed)
- Ladder: Stage 3+ correction: add brackets to shell (bolted/detachable)
- LadderBrackets: ladder to shell (required) (fixed)
- Manway: shell top (bolted/detachable)

### E03 Chemical Storage Container
External: IBC-style; bottom drain, not DN system
- Pallet: floor contact (fixed)
- Bottle: sits inside cage on Pallet (removable)
- Cage: bolted to Pallet (bolted/detachable)
- FillCap: screwed on Bottle (removable)
- DrainValve: bottom front, not DN (bolted/detachable)

### E04 Industrial Filter Housing
External: Inlet and outlet DN100 PN16
- BasePlate: floor anchor (fixed)
- Legs: base to shell (fixed)
- Shell: filter vessel (fixed)
- ClampRing: holds Lid (bolted/detachable)
- Lid: for cartridge service (removable)
- Nozzle_In: on shell (fixed)
- Flange_In: socket IN (fixed)
- Nozzle_Out: on shell (fixed)
- Flange_Out: socket OUT (fixed)
- FilterCartridge: internal (removable)

### E05 Water Treatment Vessel
External: Inlet and outlet DN100 PN16
- Skid: floor contact (fixed)
- Vessel_1: on Skid (bolted/detachable)
- Vessel_2: on Skid (bolted/detachable)
- Vessel_3: on Skid (bolted/detachable)
- Header_In: joins vessel tops (bolted/detachable)
- Flange_In: socket IN (fixed)
- Header_Out: lower manifold (bolted/detachable)
- Flange_Out: socket OUT (fixed)
- PanelPost: on Skid (fixed)
- ControlBox: on PanelPost (bolted/detachable)
- VesselSupports: vessel to skid (fixed)
- OutletBranches: vessel to Header_Out (fixed)

### F01 Cable Reel
External: Free standing
- SideDiscs: on drum (fixed)
- Legs: frame (fixed)
- Drum: rotates on Y (moving)
- Axle: through drum (fixed)
- FootBars: floor contact (fixed)
- Cable: wound on drum (moving)
- CrankHandle: on disc (moving)

### F02 Industrial Work Light
External: Free standing tripod
- TripodLegs: fold at hub (moving)
- Mast: telescopic (moving)
- Crossbar: on Mast (bolted/detachable)
- LampHousing_L: on Crossbar (bolted/detachable)
- Lens_L: front of housing (bolted/detachable)
- LampHousing_R: on Crossbar (bolted/detachable)
- Lens_R: front of housing (bolted/detachable)
- PowerCable: along Mast (removable)

### F03 Emergency Power Box
External: Wall mounted
- BoxBody: wall back plane (fixed)
- Door: hinged (moving)
- Handle: on Door (moving)
- WarningSymbol: on Door (decal at texture stage) (fixed)
- Hinges: door to body (fixed)
- Sockets: interior (bolted/detachable)

### F04 Wall-mounted Hose Reel
External: Wall mounted
- WallBracket: wall back plane (bolted/detachable)
- ReelDiscs: rotate on Y (moving)
- Drum: with discs (moving)
- Hub: on WallBracket (fixed)
- Hose: from drum (moving)
- Nozzle: hose end (removable)
- CrankHandle: on front disc (moving)

### F05 Industrial Safety Cabinet
External: Free standing
- Plinth: floor contact (fixed)
- CabinetBody: on Plinth (fixed)
- Door_L: hinged (moving)
- Handle_L: on Door_L (moving)
- Door_R: hinged (moving)
- Handle_R: on Door_R (moving)
- WarningSymbol: decal at texture stage (fixed)
- Hinges: doors to body (fixed)
- Shelves: interior (bolted/detachable)

## Open decisions
- Gaskets: the Stage 02 mockup shows them, Stage 01 has none. Adding them changes face-to-face stack-up.
- A02 air outlet, A03 exhaust/power, E03 drain and electrical cable entries have no socket yet.
