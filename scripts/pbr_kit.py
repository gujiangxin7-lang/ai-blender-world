"""
pbr_kit.py — Anti-Plastic Architectural PBR Material Factory for ai-blender-world.

Provides 20+ calibrated architectural materials with:
- Realistic non-clipped albedos & micro-roughness breakup (zero "plastic CG toy" look)
- Built-in weather hooks: top-facing normal Z-mask snow accumulation + wet puddle reflections
- Emission intensity hook for warm dusk/night interiors and station/campus signage
- Clean glTF-safe flattening helper for Three.js export (Module 7)
"""

from __future__ import annotations

from typing import Dict, Optional, Tuple

import bpy

import compat_bpy as cb


# Calibrated architectural material library
# Fields: base_color (sRGB-like tuple), metallic, roughness, rough_var, bump_scale, bump_strength,
#         coat, transmission, alpha, emission_color, emission_strength,
#         snow_eligible, wet_eligible, is_brick, is_interior_glow, is_signage
MATERIAL_SPECS: Dict[str, dict] = {
    "concrete_arch": {
        "color": (0.48, 0.46, 0.43), "metallic": 0.0, "roughness": 0.68, "rough_var": 0.14,
        "bump_scale": 14.0, "bump_strength": 0.08, "snow_eligible": True, "wet_eligible": True,
    },
    "stone_travertine": {
        "color": (0.64, 0.59, 0.50), "metallic": 0.0, "roughness": 0.55, "rough_var": 0.12,
        "bump_scale": 18.0, "bump_strength": 0.06, "snow_eligible": True, "wet_eligible": True,
    },
    "brick_campus": {
        "color": (0.38, 0.15, 0.10), "metallic": 0.0, "roughness": 0.78, "rough_var": 0.10,
        "bump_scale": 10.0, "bump_strength": 0.14, "snow_eligible": True, "wet_eligible": True,
        "is_brick": True,
    },
    "plaza_granite": {
        "color": (0.50, 0.51, 0.53), "metallic": 0.0, "roughness": 0.42, "rough_var": 0.15,
        "bump_scale": 12.0, "bump_strength": 0.05, "snow_eligible": True, "wet_eligible": True,
    },
    "asphalt_road": {
        "color": (0.09, 0.095, 0.105), "metallic": 0.0, "roughness": 0.66, "rough_var": 0.16,
        "bump_scale": 35.0, "bump_strength": 0.12, "snow_eligible": True, "wet_eligible": True,
    },
    "road_marking_yellow": {
        "color": (0.82, 0.64, 0.08), "metallic": 0.0, "roughness": 0.52, "rough_var": 0.08,
        "bump_scale": 20.0, "bump_strength": 0.03, "snow_eligible": True, "wet_eligible": True,
    },
    "road_marking_white": {
        "color": (0.78, 0.79, 0.80), "metallic": 0.0, "roughness": 0.55, "rough_var": 0.08,
        "bump_scale": 20.0, "bump_strength": 0.03, "snow_eligible": True, "wet_eligible": True,
    },
    "metal_aluminum": {
        "color": (0.64, 0.67, 0.71), "metallic": 0.88, "roughness": 0.30, "rough_var": 0.08,
        "bump_scale": 25.0, "bump_strength": 0.02, "snow_eligible": True, "wet_eligible": False,
    },
    "metal_dark_frame": {
        "color": (0.08, 0.09, 0.11), "metallic": 0.85, "roughness": 0.34, "rough_var": 0.08,
        "bump_scale": 25.0, "bump_strength": 0.02, "snow_eligible": True, "wet_eligible": False,
    },
    "steel_rail": {
        "color": (0.28, 0.26, 0.24), "metallic": 0.92, "roughness": 0.28, "rough_var": 0.10,
        "bump_scale": 30.0, "bump_strength": 0.04, "snow_eligible": False, "wet_eligible": False,
    },
    "ballast_gravel": {
        "color": (0.22, 0.21, 0.20), "metallic": 0.0, "roughness": 0.90, "rough_var": 0.08,
        "bump_scale": 60.0, "bump_strength": 0.25, "snow_eligible": True, "wet_eligible": True,
    },
    "glass_lowe": {
        "color": (0.36, 0.48, 0.56), "metallic": 0.05, "roughness": 0.05, "rough_var": 0.02,
        "bump_scale": 6.0, "bump_strength": 0.005, "transmission": 0.55, "alpha": 0.52,
        "coat": 0.4, "snow_eligible": False, "wet_eligible": False,
    },
    "roof_metal_warm": {
        "color": (0.58, 0.54, 0.48), "metallic": 0.55, "roughness": 0.36, "rough_var": 0.10,
        "bump_scale": 16.0, "bump_strength": 0.04, "snow_eligible": True, "wet_eligible": False,
    },
    "roof_tile_dark": {
        "color": (0.14, 0.16, 0.19), "metallic": 0.15, "roughness": 0.48, "rough_var": 0.10,
        "bump_scale": 22.0, "bump_strength": 0.10, "snow_eligible": True, "wet_eligible": False,
    },
    "wood_warm": {
        "color": (0.36, 0.21, 0.11), "metallic": 0.0, "roughness": 0.62, "rough_var": 0.10,
        "bump_scale": 20.0, "bump_strength": 0.08, "snow_eligible": True, "wet_eligible": False,
    },
    "vermilion_lacquer": {
        "color": (0.48, 0.08, 0.06), "metallic": 0.05, "roughness": 0.34, "rough_var": 0.06,
        "bump_scale": 12.0, "bump_strength": 0.02, "coat": 0.35, "snow_eligible": False, "wet_eligible": False,
    },
    "train_white": {
        "color": (0.80, 0.82, 0.84), "metallic": 0.10, "roughness": 0.16, "rough_var": 0.03,
        "bump_scale": 10.0, "bump_strength": 0.005, "coat": 0.7, "snow_eligible": False, "wet_eligible": False,
    },
    "train_gold_stripe": {
        "color": (0.74, 0.54, 0.22), "metallic": 0.86, "roughness": 0.20, "rough_var": 0.04,
        "bump_scale": 12.0, "bump_strength": 0.005, "coat": 0.4, "snow_eligible": False, "wet_eligible": False,
    },
    "train_red_stripe": {
        "color": (0.60, 0.07, 0.07), "metallic": 0.25, "roughness": 0.18, "rough_var": 0.03,
        "bump_scale": 12.0, "bump_strength": 0.005, "coat": 0.5, "snow_eligible": False, "wet_eligible": False,
    },
    "warm_interior_glow": {
        "color": (0.95, 0.78, 0.52), "metallic": 0.0, "roughness": 0.50, "rough_var": 0.0,
        "emission_color": (1.0, 0.74, 0.40), "emission_strength": 3.5,
        "snow_eligible": False, "wet_eligible": False, "is_interior_glow": True,
    },
    "signage_red_glow": {
        "color": (0.85, 0.09, 0.08), "metallic": 0.1, "roughness": 0.25, "rough_var": 0.0,
        "emission_color": (1.0, 0.12, 0.10), "emission_strength": 6.5,
        "snow_eligible": False, "wet_eligible": False, "is_signage": True,
    },
    "signage_white_glow": {
        "color": (0.90, 0.88, 0.82), "metallic": 0.1, "roughness": 0.25, "rough_var": 0.0,
        "emission_color": (1.0, 0.93, 0.80), "emission_strength": 5.5,
        "snow_eligible": False, "wet_eligible": False, "is_signage": True,
    },
    "lamp_head_glow": {
        "color": (1.0, 0.88, 0.65), "metallic": 0.0, "roughness": 0.20, "rough_var": 0.0,
        "emission_color": (1.0, 0.82, 0.52), "emission_strength": 10.0,
        "snow_eligible": False, "wet_eligible": False, "is_interior_glow": True,
    },
    "water_reflect": {
        "color": (0.04, 0.07, 0.10), "metallic": 0.0, "roughness": 0.025, "rough_var": 0.01,
        "bump_scale": 6.0, "bump_strength": 0.015, "coat": 0.3,
        "snow_eligible": False, "wet_eligible": False,
    },
    "epdm_track_red": {
        "color": (0.54, 0.15, 0.12), "metallic": 0.0, "roughness": 0.76, "rough_var": 0.08,
        "bump_scale": 40.0, "bump_strength": 0.08, "snow_eligible": True, "wet_eligible": True,
    },
    "grass_turf": {
        "color": (0.13, 0.26, 0.08), "metallic": 0.0, "roughness": 0.86, "rough_var": 0.10,
        "bump_scale": 28.0, "bump_strength": 0.15, "snow_eligible": True, "wet_eligible": False,
    },
    "foliage_green": {
        "color": (0.11, 0.24, 0.08), "metallic": 0.0, "roughness": 0.68, "rough_var": 0.12,
        "bump_scale": 18.0, "bump_strength": 0.12, "snow_eligible": True, "wet_eligible": False,
    },
    "foliage_autumn": {
        "color": (0.68, 0.42, 0.08), "metallic": 0.0, "roughness": 0.65, "rough_var": 0.12,
        "bump_scale": 18.0, "bump_strength": 0.12, "snow_eligible": True, "wet_eligible": False,
    },
    "tree_bark": {
        "color": (0.18, 0.13, 0.09), "metallic": 0.0, "roughness": 0.86, "rough_var": 0.08,
        "bump_scale": 25.0, "bump_strength": 0.18, "snow_eligible": False, "wet_eligible": False,
    },
    "mountain_rock": {
        "color": (0.19, 0.20, 0.22), "metallic": 0.0, "roughness": 0.88, "rough_var": 0.10,
        "bump_scale": 4.0, "bump_strength": 0.30, "snow_eligible": True, "wet_eligible": False,
    },
    "urban_massing": {
        "color": (0.34, 0.36, 0.40), "metallic": 0.05, "roughness": 0.62, "rough_var": 0.10,
        "bump_scale": 10.0, "bump_strength": 0.04, "snow_eligible": True, "wet_eligible": False,
    },
    "white_massing": {
        "color": (0.76, 0.77, 0.78), "metallic": 0.0, "roughness": 0.60, "rough_var": 0.04,
        "bump_scale": 10.0, "bump_strength": 0.01, "snow_eligible": False, "wet_eligible": False,
    },
    "snow_particle": {
        "color": (0.85, 0.88, 0.92), "metallic": 0.0, "roughness": 0.80, "rough_var": 0.0,
        "emission_color": (0.88, 0.92, 0.98), "emission_strength": 0.45,
        "snow_eligible": False, "wet_eligible": False,
    },
    "led_screen_glow": {
        "color": (0.18, 0.56, 0.95), "metallic": 0.05, "roughness": 0.18, "rough_var": 0.0,
        "emission_color": (0.28, 0.68, 1.0), "emission_strength": 7.5,
        "snow_eligible": False, "wet_eligible": False, "is_signage": True,
    },
    "boardwalk_wood": {
        "color": (0.34, 0.20, 0.11), "metallic": 0.0, "roughness": 0.68, "rough_var": 0.12,
        "bump_scale": 30.0, "bump_strength": 0.12, "snow_eligible": True, "wet_eligible": True,
    },
}


