"""
promo_video.py — Module 8: Director's Cut & One-Take Architectural Promo Video Engine (v1.3).

Built from frame-by-frame analysis of viral 2026 Douyin & Bilibili 3D architectural showcase reels.
Supports 3 cinema camera styles + 3 platform-calibrated duration presets + custom director shot lists:

Camera Styles (`--style`):
  - `director_cut` (default): High-altitude drone white-clay build-up -> 0.8s rapid color ignition ->
      3 crisp editorial close-up cuts (Hero Facade 35-40mm, Detail Tele 46-50mm, Eye-Level 26-30mm) ->
      Grand high-altitude drone pull-back finale. Best for stations, malls, standalone landmarks, Douyin 15s.
  - `one_take`: Anti-motion-sickness continuous single-take drone flight! High-altitude white-clay
      overview -> rapid color ignition -> seamless swooping drone dive along the main axis/waterfront ->
      continuous sweeping pull-back & rise finale. Best for campuses, lakes/boardwalks, continuous axes.
  - `hybrid`: Best of both worlds — high drone clay build-up -> rapid color + seamless dive into facade ->
      2 crisp telephoto detail cuts -> grand drone finale. Ideal for 20s/30s hero showcases!

Duration Presets (`--preset`):
  - `short_15s` (default 15.0s): Douyin / Xiaohongshu golden retention window.
  - `showcase_20s` (20.0s): Multi-landmark complexes, malls, waterfront parks.
  - `tour_30s` (30.0s): Bilibili / YouTube horizontal deep architectural showcase.

Usage:
  blender --background out/world.blend --python scripts/promo_video.py -- --out out/promo_video.mp4
  blender --background out/world.blend --python scripts/promo_video.py -- --out out/promo_onetake.mp4 --style one_take --preset showcase_20s
  blender --background out/world.blend --python scripts/promo_video.py -- --out out/promo_douyin.mp4 --ratio 9:16 --style hybrid --preset short_15s
"""

from __future__ import annotations

import argparse
import math
import os
import shutil
import subprocess
import sys
from typing import Dict, List, Optional, Sequence, Tuple

import bpy
import numpy as np
from mathutils import Vector

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import compat_bpy as cb  # noqa: E402


# ---------------------------------------------------------------------------
# 1. Scene Bounds & Clay-Wireframe Override Material
# ---------------------------------------------------------------------------

def _compute_scene_bounds() -> Tuple[Vector, float, float]:
    """Return (hero_center, hero_radius, drone_radius) so drone overview frames the ENTIRE world."""
    scene = bpy.context.scene
    hero_objs = [
        o for o in scene.objects
        if o.type in ("MESH", "FONT")
        and not o.hide_render
        and any(c.name == "03_Hero" for c in o.users_collection)
    ]
    if not hero_objs:
        hero_objs = [
            o for o in scene.objects
            if o.type in ("MESH", "FONT")
            and not o.hide_render
            and "backdrop" not in o.name.lower()
            and "ground" not in o.name.lower()
        ]
    if not hero_objs:
        return Vector((0.0, 0.0, 12.0)), 90.0, 150.0

    mins = Vector((1e9, 1e9, 1e9))
    maxs = Vector((-1e9, -1e9, -1e9))
    for obj in hero_objs:
        for c in obj.bound_box:
            wc = obj.matrix_world @ Vector(c)
            mins.x, mins.y, mins.z = min(mins.x, wc.x), min(mins.y, wc.y), min(mins.z, wc.z)
            maxs.x, maxs.y, maxs.z = max(maxs.x, wc.x), max(maxs.y, wc.y), max(maxs.z, wc.z)

    center = (mins + maxs) * 0.5
    hero_span = math.hypot(maxs.x - mins.x, maxs.y - mins.y) * 0.5
    hero_radius = max(55.0, min(160.0, hero_span * 0.85))
    drone_radius = max(hero_radius * 1.45, 130.0)
    return center, hero_radius, drone_radius


def _create_clay_wire_material() -> bpy.types.Material:
    """Clean architectural matte white clay + crisp dark wireframe edges."""
    mat = bpy.data.materials.get("ABW_PromoClay")
    if mat is not None:
        return mat
    mat = bpy.data.materials.new("ABW_PromoClay")
    nt = cb.ensure_node_tree(mat)
    nodes, links = nt.nodes, nt.links
    nodes.clear()

    out = nodes.new("ShaderNodeOutputMaterial")
    out.location = (420, 0)
    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (120, 0)
    cb.set_bsdf(bsdf, **{"Roughness": 0.62, "Metallic": 0.0, "Specular IOR Level": 0.35})
    links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    wire = nodes.new("ShaderNodeWireframe")
    wire.location = (-360, 120)
    wire.use_pixel_size = True
    wire.inputs["Size"].default_value = 1.1

    _, mixed_col = cb.mix_rgba(
        nt,
        factor_socket=wire.outputs["Fac"],
        color_a=(0.84, 0.85, 0.87),
        color_b=(0.13, 0.16, 0.21),
        location=(-120, 100),
    )
    links.new(mixed_col, bsdf.inputs["Base Color"])
    return mat


