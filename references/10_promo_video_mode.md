# Module 8 (Optional) — Director's Cut Promo Video Mode (`promo_video.py`)

Triggered whenever the user finishes modeling and says: **"做一下这个宣传视频" / "生成宣传片" / "帮我拍一条展示视频"**.

> **Director's Aesthetic Autonomy Rule (独立导演审美原则):**
> NEVER blindly copy a cramped single-angle reference clip. Treat yourself as an **Architectural Film Director**: establish the **grand global picture first** (high-altitude drone scale so viewers immediately grasp the entire world), ignite full color & weather lighting crisply, then **cut decisively between hero close-ups and grand establishing panoramas** tailored to what makes THIS specific place iconic!

---

## 1. The 4-Act Drone-First Director's Cut Rhythm (Golden Default `15s` @ 30fps; Presets `15s / 20s / 30s`)

```text
  0.0s ────────── 3.0s ──── 3.8s ─────────────── 11.0s ─────────────── 15.0s
  │ ACT 1: 高空全局 │ ACT 2: │     ACT 3: 3 组电影级快切特写    │ ACT 4: 宏大全局收尾 │
  │ 无人机拉高俯瞰   │ 0.8s   │ Cut A: 英雄立面低角度推镜       │ 高空无人机大气拉升  │
  │ 白模+线框快速生长│ 瞬间上色│ Cut B: 标志细节 50mm 长焦特写   │ 全貌海报级定格结尾  │
  │                │        │ Cut C: 人眼步行/水面倒影仰视     │                    │
```

### Duration Selection Guide (`--preset`)
- **`short_15s`（默认 15 秒 · 最推荐）**：抖音 / 小红书黄金完播率档位，前 3 秒高空全局白模建构拉满留存，紧接 0.8 秒瞬间扫光上色 + 3 组利落快切特写 + 4 秒高空全景收尾，节奏最紧、最抓人。
- **`showcase_20s`（20 秒 · 多地标展示）**：适合大型商业综合体、湖泊湿地公园或多重点建筑，每个特写多留呼吸感或增加中景过渡。
- **`tour_30s`（30 秒 · B 站深度巡礼）**：适合整座大学校园或完整城市片区横屏宣传片，充裕展示多建筑打卡点与宏大空间格局。

| Act | Timing | Director's Camera Grammar | Visual Purpose |
| :--- | :--- | :--- | :--- |
| **Act 1 — High-Altitude Drone Overview (`高空全局白模建构`)** | `0.0s – 2.6s` | High-altitude drone establishing glide (`24mm` wide, high Z) framing the **entire site, plaza/lake, roads, skyline & mountains** | Viewers immediately understand global layout & scale while 4 staggered construction waves rapidly grow the white-clay + wireframe model from ground up! |
| **Act 2 — Rapid Color & Light Ignition (`利落快速上色`)** | `2.6s – 3.4s` | Drone holds grand overview as a snappy **0.8s luminous diagonal sweep** ignites across the entire scene | Instant, high-impact reveal from architectural clay into full PBR materials, weather sky (`snow_sunset` / `rainy_night` / `golden_hour`), and glowing signage! |
| **Act 3 — Crisp Editorial Close-Up Cuts (`电影级快切特写`)** | `3.4s – 7.2s` | **Hard editorial cuts** (zero dizzy whip-pans!):<br>• **Cut A (`34–40mm`)**: Low-angle monumental push-in toward the hero facade, signage & plaza/water reflection.<br>• **Cut B (`46–50mm` tele)**: Tight cinematic tracking close-up across the subject's signature detail (CR400 bullet train / lakeside arch bridge & pavilion / mall LED billboard & towers / campus gate). | Shows off architectural craft, texture richness, and human-scale atmosphere with cinema trailer pacing! |
| **Act 4 — Grand Drone Pull-Back Finale (`宏大全局拉升收尾`)** | `7.2s – 10.0s` | Crisp cut back to a **sweeping high-altitude drone pull-back & rise (`28mm → 24mm`)** | Leaves the viewer with an unforgettable full-world establishing poster frame! |

---

## 2. Customizing Your Own Director Shots (`custom_shots`)

`scripts/promo_video.py` automatically computes smart 4-Act drone + close-up shots from any scene's bounding box, **AND** lets Agents inject bespoke `custom_shots` tailored to the exact landmark:
- **Commercial Mall (e.g., 秦皇岛茂业天地)**: Tilt Cut B sharply upward past the glowing outdoor LED screen toward the rising glass office towers in `rainy_night`.
- **Scenic Lake Park (e.g., 太原晋阳湖)**: Skim Cut B low across the water surface toward the illuminated arch bridge & octagonal lakeside pavilion in `golden_hour`.
- **HSR Station (e.g., 长治东站)**: Glide Cut B right alongside the snow-dusted platform canopy & aerodynamic CR400 Fuxing nose in `snow_sunset`.

---

## 3. One-Line Run Commands

```powershell
# 默认 15 秒黄金节奏横屏宣传片（--preset short_15s | showcase_20s | tour_30s）
blender --background out/world.blend --python scripts/promo_video.py -- --out out/promo_video.mp4 --preset short_15s

# 9:16 竖屏爆款版（抖音 / 小红书 / 视频号，15秒黄金完播率）
blender --background out/world.blend --python scripts/promo_video.py -- --out out/promo_vertical.mp4 --ratio 9:16 --preset short_15s

# 极速预览小样（快速核验高空全局与快切节奏）
blender --background out/world.blend --python scripts/promo_video.py -- --out out/promo_draft.mp4 --draft

# 1080p 高清成片
blender --background out/world.blend --python scripts/promo_video.py -- --out out/promo_1080p.mp4 --res 1920x1080
```

---

## 4. Visual QA Keyframes Before Delivery

Inspect all 4 auto-exported act keyframes in `out/promo_keyframes/`:
1. `act1_drone_clay.png` — confirms high-altitude full-world overview & crisp white-clay wireframe build-up;
2. `act2_rapid_color_wipe.png` — confirms punchy luminous clay-to-color transition;
3. `act3_closeup_hero.png` — confirms dramatic, unobstructed architectural close-up framing;
4. `act4_drone_finale.png` — confirms grand, balanced full-world closing panorama.
