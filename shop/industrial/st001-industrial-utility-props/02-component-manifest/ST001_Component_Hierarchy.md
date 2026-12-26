# ST001 Component Hierarchy

Target structure for Stage 3+. Stage 01 blockouts are one mesh per asset; the split below is **planned**, not yet applied to any .blend.

`ST001_Assets` > `ST001_<Group>` > `ST001_<ID>_<Name>`. The root object keeps the Stage 01 name (empty or main mesh at the pivot); every component and socket is its direct child.

## Industrial Machinery

### A01 Centrifugal Water Pump
Collection `ST001_A01_CentrifugalWaterPump` · root `SM_ST001_A01_CentrifugalWaterPump`

- `SM_ST001_A01_BaseFrame` — fixed: floor anchor
- `SM_ST001_A01_Motor` — bolted/detachable: bolted to BaseFrame via MotorFoot
- `SM_ST001_A01_MotorFoot` — fixed: welded to BaseFrame
- `SM_ST001_A01_DriveShaft` — moving: rotates on X, motor to volute
- `SM_ST001_A01_VoluteCasing` — bolted/detachable: bolted to VoluteFoot
- `SM_ST001_A01_VoluteFoot` — fixed: on BaseFrame
- `SM_ST001_A01_SuctionNozzle` — fixed: integral with casing
- `SM_ST001_A01_Flange_Suction` — fixed: socket SUCTION
- `SM_ST001_A01_DischargeNeck` — fixed: integral with casing
- `SM_ST001_A01_Flange_Discharge` — fixed: socket DISCHARGE
- `SM_ST001_A01_CouplingGuard` — bolted/detachable, **planned**: covers DriveShaft
- `SM_ST001_A01_TerminalBox` — bolted/detachable, **planned**: on Motor
- `SOCKET_A01_DISCHARGE` — socket (empty)
- `SOCKET_A01_SUCTION` — socket (empty)

### A02 Industrial Air Compressor
Collection `ST001_A02_IndustrialAirCompressor` · root `SM_ST001_A02_IndustrialAirCompressor`

- `SM_ST001_A02_ReceiverTank` — fixed: shell and two heads
- `SM_ST001_A02_FootRollers` — bolted/detachable: under ReceiverTank (contact to be designed)
- `SM_ST001_A02_DeckPlate` — fixed: welded to tank
- `SM_ST001_A02_Motor` — bolted/detachable: on DeckPlate
- `SM_ST001_A02_CompressorHeads` — bolted/detachable: on DeckPlate
- `SM_ST001_A02_DischargeLine` — bolted/detachable: tank to head
- `SM_ST001_A02_DriveBelt` — moving, **planned**: motor to compressor
- `SM_ST001_A02_BeltGuard` — bolted/detachable, **planned**: on DeckPlate
- `SM_ST001_A02_PressureSwitch` — bolted/detachable, **planned**: on tank

### A03 Diesel Generator
Collection `ST001_A03_DieselGenerator` · root `SM_ST001_A03_DieselGenerator`

- `SM_ST001_A03_SkidBase` — fixed: floor contact
- `SM_ST001_A03_Enclosure` — fixed: on SkidBase
- `SM_ST001_A03_AccessDoors` — moving: hinged to Enclosure
- `SM_ST001_A03_Louvres` — fixed: in left door
- `SM_ST001_A03_ControlPanel` — bolted/detachable: front face
- `SM_ST001_A03_ExhaustStack` — bolted/detachable: roof flange
- `SM_ST001_A03_DoorHinges` — fixed, **planned**: door to Enclosure
- `SM_ST001_A03_DoorHandles` — bolted/detachable, **planned**: on AccessDoors
- `SM_ST001_A03_PowerOutlet` — bolted/detachable, **planned**: cable interface

### A04 Industrial Cooling Unit
Collection `ST001_A04_IndustrialCoolingUnit` · root `SM_ST001_A04_IndustrialCoolingUnit`