def _create_clay_studio_world() -> bpy.types.World:
    """Crisp neutral architectural studio daylight sky for Act 1 white-clay drone overview."""
    world = bpy.data.worlds.get("ABW_PromoClayWorld")
    if world is None:
        world = bpy.data.worlds.new("ABW_PromoClayWorld")
    nt = cb.ensure_node_tree(world)
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = (0.44, 0.47, 0.52, 1.0)
    bg.inputs["Strength"].default_value = 1.35
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    return world


# ---------------------------------------------------------------------------
# 2. Staged 4-Wave Rapid Clay Build-Up Animation (Act 1)
# ---------------------------------------------------------------------------

def _animate_clay_buildup(buildup_end_frame: int) -> Dict[str, Tuple[Vector, bool]]:
    """Animate the entire world rising rapidly in 4 waves during Act 1 high-altitude drone shot."""
    scene = bpy.context.scene
    originals: Dict[str, Tuple[Vector, bool]] = {}

    wave1, wave2, wave3, wave4 = [], [], [], []
    for obj in scene.objects:
        if obj.type not in ("MESH", "FONT") or obj.hide_render:
            continue
        if obj.name.startswith("ABW_Particle_"):
            continue
        originals[obj.name] = (obj.scale.copy(), obj.hide_render)
        cols = {c.name for c in obj.users_collection}
        lname = obj.name.lower()

        if "01_Site" in cols and not ("backdrop" in lname or "mountain" in lname or "skyline" in lname):
            wave1.append(obj)
        elif "backdrop" in lname or "mountain" in lname or "skyline" in lname or "osm_" in lname:
            wave2.append(obj)
        elif "03_Hero" in cols:
            min_z = min((obj.matrix_world @ Vector(c)).z for c in obj.bound_box)
            wave3.append((min_z, obj))
        else:
            wave4.append(obj)

    wave3_sorted = [o for _, o in sorted(wave3, key=lambda item: item[0])]
    total = max(20, buildup_end_frame)

    wave_specs = [
        (wave1, 1, int(total * 0.24)),
        (wave2, int(total * 0.16), int(total * 0.48)),
        (wave3_sorted, int(total * 0.34), int(total * 0.84)),
        (wave4, int(total * 0.72), total),
    ]

    for objs, f_start, f_end in wave_specs:
        if not objs:
            continue
        span = max(4, f_end - f_start)
        pop_dur = max(3, min(8, int(total * 0.12)))
        n = len(objs)
        for idx, obj in enumerate(objs):
            orig_scale = originals[obj.name][0]
            t_frac = idx / max(1, n - 1) if n > 1 else 0.0
            obj_start = int(round(f_start + t_frac * max(1, span - pop_dur)))
            obj_done = min(total, obj_start + pop_dur)

            if obj_start > 1:
                obj.hide_render = True
                obj.keyframe_insert(data_path="hide_render", frame=1)
                obj.hide_render = True
                obj.keyframe_insert(data_path="hide_render", frame=max(1, obj_start - 1))

            obj.hide_render = False
            obj.keyframe_insert(data_path="hide_render", frame=obj_start)

            obj.scale = (orig_scale.x, orig_scale.y, max(0.001, orig_scale.z * 0.002))
            obj.keyframe_insert(data_path="scale", frame=max(1, obj_start))

            obj.scale = orig_scale
            obj.keyframe_insert(data_path="scale", frame=max(obj_start + 1, obj_done))

    return originals


# ---------------------------------------------------------------------------
# 3. Camera Choreography Engines: `director_cut`, `one_take`, `hybrid`
# ---------------------------------------------------------------------------

def _catmull_rom(pts: Sequence[Vector], t_global: float) -> Vector:
    """Smooth anti-motion-sickness spline evaluation across control points for `one_take` drone flights."""
    n = len(pts)
    if n == 1:
        return pts[0].copy()
    u = max(0.0, min(1.0, t_global)) * (n - 1)
    i = min(n - 2, int(u))
    t = u - i
    p0 = pts[max(0, i - 1)]
    p1 = pts[i]
    p2 = pts[min(n - 1, i + 1)]
    p3 = pts[min(n - 1, i + 2)]
    t2 = t * t
    t3 = t2 * t
    return 0.5 * (
        (2.0 * p1)
        + (-p0 + p2) * t
        + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * t2
        + (-p0 + 3.0 * p1 - 3.0 * p2 + p3) * t3
    )


