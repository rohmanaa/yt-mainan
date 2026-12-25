# ST001 · Stage 08 · Final QC

**Overall: PENDING. The final Stage 05 video is not in the repository and was not inspected.**

| Check | Result |
|---|---|
| 3840×2160, 16:9 | Not inspected |
| 30 fps, 10 s | Not inspected (the .blend has frames 1–300) |
| H.264, Rec.709 | Not inspected |
| No audio | Not inspected |
| Artifacts, flicker, loop | Not inspected |
| Composition and quality | Not inspected on video; only the v6 854×480 still was viewed |

## Observed in existing files
- The v6 still matches the Master Visual's composition: ribbons, large glass sphere, four small spheres, reflective floor. Warm floor light is weaker than in the Master.
- Repository notes still say Stage 04 v6 QC is not passed and Stage 05 is locked. Confirm that the video on your PC was rendered from an approved scene, and which .blend was used.
- The .blend uses the Filmic view transform. Check the video's colour tags (Rec.709).
- The v6 notes say ribbon self-intersection was not tested: watch the folds closely.

## To finish
Run on your PC (needs ffprobe): `python scripts/ST001_stage08_package.py PATH_TO_VIDEO`
Then watch the whole video at 100% size, loop included.
