# Blender 4.0 – 5.3+ Python API (`bpy`) Guardrails

LLM training data is heavily biased toward Blender 2.8–3.6 code. The table below catalogs the **exact breaking changes verified on Blender 4.x and Blender 5.3.1** that cause scripts from DeepSeek, Doubao, and even frontier models to crash. **Always prefer `scripts/compat_bpy.py` helpers over raw calls.**

---

## 1. Verified Breaking Changes (Blender 3.x → 4.x → 5.3.1)

| Area | Broken Legacy Code (NEVER Write) | Safe Cross-Version Code (`4.0 – 5.3+`) |
| :--- | :--- | :--- |
| **EEVEE Engine Name** | `scene.render.engine = 'BLENDER_EEVEE_NEXT'` (crashes in 5.0+ where it reverted to `'BLENDER_EEVEE'`!) or `'BLENDER_EEVEE'` (crashes in 4.2–4.5!) | Call `compat_bpy.set_render_engine(scene, 'EEVEE')` — dynamically inspects `enum_items` (`BLENDER_EEVEE` vs `BLENDER_EEVEE_NEXT`). |
| **Physical Sky Type** | `sky.sky_type = 'NISHITA'` (**CRASHES in Blender 5.3+!** Removed and replaced by `'MULTIPLE_SCATTERING'` / `'SINGLE_SCATTERING'`) | Call `compat_bpy.create_physical_sky(world_nt)` — selects `'MULTIPLE_SCATTERING'` if present, else `'NISHITA'`, else `'HOSEK_WILKIE'`. |
| **Sky Dust Property** | `sky.dust_density = 1.5` (**AttributeError in Blender 5.3+!**) | Check `if hasattr(sky, 'dust_density'):` before assigning; use `air_density`, `ozone_density`, `sun_elevation`, `sun_rotation`, `altitude`. |
| **Principled BSDF Sockets** | `bsdf.inputs['Specular']`, `bsdf.inputs['Subsurface']`, `bsdf.inputs['Transmission']`, or numeric indices like `bsdf.inputs[7]` | Use `compat_bpy.set_bsdf(bsdf, ...)` with 4.x/5.x names: `'Base Color'`, `'Metallic'`, `'Roughness'`, `'Specular IOR Level'`, `'Subsurface Weight'`, `'Transmission Weight'`, `'Coat Weight'`, `'Emission Color'`, `'Emission Strength'`. |
| **ShaderNodeMix (RGBA)** | `mix = nt.nodes.new('ShaderNodeMix'); mix.data_type='RGBA'; mix.inputs['A']` (**BUG!** Grabs FLOAT input index 2 instead of RGBA input index 6!) | Use `compat_bpy.mix_rgba(nt, fac, col_a, col_b)` which matches sockets where `s.type == 'RGBA'` (indices 6, 7 and output index 2). |
| **Auto Smooth** | `mesh.use_auto_smooth = True` (**Removed in Blender 4.1+!**) | Use `mesh.polygons.foreach_set('use_smooth', ...)` + bevels / edge split modifier, or `compat_bpy.set_smooth_shading(obj, smooth=True)`. |
| **Compositor Node Tree** | `scene.use_nodes = True; scene.node_tree.nodes` (**Deprecated/None in Blender 5.x!** Uses `compositing_node_group`.) | Use `compat_bpy.setup_compositor_glare(scene, ...)` which safely detects 5.x vs 4.x compositor APIs and gracefully skips if unavailable. |
| **`Material.use_nodes` / `World.use_nodes`** | Still works in 5.3 with DeprecationWarning; may disappear in 6.0 | Use `compat_bpy.ensure_node_tree(mat_or_world)` which checks `if getattr(id, 'node_tree', None) is None:` before touching `use_nodes`. |
| **Context-Fragile `bpy.ops`** | Repeated `bpy.ops.mesh.primitive_cube_add()` + `bpy.ops.object.mode_set()` in loops | Build geometry via `bmesh.new()` + `bpy.data.meshes.new()` + `bpy.data.objects.new()` + `collection.objects.link(obj)` — 100% headless-safe and 10x faster! |
| **Material Memory Leaks** | `bpy.data.materials.new("Concrete")` inside loops creates `.001`, `.002` duplicates | Reuse materials by exact name lookup (`pbr_kit.get_material(name)`). |
| **Text Extrusion Fonts (Chinese)** | Default `Bfont` cannot render Chinese characters (shows empty/missing glyphs!) | Use `compat_bpy.load_cjk_font()` which auto-discovers system CJK fonts on Windows (`msyh.ttc`, `simhei.ttf`, `Deng.ttf`), macOS (`PingFang.ttc`, `STHeiti`), or Linux (`NotoSansCJK`). |

---

## 2. Clean Collection Organization Convention

Every script places created objects into deterministic top-level collections so debugging and Module 7 export are effortless:

- `01_Site` — Terrain, plazas, roads, bridges, water pools, horizon mountains/skyline
- `02_Massing` — White-box blocks (hidden or deleted once `03_Hero` replaces them)
- `03_Hero` — Main station hall / campus landmarks / roofs / curtain walls / signage / tracks & trains
- `04_Props` — Instanced lamps, trees, benches, planters, signs, vehicles
- `05_Weather_Light` — Sun lamps, night accent lights, volumetric boxes, snowflake/rain instances *(excluded from Three.js GLB export!)*
- `06_Cameras` — Named hero & QA cameras *(excluded from Three.js GLB export!)*
