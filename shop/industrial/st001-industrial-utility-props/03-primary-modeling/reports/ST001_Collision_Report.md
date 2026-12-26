# ST001 Stage 03 - Collision and Intersection

Exact booleans on the saved meshes. Noise floor 5.0 mm3.

## Modular joints (10) + DN80 reducer check

| Joint | Socket gap mm | Penetration mm3 | Contact mm2 | Bolt hole offset mm | Result |
|---|---|---|---|---|---|
| C01.P2 -> D01.P1 | 0.0 | 0.0 | 10581 | 0.0 | PASS |
| D01.P2 -> C03.P1 | 0.0 | 0.0 | 10581 | 0.0 | PASS |
| C03.P3 -> D03.INLET | 0.0 | 0.0 | 10581 | 0.0 | PASS |
| C03.P2 -> D02.P1 | 0.0 | 0.0 | 10581 | 0.0 | PASS |
| D02.P2 -> D05.P1 | 0.0 | 0.0 | 10582 | 0.0 | PASS |
| D05.P2 -> C05.P1 | 0.0 | 0.0 | 10581 | 0.0 | PASS |
| C05.P2 -> C04.P1 | 0.0 | 0.0 | 10581 | 0.0 | PASS |
| C05.P3 -> C02.P1 | 0.0 | 0.0 | 10581 | 0.0 | PASS |
| C02.P2 -> C01.P1 | 0.0 | 0.0 | 10582 | 0.0 | PASS |
| C01.GAUGE -> D04.STEM | 0.0 | -0.0 | 243 | thread | PASS |
| C04.P2 -> A01.DISCHARGE (extra) | 0.0002 | 0.0 | 9583 | 0.0 | PASS |

- Non-adjacent interferences in the assembled line: 0 
- Gauge with C01 plug left in: 11974 mm3 overlap (the plug must be removed before fitting D04).
- Component pairs overlapping inside an asset: 0
- Touching pairs with boolean volume above the floor but mean depth <= 0.001 mm (float32 rounding on large faces): 2 {'F01': [{'a': 'Drum', 'b': 'SideDiscs', 'volume_mm3': 37.5, 'mean_depth_mm': 0.00014}], 'F03': [{'a': 'BoxBody', 'b': 'Door', 'volume_mm3': 6.8, 'mean_depth_mm': 0.00042}]}

Not tested: bolt installation / wrench space, handwheel, lever, door and fan swept-motion clearance.
