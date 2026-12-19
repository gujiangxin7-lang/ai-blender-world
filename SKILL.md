---
name: ai-blender-world
description: >-
  Build ANY real-world 3D architectural or landscape world on Earth in Blender — shopping malls
  and commercial complexes (e.g. 秦皇岛茂业天地), scenic lakes and waterfront parks (e.g. 太原晋阳湖),
  high-speed rail stations with full viaducts/roads/plazas (e.g. 长治东站), riverside landmark towers
  with rivers/parks/bridges (e.g. 广州塔+珠江+广州塔公园), university campuses, civic plazas, historic
  streets, or any real OpenStreetMap neighborhood — enforcing the No-Isolated-Landmarks holistic
  district context rule, automatic cross-platform reference research (Douyin, Xiaohongshu, Bilibili,
  Baidu, Google, OSM), 8 physical weather/lighting presets, automated geometry & visual QA, optional
  Three.js GLB walkable web export, and a one-click 3-Act / 4-Act Promo Video generator. Engineered
  for cross-model parity across Codex, Claude Code, Antigravity, DeepSeek, and Doubao. Use whenever
  the user asks to model ANY real-world place in Blender, render weather/atmosphere stills, export
  Three.js GLB, or generate a 3D promo video.
---

# ai-blender-world — Real-World 3D Architectural & Landscape Modeling Skill

**Core Promise:** Any user, on any model (Codex, Claude Code, Antigravity, DeepSeek, Doubao), gives one natural-language request (e.g., *"建一座秦皇岛茂业天地 / 太原晋阳湖 / 长治东站，指定天气和具体特征"*) and moves step-by-step through an **8-module pipeline** to produce a grounded `.blend` world, multi-weather renders, an optional walkable Three.js `.glb` web scene, and an optional **one-click Director's Cut 4-Act Promo Video MP4** (high-altitude drone clay build-up → rapid color sweep → close-up cuts or one-take drone flyby → aerial finale).

> **Why this skill closes the gap between weaker models and frontier models:**
> Weaker models fail at 3D modeling mostly because they (1) guess coordinates without a metric plan, (2) hallucinate deprecated Blender `bpy` APIs, (3) build a naked isolated building with zero real-world surrounding roads/rivers/parks/viaducts, and (4) never verify geometry or renders. This skill eliminates all four failures by enforcing a **Metric Blueprint + Mandatory District Context Bundle first**, offloading fragile geometry/infrastructure/materials/weather to **tested Python builders in `scripts/`**, splitting work into **short modular files**, and gating completion behind **automated geometry audit + visual before/after QA**.

---

## Core Rule #0: Search-Driven Surrounding Auto-Discovery ("搜出来旁边有什么，就自动建什么")

**NEVER build a naked standalone hero building, and NEVER guess/hardcode irrelevant stock templates!**
Every place on Earth has its own real surrounding ecosystem that cannot be enumerated statically in advance. Instead, **automatically discover what ACTUALLY surrounds the target landmark first, then model everything discovered**:

1. **Automated Geographic Surrounding Scan (Code-Driven — Run in Module 1):**
   Run `python scripts/discover_context.py --place "<地点名>" --radius 600 --out ./site_data` (or pass `--lat/--lon`). It automatically queries real OpenStreetMap geography around the landmark and outputs:
   - `site_data/context_discovery.md` & `context_discovery.json`: every real **river/lake/coastline, park/plaza/garden, bridge/viaduct/ramp, municipal road/avenue, railway/tram, and nearby landmark** with compass direction, distance, and span!
   - `site_data/osm_local.json`: 1:1 local metric geometry ready to auto-extrude in Blender via `arch_kit.build_discovered_context(...)`!
2. **Full-Platform Web Search Enrichment (Douyin / Xiaohongshu / Bilibili / Baidu / Google / Maps):**
   Simultaneously search `"{地点} 周边 配套 航拍 俯拍 旁边有什么 地图"` to capture iconic surrounding details OSM tags may omit (e.g., elevated 2F drop-off ramps at **长治东站**, **珠江 + 广州塔公园 + 猎德大桥** next to **广州塔**, coastal cliffs/piers, historic streets, sculptures, or mountain ranges).
