# Module 6 — Automated Geometry Audit, 5-Juror Review & Root-Cause Repair

Never declare a Blender scene finished on the first generation pass. Every scene passes **both** programmatic hard geometry auditing AND structured visual critique.

---

## 1. Automated Hard Geometry Audit (`scripts/qa_audit.py`)

This gate is specifically designed to close the gap for **text-only / weaker models (Doubao / DeepSeek)** that cannot inspect viewport pixels directly. Running `qa_audit.run_audit(blueprint, out_dir)` outputs `qa_report.txt` with unambiguous `[PASS]` / `[FAIL]` / `[WARN]` lines:

| Check ID | What It Measures | Failure Threshold | Root-Cause Fix |
| :--- | :--- | :--- | :--- |
| `QA-01 Metric Unit` | `scene.unit_settings.system == 'METRIC'` & `scale_length == 1.0` | Not metric | Set metric in `01_site.py` |
| `QA-02 Transform Hygiene` | Unapplied non-uniform scale (`|sx-1|>0.01` on hero/export meshes) | Any hero mesh with distorted scale | Apply scale or build at real size in `bmesh` |
| `QA-03 Ground Contact` | Floating meshes (`min_z > 0.15 m` for grounded buildings/props/trains, excluding roofs/canopies/lamps/signage/particles) | Any unexpected floating grounded object | Snap object `min_z` to supporting slab/rail top `Z` |
| `QA-04 Ground Burying` | Deep unintended underground sink (`max_z < 0.0` for non-foundation meshes) | Buried structures | Raise `Z` offset to `0.0` |
| `QA-05 Material Coverage` | Meshes without any material slot (excluding hidden/wire helpers) | Any visible hero/mid mesh missing material | Assign via `pbr_kit.get_material(...)` |
| `QA-06 Horizon Completeness` | Scene bounding radius covers backdrop (`max_xy >= 220 m` for exteriors) | Tiny isolated island with empty void | Call `build_horizon_mountains` or `build_urban_skyline_ring` |
| `QA-07 Camera Rig` | At least 4 named cameras (`Cam_01..04`) aimed at valid targets | Missing cameras or inside solid geometry | Rebuild camera rig in `06_cameras_qa.py` |
| `QA-08 Polygon Budget` | Evaluated triangles vs target (`<= 500k` web, `<= 2M` local) | Exceeds budget | Convert repeated trees/lamps/sleepers to `compat_bpy.instance_mesh` |
| `QA-09 Normal & Bounds` | Degenerate zero-dimension meshes (`dim == 0` on all 3 axes) | Corrupt empty mesh | Fix builder dimensions |

---

## 2. Visual Verification Renders

1. **Massing Gate (Module 2):** `qa_audit.render_four_view_massing(...)` renders `NE / NW / SE / SW` aerial clay views stitched into `qa_4view_massing.png`.
2. **Final Hero Shots (Module 6):** Renders `Cam_01_AerialHero.png`, `Cam_02_FrontAxis.png`, `Cam_03_EyeLevel.png`, `Cam_04_DetailClose.png`.
3. **Same-Camera Before/After Rule:** Whenever fixing a visual defect, NEVER move the camera to hide the problem. Re-render from the **exact same camera** (`*_v1.png` vs `*_v2.png`) and compare side-by-side!

---

## 3. Five-Juror Scoring Gate (Every Juror Must Reach ≥ 8 / 10)

Score each dimension honestly from 1 to 10 (max 3 repair rounds):

1. **Scale & Proportion Fidelity (`尺度还原度`)**
   - Do building heights, road widths, platform clearances, train heights, and lamp/tree heights match real-world human scale?
2. **Landmark Recognizability (`地标辨识度`)**
   - Without reading text labels, can a viewer immediately identify the archetype and requested signature features (roof silhouette, signage text, plaza axis, campus gate/field)?
3. **Horizon & Spatial Composition (`空间层次与地平线`)**
   - Are Foreground (plaza/lamps/paving), Midground (hero architecture), and Background (mountains/urban skyline) all present with zero empty void edges?
4. **Material & Weather Realism (`材质与天气氛围`)**
   - Zero plastic flat boxes? Clear warm-interior vs cool-exterior light contrast? Does snow/rain visibly couple to roofs and pavement?
5. **Engineering Hygiene (`工程规范与性能`)**
   - Zero `[FAIL]` lines in `qa_report.txt`? Clean Outliner collections (`01_Site`, `02_Hero`, `03_Props`, `04_Weather_Light`, `05_Cameras`)? Instanced props?

---

## 4. The 4-Part Effect Repair Contract (Distilled from Viral Workflow)

Whenever repairing a defect (or when a Chat-Mode user sends back `qa_report.txt` + a screenshot), ALWAYS write this 4-part diagnosis **before** editing code:

```markdown
### 返修单（Round N）
1. **目标与参考**：明确修完后该区域应达到的真实画面效果（例如：雪后黄昏下站前广场呈现薄雪与微弱金色倒影，远处太行山轮廓清晰有层次）。
2. **问题清单（具体位置 + 根因）**：
   - ① [Cam_02 正立面] 远山过白发糊 → 根因：体积雾密度过高（0.008）吞掉了远山对比度。
   - ② [QA-03 审计报错] 东侧 3 棵行道树浮空 Z=+0.8m → 根因：未按广场标高 Z=0 落底。
3. **不许做什么（红线禁令）**：
   - ✕ 不许靠拉高雾气或虚化来遮掩远山或穿模问题；
   - ✕ 不许删减站台雨棚或复兴号车厢来凑合格；
   - ✕ 不许变动 `Cam_02_FrontAxis` 机位躲避缺陷。
4. **怎么验收**：
   - 只修改 `05_weather_light.py` 与 `04_props_foliage.py`，重跑后 `qa_report.txt` 零 `[FAIL]`，并用同一机位 `Cam_02_FrontAxis` 前后图对比确认远山锐利且树木稳落地。
```
