"""
weather_kit.py — 8 Physical Weather & Time-of-Day Presets + Multi-Weather Timeline Switcher.

Tested for Blender 4.0–5.3+ (automatically handles MULTIPLE_SCATTERING vs NISHITA sky).
Automatically couples sky, sun key light, cool ambient fill, atmospheric mist,
snow/rain particle instances, and PBR surface snow/wetness/interior glow.
"""

from __future__ import annotations

import math
import random
from typing import Dict, List, Optional, Tuple

import bmesh
import bpy

import compat_bpy as cb
import pbr_kit


WEATHER_PRESETS: Dict[str, dict] = {
    "clear_day": {
        "label": "晴朗通透日景",
        "sun_elevation_deg": 42.0,
        "sun_azimuth_deg": 145.0,
        "sun_energy": 4.2,
        "sun_color": (1.0, 0.96, 0.90),
        "world_strength": 0.95,
        "air_density": 1.0,
        "ozone_density": 1.2,
        "exposure": -0.25,
        "snow_amount": 0.0,
        "wetness": 0.0,
        "interior_glow": 0.4,
        "signage_glow": 2.5,
        "fog_density": 0.0,
        "fog_color": (0.76, 0.84, 0.95),
        "particles": None,
        "night_tint": None,
    },
    "golden_hour": {
        "label": "金色黄昏",
        "sun_elevation_deg": 7.5,
        "sun_azimuth_deg": 118.0,
        "sun_energy": 3.4,
        "sun_color": (1.0, 0.68, 0.38),
        "world_strength": 0.72,
        "air_density": 1.6,
        "ozone_density": 1.8,
        "exposure": 0.05,
        "snow_amount": 0.0,
        "wetness": 0.15,
        "interior_glow": 4.2,
        "signage_glow": 6.5,
        "fog_density": 0.0005,
        "fog_color": (0.95, 0.68, 0.45),
        "particles": None,
        "night_tint": None,
    },
    "pink_dusk": {
        "label": "粉色暮色",
        "sun_elevation_deg": 2.2,
        "sun_azimuth_deg": 112.0,
        "sun_energy": 1.8,
        "sun_color": (1.0, 0.58, 0.62),
        "world_strength": 0.55,
        "air_density": 1.8,
        "ozone_density": 3.2,
        "exposure": 0.35,
        "snow_amount": 0.0,
        "wetness": 0.25,
        "interior_glow": 5.8,
        "signage_glow": 8.0,
        "fog_density": 0.0006,
        "fog_color": (0.82, 0.56, 0.68),
        "particles": None,
        "night_tint": (0.28, 0.18, 0.34),
    },
    "light_rain_dusk": {
        "label": "细雨傍晚",
        "sun_elevation_deg": 5.0,
        "sun_azimuth_deg": 125.0,
        "sun_energy": 1.3,
        "sun_color": (0.76, 0.82, 0.94),
        "world_strength": 0.48,
        "air_density": 2.2,
        "ozone_density": 1.4,
        "exposure": 0.25,
        "snow_amount": 0.0,
        "wetness": 0.88,
        "interior_glow": 6.5,
        "signage_glow": 8.5,
        "fog_density": 0.0011,
        "fog_color": (0.42, 0.48, 0.58),
        "particles": "rain",
        "night_tint": (0.16, 0.20, 0.28),
    },
    "rainy_night": {
        "label": "霓虹雨夜",
        "sun_elevation_deg": -6.0,
        "sun_azimuth_deg": 120.0,
        "sun_energy": 0.35,
        "sun_color": (0.36, 0.50, 0.85),
        "world_strength": 0.22,
        "air_density": 1.5,
        "ozone_density": 2.0,
        "exposure": 0.55,
        "snow_amount": 0.0,
        "wetness": 0.96,
        "interior_glow": 9.0,
        "signage_glow": 11.0,
        "fog_density": 0.0012,
        "fog_color": (0.07, 0.10, 0.18),
        "particles": "rain",
        "night_tint": (0.03, 0.05, 0.11),
    },
    "snow_sunset": {
        "label": "雪后夕阳",
        "sun_elevation_deg": 6.5,
        "sun_azimuth_deg": 115.0,
        "sun_energy": 3.2,
        "sun_color": (1.0, 0.66, 0.36),
        "world_strength": 0.68,
        "air_density": 1.5,
        "ozone_density": 2.2,
        "exposure": -0.05,
        "snow_amount": 0.82,
        "wetness": 0.18,
        "interior_glow": 6.8,
        "signage_glow": 8.5,
        "fog_density": 0.00055,
        "fog_color": (0.86, 0.64, 0.50),
        "particles": "light_snow",
        "night_tint": None,
    },
    "heavy_snow": {
        "label": "鹅毛大雪",
        "sun_elevation_deg": 12.0,
        "sun_azimuth_deg": 135.0,
        "sun_energy": 1.6,
        "sun_color": (0.82, 0.88, 0.98),
        "world_strength": 0.62,
        "air_density": 2.4,
        "ozone_density": 1.5,
        "exposure": 0.10,
        "snow_amount": 0.96,
        "wetness": 0.08,
        "interior_glow": 7.8,
        "signage_glow": 9.5,
        "fog_density": 0.0014,
        "fog_color": (0.62, 0.68, 0.78),
        "particles": "heavy_snow",
        "night_tint": (0.34, 0.40, 0.50),
    },
    "morning_mist": {
        "label": "清晨薄雾",
        "sun_elevation_deg": 11.0,
        "sun_azimuth_deg": 68.0,
        "sun_energy": 2.8,
        "sun_color": (1.0, 0.86, 0.68),
        "world_strength": 0.78,
        "air_density": 2.0,
        "ozone_density": 1.6,
        "exposure": 0.0,
        "snow_amount": 0.0,
        "wetness": 0.35,
        "interior_glow": 2.6,
        "signage_glow": 4.5,
        "fog_density": 0.0010,
        "fog_color": (0.76, 0.80, 0.86),
        "particles": None,
        "night_tint": None,
    },
}