3. **"Discovered → Blueprint → Modeled → QA-10 Verified" Closed Loop:**
   - Record every real surrounding element found into `blueprint.json -> discovered_surroundings`.
   - In Module 2 (`01_site.py`), auto-generate the real geographic layout with `arch_kit.build_discovered_context("./site_data/osm_local.json", exclude_hero_radius=...)`, then refine key discovered focal facilities (viaducts, avenues, rivers, parks, bridges, traffic, or custom `bmesh` local features).
   - In Module 6 (`qa_audit.py`), **QA-10** cross-checks `blueprint.json -> discovered_surroundings` against the built Blender scene and flags `[FAIL]` if any major discovered surrounding category (waterways, parks/plazas, bridges/viaducts, roads, railways) was silently dropped!

---

## Execution Mode Detection (Choose Immediately)

Detect your runtime environment before starting:

| Mode | Runtime | How You Execute |
| :--- | :--- | :--- |
| **Mode A: Agentic Local** | Codex, Claude Code, Antigravity, Cursor, DeepSeek Harness (has file + shell tools, and local Blender CLI or Blender MCP) | Copy `templates/project_starter/` into a new workspace folder, write `blueprint.json` + modular stage scripts importing `scripts/*.py`, execute Blender headlessly (`blender -b --python build_all.py`) or via Blender MCP, run `qa_audit.py`, inspect rendered PNGs, self-repair until all gates pass. |
| **Mode B: Chat-Only / Copy-Paste** | Doubao Web/App, DeepSeek Web Chat, or any chat without local shell/Blender access | Follow the exact same 8 modules turn-by-turn. Never dump one 800-line raw script. Output: (1) `blueprint.json` first, (2) `_01_site.py` ~ `_08_promo_video.py`: short modular stage scripts that import `scripts/*.py` from this repo (or obey `references/07_bpy_4x_5x_guardrails.md` if standalone), (3) exact one-line run command + ask user to paste back `qa_report.txt` and preview images for targeted fixes. For ultra-compact chat pasting, users can also start from [CHAT_PROMPT.md](./CHAT_PROMPT.md). |

---

## The 8-Module Pipeline (Strict Order — Never Skip Gates)

Read only the reference files needed for the current module (progressive disclosure):

### Module 1 — Full-Platform Real-World Research & Metric Blueprint (`blueprint.json`)
- **Read:** [references/01_research_and_blueprint.md](./references/01_research_and_blueprint.md) + the matching archetype doc (or the Universal Decomposition Guide for ANY place on Earth):
  - **ANY Place / Shopping Mall / Lake Park / Global OSM District** → [references/09_universal_composer.md](./references/09_universal_composer.md)
  - HSR Station / Rail Hub → [references/02_archetype_hsr_station.md](./references/02_archetype_hsr_station.md)
  - University / School Campus → [references/03_archetype_campus.md](./references/03_archetype_campus.md)
  - Civic Landmark / Plaza / Historic Complex → [references/04_archetype_landmark.md](./references/04_archetype_landmark.md)
- **Actions:**
  1. **Automatic Surrounding Discovery (`scripts/discover_context.py`):** First run `python scripts/discover_context.py --place "<地点名>" --radius 600 --out ./site_data` (or pass `--lat/--lon`) to automatically scan and list what REALLY exists around this landmark (`context_discovery.md`, `context_discovery.json`, `osm_local.json`: rivers/lakes, parks/plazas, bridges/viaducts, roads, railways, adjacent landmarks).
  2. **Full-Platform Multi-Source Search:** Automatically search **every reachable platform** — **抖音 (Douyin), 小红书 (Xiaohongshu), B站 (Bilibili), 百度/百度百科 (Baidu), Google / Wikipedia, Satellite Maps & 720° Panoramas** — querying BOTH the hero architecture AND its real surroundings (`"{地点} 周边 配套 航拍 俯拍 旁边有什么"`). Combine web findings with `context_discovery.md`. Only fall back to engineering standards (marked `inferred`) for figures not published anywhere.
  3. Lock a single **Metric Coordinate Origin `(0, 0, 0)`** (`Z = 0` = main ground/plaza level) and write `blueprint.json` validating against [templates/blueprint.schema.json](./templates/blueprint.schema.json) — **MUST fill `discovered_surroundings`** with everything real that search & `discover_context.py` found around this place!
