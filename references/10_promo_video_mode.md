# Module 8 (Optional) — Director's Cut & One-Take Promo Video Mode (`promo_video.py`)

Triggered whenever the user finishes modeling and says: **"做一下这个宣传视频" / "拍一条展示视频" / "生成发抖音/B站的宣传片"**.

> **Director's Aesthetic Autonomy Rule (独立导演审美原则):**
> NEVER copy a cramped single-angle reference clip. Act as an **Architectural Film Director**: establish the **grand global picture first** (high-altitude drone scale so viewers immediately see the entire world), ignite full color & weather lighting crisply, then choose the right camera language (**Multi-Shot Cuts vs. One-Take Drone Dive vs. Hybrid**) and duration (**15s / 20s / 30s**) tailored specifically to what makes THIS place iconic!

---

## 1. Full-Web Viral Benchmark Findings (Frame-by-Frame Deconstruction)

Distilled from empirical frame-by-frame breakdown of top 2026 Douyin & Bilibili 3D Blender architectural films (**杭州钱江新城 12.7km²**, **大连理工《凌工路二号》**, **哈工大 1.55km 漫游**, **浙大紫金港 1.3万赞**, **萧山中学**, **哈尔滨高铁站**) plus international ArchViz showreel standards:

| Viral Archetype Analyzed | Observed Camera Style | Observed Duration | Key Takeaway Distilled into Module 8 |
| :--- | :--- | :--- | :--- |
| **Standalone Station / Landmark** (e.g., 哈尔滨高铁站 4510赞) | Fixed clay growth → single trackside reveal | `13.4 s` | **Hook wins, framing loses:** 3-second clay→color hook drives huge retention, *but* lacking a high-altitude overview makes the world feel cramped. **Always open high like a drone first!** |
| **Mega City / Multi-Landmark** (e.g., 杭州钱江新城 6 大地标) | **Editorial Cuts** (Macro panorama ↔ structural close-up ↔ riverfront finale) | `46 s` | Large footprints & standalone monuments **must use rhythmic cuts** alternating macro scale and tight architectural close-ups (`2.2–4s` per cut). |
| **Emotional Campus / Scenic Film** (e.g., 大连理工《凌工路二号》 / 浙大紫金港) | **Multi-Shot Montage + Weather Shifts** (Sunrise drone → gate close-up → courtyard/bench macro → night finale) | `20–60 s` (Douyin) / `60–160 s` (Bilibili) | Combining **Grand Drone Overview + Hero Signage Close-Up + Human-Scale Micro Detail** creates cinematic realism. |
| **Linear Axis / Boulevard / Lakefront** (e.g., 哈工大 1.55km 漫游 / 萧山中学穿门) | **One-Take Continuous Flight** (steady-speed axis glide / drone dive through gate) | `15–25 s` (short) / `132 s` (full tour) | **One-Take works ONLY on clear continuous spatial axes** (ceremonial avenue, boardwalk, bridge) with **uniform speed and zero sharp whip-turns** to prevent 3D motion sickness! |

---

## 2. Decision Matrix: One-Take (`one_take`) vs. Editorial Cuts (`director_cut`) vs. Hybrid (`hybrid`)

Select the camera style automatically based on the user's subject (or honor their explicit request):

| Scene Type & Platform | Recommended `--style` | Recommended `--preset` | Why It Wins |
| :--- | :--- | :--- | :--- |
| **HSR Station / Commercial Mall / Standalone Landmark** (e.g., 长治东站、秦皇岛茂业天地) on **Douyin / Xiaohongshu** | **`director_cut`** *(Default)* | **`short_15s`** (`15s`) | Highest short-video completion rate (`12–18s` sweet spot). Zero dead travel time: High Drone Clay (`3s`) → Rapid Color (`0.8s`) → 3 Punchy Close-Up Cuts (`7.2s`) → Grand Drone Finale (`4s`). |
| **Scenic Lake Park / Campus Main Axis / Waterfront** (e.g., 太原晋阳湖、大学主轴林荫道) | **`one_take`** or **`hybrid`** | **`showcase_20s`** (`20s`) | Smooth continuous anti-nausea drone flight shows off spatial flow (high overview → swooping dive across water/plaza/bridge → continuous rise finale). |
| **Large Campus / Multi-Landmark City District / Bilibili Horizontal Feature** | **`hybrid`** or **`director_cut`** | **`tour_30s`** (`30s`) | Bilibili viewers reward depth and breathing room: drone dive hook + 3–5 tailored landmark close-ups + majestic skyline pull-back. |