def _ensure_world(scene: bpy.types.Scene) -> bpy.types.World:
    world = scene.world
    if world is None:
        world = bpy.data.worlds.new("ABW_World")
        scene.world = world
    return world


def _ensure_sun_lamp(col_name: str = "05_Weather_Light") -> bpy.types.Object:
    obj = bpy.data.objects.get("ABW_Sun_Key")
    if obj is None:
        light_data = bpy.data.lights.new("ABW_Sun_Key_Data", type="SUN")
        obj = bpy.data.objects.new("ABW_Sun_Key", light_data)
        cb.link_object(obj, col_name)
    obj.location = (0.0, 0.0, 120.0)
    return obj


def _spawn_weather_particles(
    mode: Optional[str],
    site_radius: float = 130.0,
    max_height: float = 55.0,
    seed: int = 42,
    col_name: str = "05_Weather_Light",
) -> int:
    """Create lightweight instanced snowflakes or rain streaks in 3 depth bands."""
    # Remove previous weather particle objects
    for obj in list(bpy.data.objects):
        if obj.name.startswith("ABW_Particle_"):
            bpy.data.objects.remove(obj, do_unlink=True)

    if mode not in ("light_snow", "heavy_snow", "rain"):
        return 0

    rng = random.Random(seed)
    bm = bmesh.new()
    if mode == "rain":
        bmesh.ops.create_cone(
            bm, cap_ends=True, cap_tris=False, segments=4,
            radius1=0.015, radius2=0.015, depth=1.1,
        )
        count = 450
    else:
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.08 if mode == "light_snow" else 0.13)
        count = 350 if mode == "light_snow" else 750

    mesh = bpy.data.meshes.new(f"ABW_Particle_{mode}_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(pbr_kit.get_material("snow_particle"))

    for i in range(count):
        x = rng.uniform(-site_radius, site_radius)
        y = rng.uniform(-site_radius, site_radius * 0.75)
        z = rng.uniform(2.0, max_height)
        s = rng.uniform(0.6, 1.6)
        rot = (0.08, 0.05, rng.uniform(0, math.tau)) if mode == "rain" else (0.0, 0.0, rng.uniform(0, math.tau))
        cb.instance_mesh(mesh, f"ABW_Particle_{i:04d}", (x, y, z), rot, (s, s, s), col_name)

    return count


def apply_weather_preset(
    preset_name: str = "snow_sunset",
    snow_override: Optional[float] = None,
    wetness_override: Optional[float] = None,
    fog_override: Optional[float] = None,
    site_radius: float = 130.0,
    spawn_particles: bool = True,
    frame: Optional[int] = None,
) -> dict:
    """
    Configure physical sky, directional sun, atmospheric volume mist, AgX color management,
    optional particles, and weather-coupled PBR material snow/wetness/interior glow.
    """
    if preset_name not in WEATHER_PRESETS:
        preset_name = "golden_hour"
    cfg = dict(WEATHER_PRESETS[preset_name])

    if snow_override is not None:
        cfg["snow_amount"] = float(snow_override)
    if wetness_override is not None:
        cfg["wetness"] = float(wetness_override)
    if fog_override is not None:
        cfg["fog_density"] = float(fog_override)

    scene = bpy.context.scene
    world = _ensure_world(scene)
    nt = cb.ensure_node_tree(world)

    # Build or reuse clean world node graph
    sky = nt.nodes.get("ABW_Sky")
    bg = nt.nodes.get("ABW_Background")
    tint_mix = nt.nodes.get("ABW_NightMix")
    vol_scatter = nt.nodes.get("ABW_VolScatter")

    if sky is None or bg is None:
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputWorld")
        out.location = (520, 0)

        bg = nt.nodes.new("ShaderNodeBackground")
        bg.name = "ABW_Background"
        bg.location = (220, 120)
        nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

        # Build physical sky + horizon sunset warmth gradient (NEVER plug infinite World VolumeScatter
        # into World Output — in EEVEE/Cycles an infinite world volume absorbs the entire sky to black!)
        tex_coord = nt.nodes.new("ShaderNodeTexCoord")
        tex_coord.location = (-780, -120)
        sep_xyz = nt.nodes.new("ShaderNodeSeparateXYZ")
        sep_xyz.location = (-580, -120)
        nt.links.new(tex_coord.outputs["Generated"], sep_xyz.inputs["Vector"])

        grad_ramp = nt.nodes.new("ShaderNodeValToRGB")
        grad_ramp.name = "ABW_SkyGrad"
        grad_ramp.location = (-360, -140)
        grad_ramp.color_ramp.elements[0].position = 0.0
        grad_ramp.color_ramp.elements[0].color = (0.95, 0.56, 0.30, 1.0)
        grad_ramp.color_ramp.elements[1].position = 0.42
        grad_ramp.color_ramp.elements[1].color = (0.14, 0.24, 0.45, 1.0)
        nt.links.new(sep_xyz.outputs["Z"], grad_ramp.inputs["Fac"])

        sky = cb.create_physical_sky(nt, location=(-420, 180))
        sky.name = "ABW_Sky"

        tint_mix, mixed_col = cb.mix_rgba(
            nt,
            factor_socket=0.45,
            color_a=sky.outputs["Color"],
            color_b=grad_ramp.outputs["Color"],
            location=(-40, 120),
        )
        tint_mix.name = "ABW_NightMix"
        nt.links.new(mixed_col, bg.inputs["Color"])

    # Update physical sky parameters safely
    elev_rad = math.radians(max(-2.0, cfg["sun_elevation_deg"]))
    azim_rad = math.radians(cfg["sun_azimuth_deg"])
    if hasattr(sky, "sun_elevation"):
        sky.sun_elevation = elev_rad
    if hasattr(sky, "sun_rotation"):
        sky.sun_rotation = azim_rad
    if hasattr(sky, "air_density"):
        sky.air_density = cfg["air_density"]
    if hasattr(sky, "ozone_density"):
        sky.ozone_density = cfg["ozone_density"]
    if hasattr(sky, "sun_disc"):
        sky.sun_disc = cfg["sun_elevation_deg"] > 0.0
    if hasattr(sky, "sun_intensity"):
        sky.sun_intensity = 0.8

    # Blend artistic sunset/night horizon gradient cleanly with physical sky
    grad_ramp = nt.nodes.get("ABW_SkyGrad")
    sky_palettes = {
        "clear_day":       ((0.72, 0.86, 1.00), (0.16, 0.44, 0.88), 0.30),
        "golden_hour":     ((1.00, 0.54, 0.24), (0.14, 0.24, 0.48), 0.55),
        "pink_dusk":       ((0.96, 0.48, 0.62), (0.14, 0.12, 0.34), 0.68),
        "light_rain_dusk": ((0.38, 0.44, 0.54), (0.12, 0.16, 0.26), 0.72),
        "rainy_night":     ((0.06, 0.10, 0.20), (0.015, 0.025, 0.065), 0.92),
        "snow_sunset":     ((0.98, 0.56, 0.30), (0.16, 0.28, 0.52), 0.58),
        "heavy_snow":      ((0.68, 0.75, 0.84), (0.34, 0.42, 0.54), 0.75),
        "morning_mist":    ((0.94, 0.80, 0.64), (0.28, 0.44, 0.66), 0.48),
    }
    bot_c, top_c, blend_f = sky_palettes.get(preset_name, ((0.95, 0.56, 0.30), (0.16, 0.28, 0.52), 0.50))
    if grad_ramp is not None:
        grad_ramp.color_ramp.elements[0].color = (*bot_c, 1.0)
        grad_ramp.color_ramp.elements[1].color = (*top_c, 1.0)
    tint_mix.inputs[0].default_value = blend_f

    bg.inputs["Strength"].default_value = max(0.35, cfg["world_strength"] * 1.45)

    # Directional Sun Key Lamp (gives crisp architectural shadows in both EEVEE & Cycles)
    sun_obj = _ensure_sun_lamp()
    sun_obj.data.energy = cfg["sun_energy"] * 1.35
    sun_obj.data.color = cfg["sun_color"]
    sun_obj.data.angle = math.radians(1.5 if cfg["sun_elevation_deg"] > 15 else 3.0)
    # Tilt sun from elevation & azimuth (shining onto South -Y facade from South-East/South-West)
    tilt_x = math.radians(90.0 - max(10.0, cfg["sun_elevation_deg"]))
    sun_obj.rotation_euler = (tilt_x, 0.0, azim_rad)

    # Color management
    cb.configure_color_management(scene, exposure=cfg["exposure"])

    # Keyframes for multi-weather timeline mode
    if frame is not None:
        bg.inputs["Strength"].keyframe_insert(data_path="default_value", frame=frame)
        tint_mix.inputs[0].keyframe_insert(data_path="default_value", frame=frame)
        sun_obj.data.keyframe_insert(data_path="energy", frame=frame)
        sun_obj.data.keyframe_insert(data_path="color", frame=frame)
        sun_obj.keyframe_insert(data_path="rotation_euler", frame=frame)
        if hasattr(sky, "sun_elevation"):
            sky.keyframe_insert(data_path="sun_elevation", frame=frame)

    # Sync all architectural materials (snow top-mask, puddles, interior warm windows)
    pbr_kit.apply_weather_response(
        snow_amount=cfg["snow_amount"],
        wetness=cfg["wetness"],
        interior_glow=cfg["interior_glow"],
        signage_glow=cfg["signage_glow"],
        frame=frame,
    )

    if spawn_particles and frame is None:
        _spawn_weather_particles(cfg.get("particles"), site_radius=site_radius)

    return cfg


def setup_multi_weather_timeline(
    primary_preset: str = "snow_sunset",
    extra_presets: Optional[List[str]] = None,
) -> Dict[int, str]:
    """
    Bind Frames 1..4 to 4 distinct weather presets (YNUCampus trick!).
    Open world.blend and scrub Frame 1/2/3/4 to switch seasons & lighting instantly.
    """
    scene = bpy.context.scene
    presets = [primary_preset]
    for p in (extra_presets or ["clear_day", "golden_hour", "snow_sunset", "rainy_night"]):
        if p not in presets:
            presets.append(p)
        if len(presets) >= 4:
            break

    mapping: Dict[int, str] = {}
    scene.frame_start = 1
    scene.frame_end = len(presets)

    for idx, pname in enumerate(presets, start=1):
        scene.frame_set(idx)
        apply_weather_preset(pname, spawn_particles=False, frame=idx)
        mapping[idx] = pname

    # Restore Frame 1 as active render state & spawn primary particles
    scene.frame_set(1)
    apply_weather_preset(primary_preset, spawn_particles=True, frame=None)
    return mapping
