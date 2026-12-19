# Module 1 — Real-World Research, Spatial Alignment & Metric Blueprint

Before creating a single mesh in Blender, lock **facts, coordinates, and real-world metric dimensions** into `blueprint.json`. This single discipline eliminates 80% of spatial drift and hallucination across all model tiers.

---

## 1. Information Gathering Checklist

When the user names a real-world place (e.g., an HSR station, university campus, or city landmark):

1. **Identity & Cultural Motif**
   - Architectural theme (e.g., mountain ridge triangular folds, vaulted steel wing, classical Chinese eaves, modernist glass atrium).
   - Signature signage text (exact Chinese/English characters on the roof/facade/gate, e.g., `"长治东站"` or `"XX大学"`).
2. **Macro Dimensions (Meters)**
   - Footprint width `X` (East-West) and depth `Y` (North-South).
   - Hero building height `Z`, eave height, floor count, typical floor height (`3.6–4.5 m` for academic/office, `6–18 m` for station concourse).
   - For stations: platform count, track count (`N台M线`), platform width (`9–12 m`), platform spacing (`20–24 m`), platform length (`450 m` full or `220–300 m` cropped scenic showcase).
   - For campuses: core plaza dimensions, main axis length, number of key landmark buildings vs. modular background blocks.
3. **Orientation & Surrounding Geography**
   - Which direction does the hero facade face? Default convention in `ai-blender-world`:
     - **Hero facade faces `-Y` (South)** so cameras placed at `(0, -dist, z)` look straight at the front elevation.
     - **`+X` = East (right)**, **`+Y` = North (back/tracks/campus interior)**, **`+Z` = Up**, **`Z = 0.0 m`** = main front plaza level.
   - What sits behind/around the site? Mountains (e.g., Taihang ridge), river/lake, or dense urban blocks? Record this in `backdrop` so the horizon is never empty.
4. **Weather, Time & Mood**
   - Map the user's description to one primary preset in `weather_kit.py`:
     `clear_day` | `golden_hour` | `pink_dusk` | `light_rain_dusk` | `rainy_night` | `snow_sunset` | `heavy_snow` | `morning_mist`.
   - Note secondary user cues (e.g., wet puddle reflections, snow depth, warm glowing waiting hall, moving or parked trains, multi-weather timeline frames).

> **Missing Data Rule:** If exact official dimensions cannot be found (or you are in an offline chat), derive realistic values from engineering standards in `references/02`–`04`, and tag those keys in `blueprint.json` under `"inferred_fields": [...]`. Never invent absurd numbers (like a 2m-tall railway station or 50m-wide single lane road).

---

## 2. Optional 2D Coordinate Locking via OpenStreetMap (`fetch_osm.py`)

For multi-building campuses or urban districts:

```bash
python scripts/fetch_osm.py --lat 36.220 --lon 113.180 --radius 500 --out ./site_data
```

This pulls free OpenStreetMap building polygons & road polylines, converts them into local metric `(X, Y)` coordinates centered at `(0, 0)`, saves `site_data/osm_local.json`, and generates `site_data/site_check_v1.png` (a color-coded 2D verification map).

**2D Sanity Gate before 3D:**
- Verify major road axes and main building groupings aren't accidentally merged or split.
- Verify the main plaza sits near `(0, 0)`.

---

## 3. Metric Blueprint Rules (`blueprint.json`)

Every `blueprint.json` must follow `templates/blueprint.schema.json` and define:

- `project_name`, `archetype` (`hsr_station` | `campus` | `landmark_plaza` | `custom_site`)
- `origin_note`: exact human-readable definition of `(0, 0, 0)`
- `site`: `{ width_m, depth_m, plaza_width_m, plaza_depth_m, road_width_m, backdrop_type, backdrop_height_m }`
- `hero_structures`: explicit list of main buildings with `id`, `name`, `center [x,y,z]`, `size [w,d,h]`, `roof_style`, `facade_style`, `signage_text`, `tier ("hero" | "mid" | "far")`
- `special_systems`: e.g., `tracks` (for HSR stations) or `athletic_field` / `lake` / `gate` (for campuses)
- `weather`: `{ primary_preset, multi_weather_timeline (bool), snow_amount, wetness, fog_density }`
- `cameras`: at least 4 named camera specs (`Cam_01_AerialHero`, `Cam_02_FrontAxis`, `Cam_03_EyeLevel`, `Cam_04_DetailClose`)
- `export_web`: `{ enabled (bool), max_triangles }`

---

## 4. Module 1 Exit Gate

Do NOT advance to Module 2 until:
1. All hero buildings have numeric `[x, y, z]` and `[w, d, h]` in meters.
2. Zero overlapping footprints between buildings and roads/tracks (check `(x ± w/2, y ± d/2)` math!).
3. Weather preset and horizon backdrop are explicitly chosen.