def get_material(name: str, custom_color: Optional[Tuple[float, float, float]] = None) -> bpy.types.Material:
    """
    Get or build a calibrated architectural PBR material by preset name.
    Reuses existing datablocks cleanly (prevents .001/.002 leaks).
    """
    mat_key = f"ABW_{name}" if custom_color is None else f"ABW_{name}_{int(custom_color[0]*255)}_{int(custom_color[1]*255)}_{int(custom_color[2]*255)}"
    existing = bpy.data.materials.get(mat_key)
    if existing is not None:
        return existing

    spec = dict(MATERIAL_SPECS.get(name, MATERIAL_SPECS["concrete_arch"]))
    if custom_color is not None:
        spec["color"] = tuple(custom_color[:3])

    mat = bpy.data.materials.new(mat_key)
    nt = cb.ensure_node_tree(mat)
    nodes = nt.nodes
    links = nt.links
    nodes.clear()

    out = nodes.new("ShaderNodeOutputMaterial")
    out.location = (650, 0)

    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (300, 0)
    links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    # Tag metadata for weather controller & GLB export
    mat["abw_preset"] = name
    mat["abw_base_color"] = list(spec["color"])
    mat["abw_snow_eligible"] = bool(spec.get("snow_eligible", False))
    mat["abw_wet_eligible"] = bool(spec.get("wet_eligible", False))
    mat["abw_is_interior_glow"] = bool(spec.get("is_interior_glow", False))
    mat["abw_is_signage"] = bool(spec.get("is_signage", False))

    # Base scalar settings
    cb.set_bsdf(
        bsdf,
        **{
            "Base Color": spec["color"],
            "Metallic": spec.get("metallic", 0.0),
            "Roughness": spec.get("roughness", 0.55),
            "Specular IOR Level": 0.5,
            "Coat Weight": spec.get("coat", 0.0),
            "Transmission Weight": spec.get("transmission", 0.0),
            "Alpha": spec.get("alpha", 1.0),
        },
    )

    if spec.get("alpha", 1.0) < 0.99 and hasattr(mat, "blend_method"):
        try:
            mat.blend_method = "BLEND"
        except Exception:
            pass

    if "emission_color" in spec:
        cb.set_bsdf(
            bsdf,
            **{
                "Emission Color": spec["emission_color"],
                "Emission Strength": spec.get("emission_strength", 1.0),
            },
        )

    # Coordinate + procedural micro-variation (breaks plastic uniformity)
    tex_coord = nodes.new("ShaderNodeTexCoord")
    tex_coord.location = (-1050, 0)

    noise = nodes.new("ShaderNodeTexNoise")
    noise.location = (-800, 120)
    noise.inputs["Scale"].default_value = spec.get("bump_scale", 12.0)
    noise.inputs["Detail"].default_value = 6.0
    noise.inputs["Roughness"].default_value = 0.58
    links.new(tex_coord.outputs["Object"], noise.inputs["Vector"])

    # Subtle albedo variation (or brick texture for campus buildings)
    base_col = spec["color"]
    darker_col = (base_col[0] * 0.84, base_col[1] * 0.84, base_col[2] * 0.84)
    if spec.get("is_brick", False):
        brick = nodes.new("ShaderNodeTexBrick")
        brick.location = (-560, 260)
        brick.inputs["Scale"].default_value = 2.6
        brick.inputs["Mortar Size"].default_value = 0.025
        brick.inputs["Color1"].default_value = (*base_col, 1.0)
        brick.inputs["Color2"].default_value = (*darker_col, 1.0)
        brick.inputs["Mortar"].default_value = (0.52, 0.50, 0.46, 1.0)
        links.new(tex_coord.outputs["Object"], brick.inputs["Vector"])
        col_socket = brick.outputs["Color"]
    else:
        _, col_socket = cb.mix_rgba(
            nt,
            factor_socket=noise.outputs["Fac"],
            color_a=darker_col,
            color_b=base_col,
            location=(-540, 220),
        )

    # Micro roughness breakup
    base_r = spec.get("roughness", 0.55)
    r_var = spec.get("rough_var", 0.08)
    if r_var > 0.0:
        _, rough_socket = cb.mix_float(
            nt,
            factor_socket=noise.outputs["Fac"],
            val_a=max(0.03, base_r - r_var),
            val_b=min(0.98, base_r + r_var),
            location=(-540, -60),
        )
    else:
        r_val = nodes.new("ShaderNodeValue")
        r_val.outputs[0].default_value = base_r
        r_val.location = (-540, -60)
        rough_socket = r_val.outputs[0]

    # Weather Hook 1: Wetness / Puddle Reflections (darkens wet stone + creates mirror puddles)
    if spec.get("wet_eligible", False):
        wet_driver = nodes.new("ShaderNodeValue")
        wet_driver.name = "ABW_Wetness"
        wet_driver.outputs[0].default_value = 0.0
        wet_driver.location = (-800, -320)

        puddle_noise = nodes.new("ShaderNodeTexNoise")
        puddle_noise.location = (-800, -140)
        puddle_noise.inputs["Scale"].default_value = 0.12
        puddle_noise.inputs["Detail"].default_value = 3.0
        links.new(tex_coord.outputs["Object"], puddle_noise.inputs["Vector"])

        puddle_ramp = nodes.new("ShaderNodeValToRGB")
        puddle_ramp.location = (-540, -240)
        puddle_ramp.color_ramp.elements[0].position = 0.36
        puddle_ramp.color_ramp.elements[0].color = (0.04, 0.04, 0.04, 1.0)
        puddle_ramp.color_ramp.elements[1].position = 0.62
        puddle_ramp.color_ramp.elements[1].color = (0.28, 0.28, 0.28, 1.0)
        links.new(puddle_noise.outputs["Fac"], puddle_ramp.inputs["Fac"])

        _, rough_socket = cb.mix_float(
            nt,
            factor_socket=wet_driver.outputs[0],
            val_a=rough_socket,
            val_b=puddle_ramp.outputs["Color"],
            location=(-240, -140),
        )

        # Darken wet diffuse slightly
        wet_dark_col = (base_col[0] * 0.68, base_col[1] * 0.68, base_col[2] * 0.68)
        wet_col_fac = nodes.new("ShaderNodeMath")
        wet_col_fac.operation = "MULTIPLY"
        wet_col_fac.location = (-360, 120)
        links.new(wet_driver.outputs[0], wet_col_fac.inputs[0])
        wet_col_fac.inputs[1].default_value = 0.65

        _, col_socket = cb.mix_rgba(
            nt,
            factor_socket=wet_col_fac.outputs[0],
            color_a=col_socket,
            color_b=wet_dark_col,
            location=(-220, 220),
        )

    # Weather Hook 2: Snow Accumulation on upward-facing surfaces (World Normal Z mask)
    if spec.get("snow_eligible", False):
        snow_driver = nodes.new("ShaderNodeValue")
        snow_driver.name = "ABW_SnowAmount"
        snow_driver.outputs[0].default_value = 0.0
        snow_driver.location = (-540, 480)

        geom = nodes.new("ShaderNodeNewGeometry")
        geom.location = (-800, 460)
        sep = nodes.new("ShaderNodeSeparateXYZ")
        sep.location = (-580, 400)
        links.new(geom.outputs["Normal"], sep.inputs["Vector"])

        # Mask = clamp((Normal.Z - 0.55) * 4.0) * snow_amount * noise_variation
        sub = nodes.new("ShaderNodeMath")
        sub.operation = "SUBTRACT"
        sub.location = (-380, 420)
        links.new(sep.outputs["Z"], sub.inputs[0])
        sub.inputs[1].default_value = 0.52

        mul_slope = nodes.new("ShaderNodeMath")
        mul_slope.operation = "MULTIPLY"
        mul_slope.use_clamp = True
        mul_slope.location = (-220, 420)
        links.new(sub.outputs[0], mul_slope.inputs[0])
        mul_slope.inputs[1].default_value = 3.5

        snow_mask = nodes.new("ShaderNodeMath")
        snow_mask.operation = "MULTIPLY"
        snow_mask.use_clamp = True
        snow_mask.location = (-60, 420)
        links.new(mul_slope.outputs[0], snow_mask.inputs[0])
        links.new(snow_driver.outputs[0], snow_mask.inputs[1])

        _, col_socket = cb.mix_rgba(
            nt,
            factor_socket=snow_mask.outputs[0],
            color_a=col_socket,
            color_b=(0.80, 0.83, 0.87),
            location=(70, 240),
        )
        _, rough_socket = cb.mix_float(
            nt,
            factor_socket=snow_mask.outputs[0],
            val_a=rough_socket,
            val_b=0.72,
            location=(70, -80),
        )

    links.new(col_socket, bsdf.inputs["Base Color"])
    links.new(rough_socket, bsdf.inputs["Roughness"])

    # Subtle micro bump
    bump_strength = spec.get("bump_strength", 0.05)
    if bump_strength > 0.0:
        bump = nodes.new("ShaderNodeBump")
        bump.location = (60, -260)
        bump.inputs["Strength"].default_value = bump_strength
        bump.inputs["Distance"].default_value = 0.05
        links.new(noise.outputs["Fac"], bump.inputs["Height"])
        links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    return mat


