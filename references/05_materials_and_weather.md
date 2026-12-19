# Module 5 — Anti-Plastic PBR Materials, Weather & Cinematic Lighting

Most AI-generated 3D scenes look fake ("plastic CG toy") for **four concrete technical reasons**:
1. Pure saturated or `#FFFFFF` flat colors with zero micro-variation.
2. Uniform roughness (`Roughness = 0.5` everywhere) with zero surface breakup or specular contrast.
3. Flat overhead light with no warm/cool contrast and no interior light behind glass.
4. No weather-to-material coupling (snow scene with bare dry black roofs, or rain scene with bone-dry matte concrete).

`scripts/pbr_kit.py` and `scripts/weather_kit.py` eliminate all four automatically.

---

## 1. Anti-Plastic Albedo & Roughness Discipline

| Material Preset (`pbr_kit.get_material(name)`) | Base Albedo (Linear-Safe sRGB) | Metallic | Base Roughness | Micro-Detail |
| :--- | :--- | :--- | :--- | :--- |
| `concrete_arch` | Warm grey `(0.52, 0.50, 0.47)` | `0.0` | `0.62–0.78` | Dual-scale Noise bump + roughness breakup |
| `stone_travertine` | Cream-beige `(0.68, 0.63, 0.55)` | `0.0` | `0.48–0.65` | Subtle stone grain + mortar variation |
| `brick_campus` | Deep terracotta `(0.42, 0.17, 0.12)` | `0.0` | `0.72–0.85` | Procedural `ShaderNodeTexBrick` + bump |
| `plaza_granite` | Light cool grey `(0.58, 0.59, 0.61)` | `0.0` | `0.38–0.55` | Tile grid + puddle roughness hook |
| `asphalt_road` | Charcoal `(0.11, 0.115, 0.12)` | `0.0` | `0.58–0.75` | Aggregate grit + dynamic rain wetness |
| `metal_aluminum` | Brushed silver `(0.68, 0.70, 0.73)` | `0.90` | `0.26–0.36` | Fine anisotropic noise |
| `metal_dark_frame` | Gunmetal `(0.09, 0.10, 0.12)` | `0.85` | `0.32–0.42` | Curtain wall mullions & canopy trusses |
| `steel_rail` | Dark weathered steel `(0.26, 0.25, 0.24)` | `0.92` | `0.24–0.38` | Specular top rail glint |
| `glass_lowe` | Subtle blue-green tint `(0.55, 0.68, 0.74)` | `0.0` | `0.04` | High crisp Fresnel reflection + partial alpha/transmission |
| `train_white` | Satin ceramic white `(0.84, 0.85, 0.87)` | `0.10` | `0.18` | Clearcoat (`Coat Weight = 0.6`) |
| `train_gold_stripe` | CR400 champagne gold `(0.76, 0.58, 0.26)` | `0.85` | `0.22` | Iconic Fuxing accent band |
| `train_red_stripe` | CR400 crimson `(0.62, 0.08, 0.08)` | `0.25` | `0.20` | Alternate CR400AF livery |
| `roof_tile_dark` | Architectural slate `(0.14, 0.16, 0.19)` | `0.15` | `0.42–0.55` | Folded roofs & traditional eaves |
| `warm_interior_glow` | Warm tungsten `(1.0, 0.76, 0.44)` | `0.0` | `0.5` | `Emission Strength` auto-driven by weather (low by day, rich glow at dusk/night) |
| `signage_red_glow` | Vibrant station red `(0.95, 0.12, 0.10)` | `0.0` | `0.25` | `Emission Strength = 5.0–12.0` |
| `signage_white_glow` | Warm architectural white `(1.0, 0.94, 0.82)` | `0.0` | `0.25` | `Emission Strength = 4.0–10.0` |
| `water_reflect` | Deep slate blue `(0.04, 0.08, 0.11)` | `0.0` | `0.02` | Subtle wind ripple normal bump |
| `epdm_track_red` | Athletic track red `(0.58, 0.16, 0.13)` | `0.0` | `0.78` | Matte rubber grain |
| `grass_turf` | Natural olive-green `(0.14, 0.28, 0.09)` | `0.0` | `0.85` | Dual-tone natural patch noise |
| `foliage_green` / `foliage_autumn` | Rich green or golden ginkgo | `0.0` | `0.68` | Subtle color variation per island |

