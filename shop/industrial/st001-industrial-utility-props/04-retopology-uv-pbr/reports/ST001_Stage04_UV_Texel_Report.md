# UV and texel density report (pilot)

| Asset | Map size | px/m | Density CV % | Mean stretch | Area >1.5 stretch % | Fill % | Overlap texels |
|---|---|---|---|---|---|---|---|
| A05 | 2048 | 685 | 3.5 | 1.053 | 0.23 | 42.9 | 0 |
| B04 | 2048 | 1637 | 3.6 | 1.187 | 0.05 | 73.4 | 0 |
| C01 | 2048 | 1671 | 5.3 | 1.114 | 0.42 | 58.9 | 0 |
| D04 | 512 | 1482 | 5.4 | 1.098 | 2.77 | 61.6 | 0 |
| E04 | 2048 | 803 | 4.9 | 1.111 | 0.41 | 57.2 | 0 |
| F03 | 2048 | 1085 | 2.6 | 1.147 | 0.02 | 65.6 | 0 |

One 0-1 atlas per asset, no UDIM. Smart-projected islands (curved parts are split into several islands). Overlap is counted at texel centres. Size rule used: smallest of 512/1024/2048 reaching 900 px/m, capped at 2048, so A05 and E04 stay below that target. Density is not yet equal across assets; a pack-wide target needs your decision.
