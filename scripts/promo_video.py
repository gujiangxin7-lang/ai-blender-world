"""
promo_video.py — Module 8: One-Click 3-Act Architectural Promo Video Generator for ai-blender-world.

Transforms ANY completed Blender architectural scene (`out/world.blend`) into a viral-ready
3D showcase reel (Douyin / Bilibili / Xiaohongshu / YouTube):
  Act 1 (0.0s - 2.8s): Wide aerial white-clay + wireframe rapid build-up animation (4 waves)
  Act 2 (2.8s - 3.9s): Dynamic dolly push-in + diagonal luminous Clay -> Full-Color PBR wipe
  Act 3 (3.9s - 10.0s): Smooth cinematic promo camera glide through the full colored weather world

Usage:
  blender --background out/world.blend --python scripts/promo_video.py -- --out out/promo_video.mp4
  blender --background out/world.blend --python scripts/promo_video.py -- --out out/promo_vertical.mp4 --ratio 9:16
  blender --background out/world.blend --python scripts/promo_video.py -- --out out/promo_draft.mp4 --draft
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

def _compute_hero_bounds() -> Tuple[Vector, float]:
    """Compute center and characteristic radius of the Hero architecture cleanly."""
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
        return Vector((0.0, 0.0, 12.0)), 90.0

    mins = Vector((1e9, 1e9, 1e9))
    maxs = Vector((-1e9, -1e9, -1e9))
    for obj in hero_objs:
        for c in obj.bound_box:
            wc = obj.matrix_world @ Vector(c)
            mins.x = min(mins.x, wc.x)
            mins.y = min(mins.y, wc.y)
            mins.z = min(mins.z, wc.z)
            maxs.x = max(maxs.x, wc.x)
            maxs.y = max(maxs.y, wc.y)
            maxs.z = max(maxs.z, wc.z)

    center = (mins + maxs) * 0.5
    span_xy = math.hypot(maxs.x - mins.x, maxs.y - mins.y) * 0.5
    radius = max(55.0, min(170.0, span_xy * 0.85))
    return center, radius


def _create_clay_wire_material() -> bpy.types.Material:
    """Create a sleek architectural white-clay + dark-slate wireframe edge material."""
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

    # Subtle architectural wireframe lines blended onto clean matte clay
    wire = nodes.new("ShaderNodeWireframe")
    wire.location = (-360, 120)
    wire.use_pixel_size = True
    wire.inputs["Size"].default_value = 1.15

    _, mixed_col = cb.mix_rgba(
        nt,
        factor_socket=wire.outputs["Fac"],
        color_a=(0.82, 0.83, 0.85),
        color_b=(0.14, 0.17, 0.22),
        location=(-120, 100),
    )
    links.new(mixed_col, bsdf.inputs["Base Color"])
    return mat


def _create_clay_studio_world() -> bpy.types.World:
    """Neutral architectural studio grey sky for crisp Act 1 white-clay modeling look."""
    world = bpy.data.worlds.get("ABW_PromoClayWorld")
    if world is None:
        world = bpy.data.worlds.new("ABW_PromoClayWorld")
    nt = cb.ensure_node_tree(world)
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = (0.38, 0.41, 0.46, 1.0)
    bg.inputs["Strength"].default_value = 1.25
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    return world


# ---------------------------------------------------------------------------
# 2. Staged 4-Wave Clay Build-Up Animation (Act 1)
# ---------------------------------------------------------------------------

def _animate_clay_buildup(buildup_end_frame: int) -> Dict[str, Tuple[Vector, bool]]:
    """
    Animate all scene meshes rising rapidly in 4 architectural construction waves
    during frames [1 .. buildup_end_frame] so Act 1 visually replays the 3D modeling process.
    Returns original transforms dict for clean restoration.
    """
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
            # Sort hero parts bottom-to-top so plinths -> walls -> roofs -> signage assemble naturally!
            min_z = min((obj.matrix_world @ Vector(c)).z for c in obj.bound_box)
            wave3.append((min_z, obj))
        else:
            wave4.append(obj)

    wave3_sorted = [o for _, o in sorted(wave3, key=lambda item: item[0])]
    total = max(24, buildup_end_frame)

    wave_specs = [
        (wave1, 1, int(total * 0.24)),
        (wave2, int(total * 0.18), int(total * 0.48)),
        (wave3_sorted, int(total * 0.36), int(total * 0.84)),
        (wave4, int(total * 0.72), total),
    ]

    for objs, f_start, f_end in wave_specs:
        if not objs:
            continue
        span = max(4, f_end - f_start)
        pop_dur = max(4, min(10, int(total * 0.12)))
        n = len(objs)
        for idx, obj in enumerate(objs):
            orig_scale = originals[obj.name][0]
            t_frac = idx / max(1, n - 1) if n > 1 else 0.0
            obj_start = int(round(f_start + t_frac * max(1, span - pop_dur)))
            obj_done = min(total, obj_start + pop_dur)

            # Frame 1: hidden & flattened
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

            # Smooth ease-out interpolation on Z pop-up
            if obj.animation_data and obj.animation_data.action:
                try:
                    for fc in getattr(obj.animation_data.action, "fcurves", []):
                        for kp in fc.keyframe_points:
                            kp.interpolation = "BEZIER"
                except Exception:
                    pass

    return originals


# ---------------------------------------------------------------------------
# 3. 3-Act Cinematic Camera Choreography (Wide Clay -> Dolly Push-In -> Tour)
# ---------------------------------------------------------------------------

def _build_promo_camera(
    center: Vector,
    radius: float,
    total_frames: int,
    f_act1_end: int,
    f_wipe_end: int,
    is_vertical: bool = False,
) -> Tuple[bpy.types.Object, bpy.types.Object]:
    """Build gimbal-free cinema camera + Track-To target empty covering all 3 acts."""
    # Remove any old promo camera/target
    for old_name in ("Cam_Promo", "Cam_Promo_Target"):
        old = bpy.data.objects.get(old_name)
        if old:
            bpy.data.objects.remove(old, do_unlink=True)

    target = bpy.data.objects.new("Cam_Promo_Target", None)
    target.empty_display_type = "PLAIN_AXES"
    cb.link_object(target, "06_Cameras")

    cam_data = bpy.data.cameras.new("Cam_Promo_Data")
    cam_data.clip_start = 0.25
    cam_data.clip_end = 3000.0
    cam = bpy.data.objects.new("Cam_Promo", cam_data)
    cb.link_object(cam, "06_Cameras")

    track = cam.constraints.new(type="TRACK_TO")
    track.target = target
    track.track_axis = "TRACK_NEGATIVE_Z"
    track.up_axis = "UP_Y"

    cx, cy, cz = center.x, center.y, max(8.0, center.z)
    dist_mul = 1.25 if is_vertical else 1.0  # Pull slightly wider for 9:16 portrait framing!

    f_mid_tour = int(f_wipe_end + (total_frames - f_wipe_end) * 0.45)
    f_late_tour = int(f_wipe_end + (total_frames - f_wipe_end) * 0.78)

    cam_keys = [
        # Act 1: Wide establishing aerial sweep (shows full site white-clay growing!)
        (1, (cx + radius * 1.48 * dist_mul, cy - radius * 1.88 * dist_mul, cz + radius * 0.88), 24.0),
        (f_act1_end, (cx + radius * 0.72 * dist_mul, cy - radius * 1.72 * dist_mul, cz + radius * 0.64), 26.0),
        # Act 2: Dramatic dolly push-in & swoop down right as color sweeps across!
        (f_wipe_end, (cx - radius * 0.14 * dist_mul, cy - radius * 1.15 * dist_mul, max(7.5, cz * 0.65)), 31.0),
        # Act 3: Cinematic promo tour — low-angle facade glide -> sweeping side reveal -> grand pull-back finale
        (f_mid_tour, (cx - radius * 0.92 * dist_mul, cy - radius * 0.88 * dist_mul, max(12.0, cz * 0.95)), 30.0),
        (f_late_tour, (cx - radius * 1.18 * dist_mul, cy + radius * 0.35 * dist_mul, cz + radius * 0.42), 28.0),
        (total_frames, (cx + radius * 1.05 * dist_mul, cy - radius * 1.50 * dist_mul, cz + radius * 0.56), 27.0),
    ]

    target_keys = [
        (1, (cx, cy + radius * 0.08, cz * 0.45)),
        (f_act1_end, (cx, cy + radius * 0.04, cz * 0.55)),
        (f_wipe_end, (cx, cy - radius * 0.05, cz * 0.72)),
        (f_mid_tour, (cx + radius * 0.08, cy + radius * 0.05, cz * 0.68)),
        (f_late_tour, (cx, cy + radius * 0.18, cz * 0.52)),
        (total_frames, (cx, cy + radius * 0.05, cz * 0.55)),
    ]

    for fr, loc, lens in cam_keys:
        cam.location = loc
        cam.keyframe_insert(data_path="location", frame=fr)
        cam_data.lens = lens
        cam_data.keyframe_insert(data_path="lens", frame=fr)

    for fr, loc in target_keys:
        target.location = loc
        target.keyframe_insert(data_path="location", frame=fr)

    bpy.context.scene.camera = cam
    return cam, target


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
    """
    Blend synchronized Clay & Full-Color frames with a crisp luminous color-reveal sweep!
    style: 'diagonal' | 'left_right' | 'radial'
    """
    clay = _load_image_np(clay_path)
    color = _load_image_np(color_path)
    h, w, _ = clay.shape

    # Smoothstep eased sweep progress
    p = max(0.0, min(1.0, progress))
    p_ease = p * p * (3.0 - 2.0 * p)

    xs = np.linspace(0.0, 1.0, w, dtype=np.float32)[None, :]
    ys = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None]

    if style == "left_right":
        field = xs
    elif style == "radial":
        field = np.sqrt((xs - 0.5) ** 2 + (ys - 0.5) ** 2) * 1.42
    else:
        # Dramatic diagonal cinema sweep from bottom-left to top-right
        field = xs * 0.72 + (1.0 - ys) * 0.28

    edge = -0.10 + p_ease * 1.22
    soft = 0.045
    mask = np.clip((edge - field) / soft, 0.0, 1.0)[..., None]

    # Subtle warm-white luminous sweep line right along the reveal edge!
    glow_band = np.exp(-((field - edge) / 0.022) ** 2)[..., None] * 0.55 * math.sin(p_ease * math.pi)
    glow_rgb = np.array([1.0, 0.86, 0.62, 0.0], dtype=np.float32)

    blended = clay * (1.0 - mask) + color * mask + glow_band * glow_rgb
    blended[..., 3] = 1.0
    _save_image_np(blended, out_path)


def _encode_frames_to_mp4(frames_dir: str, out_mp4: str, fps: int, width: int, height: int) -> str:
    """Encode numbered PNG sequence `frame_%04d.png` into H.264 MP4 via ffmpeg or Blender VSE fallback."""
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

    # Zero-dependency fallback: encode natively using Blender's built-in VSE + FFmpeg!
    print("[promo_video] Encoding MP4 via Blender native VSE FFmpeg...")
    vse_scene = bpy.data.scenes.new("ABW_VSE_Encode")
    vse_scene.render.resolution_x = width
    vse_scene.render.resolution_y = height
    vse_scene.render.fps = fps
    vse_scene.sequence_editor_create()

    pngs = sorted(f for f in os.listdir(frames_dir) if f.startswith("frame_") and f.endswith(".png"))
    strip = vse_scene.sequence_editor.strips.new_image(
        name="PromoFrames",
        filepath=os.path.join(frames_dir, pngs[0]),
        channel=1,
        frame_start=1,
    ) if hasattr(vse_scene.sequence_editor, "strips") else vse_scene.sequence_editor.sequences.new_image(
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
    duration_sec: float = 10.0,
    fps: int = 30,
    ratio: str = "16:9",
    resolution: Optional[Tuple[int, int]] = None,
    wipe_style: str = "diagonal",
    draft: bool = False,
    keep_temp_frames: bool = False,
) -> dict:
    """
    Generate the 3-Act Promo Video (`Clay Build-Up -> Push-In Color Wipe -> Cinematic Tour`)
    from the currently loaded Blender scene.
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

    # Ensure even dimensions for H.264
    res_x = res_x - (res_x % 2)
    res_y = res_y - (res_y % 2)

    total_frames = max(48, int(round(duration_sec * fps)))
    f_act1_end = max(18, int(round(min(2.8, duration_sec * 0.30) * fps)))
    f_wipe_dur = max(10, int(round(min(1.1, duration_sec * 0.14) * fps)))
    f_wipe_start = f_act1_end
    f_wipe_end = min(total_frames - 12, f_wipe_start + f_wipe_dur)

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

    # Step A: Auto-frame scene & build 3-Act cinema camera + 4-wave clay build-up
    center, radius = _compute_hero_bounds()
    _build_promo_camera(center, radius, total_frames, f_act1_end, f_wipe_end, is_vertical=(ratio == "9:16"))
    _animate_clay_buildup(f_act1_end)

    # Save editable animated Blender project before material override!
    anim_blend = os.path.join(out_dir, "promo_animated.blend")
    bpy.ops.wm.save_as_mainfile(filepath=anim_blend)
    print(f"[promo_video] Saved editable animated project -> {anim_blend}")

    # Step B: PASS 1 — Render White-Clay + Wireframe Build-Up (Frames 1 .. f_wipe_end)
    orig_world = scene.world
    orig_override = scene.view_layers[0].material_override
    orig_exposure = scene.view_settings.exposure

    # Hide weather snow/rain particles during clean architectural clay pass
    hidden_particles = []
    for o in scene.objects:
        if o.name.startswith("ABW_Particle_") and not o.hide_render:
            o.hide_render = True
            hidden_particles.append(o)

    scene.world = _create_clay_studio_world()
    scene.view_layers[0].material_override = _create_clay_wire_material()
    scene.view_settings.exposure = -0.15

    print(f"[promo_video] Pass 1 (Clay Build-Up): rendering frames 1..{f_wipe_end} ({res_x}x{res_y})...")
    for fr in range(1, f_wipe_end + 1):
        scene.frame_set(fr)
        p = os.path.join(tmp_clay, f"frame_{fr:04d}.png")
        scene.render.filepath = p
        bpy.ops.render.render(write_still=True)

    # Step C: PASS 2 — Restore Original Full-Color PBR & Weather Lighting (Frames f_wipe_start .. total_frames)
    scene.world = orig_world
    scene.view_layers[0].material_override = orig_override
    scene.view_settings.exposure = orig_exposure
    for o in hidden_particles:
        o.hide_render = False

    # Freeze weather timeline at Frame 1 look if multi-weather keyframes exist on World/Sun/Materials
    # (prevents frames 2,3,4 from flickering through 4 seasons during the promo shot!)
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

    print(f"[promo_video] Pass 2 (Full-Color Weather Tour): rendering frames {f_wipe_start}..{total_frames}...")
    for fr in range(f_wipe_start, total_frames + 1):
        scene.frame_set(fr)
        p = os.path.join(tmp_color, f"frame_{fr:04d}.png")
        scene.render.filepath = p
        bpy.ops.render.render(write_still=True)

    # Step D: Assemble final sequence (Clay -> Luminous Diagonal Color Wipe -> Full-Color Tour)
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

    # Save 3 diagnostic keyframe stills for instant QA inspection
    f_k1 = max(2, int(f_act1_end * 0.68))
    f_k2 = int((f_wipe_start + f_wipe_end) * 0.5)
    f_k3 = int(f_wipe_end + (total_frames - f_wipe_end) * 0.35)
    keyframe_paths = {}
    for label, fnum in (("act1_clay_buildup", f_k1), ("act2_color_wipe", f_k2), ("act3_color_hero", f_k3)):
        kp = os.path.join(kf_dir, f"{label}.png")
        shutil.copy2(os.path.join(tmp_final, f"frame_{fnum:04d}.png"), kp)
        keyframe_paths[label] = kp

    # Step E: Encode final MP4
    mp4_path = _encode_frames_to_mp4(tmp_final, out_mp4, fps=fps, width=res_x, height=res_y)

    if not keep_temp_frames:
        for d in (tmp_clay, tmp_color, tmp_final):
            shutil.rmtree(d, ignore_errors=True)

    size_mb = os.path.getsize(mp4_path) / (1024 * 1024) if os.path.exists(mp4_path) else 0.0
    print(f"[promo_video] DONE! {mp4_path} ({size_mb:.2f} MB) | Keyframes in {kf_dir}")
    return {
        "mp4": mp4_path,
        "animated_blend": anim_blend,
        "keyframes": keyframe_paths,
        "frames": total_frames,
        "fps": fps,
        "resolution": (res_x, res_y),
    }


