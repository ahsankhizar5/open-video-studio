---
name: blender-3d-animation
description: Headless Blender (D:\Tools\Blender\blender.exe) PBR/EEVEE 3D pipeline for importing Sketchfab GLB vehicles and beat-by-beat props, outdoor HDRI lighting, realistic shadows/AO, interior cutaways, keyframed mechanical animations, and native 1080x1920 rendering.
---

# Blender 3D Scene, Prop & PBR Animation

Use portable Blender on **`D:`** (keeps `C:` drive free):
```powershell
& 'D:\Tools\Blender\blender.exe' --background --python '<script.py>' -- <args>
```

## Quality Rules (No "Toy Car Spinning" Look!)
1. **True PBR Realism:** Use `BLENDER_EEVEE_NEXT` (Blender 4.2+) or `BLENDER_EEVEE` with:
   - World sky (`ShaderNodeTexSky`, Nishita physical sun & sky!) or crisp daytime HDRI
   - Enabled **Raytracing / Ambient Occlusion / Soft Shadows** (`shadow_resolution = 2048`)
   - Filmic / **AgX** color management (`view_transform = 'AgX'`, `look = 'AgX - Punchy'`)
   - Procedural/high-res PBR textures (roughness + bump/normal maps for asphalt, dirt, concrete, metal, fabric, rust)
2. **Every Spoken Prop Is Real & Animated:**
   - Import the hero `.glb` vehicle **plus separate `.glb` / modeled props** for every line in the storyboard (child seat, bucket seat, spray can, welding torch, tools, highway road, detached fenders/pipes, engine bay).
   - Animate **every action physically with keyframes**:
     - Parts dropping, bolting, sliding, or detaching with realistic gravity & bounce
     - Camera cutting cleanly to tight interior/underbody/rear/hood close-ups (hide roof/door meshes temporarily for crisp cabin shots like installing a child seat!)
     - Highway driving shots with scrolling road strips + spinning wheels + subtle suspension bounce
     - Welding spark particles / spray mist / exhaust smoke / dynamic color-shift shaders
3. **Native `1080×1920` Vertical Output:**
   - `scene.render.resolution_x = 1080`
   - `scene.render.resolution_y = 1920`
   - `scene.render.resolution_percentage = 100`
   - `scene.render.fps = 24` (or `30`)
   - Render each storyboard shot as a separate clip or image sequence into `D:\VideoStudio\temp\renders\shot_XX.mp4` so failed shots can be re-rendered independently without losing progress!
4. **Always Preview First:** Render 1 still keyframe per storyboard shot (`--preview`), combine into a contact sheet, and inspect with `read_file` BEFORE rendering full animation sequences.
