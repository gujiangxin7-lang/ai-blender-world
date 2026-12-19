# Archetype Guide — University & School Campus (`campus`)

Distilled from top viral 3D campus rebuilds (ZJU Zijingang, HIT 1.55km, YNU Chenggong, DLUT, HFUT, Xiaoshan High School). The secret to a breathtaking campus is **clear ceremonial axis + 2–3 Hero Landmarks + modular mid-tier academic blocks + lush instanced greenery + warm dusk window glow**.

---

## 1. Standard Campus Dimensions (Meters)

| Component | Real-World Standard | Notes |
| :--- | :--- | :--- |
| **Main Ceremonial Avenue (主轴大道)** | Width `16 – 24 m` (road + twin tree-lined sidewalks) | Runs along `Y` from South Gate to Main Building / Library |
| **Secondary Campus Roads** | Width `7 – 10 m` + `2.5 m` sidewalks each side | Asphalt or brick-paved walkways |
| **South / Main Gate (标志性校门)** | Width `28 – 55 m`, Height `9 – 15 m` | Archway / modern portal + school name plaque + guard booths |
| **Library / Administration Building (Hero)** | Width `60 – 110 m`, Depth `35 – 60 m`, Height `24 – 48 m` | Always build at **Hero detail** (colonade, atrium glass, steps, cornice) |
| **Standard Teaching Building (教学楼)** | Floor height `3.9 m`, 4–6 floors (`16–24 m`), Bay width `3.6 m` | Build via `arch_kit.build_modular_building` (U-shape, L-shape, or Courtyard) |
| **Dormitory Blocks (宿舍楼)** | Floor height `3.1 m`, 6–8 floors (`19–25 m`), Balcony rhythm | Repeated modular bays with balcony recesses |
| **400m Athletic Track Field (操场)** | Outer `176 m × 96 m`, 8 lanes (`9.76 m` track width), Inner football pitch `105 m × 68 m` | Red EPDM track + green turf + white lane lines + floodlight masts |
| **Campus Lake & Arch Bridge** | Water level `Z = -0.35 m`, Bank stone rim `Z = 0.0 m` | Mirrors golden-hour sky & lit library facade! |
| **Campus Trees (梧桐 / 银杏 / 香樟 / 松柏)** | Height `7 – 14 m`, Crown radius `3 – 5 m`, Spacing `8 – 12 m` | Always instanced (`compat_bpy.instance_mesh`) with ±20% random scale & Z-rotation |

---

## 2. Three-Tier Campus Detail Strategy (Hero / Mid / Far)

Do NOT spend equal polygons on every building:

1. **Tier 1 — Hero Landmarks (2–4 structures):** Main Gate, Central Library / Administration Building, Ceremonial Plaza & Reflecting Pool, Iconic Motto Stone / Clock Tower. Full structural features: grand entrance steps, columns, mullioned curtain walls, signature roof profile, glowing signage.
2. **Tier 2 — Midground Campus Fabric (10–25 structures):** Teaching buildings, canteens, dormitories, gymnasium. Built rapidly via `arch_kit.build_modular_building(...)` with real recessed window grids, roof parapets, warm randomized lit windows, and consistent campus color palette (e.g., red brick + travertine, or modern white concrete + warm wood louvers).
3. **Tier 3 — Far Context & Boundary:** Perimeter campus fence/wall, outer tree belt, and surrounding low-poly city skyline or hills (`Y / X` beyond campus perimeter) so aerial drone shots never expose an empty void edge.

---

## 3. Recommended Campus Composition Flow

- **Coordinate Origin `(0, 0, 0)`:** Center of the Ceremonial Plaza in front of the Library / Main Building (or center of the campus if using `fetch_osm.py`).
- **Signature Storytelling Shots (Cameras):**
  1. `Cam_01_AerialHero`: 3/4 bird's-eye view from South-East showing Main Gate → Tree-Lined Axis → Library → Athletic Field → Horizon.
  2. `Cam_02_GateAxis`: Symmetrical eye-level/low-drone shot looking straight through the Main Gate down the avenue toward the Library.
  3. `Cam_03_LakeReflection`: Low-angle shot across the campus lake / reflecting pool capturing warm dusk windows mirrored in water.
  4. `Cam_04_WalkwayEyeLevel`: `Z = 1.75 m` pedestrian perspective along a tree-lined walkway with lamps, benches, and brick paving.

---

## 4. Campus-Specific Realism Touches

- **Lit Window Variation:** Never make all windows identically dark or identically glowing. Assign 25–45% of academic/dorm windows warm emissive interior backing (`2800K–3400K`) at dusk/night for instant lived-in realism.
- **Seasonal Foliage Palette:**
  - `clear_day` / `rainy_night`: lush deep & fresh greens
  - `golden_hour` / autumn vibe: golden ginkgo yellows + warm maple oranges
  - `snow_sunset` / `heavy_snow`: muted evergreen pines + snow-dusted branches
- **Ground Paving Contrast:** Separate asphalt roads (`Roughness ~0.65`), light stone plaza tiles (`Roughness ~0.45`), red athletic track, and deep green lawns so aerial views read clearly like real satellite photography.
