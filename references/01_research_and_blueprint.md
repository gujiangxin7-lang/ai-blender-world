# Module 1 — Full-Platform Real-World Research, Spatial Alignment & Metric Blueprint

Before creating a single mesh in Blender, lock **multi-platform real-world evidence, coordinates, and metric dimensions** into `blueprint.json`. Broader reference coverage directly produces more accurate, recognizable 3D worlds regardless of LLM tier.

---

## 1. Mandatory Full-Platform Multi-Source Search Protocol

Whenever the user names a real-world place (e.g., 秦皇岛茂业天地, 长治东站, 太原晋阳湖, any university campus, or any global landmark), **automatically search EVERY reachable platform** before drafting `blueprint.json`:

| Source Group | Target Platforms | What Visual & Engineering Facts to Extract |
| :--- | :--- | :--- |
| **1. Short Video & Aerial Footage** | **抖音 (Douyin)**, **B站 (Bilibili)**, YouTube | Drone aerial establishing angles, 360° roof silhouette, surrounding mountains/skyline, night lighting & dynamic atmosphere, moving traffic/trains/water |
| **2. Ground-Level Photo Details** | **小红书 (Xiaohongshu)**, Instagram, 720云全景 | Street-level facade texture & color palette, entrance canopy shape, plaza tile patterns, outdoor LED screen placement, exact Chinese/English signage wording & glow color, benches/lamps/trees |
| **3. Architecture & Engineering Specs** | **百度 / 百度百科 (Baidu)**, **Google**, Wikipedia, ArchDaily / Design Institute press releases | Official footprint & floor area (`m²`), height (`m`), floor count, HSR platform/track count (`N台M线`), architectural design theme (e.g., folded mountain ridge, curved canopy), completion year & layout axis |
| **4. 2D Geographic & Footprint Truth** | **OpenStreetMap (`fetch_osm.py`)**, Satellite Maps (高德/百度/Google Earth) | Exact 1:1 metric footprint coordinates `(X, Y)`, building orientation (`North/+Y`), road network widths, lake/river shoreline curves, surrounding urban fabric |

### Cross-Platform Research Execution Rules
1. **Use every search/browser tool available in your host:**
   - If you have web search + browser tools (Codex, Claude Code, Antigravity, DeepSeek/Doubao with Web Search): run targeted queries across **抖音、小红书、B站、百度、谷歌** (e.g., `"{地点} 航拍 实景 抖音 小红书 B站"`, `"{地点} 建筑设计 外观 尺寸 高度 屋顶 百度"`, `"{地点} architecture height layout Google Wikipedia"`).
   - Prioritize real photography, drone aerials, and official engineering numbers over rumors.
2. **Synthesize a Cross-Platform Evidence Matrix** before writing `blueprint.json`:
   - Summarize verified facts with source tags: `[Verified: Baidu/Google/Douyin/Xiaohongshu/Bilibili/OSM]` vs. `[Inferred]` for any dimension not publicly published.
   - Never hallucinate fake official statistics — if a number is estimated from photos or engineering standards (`references/02`–`04`, `09`), mark it in `"inferred_fields": [...]`.

---

## 2. Information Gathering Checklist

1. **Identity & Cultural Motif**
   - Architectural theme (folded triangular mountain ridge, stepped mall podium + glass towers, lakeside pavilion + arch bridge, classical university gate).
   - Exact signature signage text (e.g., `"茂业天地"`, `"长治东站"`, `"晋阳湖"`).
2. **Macro Dimensions (Meters)**
   - Footprint width `X` (East-West) and depth `Y` (North-South).
   - Hero height `Z`, floor count, floor height, platform/track counts, lake radii, plaza size.
3. **Orientation, Surrounding Geography & Mandatory Supporting Infrastructure (No Isolated Landmarks!)**
   - Default convention in `ai-blender-world`:
     - **Hero facade faces `-Y` (South)** so cameras placed at `(0, -dist, z)` look straight at the front elevation.
     - **`+X` = East**, **`+Y` = North**, **`+Z` = Up**, **`Z = 0.0 m`** = main plaza/shoreline level.
   - **Search-Driven Surrounding Discovery ("搜出来旁边有什么，就自动建什么"):**
     Never try to guess from a rigid template, and never build a naked isolated building! Always combine **two discovery passes** and record all real findings in `blueprint.json -> discovered_surroundings`:
     1. **Automated Code Scan (`scripts/discover_context.py`)**: Run `python scripts/discover_context.py --place "<地点名>" --radius 600 --out ./site_data` to automatically pull real nearby **waterways (rivers/lakes), parks/plazas, bridges/viaducts, municipal roads, railways, and adjacent landmarks** with compass directions, distances, and 1:1 local coordinates (`osm_local.json` + `context_discovery.md`).
     2. **Web & Aerial Enrichment**: Search `"{地点} 周边 配套 航拍 俯拍 旁边有什么"` across Douyin, Xiaohongshu, Bilibili, Baidu, and Google to catch iconic surrounding elements OSM may miss (e.g., 2F drop-off viaducts at **长治东站**, **珠江 + 广州塔公园 + 跨江桥梁** around **广州塔**, coastal piers, historic streets, or surrounding mountains).
     - Whatever is discovered around THIS location goes into `discovered_surroundings` and MUST be modeled (enforced by `qa_audit.py` **QA-10**)!
   - Surrounding horizon: mountains, lake/river/coastline, or urban skyline (`backdrop_type`: `"mountains"` | `"urban"` | `"both"`).
4. **Weather, Time & Delivery Options**
   - Primary weather preset: `clear_day` | `golden_hour` | `pink_dusk` | `light_rain_dusk` | `rainy_night` | `snow_sunset` | `heavy_snow` | `morning_mist`.
   - Ask/detect if user also wants:
     - **Module 7**: Three.js `.glb` interactive walkable web scene;
     - **Module 8**: One-click **Promo Video Showreel (`promo_video.mp4`)** (wide aerial clay build-up → dolly push-in & color reveal → cinematic showcase tour).

---

## 3. Optional 2D Coordinate Locking via OpenStreetMap (`fetch_osm.py`)

For multi-building campuses, commercial districts, lake parks, or real neighborhoods anywhere on Earth:

```bash
python scripts/fetch_osm.py --lat <LAT> --lon <LON> --radius 500 --out ./site_data
```

Generates `site_data/osm_local.json` (projected metric coordinates centered at `(0, 0)`) and `site_data/site_check_v1.svg` (2D verification map). You can directly import the real roads, waters, and surrounding buildings into Blender via `arch_kit.build_from_osm_json(...)`!

---

## 4. Module 1 Exit Gate

Do NOT advance to Module 2 until:
1. Multi-platform evidence (Douyin / Xiaohongshu / Bilibili / Baidu / Google / OSM as reachable) is summarized.
2. Every hero structure has numeric `[x, y, z]` and `[w, d, h]` in meters in `blueprint.json`.
3. `discovered_surroundings` explicitly lists all major real surrounding features found by `discover_context.py` + multi-platform web search (waterways, parks/plazas, bridges/viaducts, roads, railways, adjacent landmarks) — **"搜出来旁边有什么，就建什么"**, zero naked landmarks.
4. Zero overlapping footprints between buildings and roads/tracks/lakes/rivers.
5. Weather preset and horizon backdrop are explicitly chosen.
