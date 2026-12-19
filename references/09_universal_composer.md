# Universal Real-World Decomposition Guide (Build ANY Place on Earth)

`ai-blender-world` is NOT limited to HSR stations or campuses. Any real-world place on Earth — a **shopping mall complex** (e.g., 秦皇岛茂业天地), a **scenic lakefront park** (e.g., 太原晋阳湖), an **HSR station** (e.g., 长治东站), a **historic street**, a **coastal bridge**, or a **city CBD** — can be built in minutes by decomposing it into **5 Universal Layers** and assembling tested builders from `scripts/arch_kit.py`.

---

## The Universal 5-Layer Decomposition Method ("万物拆解五件套")

Whenever the user asks for ANY real-world location, decompose it into:

| Layer | Question to Answer | Ready-Made `arch_kit.py` Builders |
| :--- | :--- | :--- |
| **1. Base Geography & Real Footprint** | Is it a flat urban plaza, a river/lake waterfront, coastal terrain, or hilly terrain? Should we pull real OpenStreetMap shapes? | `build_ground_plaza`, `build_river_corridor`, `build_scenic_lake`, `build_city_plaza_park`, `build_from_osm_json` (ANY lat/lon on Earth!), `build_horizon_mountains`, `build_urban_skyline_ring` |
| **2. Hero Architecture & Bridges** | What is the unmistakable visual anchor? (Twisted tower? Folded station roof? Mall podium + towers? Waterfront bridge & pagoda?) | `build_landmark_tower`, `build_commercial_podium`, `build_glass_tower`, `build_station_hall_block`, `build_folded_ridge_roof`, `build_curved_canopy_roof`, `build_cable_stayed_bridge`, `build_arch_bridge`, `build_chinese_pavilion`, `build_campus_gate` |
| **3. Facade, Glazing & Identity** | What makes locals recognize it immediately? (Mall LED big screen? Station roof name? Curtain wall rhythm? Glowing tower decks?) | `build_curtain_wall`, `build_led_billboard`, `build_signage_letters` (Chinese + English!), warm interior glowing floors |
| **4. Supporting Infrastructure & Life** | **What surrounds & connects the landmark?** (2F drop-off viaducts, multi-lane municipal avenues, crosswalks, vehicles, parks, tracks + CR400 train, lamps, trees?) | `build_elevated_viaduct`, `build_urban_road_corridor`, `build_traffic_vehicles`, `build_hsr_tracks_and_platforms`, `build_cr400_train`, `build_athletic_track_field`, `build_streetlamps`, `build_instanced_trees` |
| **5. Weather, Atmosphere & Web/Video** | What time of day and weather does the user want? Do they also want a Three.js walkthrough or 4-Act Promo Video? | `weather_kit.apply_weather_preset` (8 presets) / `setup_multi_weather_timeline` + `export_glb.export_threejs_glb` + `promo_video.py` |

> **Core Iron Rule (v1.4 — No Isolated Landmarks / 反孤立单体铁律):**
> Never build only a standalone hero building! Always assemble **Layer 1 + Layer 2 + Layer 4 together** so the landmark is anchored inside its real-world supporting ecosystem (e.g., HSR station + drop-off viaduct + municipal avenues + front square; Canton Tower + Pearl River + Canton Tower Park + cross-river bridge + CBD skyline).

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
3. Replace only the 1–3 focal landmark footprints with custom Hero builders (`build_commercial_podium`, `build_station_hall_block`, `build_landmark_tower`, `build_glass_tower`, `build_chinese_pavilion`, etc.) and apply any of the 8 weather presets!

### Example D — Riverfront Landmark Tower & Park District (`landmark_plaza`, e.g. 广州塔 + 珠江 + 广州塔公园)
1. **River & Park Base**:
   - `build_river_corridor(river_y=165.0, river_width=190.0, river_length=1400.0)` — Pearl River channel with dual stone embankments, riverside promenades, waterfront park belt, trees, and lamps.
   - `build_city_plaza_park(center=(0.0, -110.0), width=200.0, depth=140.0)` — Canton Tower Park & civic plaza with central fountain, radial walks, lawns, and trees.
   - `build_urban_road_corridor(...)` — riverside boulevards (阅江路 / 临江大道) with crosswalks and instanced vehicles.
2. **Hero Tower, Cross-River Bridge & Opposite-Bank CBD**:
   - `build_landmark_tower(center=(0.0, 0.0), total_height=340.0, twist_deg=135.0)` — iconic twisted hyperboloid diagrid tower + illuminated observation decks + spire.
   - `build_cable_stayed_bridge(center_x=290.0, river_y=165.0, span_length=260.0)` — Liede / Guangzhou cross-river bridge with A-frame pylons & stay cables.
   - `build_glass_tower(...)` cluster on the opposite river bank (`Y > +310 m`) + `build_urban_skyline_ring(...)` for the Pearl River New Town CBD skyline.
3. **Atmosphere**: `rainy_night`, `pink_dusk`, or `golden_hour` — river water reflects the glowing tower rings, bridge cables, and CBD skyline!

### Example E — Full HSR Station District (`hsr_station`, e.g. 长治东站 + 进站高架 + 市政路网 + 西广场)
1. **Supporting Roads, Viaduct & Front Square**:
   - `build_elevated_viaduct(...)` — U-shaped 2F drop-off viaduct ramping from the East feeder road up to `Z = 7.0 m` across the station entrance and back down to the West feeder road, with grounded piers, guardrails, lane marks, and moving vehicles.
   - `build_urban_road_corridor(...)` — East/West connecting avenues (e.g., 安泽街 / 潞泽街) + South arterial ring road (e.g., 东外环) with crosswalks, medians, lamps, and traffic.
   - `build_city_plaza_park(center=(0.0, -135.0), width=220.0, depth=160.0)` — landscaped station west square with circular fountain, pedestrian paths, and trees.
2. **Hero Station & Rear Track Yard**:
   - `build_station_hall_block(...)` + `build_folded_ridge_roof(...)` + `build_signage_letters("长治东站")` + `build_hsr_tracks_and_platforms(...)` + `build_cr400_train(...)` + `build_horizon_mountains(...)` + surrounding city blocks.