def _create_promo_camera_rig() -> Tuple[bpy.types.Object, bpy.types.Object]:
    for old_name in ("Cam_Promo", "Cam_Promo_Target"):
        old = bpy.data.objects.get(old_name)
        if old:
            bpy.data.objects.remove(old, do_unlink=True)

    target = bpy.data.objects.new("Cam_Promo_Target", None)
    cb.link_object(target, "06_Cameras")

    cam_data = bpy.data.cameras.new("Cam_Promo_Data")
    cam_data.clip_start = 0.25
    cam_data.clip_end = 3200.0
    cam = bpy.data.objects.new("Cam_Promo", cam_data)
    cb.link_object(cam, "06_Cameras")

    track = cam.constraints.new(type="TRACK_TO")
    track.target = target
    track.track_axis = "TRACK_NEGATIVE_Z"
    track.up_axis = "UP_Y"
    bpy.context.scene.camera = cam
    return cam, target


def _build_director_shots(
    center: Vector,
    hero_r: float,
    drone_r: float,
    total_frames: int,
    f_act1_end: int,
    f_wipe_end: int,
    style: str = "director_cut",
    is_vertical: bool = False,
    custom_shots: Optional[List[dict]] = None,
) -> List[dict]:
    """Generate clean editorial shots for `director_cut` or `hybrid` modes."""
    if custom_shots:
        return custom_shots

    cx, cy, cz = center.x, center.y, max(10.0, center.z)
    vm = 1.24 if is_vertical else 1.0
    rem = max(30, total_frames - f_wipe_end)

    if style == "hybrid":
        # Hybrid: High-Altitude Drone Clay -> Seamless Dive into Facade during Color Ignite -> 2 Crisp Tele Cuts -> Grand Drone Finale
        f_dive_end = f_wipe_end + int(rem * 0.22)
        f_cut1_end = f_wipe_end + int(rem * 0.50)
        f_cut2_end = f_wipe_end + int(rem * 0.74)
        return [
            {
                "name": "Shot1_HighDrone_DiveIn",
                "f0": 1,
                "f1": f_dive_end,
                "waypoints_loc": [
                    (cx + drone_r * 1.42 * vm, cy - drone_r * 1.68 * vm, cz + drone_r * 1.18),
                    (cx + drone_r * 0.82 * vm, cy - drone_r * 1.48 * vm, cz + drone_r * 0.85),
                    (cx + hero_r * 0.12 * vm, cy - hero_r * 1.08 * vm, max(7.0, cz * 0.55)),
                ],
                "waypoints_tgt": [
                    (cx, cy + hero_r * 0.12, cz * 0.35),
                    (cx, cy + hero_r * 0.05, cz * 0.50),
                    (cx, cy - hero_r * 0.08, cz * 0.76),
                ],
                "lens0": 24.0,
                "lens1": 34.0,
            },
            {
                "name": "Shot2_CloseUp_DetailTele",
                "f0": f_dive_end + 1,
                "f1": f_cut1_end,
                "loc0": (cx - hero_r * 1.08 * vm, cy - hero_r * 0.25 * vm, max(9.0, cz * 0.70)),
                "loc1": (cx - hero_r * 0.82 * vm, cy + hero_r * 0.55 * vm, max(12.0, cz * 0.84)),
                "tgt0": (cx + hero_r * 0.10, cy + hero_r * 0.15, cz * 0.54),
                "tgt1": (cx + hero_r * 0.18, cy + hero_r * 0.28, cz * 0.48),
                "lens0": 46.0,
                "lens1": 52.0,
            },
            {
                "name": "Shot3_CloseUp_EyeLevelReflection",
                "f0": f_cut1_end + 1,
                "f1": f_cut2_end,
                "loc0": (cx + hero_r * 0.46 * vm, cy - hero_r * 1.12 * vm, 2.6),
                "loc1": (cx + hero_r * 0.20 * vm, cy - hero_r * 0.90 * vm, 3.8),
                "tgt0": (cx - hero_r * 0.06, cy - hero_r * 0.08, cz * 0.65),
                "tgt1": (cx, cy - hero_r * 0.05, cz * 0.76),
                "lens0": 26.0,
                "lens1": 32.0,
            },
            {
                "name": "Shot4_GrandDrone_Finale",
                "f0": f_cut2_end + 1,
                "f1": total_frames,
                "loc0": (cx - drone_r * 0.65 * vm, cy - drone_r * 1.25 * vm, cz + drone_r * 0.55),
                "loc1": (cx + drone_r * 1.15 * vm, cy - drone_r * 1.65 * vm, cz + drone_r * 0.98),
                "tgt0": (cx, cy + hero_r * 0.05, cz * 0.52),
                "tgt1": (cx, cy + hero_r * 0.10, cz * 0.42),
                "lens0": 28.0,
                "lens1": 24.0,
            },
        ]

    # Default `director_cut`: 4-Act 5-Shot high-retention montage
    f_cut1_end = f_wipe_end + int(rem * 0.24)
    f_cut2_end = f_wipe_end + int(rem * 0.48)
    f_cut3_end = f_wipe_end + int(rem * 0.72)

    return [
        {
            "name": "Shot1_HighDrone_Overview",
            "f0": 1,
            "f1": f_wipe_end,
            "loc0": (cx + drone_r * 1.40 * vm, cy - drone_r * 1.65 * vm, cz + drone_r * 1.15),
            "loc1": (cx + drone_r * 0.85 * vm, cy - drone_r * 1.48 * vm, cz + drone_r * 0.88),
            "tgt0": (cx, cy + hero_r * 0.12, cz * 0.35),
            "tgt1": (cx, cy + hero_r * 0.06, cz * 0.48),
            "lens0": 24.0,
            "lens1": 27.0,
        },
        {
            "name": "Shot2_CloseUp_HeroFacade",
            "f0": f_wipe_end + 1,
            "f1": f_cut1_end,
            "loc0": (cx - hero_r * 0.28 * vm, cy - hero_r * 1.28 * vm, max(5.5, cz * 0.42)),
            "loc1": (cx + hero_r * 0.08 * vm, cy - hero_r * 0.86 * vm, max(7.5, cz * 0.56)),
            "tgt0": (cx, cy - hero_r * 0.12, cz * 0.78),
            "tgt1": (cx, cy - hero_r * 0.10, cz * 0.82),
            "lens0": 34.0,
            "lens1": 40.0,
        },
        {
            "name": "Shot3_CloseUp_DetailGlide",
            "f0": f_cut1_end + 1,
            "f1": f_cut2_end,
            "loc0": (cx - hero_r * 1.10 * vm, cy - hero_r * 0.25 * vm, max(9.0, cz * 0.72)),
            "loc1": (cx - hero_r * 0.85 * vm, cy + hero_r * 0.55 * vm, max(12.0, cz * 0.85)),
            "tgt0": (cx + hero_r * 0.10, cy + hero_r * 0.15, cz * 0.55),
            "tgt1": (cx + hero_r * 0.18, cy + hero_r * 0.28, cz * 0.48),
            "lens0": 46.0,
            "lens1": 50.0,
        },
        {
            "name": "Shot4_CloseUp_EyeLevelReveal",
            "f0": f_cut2_end + 1,
            "f1": f_cut3_end,
            "loc0": (cx + hero_r * 0.46 * vm, cy - hero_r * 1.12 * vm, 2.6),
            "loc1": (cx + hero_r * 0.22 * vm, cy - hero_r * 0.94 * vm, 3.8),
            "tgt0": (cx - hero_r * 0.06, cy - hero_r * 0.08, cz * 0.65),
            "tgt1": (cx, cy - hero_r * 0.05, cz * 0.76),
            "lens0": 26.0,
            "lens1": 30.0,
        },
        {
            "name": "Shot5_GrandDrone_Finale",
            "f0": f_cut3_end + 1,
            "f1": total_frames,
            "loc0": (cx - drone_r * 0.65 * vm, cy - drone_r * 1.25 * vm, cz + drone_r * 0.55),
            "loc1": (cx + drone_r * 1.15 * vm, cy - drone_r * 1.65 * vm, cz + drone_r * 0.98),
            "tgt0": (cx, cy + hero_r * 0.05, cz * 0.52),
            "tgt1": (cx, cy + hero_r * 0.10, cz * 0.42),
            "lens0": 28.0,
            "lens1": 24.0,
        },
    ]