- `SM_ST001_A04_BaseFrame` — fixed: floor contact
- `SM_ST001_A04_Casing` — fixed: on BaseFrame
- `SM_ST001_A04_FanShrouds` — bolted/detachable: roof of Casing
- `SM_ST001_A04_FanDiscs` — moving: proxy for three rotors, rotate on Z
- `SM_ST001_A04_CoilLouvres` — fixed: front face
- `SM_ST001_A04_FanGuards` — bolted/detachable, **planned**: over shrouds
- `SM_ST001_A04_ServicePanel` — bolted/detachable, **planned**: removable side panel

### A05 Ventilation Fan
Collection `ST001_A05_VentilationFan` · root `SM_ST001_A05_VentilationFan`

- `SM_ST001_A05_Frame` — fixed: wall opening 1000x1000
- `SM_ST001_A05_HubMotor` — bolted/detachable: held by GuardSpokes
- `SM_ST001_A05_Blades` — moving: rotate on Y about hub
- `SM_ST001_A05_GuardRings` — bolted/detachable: front of Frame
- `SM_ST001_A05_GuardSpokes` — bolted/detachable: frame to hub
- `SM_ST001_A05_MountingHoles` — fixed, **planned**: frame corners

## Electrical Systems

### B01 Main Electrical Control Cabinet
Collection `ST001_B01_MainElectricalControlCabinet` · root `SM_ST001_B01_MainElectricalControlCabinet`

- `SM_ST001_B01_Plinth` — fixed: floor anchor, cable entry below
- `SM_ST001_B01_CabinetBody` — fixed: on Plinth
- `SM_ST001_B01_Door_L` — moving: hinge on left edge
- `SM_ST001_B01_Handle_L` — moving: on Door_L
- `SM_ST001_B01_Door_R` — moving: hinge on right edge
- `SM_ST001_B01_Handle_R` — moving: on Door_R
- `SM_ST001_B01_IndicatorLamps` — bolted/detachable: through Door_L
- `SM_ST001_B01_HMIScreen` — bolted/detachable: front of Door_L
- `SM_ST001_B01_Hinges` — fixed, **planned**: doors to body
- `SM_ST001_B01_TerminalRails` — bolted/detachable, **planned**: interior
- `SM_ST001_B01_CableGlandPlate` — bolted/detachable, **planned**: under body

### B02 Distribution Panel
Collection `ST001_B02_DistributionPanel` · root `SM_ST001_B02_DistributionPanel`

- `SM_ST001_B02_CabinetBody` — fixed: wall back plane
- `SM_ST001_B02_Door` — moving: hinged to body
- `SM_ST001_B02_Handle` — moving: on Door
- `SM_ST001_B02_IndicatorLamps` — bolted/detachable: through Door
- `SM_ST001_B02_Hinges` — fixed, **planned**: door to body
- `SM_ST001_B02_MountingLugs` — bolted/detachable, **planned**: back face
- `SM_ST001_B02_TerminalStrip` — bolted/detachable, **planned**: interior
- `SM_ST001_B02_CableGlands` — bolted/detachable, **planned**: bottom

### B03 Transformer Unit
Collection `ST001_B03_TransformerUnit` · root `SM_ST001_B03_TransformerUnit`

- `SM_ST001_B03_BaseFrame` — fixed: floor contact
- `SM_ST001_B03_MainTank` — fixed: on BaseFrame
- `SM_ST001_B03_RadiatorFins` — fixed: front and rear of MainTank
- `SM_ST001_B03_Bushings` — bolted/detachable: three, on tank lid
- `SM_ST001_B03_TerminalCaps` — bolted/detachable, **planned**: top of Bushings
- `SM_ST001_B03_LiftingLugs` — fixed, **planned**: tank lid
- `SM_ST001_B03_EarthTerminal` — bolted/detachable, **planned**: tank base

### B04 Industrial Junction Box
Collection `ST001_B04_IndustrialJunctionBox` · root `SM_ST001_B04_IndustrialJunctionBox`

- `SM_ST001_B04_BoxBody` — fixed: wall back plane
- `SM_ST001_B04_Cover` — bolted/detachable: screwed to body
- `SM_ST001_B04_CoverLatch` — moving: on Cover
- `SM_ST001_B04_CableGlands` — bolted/detachable: bottom of body
- `SM_ST001_B04_TerminalBlock` — bolted/detachable, **planned**: interior
- `SM_ST001_B04_CoverScrews` — bolted/detachable, **planned**: cover corners

