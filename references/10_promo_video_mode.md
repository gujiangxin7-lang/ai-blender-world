# Module 8 (Optional) — One-Click Promo Video Generator (`promo_video.py`)

Triggered whenever the user finishes modeling and says: **"做一下这个宣传视频" / "生成白模变实景的宣传片" / "渲染发抖音/B站的展示视频"**.

Designed specifically for viral 3D architectural showcase reels on **Douyin, Bilibili, Xiaohongshu, and YouTube** — works automatically on ANY `.blend` scene built by `ai-blender-world` (HSR station, mall, lake park, campus, or global OSM district)!

---

## 1. The Signature 3-Act Visual Structure (Default 10s @ 30fps)

```text
  0.0s ─────────────── 2.8s ─────────── 3.9s ───────────────────────── 10.0s
  │  ACT 1: 白模生长历程  │ ACT 2: 推拉扫光上色 │   ACT 3: 电影级实景宣传巡游   │
  │  Wide Aerial Clay +   │ Dramatic Dolly     │ Smooth Low-Angle Hero Reveal │
  │  Wireframe Pop-Up     │ Push-In + Glowing  │ → Signature Zone Orbit Glide │
  │  (地基→配景→主角→树灯) │ Diagonal Color Wipe│ → Grand Pull-Back Finale     │
```

| Act | Time Window | Camera Movement | Visual Treatment |
| :--- | :--- | :--- | :--- |
| **Act 1: White-Clay Build-Up (`白模生长`)** | `0.0 s – 2.8 s` (Frames `1–84`) | Wide high aerial establishing sweep showing the entire site footprint | Clean matte architectural white clay + subtle wireframe edge accents (`ABW_PromoClay`) on neutral studio lighting. Scene collections grow rapidly in 4 staggered waves (`01_Site` → Backdrop/Urban → `03_Hero` Architecture/Signage/Trains/Bridges → `04_Props` Lamps & Trees) via snappy smooth ease-out Z-scale rise! |
| **Act 2: Dolly Push-In & Color Reveal (`推拉上色`)** | `2.8 s – 3.9 s` (Frames `85–117`) | Dynamic swooping dolly push-in from wide aerial down into dramatic Hero elevation | Synchronized **two-pass render** (Clay Pass + Full Colored PBR/Weather Pass) blended via a crisp **diagonal luminous color-reveal sweep wipe** right as the camera rushes forward — ZERO broken shaders, works on 100% of materials! |
| **Act 3: Cinematic Showcase Tour (`宣传片巡游`)** | `3.9 s – 10.0 s` (Frames `118–300`) | Smooth cinema Bezier orbit & tracking curve gliding past the front facade/reflections, signature features (trains / arch bridge / LED screen), and finishing in a majestic pull-back hero shot | Full colored PBR materials + requested weather lighting (`snow_sunset`, `rainy_night`, `golden_hour`, etc.) + glowing signage & warm interior reflections! |

---

## 2. One-Line Run Commands

Run directly against your saved `out/world.blend` (does NOT overwrite `world.blend` — saves a separate `out/promo_animated.blend` + `out/promo_video.mp4`):

```powershell
# 16:9 横屏宣传片（B站 / YouTube，默认 1280x720 30fps，约 10 秒）
blender --background out/world.blend --python scripts/promo_video.py -- --out out/promo_video.mp4

# 9:16 竖屏爆款版（抖音 / 小红书 / 视频号）
blender --background out/world.blend --python scripts/promo_video.py -- --out out/promo_vertical.mp4 --ratio 9:16

# 极速预览小样（快速检查运镜和白模生长节奏，15 秒内出片）
blender --background out/world.blend --python scripts/promo_video.py -- --out out/promo_draft.mp4 --draft

# 1080p 高清成片
blender --background out/world.blend --python scripts/promo_video.py -- --out out/promo_1080p.mp4 --res 1920x1080
```

---

## 3. Customization Options

- `--duration 10.0`: Total video length in seconds (Act 1 automatically stays `~2.8 s` so the clay intro is punchy and never drags).
- `--fps 30`: Frame rate (`24` or `30`).
- `--ratio 16:9 | 9:16`: Landscape (Bilibili/YouTube) or Portrait (Douyin/Xiaohongshu).
- `--wipe diagonal | left_right | radial`: Transition style when switching from white-clay to full-color PBR!
- `--draft`: Fast preview mode (`640x360`, `18 fps`, `6.0 s`) to verify camera choreography before final 1080p render.

---

## 4. Delivering Promo Video to the User

After `promo_video.py` finishes:
1. Verify `out/promo_video.mp4` exists and is non-empty.
2. Inspect 3 diagnostic keyframe stills saved automatically in `out/promo_keyframes/` (`act1_clay_buildup.png`, `act2_color_wipe.png`, `act3_color_hero.png`) to confirm:
   - Act 1 clearly shows the wide white-clay build-up;
   - Act 2 shows the crisp split between white clay and full color during the push-in;
   - Act 3 shows clean, cinematic framing with zero geometry obstruction.
3. Deliver both `out/promo_video.mp4` (ready to post/edit) AND `out/promo_animated.blend` (editable camera & animation project).