def _setup_one_take_camera(
    center: Vector,
    hero_r: float,
    drone_r: float,
    total_frames: int,
    is_vertical: bool = False,
) -> List[str]:
    """
    Build an anti-motion-sickness continuous single-take drone flight (`one_take`):
    High-Altitude Overview -> Smooth Sweeping Dive -> Low Monumental Flyby -> Continuous Rise & Pull-Back!
    """
    cam, target = _create_promo_camera_rig()
    cx, cy, cz = center.x, center.y, max(10.0, center.z)
    vm = 1.22 if is_vertical else 1.0

    cam_pts = [
        Vector((cx + drone_r * 1.45 * vm, cy - drone_r * 1.65 * vm, cz + drone_r * 1.18)),  # 0%: High overview
        Vector((cx + drone_r * 0.72 * vm, cy - drone_r * 1.42 * vm, cz + drone_r * 0.72)),  # 25%: Begin smooth dive on color ignite
        Vector((cx + hero_r * 0.18 * vm, cy - hero_r * 1.02 * vm, max(6.0, cz * 0.46))),    # 50%: Low heroic facade flyby
        Vector((cx - hero_r * 0.92 * vm, cy - hero_r * 0.72 * vm, max(12.0, cz * 0.85))),   # 75%: Sweeping side detail pass
        Vector((cx - drone_r * 1.12 * vm, cy - drone_r * 1.52 * vm, cz + drone_r * 0.95)),  # 100%: Grand establishing rise finale
    ]
    tgt_pts = [
        Vector((cx, cy + hero_r * 0.10, cz * 0.36)),
        Vector((cx, cy + hero_r * 0.02, cz * 0.52)),
        Vector((cx, cy - hero_r * 0.08, cz * 0.75)),
        Vector((cx + hero_r * 0.06, cy + hero_r * 0.12, cz * 0.58)),
        Vector((cx, cy + hero_r * 0.08, cz * 0.44)),
    ]

    for fr in range(1, total_frames + 1):
        u = (fr - 1) / max(1, total_frames - 1)
        # Gentle ease at start & end, uniform smooth cruise in middle (anti-nausea archviz rule!)
        u_smooth = u + 0.04 * math.sin(u * math.tau) * (-0.5)
        u_smooth = max(0.0, min(1.0, u_smooth))
        cam.location = _catmull_rom(cam_pts, u_smooth)
        cam.keyframe_insert(data_path="location", frame=fr)
        target.location = _catmull_rom(tgt_pts, u_smooth)
        target.keyframe_insert(data_path="location", frame=fr)
        # Subtle dynamic focal length breathe (24mm high -> 34mm close -> 25mm wide finale)
        cam.data.lens = 24.0 + 10.0 * math.sin(u_smooth * math.pi)
        cam.data.keyframe_insert(data_path="lens", frame=fr)

    return ["OneTake_Continuous_DroneFlight"]