> **Golden Albedo Rule:** Never set `Base Color` above `0.85` luminance on walls/snow or below `0.03` on dark asphalt. Pure `1.0` clips highlights and kills realism under AgX.

---

## 2. The 8 Physical Weather & Time-of-Day Presets (`weather_kit.py`)

| Preset Key | Sun Elev | Sky Mood | Snow Mask | Ground Wetness | Interior Glow | Atmosphere / Particles |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `clear_day` | `42°` | Crisp blue sky | `0.0` | `0.0` | `0.4` | Clean air (`air=1.0`) |
| `golden_hour` | `7°` | Warm amber sunset | `0.0` | `0.15` | `3.5` | Warm low rim + cool shadow fill |
| `pink_dusk` | `2°` | Rose-violet twilight | `0.0` | `0.25` | `5.5` | Soft horizon haze + strong signage glow |
| `light_rain_dusk` | `5°` | Overcast cool dusk | `0.0` | `0.85` | `6.0` | Puddle roughness mask + subtle rain streaks |
| `rainy_night` | `-8°` | Deep midnight blue | `0.0` | `0.95` | `8.5` | Strong mirror puddles + warm streetlamp pools |
| `snow_sunset` | `6°` | Golden-hour winter | `0.78` | `0.20` | `6.5` | Top-normal snow blanket + golden snow rim light |
| `heavy_snow` | `10°` | Cold grey winter | `0.95` | `0.10` | `7.5` | Deep snow + 3-depth snowflake instances + winter mist |
| `morning_mist` | `11°` | Cool silver-gold dawn | `0.0` | `0.35` | `2.5` | Low-altitude mist + soft golden shaft |

---

## 3. Weather-to-Material Coupling (What Makes It Look Cinematic)

1. **Snow Accumulation (`snow_amount > 0`):**
   `pbr_kit.apply_weather_response(snow_amount, wetness, interior_glow)` automatically mixes a procedural **Snow Layer** onto every exterior material (`roof`, `concrete`, `asphalt`, `plaza`, `mountains`, `canopy`) wherever the world-space surface normal satisfies `Normal.Z > (1.0 - snow_amount * 0.55)` plus noise breakup — so horizontal roofs, ground plazas, and mountain slopes gather realistic snow while vertical glass facades stay clean!
2. **Rain Wetness & Puddles (`wetness > 0`):**
   Modulates ground/plaza/asphalt `Roughness` via low-frequency puddle noise (`0.03` mirror puddles vs `0.28` damp stone) and darkens wet diffuse albedo by `25%` — instantly producing dramatic sky and building reflections!
3. **Multi-Weather Timeline Mode (`multi_weather_timeline=True`):**
   Inspired by `YNUCampus`: keyframes World Sky elevation/color, Sun lamp energy/angle, and Interior Emission across **Frames 1–4**:
   - **Frame 1:** User's primary requested weather
   - **Frame 2:** `clear_day`
   - **Frame 3:** `snow_sunset`
   - **Frame 4:** `rainy_night`
   Users open `world.blend` and simply press Left/Right arrow keys to switch seasons & weather!

---

## 4. Color Management & Render Engine Strategy

- **Color Management:** Always set `view_transform = 'AgX'` (fallback `'Filmic'` if an older build lacks AgX) and `exposure = 0.0` (tuned per preset).
- **Engine Choice:**
  - Fast preview / weak hardware / multi-angle QA: `EEVEE` (`compat_bpy.set_render_engine(scene, 'EEVEE')`) with shadows + raytracing/SSR enabled where available.
  - Final hero stills (when GPU or time allows): `CYCLES` with adaptive sampling + OpenImageDenoise (`use_denoising = True`).
