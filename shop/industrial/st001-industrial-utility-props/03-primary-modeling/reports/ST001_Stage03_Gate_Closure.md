# ST001 Stage 03 revision gate

Data: `ST001_Gate_Checks.json`, `ST001_Body_vs_Envelope_Dimensions.csv`. Script: `scripts/gate_checks.py`.

| Item | Result |
|---|---|
| B05 doors | Clear 0-120 deg (see `motion/`). |
| D02 wrench access | Ring-spanner pockets (r 19 x 30 mm) in ValveBody behind all 16 heads. Test ring 13.5-18 mm x 12 mm: clear. |
| D05 wrench access (new finding) | Same defect and same correction in MeterBody. |
| D04 lens | Geometry unchanged; transparent gauge glass is assigned in Stage 04. |
| Body vs envelope | Separate columns in the CSV. "Main body" parts are listed per row and need your approval. |
| Handwheel, levers, fans, cranks | Clear over the tested range after the F01 correction. |
| F01 crank (new finding) | Disc-mounted crank struck the legs at 90 deg. It is now keyed to the outboard axle end. Envelope depth changes; see the dimension report. |

Sockets and flange dimensions are unchanged.

Limits: rigid rotation in 1 or 5 deg steps. Coaxial mates (stem, axle, cap, motor hub, hose) are excluded, so bearing fit is not tested.
D01 stem rise, A01 shaft, belt drive, telescopic mast and tripod folding are not tested. The spanner test is geometric only and does not model tool handle swing.
