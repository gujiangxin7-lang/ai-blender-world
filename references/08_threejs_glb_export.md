# Module 7 (Optional) — Blender to Three.js Clean GLB Export & Web Walkthrough

Directly distilled from the Douyin viral Blender → Three.js HSR station pipeline (`@泥嚎糕手`). Beginners who export raw `.blend` scenes straight to Three.js almost always suffer from **black models, flipped normals, giant/tiny scale, broken procedural materials, and sideways rotated buildings**.

Running `scripts/export_glb.py` enforces all 5 Blender-side rules automatically, and `templates/threejs_viewer/index.html` enforces all 3 Three.js-side rules automatically.

---

## 1. Blender-Side Pre-Export 5 Golden Rules (Automated in `scripts/export_glb.py`)

1. **Metric Units + Apply Rotation & Scale (`Ctrl+A`)**
   - Scene units locked to `METRIC`, `scale_length = 1.0`.
   - Before export, convert/duplicate exportable meshes cleanly and apply rotation & scale (`transform_apply(location=False, rotation=True, scale=True)`) on non-instanced objects (or bake instance transforms cleanly for glTF) so web scale never explodes.
2. **Pure Principled BSDF PBR Materials Only**
   - Procedural-only or Cycles/EEVEE-exclusive shader tricks (like complex multi-node snow masks or volumetric shaders) do NOT translate natively into glTF 2.0.
   - `export_glb.py` ensures every exported material has clean Principled BSDF `Base Color`, `Metallic`, `Roughness`, `Alpha`, and `Emission` values (or baked PBR image textures when baking is requested), so nothing renders pink or broken in Three.js.
3. **Strip Stray Scene Junk**
   - Export ONLY architectural & prop collections (`01_Site`, `03_Hero`, `04_Props`).
   - Exclude `02_Massing`, `05_Weather_Light`, `06_Cameras`, hidden helpers, empties, and particle fog boxes.
4. **Correct Coordinate System (`-Z Forward, +Y Up`)**
   - Export `.glb` with `export_format='GLB'` and `export_yup=True` so Blender's `+Z Up` maps cleanly to Three.js's `+Y Up` without buildings lying sideways!
5. **Do NOT Export Lights or Cameras**
   - Set `export_lights=False` and `export_cameras=False`. Lighting, HDR sky/PMREM environment, fog, weather particles, and camera controls belong strictly in Three.js code.

---

## 2. Three.js-Side Import 3 Golden Rules (Built into `templates/threejs_viewer/index.html`)

1. **Black Model ≠ Broken Model — Always Add Environment Lighting (`PMREMGenerator` / `HemisphereLight` + `DirectionalLight`)**
   - Metallic & architectural PBR materials (`MeshStandardMaterial`) look pitch black in Three.js without an `scene.environment` map or hemisphere/ambient fill light. Our viewer generates a procedural `RoomEnvironment` / sky PMREM map + directional sun with real-time shadows out of the box!
2. **Match PBR Channels (`MeshStandardMaterial`)**
   - `GLTFLoader` automatically maps Principled BSDF PBR materials to `THREE.MeshStandardMaterial`. Our viewer configures `ACESFilmicToneMapping`, `SRGBColorSpace`, shadow casting/receiving, and dynamic wet/snow roughness hooks.
3. **Control Interaction, Weather & Cinematic Tour in Three.js**
   - The bundled `index.html` includes:
     - **Orbit + WASD First-Person Walkthrough** toggle (run locally on `http://localhost:8080`, load `scene.glb` automatically!)
     - **Live Weather · Sky · Light Console (`P` key toggle)**: switch between `晴朗日落`, `金色时刻`, `晴空正午`, `细雨傍晚`, `霓虹雨夜`, `雪后夕阳`, `暴风雪`, `极光之夜` with real-time snow/rain particles and sky color gradients!
     - **Cinematic Tour Mode**: smooth scripted camera glide across key viewpoints + live FPS/frame-time HUD (so you can watch performance stay at 30–60 fps!).

---

## 3. Quick Launch Command

```powershell
cd out/web
python -m http.server 8080
# Open http://localhost:8080 in your browser!
```
