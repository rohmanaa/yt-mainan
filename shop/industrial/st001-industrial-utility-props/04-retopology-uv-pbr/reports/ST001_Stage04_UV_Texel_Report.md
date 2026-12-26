# UV, stretch and texel density report (pilot revision 2)

| Asset | Tier | Target px/m | v1 px/m | Now px/m | Map | Fill % | Density CV % | Mean stretch | Area >1.5 stretch % | Overlap texels |
|---|---|---|---|---|---|---|---|---|---|---|
| A05 | Hero | 1500-2000 | 685 | 1552 | 4096 | 55.2 | 3.5 | 1.056 | 0.35 | 0 |
| B04 | Standard | 1000-1500 | 1637 | 1657 | 2048 | 75.2 | 3.6 | 1.187 | 0.05 | 0 |
| C01 | Hero | 1500-2000 | 1671 | 1764 | 2048 | 66.2 | 5.3 | 1.115 | 1.01 | 0 |
| D04 | Small, 2K requested | 800-1200 | 1482 | 6880 | 2048 | 65.6 | 5.8 | 1.118 | 3.39 | 0 |
| E04 | Hero | 1500-2000 | 803 | 1766 | 4096 | 69.3 | 4.9 | 1.11 | 0.44 | 0 |
| F03 | Standard | 1000-1500 | 1085 | 1094 | 2048 | 66.8 | 2.6 | 1.146 | 0.03 | 0 |

- B04 and C01 were accepted at their v1 density and remain at or above it.
- D04 is far above its accessory tier because a 2K map was requested for the dial. Its lens has no atlas space (untextured glass).
- A05 and E04: 4K maps, rebaked from geometry (not upscaled) with tighter concave packing. A05 housing UVs are cut into 8 sectors.
- Overlap is tested at texel centres at the final map size. AO is baked at half the map size (48 samples) to avoid grain.
