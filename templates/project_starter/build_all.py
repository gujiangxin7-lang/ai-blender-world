"""
build_all.py — Master 7-Module Orchestrator for ai-blender-world.

Run headlessly from your project directory:
  blender --background --python build_all.py
Optional flags after `--`:
  --skip-renders    Build .blend + run geometry audit only (fastest iteration)
  --skip-glb        Skip Module 7 Three.js GLB export
  --promo           Run Module 8 Promo Video Generator (Clay Build-Up -> Color Wipe -> Tour)
  --promo-draft     Run fast draft preview of Module 8 Promo Video
  --massing-only    Stop after Module 2 + 4-view massing sheet
"""

from __future__ import annotations

import json
import os
import sys

import bpy

PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))

# Auto-locate ai-blender-world/scripts/ relative to templates/project_starter OR env var
CANDIDATE_SCRIPT_DIRS = [
    os.environ.get("ABW_SCRIPTS_DIR", ""),
    os.path.abspath(os.path.join(PROJECT_DIR, "..", "..", "scripts")),
    os.path.abspath(os.path.join(PROJECT_DIR, "scripts")),
]
for d in CANDIDATE_SCRIPT_DIRS:
    if d and os.path.isdir(d) and d not in sys.path:
        sys.path.insert(0, d)
        break
if PROJECT_DIR not in sys.path:
    sys.path.insert(0, PROJECT_DIR)

import compat_bpy as cb  # noqa: E402
import qa_audit  # noqa: E402

import _01_site as mod_site  # noqa: E402
import _02_massing as mod_massing  # noqa: E402
import _03_hero_arch as mod_hero  # noqa: E402
import _04_props_foliage as mod_props  # noqa: E402
import _05_weather_light as mod_weather  # noqa: E402
import _06_cameras_qa as mod_qa  # noqa: E402
import _07_export_glb as mod_export  # noqa: E402
import _08_promo_video as mod_promo  # noqa: E402


def parse_extra_args() -> set:
    if "--" in sys.argv:
        return set(sys.argv[sys.argv.index("--") + 1 :])
    return set()


def main() -> None:
    flags = parse_extra_args()
    out_dir = os.path.join(PROJECT_DIR, "out")
    renders_dir = os.path.join(out_dir, "renders")
    os.makedirs(renders_dir, exist_ok=True)

    with open(os.path.join(PROJECT_DIR, "blueprint.json"), "r", encoding="utf-8") as f:
        bp = json.load(f)

    scene = cb.reset_scene_metric(fps=30)
    cb.set_render_engine(scene, bp.get("weather", {}).get("render_engine", "EEVEE"))

    # Module 2a: Site ground, plaza, approach boulevard & 360° horizon backdrop
    ctx = {"project_dir": PROJECT_DIR, "out_dir": out_dir, "renders_dir": renders_dir}
    ctx["site"] = mod_site.build(bp, ctx)

    # Module 2b: White-box massing check
    if "--massing-only" in flags:
        mod_massing.build(bp, ctx)
        mod_weather.build(bp, ctx, quick_clay=True)
        qa_audit.render_four_view_massing(renders_dir)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out_dir, "massing.blend"))
        print("[build_all] Stopped after Module 2 massing preview.")
        return

    # Module 3: Hero architectural assembly
    ctx["hero"] = mod_hero.build(bp, ctx)

    # Module 4: Instanced street furniture, lamps & foliage
    ctx["props"] = mod_props.build(bp, ctx)

    # Module 5: Materials & physical weather / lighting (+ optional multi-weather timeline)
    ctx["weather"] = mod_weather.build(bp, ctx)

    # Module 6: Cameras, hard geometry audit & visual renders
    audit_result = mod_qa.build(bp, ctx, render_stills=("--skip-renders" not in flags))

    # Save master editable Blender project BEFORE glTF flattening or promo animation!
    blend_path = os.path.join(out_dir, "world.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    print(f"[build_all] Saved editable Blender scene -> {blend_path}")

    # Module 8 (Optional): One-Click Promo Video Showreel (run BEFORE GLB material flattening!)
    if "--promo" in flags or "--promo-draft" in flags or bp.get("promo_video", {}).get("enabled", False):
        mod_promo.build(bp, ctx, draft=("--promo-draft" in flags))

    # Module 7 (Optional): Three.js GLB export + web walkthrough bundle
    if bp.get("export_web", {}).get("enabled", False) and "--skip-glb" not in flags:
        mod_export.build(bp, ctx)

    if not audit_result["passed"]:
        print("[build_all] WARNING: QA audit reported FAIL(s). Inspect out/qa_report.txt and fix!")


if __name__ == "__main__":
    main()