- **Gate 1:** Every hero structure AND every real surrounding facility discovered by search (`discovered_surroundings`) has an explicit plan and real meter dimensions. Zero naked standalone landmarks.

### Module 2 — Site Ground, Auto-Built Discovered Context, Horizon Backdrop & White-Box Massing (`01_site.py`, `02_massing.py`)
- **Actions:**
  1. `01_site.py`: Build the **real discovered surrounding environment** — call `arch_kit.build_discovered_context("./site_data/osm_local.json", exclude_hero_radius=...)` to auto-generate all real discovered roads, bridges/viaducts, rivers/waterways, parks/plazas, railways, and surrounding blocks in 1:1 meters, and upgrade key focal surrounding items discovered in search using parametric primitives (`build_elevated_viaduct`, `build_urban_road_corridor`, `build_river_corridor`, `build_city_plaza_park`, `build_cable_stayed_bridge`, or custom `bmesh`), plus a **360° horizon backdrop** (`build_horizon_mountains` / `build_urban_skyline_ring`).
  2. `02_massing.py`: Place clean white-box massing blocks for all structures strictly from `blueprint.json` coordinates.
  3. Render a **4-viewpoint massing contact sheet** (`NE / NW / SE / SW` aerial views via `qa_audit.render_four_view_massing()`).
- **Gate 2:** Proportions, building heights, and all discovered surrounding facilities (viaducts/roads/rivers/parks/bridges) align cleanly before adding architectural detail.

### Module 3 — Hero Architecture & Signature Surroundings Assembly (`03_hero_arch.py`)
- **Rule:** **Prefer calling tested parametric builders in `scripts/arch_kit.py`** over raw low-level `bpy.ops` loops, and write custom `bmesh` extensions for any unique hero motif or unique surrounding feature discovered during search!
- **Available High-Level Builders (`scripts/arch_kit.py`):**
  - **Auto-Discovery Context Engine (v1.4):** `build_discovered_context(osm_json_path, exclude_hero_radius=...)` (auto-builds real discovered roads, elevated bridges/viaducts, rivers/lakes, parks/plazas, railways & surrounding buildings directly from `discover_context.py`!)
  - **Reusable Infrastructure Primitives (use whenever search discovers them):** `build_elevated_viaduct(...)`, `build_urban_road_corridor(...)`, `build_river_corridor(...)`, `build_cable_stayed_bridge(...)`, `build_city_plaza_park(...)`, `build_traffic_vehicles(...)`
  - **Landmarks, Towers & Stations:** `build_landmark_tower(...)` (twisted hyperbolic lattice observation tower like Canton Tower + plinth + glowing observation decks + spire), `build_station_hall_block(...)`, `build_folded_ridge_roof(...)`, `build_curved_canopy_roof(...)`, `build_curtain_wall(...)`, `build_hsr_tracks_and_platforms(...)`, `build_cr400_train(...)`
  - **Commercial & Urban:** `build_commercial_podium(...)` (mall + atrium + canopy + LED + towers), `build_glass_tower(...)`, `build_led_billboard(...)`, `build_modular_building(...)`
  - **Lakes, Parks & Campus:** `build_scenic_lake(...)` (organic shore + boardwalk + island), `build_arch_bridge(...)`, `build_chinese_pavilion(...)`, `build_campus_gate(...)`, `build_athletic_track_field(...)`
  - **Universal Global Context:** `build_from_osm_json(...)` (1:1 real OpenStreetMap roads/waters/buildings for ANY lat/lon on Earth!), `build_signage_letters(...)` (extruded CJK/Latin glowing text), `build_horizon_mountains(...)`, `build_urban_skyline_ring(...)`
- **Gate 3:** Hero silhouette is unmistakably recognizable even in untextured clay view. No box-only placeholders survive for hero landmarks.

### Module 4 — Street Furniture, Life Details & Instanced Foliage (`04_props_foliage.py`)
- **Actions:**
  1. Populate foreground/midground realism cues: streetlamps (with emissive heads + night lights), benches, bollards, wayfinding boards, plaza flags/planters, vehicles/buses, walkways.
  2. Use **shared mesh instancing (`compat_bpy.instance_mesh`)** for all trees, shrubs, lamps, seats, and repeated pillars so 5,000+ props stay fast and low-memory.