### B05 Cable Distribution Cabinet
Collection `ST001_B05_CableDistributionCabinet` · root `SM_ST001_B05_CableDistributionCabinet`

- `SM_ST001_B05_Plinth` — fixed: floor anchor
- `SM_ST001_B05_CabinetBody` — fixed: on Plinth
- `SM_ST001_B05_Door_L` — moving: hinged
- `SM_ST001_B05_Handle_L` — moving: on Door_L
- `SM_ST001_B05_Door_R` — moving: hinged
- `SM_ST001_B05_Handle_R` — moving: on Door_R
- `SM_ST001_B05_CableConduits` — bolted/detachable: floor to cabinet front
- `SM_ST001_B05_Hinges` — fixed, **planned**: doors to body
- `SM_ST001_B05_ConduitClamps` — bolted/detachable, **planned**: conduit to door frame
- `SM_ST001_B05_BusbarTerminals` — bolted/detachable, **planned**: interior

## Pipe Systems

### C01 Straight Flanged Pipe
Collection `ST001_C01_StraightFlangedPipe` · root `SM_ST001_C01_StraightFlangedPipe`

- `SM_ST001_C01_PipeBody` — fixed: OD 114.3 wall 3.6 (solid in blockout)
- `SM_ST001_C01_Flange_P1` — fixed: socket P1
- `SM_ST001_C01_Flange_P2` — fixed: socket P2
- `SM_ST001_C01_GaugeBoss` — fixed: G1/2 at mid-span, socket GAUGE
- `SM_ST001_C01_GaugePlug` — removable: separate child object, remove to fit D04
- `SOCKET_C01_GAUGE` — socket (empty)
- `SOCKET_C01_P1` — socket (empty)
- `SOCKET_C01_P2` — socket (empty)

### C02 90 Degree Pipe Elbow
Collection `ST001_C02_90DegreePipeElbow` · root `SM_ST001_C02_90DegreePipeElbow`

- `SM_ST001_C02_ElbowBody` — fixed: 90 deg bend, centre-to-face 250
- `SM_ST001_C02_Flange_P1` — fixed: socket P1
- `SM_ST001_C02_Flange_P2` — fixed: socket P2
- `SOCKET_C02_P1` — socket (empty)
- `SOCKET_C02_P2` — socket (empty)

### C03 T-Junction Pipe
Collection `ST001_C03_TJunctionPipe` · root `SM_ST001_C03_TJunctionPipe`

- `SM_ST001_C03_TeeRun` — fixed: straight run
- `SM_ST001_C03_TeeBranch` — fixed: welded to run
- `SM_ST001_C03_Flange_P1` — fixed: socket P1
- `SM_ST001_C03_Flange_P2` — fixed: socket P2
- `SM_ST001_C03_Flange_P3` — fixed: socket P3
- `SOCKET_C03_P1` — socket (empty)
- `SOCKET_C03_P2` — socket (empty)
- `SOCKET_C03_P3` — socket (empty)

### C04 Pipe Reducer
Collection `ST001_C04_PipeReducer` · root `SM_ST001_C04_PipeReducer`

- `SM_ST001_C04_ReducerBody` — fixed: two necks and concentric cone
- `SM_ST001_C04_Flange_P1_DN100` — fixed: socket P1
- `SM_ST001_C04_Flange_P2_DN80` — fixed: socket P2
- `SOCKET_C04_P1` — socket (empty)
- `SOCKET_C04_P2` — socket (empty)

### C05 Cross Connector
Collection `ST001_C05_CrossConnector` · root `SM_ST001_C05_CrossConnector`

- `SM_ST001_C05_CrossRun` — fixed: X run
- `SM_ST001_C05_CrossBranch` — fixed: Z run
- `SM_ST001_C05_Flange_P1` — fixed: socket P1
- `SM_ST001_C05_Flange_P2` — fixed: socket P2
- `SM_ST001_C05_Flange_P3` — fixed: socket P3
- `SM_ST001_C05_Flange_P4` — fixed: socket P4
- `SOCKET_C05_P1` — socket (empty)
- `SOCKET_C05_P2` — socket (empty)
- `SOCKET_C05_P3` — socket (empty)
- `SOCKET_C05_P4` — socket (empty)