def _setup_promo_camera_from_shots(shots: Sequence[dict]) -> List[str]:
    cam, target = _create_promo_camera_rig()
    for sh in shots:
        f0, f1 = int(sh["f0"]), int(sh["f1"])
        l0, l1 = float(sh.get("lens0", 28.0)), float(sh.get("lens1", 28.0))
        span = max(1, f1 - f0)
        use_spline = "waypoints_loc" in sh
        w_loc = [Vector(p) for p in sh.get("waypoints_loc", [])]
        w_tgt = [Vector(p) for p in sh.get("waypoints_tgt", [])]
        p0 = Vector(sh["loc0"]) if not use_spline else None
        p1 = Vector(sh["loc1"]) if not use_spline else None
        t0 = Vector(sh["tgt0"]) if not use_spline else None
        t1 = Vector(sh["tgt1"]) if not use_spline else None

        for fr in range(f0, f1 + 1):
            u = (fr - f0) / span
            u_ease = 0.5 - 0.5 * math.cos(u * math.pi)
            if use_spline:
                cam.location = _catmull_rom(w_loc, u_ease)
                target.location = _catmull_rom(w_tgt, u_ease)
            else:
                cam.location = p0.lerp(p1, u_ease)
                target.location = t0.lerp(t1, u_ease)
            cam.keyframe_insert(data_path="location", frame=fr)
            target.keyframe_insert(data_path="location", frame=fr)
            cam.data.lens = l0 + (l1 - l0) * u_ease
            cam.data.keyframe_insert(data_path="lens", frame=fr)
    return [s["name"] for s in shots]


# ---------------------------------------------------------------------------
# 4. Native NumPy Luminous Clay -> Color Transition Composite & MP4 Encoding
# ---------------------------------------------------------------------------

def _load_image_np(path: str) -> np.ndarray:
    img = bpy.data.images.load(path, check_existing=False)
    w, h = img.size[0], img.size[1]
    arr = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(arr)
    bpy.data.images.remove(img)
    return arr.reshape((h, w, 4))


def _save_image_np(arr: np.ndarray, path: str) -> None:
    h, w, _ = arr.shape
    img = bpy.data.images.new("ABW_WipeOut", width=w, height=h, alpha=False)
    img.pixels.foreach_set(np.clip(arr, 0.0, 1.0).ravel())
    img.filepath_raw = path
    img.file_format = "PNG"
    img.save()
    bpy.data.images.remove(img)