- **Gate 4:** Human-scale reference cues (1.7m–1.8m eye-level scale, 3m–8m lamps, realistic tree canopy heights) anchor visual scale.

### Module 5 — Anti-Plastic PBR Materials & Physical Weather/Lighting (`05_weather_light.py`)
- **Read:** [references/05_materials_and_weather.md](./references/05_materials_and_weather.md)
- **Actions:**
  1. Assign materials via `scripts/pbr_kit.py` (18+ calibrated architectural materials: concrete, stone cladding, brushed aluminum, Low-E glass, dark asphalt, plaza pavers, steel rail, warm interior glowing windows, emissive station signage). Never use pure `#FFFFFF` or flat untextured colors; keep micro-roughness variation and subtle edge bevels.
  2. Apply the user's requested weather/time-of-day via `scripts/weather_kit.py` (`clear_day`, `golden_hour`, `pink_dusk`, `light_rain_dusk`, `rainy_night`, `snow_sunset`, `heavy_snow`, `morning_mist`).
  3. Automatically couple weather to materials:
     - **Snow presets:** top-facing normal Z-mask snow accumulation on roofs/ground + cold shadows + warm golden rim / warm glowing interiors + multi-depth snowflakes (when snowing).
     - **Rain presets:** dynamic puddle/wet-pavement roughness mask + crisp reflections + subtle rain streaks + warm night glow.
  4. Configure **AgX** color management + subtle Compositor glare.
  5. *(Optional Multi-Weather Timeline)* Bind Frames 1–4 to 4 presets (`golden_hour`, `clear_day`, `snow_sunset`, `rainy_night`) so users can scrub the Blender timeline to switch weather instantly.
- **Gate 5:** Clear warm/cool contrast, readable hero silhouette, zero plastic sheen, realistic sky-to-horizon transition.

### Module 6 — Automated Geometry Audit, Multi-Angle Renders & Visual QA Loop (`06_cameras_qa.py`)
- **Read:** [references/06_qa_jury_and_debug.md](./references/06_qa_jury_and_debug.md)
- **Actions:**
  1. Create a **named camera rig** (`Cam_01_AerialHero`, `Cam_02_FrontAxis`, `Cam_03_EyeLevel`, `Cam_04_DetailClose`, `Cam_05_BackOrPlatform`).
  2. Run `scripts/qa_audit.py`:
     - **Hard Geometry Audit** (works even for text-only models!): flags floating objects (`min_z > tolerance`), ground clipping, unapplied non-uniform scale, missing materials, inverted normals, poly-budget overflow, and invalid camera framing → prints `qa_report.txt` with explicit `[PASS]` / `[FAIL]` lines.
     - **Visual Contact Sheet & Hero Renders**: renders `qa_4view.png` + hero camera shots.
  3. **5-Juror Review & Root-Cause Fix Loop (up to 3 rounds):**
     Score 1–10 on `(1) Metric Scale Fidelity`, `(2) Landmark Recognizability`, `(3) Horizon & Spatial Depth`, `(4) Material & Weather Realism`, `(5) Engineering & Poly Hygiene`.
     - Any `[FAIL]` in `qa_report.txt` or any juror `< 8` triggers a targeted fix using the **4-Part Effect Repair Contract**:
       1. **Target & Reference** (exact desired look)
       2. **Defect List** (specific location + symptom, e.g., *"far mountain silhouette is washed out; canopy pillar #4 clips train roof"*)
       3. **Hard Bans** (*"NEVER hide defects with thick fog/blur; NEVER replace broken geometry with flat boxes"*)
       4. **Verification** (*"Re-render from the EXACT same camera and inspect before vs. after"*)
- **Gate 6:** Zero `[FAIL]` lines in `qa_report.txt`, all 5 jurors ≥ 8, saved clean `.blend` + final PNGs.

