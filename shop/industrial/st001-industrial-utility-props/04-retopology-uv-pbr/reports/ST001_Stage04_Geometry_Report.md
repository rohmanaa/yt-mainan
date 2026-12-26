# Geometry and polygon report (pilot)

| Asset | Triangles | Faces before/after | N-gons before/after | Quads after | Tri faces after | Non-manifold | Zero area |
|---|---|---|---|---|---|---|---|
| A05 | 11336 | 4736/6347 | 668/0 | 4989 | 1358 | 0 | 0 |
| B04 | 2708 | 1004/1579 | 30/0 | 1129 | 450 | 0 | 0 |
| C01 | 8704 | 2783/4991 | 144/0 | 3713 | 1278 | 0 | 0 |
| D04 | 2912 | 1073/1814 | 51/0 | 1098 | 716 | 0 | 0 |
| E04 | 13832 | 4963/7768 | 285/0 | 6064 | 1704 | 0 | 0 |
| F03 | 580 | 237/368 | 26/0 | 212 | 156 | 0 | 0 |

Method: automated limited dissolve, n-gon triangulation and triangle-to-quad joining, plus sharp-edge normals. This is topology cleanup, **not** hand retopology: edge flow around holes is still boolean-derived and triangle counts are unchanged. The high-poly source is the untouched Stage 03 blend. No new bevels were added (existing chamfers kept).
