# ST001 · Stage 04 v2 · Visual correction

**QC status: NOT PASSED. Awaiting visual approval. Stage 05 locked.**

## Run (from the project root, Python with bpy 4.5)
    python scripts/ST001_stage04_v2_build.py -- --still NAME.png --frame 1 --samples 64
    python scripts/ST001_stage04_v2_check.py
Source: blender/ST001_stage04.blend (read only). Output: blender/ST001_stage04_v2.blend.

## Corrections
- Ribbons rebuilt as layered bands with varied width and depth, gold edges and fine chrome rails.
- Champagne gold made visible, emission strength 0.40.
- Hollow optical glass spheres, repositioned to the Master layout; gold filament in the hero.
- New area lights, reflection-only studio strips, navy backdrop, bloom.
- Reflective floor with light cards, streaks and a glow under the hero.
- Camera static (the earlier dolly-in and orbit removed).
- New periodic motion: ribbon wave by shape keys, three spheres float; hero and lower-left sphere rest.

## Art-direction shortcuts (not physically accurate)
- Ribbons, rails and floor lights are hidden from transmission rays.
- Floor streaks and hero glow are emissive shapes.

## Remaining differences from the Master Visual
- Ribbons look flatter and less liquid; warm highlights are weaker.
- Small spheres have bright bands instead of dark centres with crisp rims.
- Hero interior has horizontal banding.
- Floor shows vertical smears and thin streaks, little true ribbon reflection.

## Checks
- Geometry, 300 frames: 0 ribbon intersections, camera static, vertex step 300->1 = 0.0044 (same as other steps).
- Stills reviewed: frames 1 and 151 at 854x480.
- 480p animation not rendered (waits for visual approval). No 4K render.