## Valves & Instruments

### D01 Gate Valve
Collection `ST001_D01_GateValve` · root `SM_ST001_D01_GateValve`

- `SM_ST001_D01_Flange_P1` — fixed: socket P1
- `SM_ST001_D01_Flange_P2` — fixed: socket P2
- `SM_ST001_D01_ValveBody` — fixed: body and gate chest
- `SM_ST001_D01_Bonnet` — bolted/detachable: bolted to body
- `SM_ST001_D01_Yoke` — bolted/detachable: on bonnet
- `SM_ST001_D01_Stem` — moving: translates on Z
- `SM_ST001_D01_Handwheel` — moving: rotates about Z, on Stem
- `SM_ST001_D01_Gate` — moving, **planned**: internal wedge
- `SOCKET_D01_P1` — socket (empty)
- `SOCKET_D01_P2` — socket (empty)

### D02 Butterfly Valve
Collection `ST001_D02_ButterflyValve` · root `SM_ST001_D02_ButterflyValve`

- `SM_ST001_D02_Flange_P1` — fixed: socket P1
- `SM_ST001_D02_Flange_P2` — fixed: socket P2
- `SM_ST001_D02_ValveBody` — fixed: between flanges
- `SM_ST001_D02_Neck` — fixed: neck and actuator pad
- `SM_ST001_D02_Stem` — moving: rotates about Z
- `SM_ST001_D02_Lever` — moving: fixed to Stem
- `SM_ST001_D02_LeverGrip` — moving: on Lever (check attachment)
- `SM_ST001_D02_Disc` — moving, **planned**: internal, on Stem
- `SOCKET_D02_P1` — socket (empty)
- `SOCKET_D02_P2` — socket (empty)

### D03 Pressure Relief Valve
Collection `ST001_D03_PressureReliefValve` · root `SM_ST001_D03_PressureReliefValve`

- `SM_ST001_D03_Flange_Inlet` — fixed: socket INLET
- `SM_ST001_D03_InletBody` — fixed: inlet leg and chamber
- `SM_ST001_D03_OutletBranch` — fixed: to outlet
- `SM_ST001_D03_Flange_Outlet` — fixed: socket OUTLET
- `SM_ST001_D03_SpringBonnet` — bolted/detachable: on chamber
- `SM_ST001_D03_Cap` — removable: on bonnet
- `SM_ST001_D03_TestLever` — moving, **planned**: on cap
- `SM_ST001_D03_SpringAndDisc` — moving, **planned**: internal
- `SOCKET_D03_INLET` — socket (empty)
- `SOCKET_D03_OUTLET` — socket (empty)

### D04 Pressure Gauge
Collection `ST001_D04_PressureGauge` · root `SM_ST001_D04_PressureGauge`

- `SM_ST001_D04_ThreadStem` — fixed: G1/2, engages 14 mm into C01 boss
- `SM_ST001_D04_HexNut` — fixed: wrench flat
- `SM_ST001_D04_Neck` — fixed: hex to case
- `SM_ST001_D04_Case` — fixed: dial 100
- `SM_ST001_D04_Lens` — bolted/detachable: front of case
- `SM_ST001_D04_Needle` — moving: pivot at dial centre
- `SM_ST001_D04_DialPlate` — fixed, **planned**: inside case
- `SOCKET_D04_STEM` — socket (empty)

### D05 Flow Meter
Collection `ST001_D05_FlowMeter` · root `SM_ST001_D05_FlowMeter`

- `SM_ST001_D05_Flange_P1` — fixed: socket P1
- `SM_ST001_D05_Flange_P2` — fixed: socket P2
- `SM_ST001_D05_MeterBody` — fixed: between flanges
- `SM_ST001_D05_TransmitterNeck` — fixed: on body
- `SM_ST001_D05_MeterHousing` — bolted/detachable: on neck
- `SM_ST001_D05_Display` — bolted/detachable: front of housing
- `SM_ST001_D05_CableGland` — bolted/detachable, **planned**: housing side
- `SOCKET_D05_P1` — socket (empty)
- `SOCKET_D05_P2` — socket (empty)

