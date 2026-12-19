# Universal Real-World Decomposition Guide (Build ANY Place on Earth)

`ai-blender-world` is NOT limited to HSR stations or campuses. Any real-world place on Earth — a **shopping mall complex** (e.g., 秦皇岛茂业天地), a **scenic lakefront park** (e.g., 太原晋阳湖), an **HSR station** (e.g., 长治东站), a **historic street**, a **coastal bridge**, or a **city CBD** — can be built in minutes by decomposing it into **5 Universal Layers** and assembling tested builders from `scripts/arch_kit.py`.

---

## The Universal 5-Layer Decomposition Method ("万物拆解五件套")

Whenever the user asks for ANY real-world location, decompose it into:

| Layer | Question to Answer | Ready-Made `arch_kit.py` Builders |
| :--- | :--- | :--- |
| **1. Base Geography & Real Footprint** | Is it a flat urban plaza, a lake/river waterfront, coastal terrain, or hilly terrain? Should we pull real OpenStreetMap shapes? | `build_ground_plaza`, `build_scenic_lake`, `build_from_osm_json` (works for ANY lat/lon on Earth via `fetch_osm.py`!), `build_horizon_mountains`, `build_urban_skyline_ring` |
| **2. Hero Architecture / Landmark** | What is the unmistakable visual anchor? (Mall podium + towers? Folded station roof? Waterfront bridge & pagoda? Historic gate? Stadium?) | `build_commercial_podium`, `build_glass_tower`, `build_station_hall_block`, `build_folded_ridge_roof`, `build_curved_canopy_roof`, `build_modular_building`, `build_arch_bridge`, `build_chinese_pavilion`, `build_campus_gate` |
| **3. Facade, Glazing & Identity** | What makes locals recognize it immediately? (Mall LED big screen & brand sign? Station roof name? Curtain wall rhythm? Traditional eaves?) | `build_curtain_wall`, `build_led_billboard`, `build_signage_letters` (supports Chinese + English!), warm interior glowing floors |
| **4. Human-Scale Life & Circulation** | What moves or lines the foreground? (Boulevard, boardwalk, athletic field, tracks + CR400 train, lamps, trees, benches?) | `build_hsr_tracks_and_platforms`, `build_cr400_train`, `build_athletic_track_field`, `build_streetlamps`, `build_instanced_trees` |
| **5. Weather, Atmosphere & Web Tour** | What time of day and weather does the user want? Do they also want a Three.js walkable webpage? | `weather_kit.apply_weather_preset` (8 presets) / `setup_multi_weather_timeline` (4-frame switcher) + `export_glb.export_threejs_glb` |

---

## Quick Blueprint Recipes for Diverse Real-World Examples

### Example A — Urban Commercial Mall Complex (`commercial_complex`, e.g. 秦皇岛茂业天地 / 万象城)
1. **Site**: Wide granite commercial plaza (`plaza_width=160m`) + bustling multi-lane avenue + urban skyline ring around it (`backdrop_type="urban"`).
2. **Hero**:
   - `build_commercial_podium(...)`: 5-story stepped stone & curtain-wall mall podium (`120m × 68m × 24m`) with grand recessed atrium canopy + illuminated storefront arcade.
   - `build_led_billboard(...)`: Curved/corner glowing outdoor 3D LED screen on the main facade.
   - `build_glass_tower(...)`: 1–2 rising modern office/hotel towers (`28m × 28m × 95–140m`) emerging seamlessly from the podium with horizontal spandrel bands, glowing office floors, and illuminated rooftop crown.
   - `build_signage_letters(...)`: Extruded glowing mall brand name (e.g. `"茂业天地"`).
3. **Atmosphere**: `rainy_night` or `golden_hour` — wet granite plaza reflects the giant LED screen, warm shopfronts, and glowing tower windows!

### Example B — Scenic Lakefront Park (`waterfront_park`, e.g. 太原晋阳湖 / 杭州西湖)
1. **Site**: `build_scenic_lake(...)` (organic wide lake basin `260m × 200m` with stone embankment, wooden/granite boardwalk promenade, and a scenic central island) + layered distant mountain ridge (`build_horizon_mountains`, e.g., Xishan/Taihang backdrop) + distant city skyline on the far shore (`backdrop_type="both"`).
2. **Hero**:
   - `build_arch_bridge(...)`: Graceful illuminated arched pedestrian bridge connecting the main shore to the island across the water.
   - `build_chinese_pavilion(...)`: Multi-eave traditional Chinese waterfront pavilion/pagoda on the island or lakeside headland with warm golden lantern glow.
   - `build_instanced_trees(...)`: Dense natural clusters of lakeside weeping/deciduous or evergreen trees + curving waterfront `build_streetlamps(...)`.
3. **Atmosphere**: `golden_hour`, `pink_dusk`, or `morning_mist` — mirror lake reflects the pavilion, arch bridge, sunset clouds, and distant mountains!

### Example C — Any Real Neighborhood / City District on Earth (`osm_world`)
1. Run `python scripts/fetch_osm.py --lat <LAT> --lon <LON> --radius 500 --out ./site_data` to download real 1:1 OpenStreetMap buildings, roads, railways, and water bodies.
2. Call `arch_kit.build_from_osm_json("./site_data/osm_local.json")` to auto-generate the true real-world street layout, water bodies, and surrounding building masses in meters.
3. Replace only the 1–3 focal landmark footprints with custom Hero builders (`build_commercial_podium`, `build_station_hall_block`, `build_glass_tower`, `build_chinese_pavilion`, etc.) and apply any of the 8 weather presets!
