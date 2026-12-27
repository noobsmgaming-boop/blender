# CINEMATIC CRASH — Blender project starter

A procedural Blender scene starter for a 3D cinematic car-crash short.

## What this creates
- Procedural highway, lane markings and concrete barriers
- Red sports-car blockout with separate body parts, wheels, glass and bumper
- Animated approach, impact turn, bumper separation and debris arcs
- Skid-mark curves, emissive sparks and smoke-puff placeholders
- Procedural road/paint surface bump, cinematic lights, camera tracking
- Motion blur, depth of field, AgX color management and compositor glow
- Saves `CINEMATIC_CRASH.blend` and renders a hero-frame preview

## Requirements
- Blender 3.6+ (Blender 4.x recommended)
- 8 GB RAM can open the starter, but keep preview resolution at 50% and close other apps.
- 256 GB storage: keep the project cache and renders on a drive with free space.

## Run on Windows
1. Install Blender from https://www.blender.org/download/
2. Open PowerShell in this repository.
3. Run (adjust the executable path if needed):

```powershell
& "C:\Program Files\Blender Foundation\Blender 4.5\blender.exe" -b --python projects/cinematic_crash/build_scene.py
```

## Run on Linux/macOS

```bash
blender -b --python projects/cinematic_crash/build_scene.py
```

The script creates:
- `CINEMATIC_CRASH.blend`
- `renders/hero_frame.png`

## Important production notes
This is a procedural **starter/blockout**, not a finished photogrammetry-quality film. The car is generated from primitives, smoke is represented by fast preview-friendly animated puffs, and debris is keyframed. For the final film:
1. Replace the blockout car with a properly licensed detailed vehicle model.
2. Add a licensed HDRI and scanned road/environment assets.
3. Build a real Mantaflow smoke simulation and bake it.
4. Add more detailed glass shards, metal fragments, suspension and wheel motion.
5. Render shot-by-shot. For an 8 GB RAM machine, use Eevee first; use Cycles only for short final shots if hardware allows.

All downloaded assets must have a license that permits your intended use.
