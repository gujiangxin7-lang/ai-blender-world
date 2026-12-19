# Archetype Guide — Civic Landmarks, Plazas & Historic Complexes (`landmark_plaza`)

Use this guide for standalone architectural landmarks (theaters, stadiums, exhibition halls, towers, civic plazas, or traditional Chinese pavilion/courtyard complexes) surrounded by urban or natural context.

---

## 1. Visual Hierarchy Principles

A landmark alone on a flat plane always looks like a student homework model. Great architectural visualization frames a landmark inside **4 spatial rings**:

| Ring | Radius from Origin | Content & Detail Level |
| :--- | :--- | :--- |
| **Ring 1: Hero Landmark** | `0 – 80 m` | Full bespoke architectural form: plinth/steps, primary structural rhythm, facade mullions/louvers/eaves, entrance canopy, rooftop crown/signage, interior light volume. |
| **Ring 2: Civic Plaza & Foreground** | `40 – 160 m` | Stepped granite plaza, reflecting water pool (adds dramatic double-sky reflection!), geometric stone tile bands, planted beds, sculptural streetlamps, benches, flagpoles, drop-off lane. |
| **Ring 3: Midground Urban Fabric** | `140 – 450 m` | Modular low-to-mid-detail surrounding city blocks (using `arch_kit.build_modular_building` or instanced skyline clusters) + boulevard trees + illuminated street grid. |
| **Ring 4: Horizon Backdrop** | `450 – 1500 m` | Layered distant mountain ridge (`arch_kit.build_horizon_mountains`) OR low-poly city skyline silhouette ring (`arch_kit.build_urban_skyline_ring`) + atmospheric aerial perspective. |

---

## 2. Landmark Geometry Recipes

- **Modern Cultural Landmark / Theater / Stadium:**
  - Elevated plinth (`+1.2 to +2.4 m`) with grand perimeter steps — immediately creates monumentality.
  - Sculptural curved roof (`build_curved_canopy_roof`) or folded geometric shell (`build_folded_ridge_roof`) + exposed structural ribs (`build_space_truss`).
  - Wrap-around glass atrium with warm interior illumination so the building acts as a glowing lantern at twilight.
- **Traditional Chinese Pavilion / Historic Gate / Courtyard Complex:**
  - Raised carved-stone platform (`须弥座 / 台基`, `1.2–2.2 m`) with central stone steps & ramp.
  - Vermilion timber colonnade (`#8C2318`, matte-satin lacquer) on stone column bases (`柱础`).
  - Overhanging multi-tier curved eaves (`飞檐歇山/攒尖顶`) with dark glazed roof tiles (`#2A3038` charcoal or `#B88628` imperial gold) and warm lantern point lights under the eaves.
- **High-Rise Tower / Twin Towers:**
  - Podium base (3–5 floors, wider footprint) + recessed tower shaft with horizontal floor slabs, curtain wall mullions, mechanical refuge floors every 12–15 stories, and crown architectural lighting.

---

## 3. Scale Anchors (Mandatory)

Human brains read monumentality ONLY by comparing the landmark against known human-scale cues. Always place at least **three** of these near the hero base:
- Grand entrance stair risers (`0.15 m` rise × `0.35 m` tread)
- Plaza streetlamps (`4.5 m` pedestrian scale, `9.0 m` boulevard scale)
- Trees (`6–11 m` height) & low planters (`0.55 m` seat height)
- Entrance glass doors (`2.4 m` height) & entrance canopies (`4.5 m` clearance)
- Parked/moving cars (`4.5 m × 1.85 m × 1.5 m`) along the approach boulevard

---

## 4. Mandatory Waterfront / Landmark District Ecosystem (Example: 广州塔 Canton Tower)

**NEVER build a lonely tower or monument on a blank square!** Whenever the user asks for an iconic urban/riverfront landmark (e.g., **广州塔 Canton Tower**, **上海东方明珠**, **天津之眼**, **武汉黄鹤楼**), you MUST automatically build its defining surrounding ecosystem using `scripts/arch_kit.py`:

1. **Hero Landmark Tower / Monument (`arch_kit.build_landmark_tower`)**:
   - Iconic hyperboloid steel-diagrid exoskeleton + stepped entry plinth + glazed core + glowing observation decks + rooftop spire.
2. **Adjacent River Corridor & Embankments (`arch_kit.build_river_corridor`)**:
   - E.g. **珠江 (Pearl River)** flowing directly north of Canton Tower (`width = 160–220 m`), complete with reflective river water, stepped stone seawalls on BOTH banks, riverside pedestrian promenades, waterfront green park strips, and riverside lamps/trees.
3. **Affiliated Landmark Park & Plaza (`arch_kit.build_city_plaza_park`)**:
   - E.g. **广州塔广场 / 广州塔公园 / 海心沙轴线公园** right at the foot of the tower — landscaped lawn quadrants, radial stone paths, central circular fountain pool & sculpture, pedestrian lamps, and park trees.
4. **Cross-River Landmark Bridge (`arch_kit.build_cable_stayed_bridge`)**:
   - E.g. **猎德大桥 / 广州大桥** spanning across the river with A-frame pylons, arched deck, and fan stay cables — creates dramatic depth in wide aerials and skyline panoramas!
5. **Riverside Avenues, Traffic & Opposite-Bank CBD Skyline**:
   - Connect riverside avenues (`build_urban_road_corridor` with instanced `build_traffic_vehicles`) and populate the opposite bank with high-rise glass towers (`build_glass_tower` / `build_urban_skyline_ring`, e.g., 珠江新城 CBD skyline) so every 360° orbit and aerial pullback looks like a living metropolis!