def _composite_color_wipe(
    clay_path: str,
    color_path: str,
    out_path: str,
    progress: float,
    style: str = "diagonal",
) -> None:
    clay = _load_image_np(clay_path)
    color = _load_image_np(color_path)
    h, w, _ = clay.shape

    p = max(0.0, min(1.0, progress))
    p_ease = p * p * (3.0 - 2.0 * p)

    xs = np.linspace(0.0, 1.0, w, dtype=np.float32)[None, :]
    ys = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None]

    if style == "left_right":
        field = xs
    elif style == "radial":
        field = np.sqrt((xs - 0.5) ** 2 + (ys - 0.5) ** 2) * 1.42
    else:
        field = xs * 0.72 + (1.0 - ys) * 0.28

    edge = -0.10 + p_ease * 1.22
    soft = 0.042
    mask = np.clip((edge - field) / soft, 0.0, 1.0)[..., None]

    glow_band = np.exp(-((field - edge) / 0.020) ** 2)[..., None] * 0.55 * math.sin(p_ease * math.pi)
    glow_rgb = np.array([1.0, 0.86, 0.62, 0.0], dtype=np.float32)

    blended = clay * (1.0 - mask) + color * mask + glow_band * glow_rgb
    blended[..., 3] = 1.0
    _save_image_np(blended, out_path)