def apply_weather_response(
    snow_amount: float = 0.0,
    wetness: float = 0.0,
    interior_glow: float = 3.5,
    signage_glow: float = 6.5,
    frame: Optional[int] = None,
) -> None:
    """
    Synchronize all ABW_* materials in the scene with the active weather preset.
    If `frame` is given, inserts keyframes so timeline scrubbing switches weather!
    """
    snow_clamped = max(0.0, min(1.0, float(snow_amount)))
    wet_clamped = max(0.0, min(1.0, float(wetness)))

    for mat in bpy.data.materials:
        if not mat.name.startswith("ABW_"):
            continue
        nt = getattr(mat, "node_tree", None)
        if nt is None:
            continue

        snow_node = nt.nodes.get("ABW_SnowAmount")
        if snow_node is not None:
            snow_node.outputs[0].default_value = snow_clamped
            if frame is not None:
                snow_node.outputs[0].keyframe_insert(data_path="default_value", frame=frame)

        wet_node = nt.nodes.get("ABW_Wetness")
        if wet_node is not None:
            wet_node.outputs[0].default_value = wet_clamped
            if frame is not None:
                wet_node.outputs[0].keyframe_insert(data_path="default_value", frame=frame)

        bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if bsdf is not None:
            em_sock = cb.get_bsdf_input(bsdf, "Emission Strength")
            if em_sock is not None:
                if mat.get("abw_is_interior_glow"):
                    em_sock.default_value = float(interior_glow)
                    if frame is not None:
                        em_sock.keyframe_insert(data_path="default_value", frame=frame)
                elif mat.get("abw_is_signage"):
                    em_sock.default_value = float(signage_glow)
                    if frame is not None:
                        em_sock.keyframe_insert(data_path="default_value", frame=frame)