## Industrial Storage

### E01 Vertical Pressure Tank
Collection `ST001_E01_VerticalPressureTank` · root `SM_ST001_E01_VerticalPressureTank`

- `SM_ST001_E01_Legs` — fixed: welded to shell, floor contact
- `SM_ST001_E01_Shell` — fixed: cylinder and two heads
- `SM_ST001_E01_Nozzle_Top` — fixed: on top head
- `SM_ST001_E01_Flange_Top` — fixed: socket TOP
- `SM_ST001_E01_Nozzle_Side` — fixed: on shell
- `SM_ST001_E01_Flange_Side` — fixed: socket SIDE
- `SM_ST001_E01_Manway` — bolted/detachable, **planned**: shell
- `SM_ST001_E01_DrainPlug` — removable, **planned**: bottom head
- `SOCKET_E01_SIDE` — socket (empty)
- `SOCKET_E01_TOP` — socket (empty)

### E02 Horizontal Storage Tank
Collection `ST001_E02_HorizontalStorageTank` · root `SM_ST001_E02_HorizontalStorageTank`

- `SM_ST001_E02_Saddles` — fixed: floor contact
- `SM_ST001_E02_Shell` — fixed: cylinder and two heads
- `SM_ST001_E02_Nozzle_Top` — fixed: on shell
- `SM_ST001_E02_Flange_Top` — fixed: socket TOP
- `SM_ST001_E02_Nozzle_End` — fixed: on end head
- `SM_ST001_E02_Flange_End` — fixed: socket END
- `SM_ST001_E02_Ladder` — bolted/detachable: Stage 3+ correction: add brackets to shell
- `SM_ST001_E02_LadderBrackets` — fixed, **planned**: ladder to shell (required)
- `SM_ST001_E02_Manway` — bolted/detachable, **planned**: shell top
- `SOCKET_E02_END` — socket (empty)
- `SOCKET_E02_TOP` — socket (empty)

### E03 Chemical Storage Container
Collection `ST001_E03_ChemicalStorageContainer` · root `SM_ST001_E03_ChemicalStorageContainer`

- `SM_ST001_E03_Pallet` — fixed: floor contact
- `SM_ST001_E03_Bottle` — removable: sits inside cage on Pallet
- `SM_ST001_E03_Cage` — bolted/detachable: bolted to Pallet
- `SM_ST001_E03_FillCap` — removable: screwed on Bottle
- `SM_ST001_E03_DrainValve` — bolted/detachable: bottom front, not DN

### E04 Industrial Filter Housing
Collection `ST001_E04_IndustrialFilterHousing` · root `SM_ST001_E04_IndustrialFilterHousing`

- `SM_ST001_E04_BasePlate` — fixed: floor anchor
- `SM_ST001_E04_Legs` — fixed: base to shell
- `SM_ST001_E04_Shell` — fixed: filter vessel
- `SM_ST001_E04_ClampRing` — bolted/detachable: holds Lid
- `SM_ST001_E04_Lid` — removable: for cartridge service
- `SM_ST001_E04_Nozzle_In` — fixed: on shell
- `SM_ST001_E04_Flange_In` — fixed: socket IN
- `SM_ST001_E04_Nozzle_Out` — fixed: on shell
- `SM_ST001_E04_Flange_Out` — fixed: socket OUT
- `SM_ST001_E04_FilterCartridge` — removable, **planned**: internal
- `SOCKET_E04_IN` — socket (empty)
- `SOCKET_E04_OUT` — socket (empty)

### E05 Water Treatment Vessel
Collection `ST001_E05_WaterTreatmentVessel` · root `SM_ST001_E05_WaterTreatmentVessel`