def _parse_cli() -> argparse.Namespace:
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    parser = argparse.ArgumentParser(description="Generate 3-Act Promo Showreel from an ai-blender-world .blend file.")
    parser.add_argument("--out", type=str, default="out/promo_video.mp4", help="Output MP4 path")
    parser.add_argument("--duration", type=float, default=10.0, help="Total duration in seconds (default 10.0)")
    parser.add_argument("--fps", type=int, default=30, help="Frames per second (default 30)")
    parser.add_argument("--ratio", type=str, choices=["16:9", "9:16"], default="16:9", help="Aspect ratio")
    parser.add_argument("--res", type=str, default="", help="Explicit WxH resolution, e.g. 1920x1080")
    parser.add_argument("--wipe", type=str, choices=["diagonal", "left_right", "radial"], default="diagonal")
    parser.add_argument("--draft", action="store_true", help="Fast low-res preview draft (15s render)")
    return parser.parse_args(argv)


if __name__ == "__main__":
    args = _parse_cli()
    res_tuple = None
    if args.res and "x" in args.res.lower():
        parts = args.res.lower().split("x")
        res_tuple = (int(parts[0]), int(parts[1]))
    generate_promo_video(
        out_mp4=args.out,
        duration_sec=args.duration,
        fps=args.fps,
        ratio=args.ratio,
        resolution=res_tuple,
        wipe_style=args.wipe,
        draft=args.draft,
    )