def _encode_frames_to_mp4(frames_dir: str, out_mp4: str, fps: int, width: int, height: int) -> str:
    os.makedirs(os.path.dirname(os.path.abspath(out_mp4)), exist_ok=True)
    ffmpeg_bin = shutil.which("ffmpeg")
    pattern = os.path.join(frames_dir, "frame_%04d.png")

    if ffmpeg_bin:
        cmd = [
            ffmpeg_bin, "-y",
            "-framerate", str(fps),
            "-i", pattern,
            "-c:v", "libx264",
            "-pix_fmt", "yuv420p",
            "-crf", "19",
            "-movflags", "+faststart",
            out_mp4,
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode == 0 and os.path.exists(out_mp4):
            print(f"[promo_video] Encoded MP4 via ffmpeg -> {out_mp4}")
            return out_mp4

    print("[promo_video] Encoding MP4 via Blender native VSE FFmpeg...")
    vse_scene = bpy.data.scenes.new("ABW_VSE_Encode")
    vse_scene.render.resolution_x = width
    vse_scene.render.resolution_y = height
    vse_scene.render.fps = fps
    vse_scene.sequence_editor_create()

    pngs = sorted(f for f in os.listdir(frames_dir) if f.startswith("frame_") and f.endswith(".png"))
    seq_api = vse_scene.sequence_editor.strips if hasattr(vse_scene.sequence_editor, "strips") else vse_scene.sequence_editor.sequences
    strip = seq_api.new_image(
        name="PromoFrames",
        filepath=os.path.join(frames_dir, pngs[0]),
        channel=1,
        frame_start=1,
    )
    for fn in pngs[1:]:
        strip.elements.append(fn)

    vse_scene.frame_start = 1
    vse_scene.frame_end = len(pngs)
    if hasattr(vse_scene.render.image_settings, "media_type"):
        vse_scene.render.image_settings.media_type = "VIDEO"
    vse_scene.render.image_settings.file_format = "FFMPEG"
    vse_scene.render.ffmpeg.format = "MPEG4"
    vse_scene.render.ffmpeg.codec = "H264"
    vse_scene.render.ffmpeg.constant_rate_factor = "MEDIUM"
    vse_scene.render.filepath = os.path.abspath(out_mp4)

    prev_scene = bpy.context.window.scene if bpy.context.window else None
    bpy.ops.render.render(animation=True, scene=vse_scene.name)
    bpy.data.scenes.remove(vse_scene)
    if prev_scene:
        bpy.context.window.scene = prev_scene
    print(f"[promo_video] Encoded MP4 via Blender VSE -> {out_mp4}")
    return out_mp4


# ---------------------------------------------------------------------------
# 5. Master Entry Point
# ---------------------------------------------------------------------------

def generate_promo_video(
    out_mp4: str,
    style: str = "director_cut",
    duration_sec: float = 15.0,
    fps: int = 30,
    ratio: str = "16:9",
    resolution: Optional[Tuple[int, int]] = None,
    wipe_style: str = "diagonal",
    custom_shots: Optional[List[dict]] = None,
    draft: bool = False,
    keep_temp_frames: bool = False,
) -> dict:
    """
    Generate the 4-Act Promo Video in `director_cut`, `one_take`, or `hybrid` style.
    """
    scene = bpy.context.scene
    if draft:
        duration_sec = min(duration_sec, 6.0)
        fps = 16
        res_x, res_y = (480, 854) if ratio == "9:16" else (640, 360)
    elif resolution:
        res_x, res_y = resolution
    else:
        res_x, res_y = (720, 1280) if ratio == "9:16" else (1280, 720)

    res_x -= res_x % 2
    res_y -= res_y % 2

    total_frames = max(48, int(round(duration_sec * fps)))
    f_act1_end = max(16, int(round(min(3.0, duration_sec * 0.22) * fps)))
    f_wipe_dur = max(8, int(round(min(0.85, duration_sec * 0.08) * fps)))
    f_wipe_start = f_act1_end
    f_wipe_end = min(total_frames - 24, f_wipe_start + f_wipe_dur)

    cb.set_render_engine(scene, "EEVEE")
    if hasattr(scene, "eevee") and hasattr(scene.eevee, "taa_render_samples"):
        scene.eevee.taa_render_samples = 16 if draft else 32
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.fps = fps
    scene.render.image_settings.file_format = "PNG"
    scene.frame_start = 1
    scene.frame_end = total_frames

    out_dir = os.path.dirname(os.path.abspath(out_mp4))
    tmp_clay = os.path.join(out_dir, "_promo_tmp_clay")
    tmp_color = os.path.join(out_dir, "_promo_tmp_color")
    tmp_final = os.path.join(out_dir, "_promo_tmp_final")
    kf_dir = os.path.join(out_dir, "promo_keyframes")
    for d in (tmp_clay, tmp_color, tmp_final, kf_dir):
        os.makedirs(d, exist_ok=True)

    # Step A: Auto-frame scene & configure requested camera style (`director_cut` | `one_take` | `hybrid`)
    center, hero_r, drone_r = _compute_scene_bounds()
    if style == "one_take" and not custom_shots:
        shot_names = _setup_one_take_camera(center, hero_r, drone_r, total_frames, is_vertical=(ratio == "9:16"))
    else:
        shots = _build_director_shots(
            center, hero_r, drone_r, total_frames, f_act1_end, f_wipe_end,
            style=style, is_vertical=(ratio == "9:16"), custom_shots=custom_shots,
        )
        shot_names = _setup_promo_camera_from_shots(shots)

    _animate_clay_buildup(f_act1_end)

    anim_blend = os.path.join(out_dir, "promo_animated.blend")
    bpy.ops.wm.save_as_mainfile(filepath=anim_blend)
    print(f"[promo_video] Style={style} | Saved editable project -> {anim_blend}")

    # Step B: PASS 1 — High-Altitude Drone White-Clay Build-Up (Frames 1 .. f_wipe_end)
    orig_world = scene.world
    orig_override = scene.view_layers[0].material_override
    orig_exposure = scene.view_settings.exposure

    hidden_objs = []
    for o in scene.objects:
        if (o.name.startswith("ABW_Particle_") or o.name.startswith("Lamp_Light_")) and not o.hide_render:
            o.hide_render = True
            hidden_objs.append(o)

    scene.world = _create_clay_studio_world()
    scene.view_layers[0].material_override = _create_clay_wire_material()
    scene.view_settings.exposure = -0.12

    print(f"[promo_video] Pass 1 (Clay Build-Up): frames 1..{f_wipe_end} ({res_x}x{res_y})...")
    for fr in range(1, f_wipe_end + 1):
        scene.frame_set(fr)
        scene.render.filepath = os.path.join(tmp_clay, f"frame_{fr:04d}.png")
        bpy.ops.render.render(write_still=True)

    # Step C: PASS 2 — Restore Full-Color PBR & Weather Lighting (Frames f_wipe_start .. total_frames)
    scene.world = orig_world
    scene.view_layers[0].material_override = orig_override
    scene.view_settings.exposure = orig_exposure
    for o in hidden_objs:
        o.hide_render = False

    if orig_world and orig_world.node_tree and orig_world.node_tree.animation_data:
        orig_world.node_tree.animation_data_clear()
    sun_obj = bpy.data.objects.get("ABW_Sun_Key")
    if sun_obj and sun_obj.animation_data:
        sun_obj.animation_data_clear()
    if sun_obj and sun_obj.data and sun_obj.data.animation_data:
        sun_obj.data.animation_data_clear()
    for mat in bpy.data.materials:
        if mat.name.startswith("ABW_") and mat.node_tree and mat.node_tree.animation_data:
            mat.node_tree.animation_data_clear()

    print(f"[promo_video] Pass 2 (Full-Color Weather {style}): frames {f_wipe_start}..{total_frames}...")
    for fr in range(f_wipe_start, total_frames + 1):
        scene.frame_set(fr)
        scene.render.filepath = os.path.join(tmp_color, f"frame_{fr:04d}.png")
        bpy.ops.render.render(write_still=True)

    # Step D: Composite sequence
    print(f"[promo_video] Compositing {total_frames} frames ({wipe_style} color sweep)...")
    for fr in range(1, total_frames + 1):
        dst = os.path.join(tmp_final, f"frame_{fr:04d}.png")
        if fr < f_wipe_start:
            shutil.copy2(os.path.join(tmp_clay, f"frame_{fr:04d}.png"), dst)
        elif fr <= f_wipe_end:
            prog = (fr - f_wipe_start) / max(1, (f_wipe_end - f_wipe_start))
            _composite_color_wipe(
                os.path.join(tmp_clay, f"frame_{fr:04d}.png"),
                os.path.join(tmp_color, f"frame_{fr:04d}.png"),
                dst,
                progress=prog,
                style=wipe_style,
            )
        else:
            shutil.copy2(os.path.join(tmp_color, f"frame_{fr:04d}.png"), dst)

    f_k1 = max(2, int(f_act1_end * 0.72))
    f_k2 = int((f_wipe_start + f_wipe_end) * 0.5)
    f_k3 = min(total_frames, f_wipe_end + max(4, int((total_frames - f_wipe_end) * 0.18)))
    f_k4 = max(f_k3, total_frames - 2)
    keyframe_paths = {}
    for label, fnum in (
        ("act1_drone_clay", f_k1),
        ("act2_rapid_color_wipe", f_k2),
        ("act3_closeup_hero", f_k3),
        ("act4_drone_finale", f_k4),
    ):
        kp = os.path.join(kf_dir, f"{label}.png")
        shutil.copy2(os.path.join(tmp_final, f"frame_{fnum:04d}.png"), kp)
        keyframe_paths[label] = kp

    mp4_path = _encode_frames_to_mp4(tmp_final, out_mp4, fps=fps, width=res_x, height=res_y)

    if not keep_temp_frames:
        for d in (tmp_clay, tmp_color, tmp_final):
            shutil.rmtree(d, ignore_errors=True)

    size_mb = os.path.getsize(mp4_path) / (1024 * 1024) if os.path.exists(mp4_path) else 0.0
    print(f"[promo_video] DONE! {mp4_path} ({size_mb:.2f} MB) | style={style} | Keyframes in {kf_dir}")
    return {
        "mp4": mp4_path,
        "animated_blend": anim_blend,
        "keyframes": keyframe_paths,
        "style": style,
        "shots": shot_names,
        "frames": total_frames,
        "fps": fps,
        "resolution": (res_x, res_y),
    }


def _parse_cli() -> argparse.Namespace:
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    parser = argparse.ArgumentParser(description="Generate Director's Cut / One-Take Promo Video for ai-blender-world.")
    parser.add_argument("--out", type=str, default="out/promo_video.mp4", help="Output MP4 path")
    parser.add_argument("--style", type=str, choices=["director_cut", "one_take", "hybrid"], default="director_cut")
    parser.add_argument("--preset", type=str, choices=["short_15s", "showcase_20s", "tour_30s"], default="")
    parser.add_argument("--duration", type=float, default=15.0, help="Total duration in seconds (default 15.0)")
    parser.add_argument("--fps", type=int, default=30, help="Frames per second (default 30)")
    parser.add_argument("--ratio", type=str, choices=["16:9", "9:16"], default="16:9")
    parser.add_argument("--res", type=str, default="", help="Explicit WxH resolution, e.g. 1920x1080")
    parser.add_argument("--wipe", type=str, choices=["diagonal", "left_right", "radial"], default="diagonal")
    parser.add_argument("--draft", action="store_true", help="Fast low-res preview draft")
    return parser.parse_args(argv)


if __name__ == "__main__":
    args = _parse_cli()
    res_tuple = None
    if args.res and "x" in args.res.lower():
        parts = args.res.lower().split("x")
        res_tuple = (int(parts[0]), int(parts[1]))
    preset_dur = {"short_15s": 15.0, "showcase_20s": 20.0, "tour_30s": 30.0}.get(args.preset, args.duration)
    generate_promo_video(
        out_mp4=args.out,
        style=args.style,
        duration_sec=preset_dur,
        fps=args.fps,
        ratio=args.ratio,
        resolution=res_tuple,
        wipe_style=args.wipe,
        draft=args.draft,
    )