- `SM_ST001_E05_Skid` — fixed: floor contact
- `SM_ST001_E05_Vessel_1` — bolted/detachable: on Skid
- `SM_ST001_E05_Vessel_2` — bolted/detachable: on Skid
- `SM_ST001_E05_Vessel_3` — bolted/detachable: on Skid
- `SM_ST001_E05_Header_In` — bolted/detachable: joins vessel tops
- `SM_ST001_E05_Flange_In` — fixed: socket IN
- `SM_ST001_E05_Header_Out` — bolted/detachable: lower manifold
- `SM_ST001_E05_Flange_Out` — fixed: socket OUT
- `SM_ST001_E05_PanelPost` — fixed: on Skid
- `SM_ST001_E05_ControlBox` — bolted/detachable: on PanelPost
- `SM_ST001_E05_VesselSupports` — fixed, **planned**: vessel to skid
- `SM_ST001_E05_OutletBranches` — fixed, **planned**: vessel to Header_Out
- `SOCKET_E05_IN` — socket (empty)
- `SOCKET_E05_OUT` — socket (empty)

## Utility Accessories

### F01 Cable Reel
Collection `ST001_F01_CableReel` · root `SM_ST001_F01_CableReel`

- `SM_ST001_F01_SideDiscs` — fixed: on drum
- `SM_ST001_F01_Legs` — fixed: frame
- `SM_ST001_F01_Drum` — moving: rotates on Y
- `SM_ST001_F01_Axle` — fixed: through drum
- `SM_ST001_F01_FootBars` — fixed: floor contact
- `SM_ST001_F01_Cable` — moving, **planned**: wound on drum
- `SM_ST001_F01_CrankHandle` — moving, **planned**: on disc

### F02 Industrial Work Light
Collection `ST001_F02_IndustrialWorkLight` · root `SM_ST001_F02_IndustrialWorkLight`

- `SM_ST001_F02_TripodLegs` — moving: fold at hub
- `SM_ST001_F02_Mast` — moving: telescopic
- `SM_ST001_F02_Crossbar` — bolted/detachable: on Mast
- `SM_ST001_F02_LampHousing_L` — bolted/detachable: on Crossbar
- `SM_ST001_F02_Lens_L` — bolted/detachable: front of housing
- `SM_ST001_F02_LampHousing_R` — bolted/detachable: on Crossbar
- `SM_ST001_F02_Lens_R` — bolted/detachable: front of housing
- `SM_ST001_F02_PowerCable` — removable, **planned**: along Mast

### F03 Emergency Power Box
Collection `ST001_F03_EmergencyPowerBox` · root `SM_ST001_F03_EmergencyPowerBox`

- `SM_ST001_F03_BoxBody` — fixed: wall back plane
- `SM_ST001_F03_Door` — moving: hinged
- `SM_ST001_F03_Handle` — moving: on Door
- `SM_ST001_F03_WarningSymbol` — fixed: on Door (decal at texture stage)
- `SM_ST001_F03_Hinges` — fixed, **planned**: door to body
- `SM_ST001_F03_Sockets` — bolted/detachable, **planned**: interior

### F04 Wall-mounted Hose Reel
Collection `ST001_F04_WallmountedHoseReel` · root `SM_ST001_F04_WallmountedHoseReel`

- `SM_ST001_F04_WallBracket` — bolted/detachable: wall back plane
- `SM_ST001_F04_ReelDiscs` — moving: rotate on Y
- `SM_ST001_F04_Drum` — moving: with discs
- `SM_ST001_F04_Hub` — fixed: on WallBracket
- `SM_ST001_F04_Hose` — moving: from drum
- `SM_ST001_F04_Nozzle` — removable: hose end
- `SM_ST001_F04_CrankHandle` — moving, **planned**: on front disc

### F05 Industrial Safety Cabinet
Collection `ST001_F05_IndustrialSafetyCabinet` · root `SM_ST001_F05_IndustrialSafetyCabinet`

- `SM_ST001_F05_Plinth` — fixed: floor contact
- `SM_ST001_F05_CabinetBody` — fixed: on Plinth
- `SM_ST001_F05_Door_L` — moving: hinged
- `SM_ST001_F05_Handle_L` — moving: on Door_L
- `SM_ST001_F05_Door_R` — moving: hinged
- `SM_ST001_F05_Handle_R` — moving: on Door_R
- `SM_ST001_F05_WarningSymbol` — fixed: decal at texture stage
- `SM_ST001_F05_Hinges` — fixed, **planned**: doors to body
- `SM_ST001_F05_Shelves` — bolted/detachable, **planned**: interior