def flatten_for_gltf_export() -> int:
    """
    Convert procedural ABW materials into clean, glTF 2.0 / Three.js-compatible
    Principled BSDF materials (removes procedural-only nodes that glTF exporters ignore).
    Returns count of flattened materials.
    """
    count = 0
    for mat in bpy.data.materials:
        if not mat.name.startswith("ABW_"):
            continue
        preset = mat.get("abw_preset", "concrete_arch")
        spec = MATERIAL_SPECS.get(preset, MATERIAL_SPECS["concrete_arch"])
        base_col = tuple(mat.get("abw_base_color", spec["color"]))

        nt = getattr(mat, "node_tree", None)
        if nt is None:
            continue

        # Read active weather values before flattening so snow/wet mood carries over!
        snow_node = nt.nodes.get("ABW_SnowAmount")
        wet_node = nt.nodes.get("ABW_Wetness")
        snow_val = snow_node.outputs[0].default_value if snow_node else 0.0
        wet_val = wet_node.outputs[0].default_value if wet_node else 0.0

        bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
        em_val = spec.get("emission_strength", 0.0)
        if bsdf is not None:
            em_sock = cb.get_bsdf_input(bsdf, "Emission Strength")
            if em_sock is not None:
                em_val = float(em_sock.default_value)

        # Blend effective base color & roughness for clean Three.js MeshStandardMaterial
        r, g, b = base_col
        rough = float(spec.get("roughness", 0.55))
        if wet_val > 0.05 and spec.get("wet_eligible", False):
            r *= 1.0 - 0.28 * wet_val
            g *= 1.0 - 0.28 * wet_val
            b *= 1.0 - 0.28 * wet_val
            rough = rough * (1.0 - 0.72 * wet_val) + 0.08 * wet_val
        if snow_val > 0.25 and preset in ("roof_metal_warm", "roof_tile_dark", "grass_turf", "mountain_rock"):
            blend = min(0.85, snow_val * 0.75)
            r = r * (1.0 - blend) + 0.82 * blend
            g = g * (1.0 - blend) + 0.85 * blend
            b = b * (1.0 - blend) + 0.89 * blend
            rough = 0.72

        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        out.location = (300, 0)
        new_bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        new_bsdf.location = (0, 0)
        nt.links.new(new_bsdf.outputs["BSDF"], out.inputs["Surface"])

        cb.set_bsdf(
            new_bsdf,
            **{
                "Base Color": (r, g, b),
                "Metallic": spec.get("metallic", 0.0),
                "Roughness": max(0.04, min(0.95, rough)),
                "Alpha": spec.get("alpha", 1.0),
                "Transmission Weight": spec.get("transmission", 0.0),
            },
        )
        if "emission_color" in spec and em_val > 0.0:
            cb.set_bsdf(
                new_bsdf,
                **{
                    "Emission Color": spec["emission_color"],
                    "Emission Strength": min(em_val, 3.5),
                },
            )
        count += 1
    return count