---

## 3. The 4-Act Rhythm Breakdown (`short_15s` Default @ 30fps)

```text
  0.0s ────────── 3.0s ──── 3.8s ─────────────── 11.0s ─────────────── 15.0s
  │ ACT 1: 高空全局 │ ACT 2: │     ACT 3: 3 组电影级快切特写    │ ACT 4: 宏大全局收尾 │
  │ 无人机拉高俯瞰   │ 0.8s   │ Cut A: 英雄立面低角度推镜 (38mm)│ 高空无人机大气拉升  │
  │ 白模+线框快速生长│ 瞬间上色│ Cut B: 标志细节长焦特写 (50mm) │ 全貌海报级定格结尾  │
  │                │        │ Cut C: 人眼水景/广场仰视 (28mm) │                    │
```

- **Focal Length Craft (Never Warp Proportions!):**
  - High-altitude drone establishing shots: **`24–27 mm`** (grand scale without fisheye distortion)
  - Monumental facade & signage close-ups: **`34–40 mm`** (clean vertical architectural lines)
  - Signature detail compression shots (trains, pavilions, bridges, LED screens): **`46–52 mm`** (true cinema telephoto compression)
  - Human eye-level plaza/reflection shots: **`26–30 mm`** at `Z = 2.6–3.8 m`

---

## 4. One-Line Run Commands

```powershell
# 1. 默认推荐：15秒电影快切版（抖音/小红书黄金完播档，16:9 横屏）
blender --background out/world.blend --python scripts/promo_video.py -- --out out/promo_15s.mp4 --style director_cut --preset short_15s

# 2. 抖音/小红书 9:16 竖屏爆款版（混合一镜俯冲 + 特写快切）
blender --background out/world.blend --python scripts/promo_video.py -- --out out/promo_vertical.mp4 --ratio 9:16 --style hybrid --preset short_15s

# 3. 高空俯冲一镜到底版（适合湖泊公园/校园主轴，20秒沉浸穿行）
blender --background out/world.blend --python scripts/promo_video.py -- --out out/promo_onetake.mp4 --style one_take --preset showcase_20s

# 4. B站 30秒 1080p 深度巡礼大片
blender --background out/world.blend --python scripts/promo_video.py -- --out out/promo_bilibili_30s.mp4 --style hybrid --preset tour_30s --res 1920x1080

# 5. 极速预览小样（快速核验高空全局、上色扫光与镜头节奏）
blender --background out/world.blend --python scripts/promo_video.py -- --out out/promo_draft.mp4 --draft
```

---

## 5. Customizing Director Shots (`custom_shots`) & Post-Production Audio Tip

- Agents can pass bespoke `custom_shots` into `promo_video.generate_promo_video(...)` to highlight unique local features (e.g., tilting up a mall's LED screen to twin glass towers, skimming over a lake toward a Chinese pavilion, or tracking a CR400 train pulling into a snow-covered station).
- **Audio Synergy Tip:** Pair the exported MP4 with a rising bass swell during `0–3s` (clay growth), a crisp whoosh + beat drop right at `3.0s` (color ignition!), and rhythmic percussion hits aligned to each cut in Act 3.
- Always inspect all 4 auto-exported act keyframes in `out/promo_keyframes/` (`act1_drone_clay.png`, `act2_rapid_color_wipe.png`, `act3_closeup_hero.png`, `act4_drone_finale.png`) before delivering `out/promo_video.mp4` and `out/promo_animated.blend`.
