# QC report

| Check | Result |
|---|---|
| GLB, glTF, FBX, BLEND re-import in Blender 4.5 | Pass: same triangle count, size, 11 materials, 11 textures |
| Khronos glTF validator (GLB, glTF) | 0 errors, 0 warnings |
| Re-test from an extracted copy of the delivery ZIP | Pass (see zip_test.txt) |
| Other viewers or engines | Not tested |
| 15 previews at 3840 x 2160 | Pass |
| Cropping | Whole-car views uncropped; detail views are cropped on purpose |
| Visual quality | Issues: smeared window trim, paint bleed and floating-looking bars at the hood vents, soft textures |
| Mesh | Open mesh; 198 edges shared by more than 2 faces (overlapping solid parts); 0 degenerate faces |
| IP / commercial clearance | NOT cleared |
| GitHub commit and push | Not done: no push access, and the repo is public |
| Marketplace submission | Not done |
