# Archetype Guide — High-Speed Rail Station (`hsr_station`)

Use these real-world Chinese & international HSR station engineering standards so every generated station looks authentically proportioned regardless of LLM tier.

---

## 1. Standard Engineering Dimensions (Meters)

| Component | Real-World Standard | Recommended Scenic Range |
| :--- | :--- | :--- |
| **Standard Rail Gauge (轨距)** | **1.435 m** (fixed — never guess!) | `1.435 m` exact |
| **Rail Head Height** | `0.176 m` above sleeper top | `0.18 m` |
| **Sleeper Spacing (枕木间距)** | `0.60 m` | `0.65–0.80 m` (instanced) |
| **Track Center-to-Center (线间距)** | `5.0 m` (350 km/h HSR) | `5.0 m` |
| **Island Platform Width (岛式站台)** | `10.5 – 12.0 m` | `11.0 – 12.0 m` |
| **Side Platform Width (侧式站台)** | `6.0 – 8.0 m` | `7.0 m` |
| **Platform Surface Height** | `1.25 m` above rail top (`Z_rail + 1.25`) | `1.25 m` |
| **Platform Center Spacing** | `20.0 – 24.0 m` (with 2 tracks between) | `22.0 m` |
| **Platform Length** | `450 m` (16-car CR400) | `260 – 450 m` |
| **Canopy Clearance (雨棚净高)** | `7.5 – 9.0 m` above platform | `8.0 m` |
| **Catenary Contact Wire Height** | `5.3 – 6.0 m` above rail top | `5.6 m` |
| **CR400 Fuxing Car Body** | Width `3.36 m`, Height `4.05 m`, Car length `25.0 m` | 4–8 cars (`100–200 m`) |
| **Main Station Hall (中小地级站)** | Width `120–180 m`, Depth `45–65 m`, Height `22–32 m` | Scale to station tier |
| **Mega Hub Station (大型枢纽站)** | Width `220–360 m`, Depth `80–140 m`, Height `32–48 m` | Elevated concourse over tracks |
| **Drop-off Viaduct (落客高架桥)** | Deck `Z = +7.5 to +9.5 m`, Width `16–22 m` | Connects plaza to 2F departures |
| **Station Signage Letters (站名牌)** | Height `3.2 – 5.5 m` per character, red or warm-white glow | Centered above main entrance canopy |

---

## 2. Recommended Spatial Layout (Origin `(0, 0, 0)` = Front Entrance Threshold)

```text
                      +Y (North: Track Yard & Horizon Backdrop)
  ┌─────────────────────────────────────────────────────────────────────┐
  │       [Far Backdrop: Mountain Ridge or Urban Skyline, Y = +300..900]│
  │  ═════════════════════════════════════════════════════════════════  │
  │  Platform 3 + Canopy + Catenary + Parked/Moving CR400 Train         │
  │  ══════════════════  Tracks (X-axis running East-West) ═══════════  │
  │  Platform 2 + Canopy + Safety Yellow Lines + Platform Signs         │
  │  ═════════════════════════════════════════════════════════════════  │
  │  Platform 1 (Side Platform)                                         │
  ├───────────────────────┬────────────────────────┬────────────────────┤
  │  West Wing            │   MAIN STATION HALL    │  East Wing         │
  │  (Offices / Aux)      │   Hero Roof + Curtain  │  (Tickets / Exit)  │
  │                       │   Wall + "XXX站" Sign  │                    │
  ├───────────────────────┴─────────(0,0,0)────────┴────────────────────┤
  │          Drop-off Canopy / Viaduct Ramp (Y = -8 to -24 m)           │
  │          Symmetrical Station Front Plaza (Y = -24 to -120 m)        │
  │          Reflecting Pool / Planters / Streetlamps / Flagpoles       │
  └─────────────────────────────────────────────────────────────────────┘
                      -Y (South: Hero Front Camera Axis)
```

---

## 3. Hero Roof & Facade Recipes (Call `scripts/arch_kit.py`)

Match the station's architectural style to the right parametric builder:
- **Folded Mountain / Triangular Ridge Roof** (e.g., Changzhi East, mountain-city stations):
  `arch_kit.build_folded_ridge_roof(name, center, width, depth, base_z, ridge_peaks=[(x_norm, height), ...], overhang=6.0)`
- **Curved Wing / Barrel Vault Canopy** (e.g., classic modern HSR hubs):
  `arch_kit.build_curved_canopy_roof(name, center, width, depth, base_z, arch_rise=8.0, overhang=8.0)`
- **Exposed Space Truss / Steel Canopy**:
  `arch_kit.build_space_truss(...)`
- **Monumental Glass Curtain Wall**:
  `arch_kit.build_curtain_wall(...)` with recessed Low-E glass, vertical mullions every `2.4–3.2 m`, horizontal transoms every `3.5–4.5 m`, and warm glowing interior baffle planes `4–6 m` behind the glass so dusk/night renders glow warmly from inside!

---

## 4. Station-Specific Anti-Slop Checks

1. **Train Wheels on Rail Top:** CR400 bottom sits at `Z = rail_top_z` (never buried in gravel or floating 1m above tracks).
2. **Platform Clearance:** Platform edge sits `1.75 m` from track centerline (`0.07 m` visual gap from 3.36m-wide car body) — zero collision between train body and platform concrete!
3. **Canopy Pillars:** Columns sit along the **platform centerline**, never in the middle of the tracks!
4. **Signage Readability:** Station name letters face `-Y`, sit proud of the fascia by `0.35 m`, and use emissive red (`#D92020`) or warm white (`#FFF2D6`) material so they pop against dusk/snow skies.
5. **Interior Warmth Layer:** Place an interior waiting-hall floor slab + warm emissive ceiling light strips behind the curtain wall; without an interior, glass looks dead and black.

---

## 5. Mandatory Station District Ecosystem (Never Build Only the Station Hall!)

Real high-speed rail stations (e.g., **长治东站 / Changzhi East Station**) are **multi-level transport hubs**, not isolated boxes. Even if the user only says *"建一个长治东站"*, ALWAYS build the complete surrounding transport & plaza ecosystem using `scripts/arch_kit.py`:

1. **Elevated 2F Drop-Off Viaduct & Approach Ramps (`arch_kit.build_elevated_viaduct`)**:
   - Continuous U-shaped or curved viaduct ramping smoothly from the East municipal avenue (`Z=0`) up to the station front 2F departure deck (`Y ≈ -18 m`, `Z = 6.5–8.0 m`), then ramping back down to the West municipal avenue (`Z=0`), complete with concrete piers grounded to `Z=0`, box girder, safety guardrails, lane lines, and instanced vehicles.
2. **Connecting Municipal Road Network (`arch_kit.build_urban_road_corridor`)**:
   - Build the left/right feeder avenues (e.g., 安泽街 / 潞泽街) and the main front arterial/ring road (e.g., 东外环) with raised sidewalks, medians, zebra crosswalks, streetlamps, and instanced traffic (`build_traffic_vehicles`) so the viaduct actually connects to real roads!
3. **Landscaped Station Front Square & Garden (`arch_kit.build_city_plaza_park`)**:
   - Circular central fountain plaza, axial stone pedestrian paths, lawn quadrants, bus/taxi drop-off zones, pedestrian lamps, and instanced park trees.
4. **Surrounding Urban Fabric & Horizon Backdrop**:
   - Add surrounding low-to-mid-rise district blocks (`build_from_osm_json` or `build_urban_skyline_ring`) + distant mountain silhouette (`build_horizon_mountains`) so high-altitude aerials and 360° orbits look completely grounded and cohesive.