### Module 7 *(Optional)* — Three.js Clean GLB Export & Walkable Web Viewer (`07_export_glb.py`)
- **Read:** [references/08_threejs_glb_export.md](./references/08_threejs_glb_export.md)
- **When triggered:** User asks for a web preview, Three.js scene, `.glb` export, or interactive first-person walkthrough.
- **Actions:**
  1. Run `scripts/export_glb.py`, enforcing the **5 Blender → Three.js Golden Rules**:
     - Metric units (`1.0 m`) + Apply Rotation & Scale (`Ctrl+A`) on all meshes
     - Convert/bake non-standard shader graphs into pure Principled BSDF PBR inputs
     - Strip stray lights, cameras, empties, and hidden helper objects from export collection
     - Export `.glb` with `-Z Forward, +Y Up` (`export_yup=True`)
     - Disable exporting lights & cameras (lighting, HDR environment, weather console, and WASD/Orbit controls live in Three.js)
  2. Copy [templates/threejs_viewer/index.html](./templates/threejs_viewer/index.html) alongside the exported `scene.glb`, providing instant `GLTFLoader` + PMREM lighting + `MeshStandardMaterial` + WASD/Orbit navigation + interactive Weather/Sky/Light console + cinematic tour button.

### Module 8 *(Optional)* — Director's Cut Promo Video Mode (`_08_promo_video.py` / `scripts/promo_video.py`)
- **Read:** [references/10_promo_video_mode.md](./references/10_promo_video_mode.md)
- **When triggered:** After modeling completes, whenever the user says *"做一下这个宣传视频"* / *"拍一条展示视频"* / *"生成宣传片"*.
- **Director's Aesthetic Autonomy:** Do NOT copy cramped single-angle templates. Direct every film with **independent cinematic judgment**: open high like a drone so viewers see the entire world first, ignite full color crisply, then alternate sharp hero/detail close-ups with grand full-world panoramas tailored to THIS landmark's signature strengths.
- **Camera Style & Duration Decision (Based on Viral Benchmarks in `10_promo_video_mode.md`):**
  - **`director_cut` (`short_15s` default):** Best for HSR stations, malls, landmarks & Douyin/Xiaohongshu high retention — High Drone Clay (`0–3.0s`) → Rapid 0.8s Color Ignite → 3 Crisp Editorial Close-Up Cuts (`34–40mm` facade, `46–50mm` tele detail, `26–30mm` eye-level reflection) → Grand Drone Pull-Back Finale.
  - **`one_take` (`showcase_20s`):** Best for continuous spatial axes (campuses, lakefront boardwalks/bridges) — anti-motion-sickness smooth spline drone dive & low flyby with zero jarring turns.
  - **`hybrid` (`showcase_20s` / `tour_30s`):** Best for Bilibili/YouTube horizontal features — high drone clay → seamless dive on color ignite → 2 tight telephoto detail cuts → grand drone finale.
- **Run & Verify:** Execute `blender --background out/world.blend --python scripts/promo_video.py -- --out out/promo_video.mp4 --style director_cut --preset short_15s` (supports `--style one_take|hybrid`, `--preset showcase_20s|tour_30s`, `--ratio 9:16`, `--draft`, `--res 1920x1080`), inspect all 4 act keyframes in `out/promo_keyframes/`, and deliver `out/promo_video.mp4` + editable `out/promo_animated.blend`.

---

## Global Guardrails (Always Enforce)

1. **Blender 4.0–5.x Compatibility:** Never hardcode deprecated Blender 3.x APIs. Always go through `scripts/compat_bpy.py` or check [references/07_bpy_4x_5x_guardrails.md](./references/07_bpy_4x_5x_guardrails.md).
2. **Anti-Slop Ban List:**
   - **NEVER build a naked isolated landmark** and **NEVER ignore real surrounding features found by search/`discover_context.py`**! Always populate `discovered_surroundings` in `blueprint.json` and pass `QA-10 Discovered Context`!
   - NEVER ship plain untextured boxes without bevels/frames for hero buildings.
   - NEVER hide bad geometry or horizon gaps with fake heavy fog/blur.
   - NEVER leave an empty grey void around the site (always add terrain + far backdrop).
   - NEVER write one monolithic 800-line script when modular stage files (`01`–`07`) keep edits safe and isolated.
   - NEVER report "done" without running `qa_audit.py` (in Mode A) or providing the exact run + audit verification commands (in Mode B).
3. **Performance & Memory Discipline:** Instance repeated objects (`trees`, `lamps`, `seats`, `sleepers`, `catenary masts`). Target `< 500k` triangles for Three.js web export and `< 2M` triangles for fast local Cycles/EEVEE rendering unless user explicitly requests ultra-high detail.
