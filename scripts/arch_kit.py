"""
arch_kit.py — Deterministic Parametric Architectural LEGO-Brick Library for ai-blender-world.

High-level builders for HSR stations, university campuses, civic plazas, and urban landmarks.
Weaker models (Doubao / DeepSeek) and frontier Agents (Codex / Claude Code / Antigravity)
call the exact same tested builders with metric parameters from blueprint.json, guaranteeing
grounded proportions, zero floating meshes, and clean instancing.
"""

from __future__ import annotations

import math
import random
from typing import List, Optional, Sequence, Tuple

import bmesh
import bpy
from mathutils import Matrix, Vector

import compat_bpy as cb
import pbr_kit


# ---------------------------------------------------------------------------
# 1. Site Ground, Plaza, Roads & Water
# ---------------------------------------------------------------------------

def build_ground_plaza(
    site_width: float = 520.0,
    site_depth: float = 480.0,
    plaza_width: float = 180.0,
    plaza_depth: float = 110.0,
    plaza_center_y: float = -65.0,
    road_width: float = 18.0,
    include_reflecting_pool: bool = True,
    collection: str = "01_Site",
) -> dict:
    """Build base terrain slab, granite front plaza, approach boulevard, and optional reflecting pool."""
    # Wide base terrain (top at Z = -0.08 so plaza sits proudly at Z = 0.0)
    ground = cb.make_box(
        "Site_Ground_Base",
        center=(0.0, 0.0, -0.58),
        size=(site_width, site_depth, 1.0),
        collection_name=collection,
        material=pbr_kit.get_material("grass_turf"),
    )

    # Front symmetrical stone plaza (top at Z = 0.00)
    plaza = cb.make_box(
        "Site_Main_Plaza",
        center=(0.0, plaza_center_y, -0.15),
        size=(plaza_width, plaza_depth, 0.30),
        collection_name=collection,
        material=pbr_kit.get_material("plaza_granite"),
        bevel=0.04,
    )

    # Decorative stone paving bands across plaza for visual scale & depth
    band_count = max(3, int(plaza_width // 24))
    step_x = plaza_width / (band_count + 1)
    for i in range(band_count):
        bx = -plaza_width * 0.5 + step_x * (i + 1)
        cb.make_box(
            f"Site_Plaza_Band_{i:02d}",
            center=(bx, plaza_center_y, -0.02),
            size=(1.4, plaza_depth - 4.0, 0.06),
            collection_name=collection,
            material=pbr_kit.get_material("stone_travertine"),
        )

    # Approach East-West boulevard in front of plaza (top at Z = -0.02)
    road_y = plaza_center_y - plaza_depth * 0.5 - road_width * 0.5 - 1.5
    road = cb.make_box(
        "Site_Approach_Boulevard",
        center=(0.0, road_y, -0.12),
        size=(site_width * 0.92, road_width, 0.20),
        collection_name=collection,
        material=pbr_kit.get_material("asphalt_road"),
    )
    # Dashed center lane markings
    dash_bm = bmesh.new()
    bmesh.ops.create_cube(dash_bm, size=1.0)
    bmesh.ops.scale(dash_bm, vec=(5.0, 0.22, 0.02), verts=dash_bm.verts)
    dash_mesh = bpy.data.meshes.new("Site_RoadDash_Mesh")
    dash_bm.to_mesh(dash_mesh)
    dash_bm.free()
    dash_mesh.materials.append(pbr_kit.get_material("road_marking_white"))
    for idx, rx in enumerate(range(int(-site_width * 0.42), int(site_width * 0.42), 12)):
        cb.instance_mesh(dash_mesh, f"Site_RoadDash_{idx:03d}", (float(rx), road_y, -0.015), collection_name=collection)

    pool = None
    if include_reflecting_pool:
        pool_w = min(46.0, plaza_width * 0.30)
        pool_d = min(38.0, plaza_depth * 0.42)
        pool_y = plaza_center_y - 4.0
        # Stone rim
        cb.make_box(
            "Site_Pool_Rim",
            center=(0.0, pool_y, 0.08),
            size=(pool_w + 1.6, pool_d + 1.6, 0.16),
            collection_name=collection,
            material=pbr_kit.get_material("stone_travertine"),
            bevel=0.03,
        )
        # Mirror-smooth water surface (dramatic sky & building reflection!)
        pool = cb.make_box(
            "Site_Reflecting_Pool",
            center=(0.0, pool_y, 0.14),
            size=(pool_w, pool_d, 0.08),
            collection_name=collection,
            material=pbr_kit.get_material("water_reflect"),
        )

    return {"ground": ground, "plaza": plaza, "road": road, "road_y": road_y, "pool": pool}


# ---------------------------------------------------------------------------
# 2. Hero Architectural Roofs & Curtain Walls
# ---------------------------------------------------------------------------

def build_folded_ridge_roof(
    name: str,
    center: Sequence[float],
    width: float,
    depth: float,
    base_z: float,
    ridge_peaks: Optional[Sequence[Tuple[float, float]]] = None,
    thickness: float = 0.85,
    overhang_x: float = 6.0,
    overhang_y: float = 6.0,
    material_name: str = "roof_metal_warm",
    trim_material_name: str = "metal_dark_frame",
    collection: str = "03_Hero",
) -> bpy.types.Object:
    """
    Build a dramatic multi-peak folded triangular mountain-ridge roof
    (e.g. Changzhi East Station / modern cultural halls) with clean thickness and soffit trim.
    ridge_peaks: list of (x_norm in [-0.5, 0.5], height_above_base_z).
    """
    total_w = width + overhang_x * 2.0
    total_d = depth + overhang_y * 2.0
    cx, cy = float(center[0]), float(center[1])

    if not ridge_peaks:
        # Default 5-peak symmetrical mountain ridge silhouette
        ridge_peaks = [
            (-0.50, 1.5),
            (-0.36, 7.5),
            (-0.22, 3.2),
            (0.00, 11.5),
            (0.22, 3.2),
            (0.36, 7.5),
            (0.50, 1.5),
        ]

    pts = sorted([(float(xn), float(h)) for xn, h in ridge_peaks], key=lambda p: p[0])
    if pts[0][0] > -0.5:
        pts.insert(0, (-0.5, pts[0][1] * 0.4))
    if pts[-1][0] < 0.5:
        pts.append((0.5, pts[-1][1] * 0.4))

    bm = bmesh.new()
    y_front = -total_d * 0.5
    y_back = total_d * 0.5

    # Build top and bottom profile strips along X, extruded front-to-back along Y
    top_front, top_back, bot_front, bot_back = [], [], [], []
    for xn, h in pts:
        x = xn * total_w
        # Slight upward sweep at front cantilever for sleek modern silhouette
        z_top_f = h + 0.8
        z_top_b = h * 0.88
        top_front.append(bm.verts.new((x, y_front, z_top_f)))
        top_back.append(bm.verts.new((x, y_back, z_top_b)))
        bot_front.append(bm.verts.new((x, y_front, z_top_f - thickness)))
        bot_back.append(bm.verts.new((x, y_back, z_top_b - thickness)))

    n = len(pts)
    for i in range(n - 1):
        # Top skin
        bm.faces.new((top_front[i], top_front[i + 1], top_back[i + 1], top_back[i]))
        # Bottom soffit
        bm.faces.new((bot_front[i + 1], bot_front[i], bot_back[i], bot_back[i + 1]))
        # Front fascia edge
        bm.faces.new((bot_front[i], bot_front[i + 1], top_front[i + 1], top_front[i]))
        # Back fascia edge
        bm.faces.new((top_back[i], top_back[i + 1], bot_back[i + 1], bot_back[i]))

    # Left & right end caps
    bm.faces.new((bot_front[0], top_front[0], top_back[0], bot_back[0]))
    bm.faces.new((top_front[-1], bot_front[-1], bot_back[-1], top_back[-1]))

    roof_obj = cb.create_mesh_object(
        name=name,
        bm=bm,
        collection_name=collection,
        material=pbr_kit.get_material(material_name),
        location=(cx, cy, base_z),
    )

    # Exposed underside steel structural beams tucked cleanly beneath the roof slope
    for idx, (xn, h) in enumerate(pts[1:-1], start=1):
        bx = cx + xn * total_w
        bz = base_z + min(h * 0.88, h + 0.8) - thickness - 0.35
        cb.make_box(
            f"{name}_Rib_{idx:02d}",
            center=(bx, cy, bz),
            size=(0.45, total_d * 0.92, 0.55),
            collection_name=collection,
            material=pbr_kit.get_material(trim_material_name),
        )

    # Solid glazed/stone triangular gable infill walls beneath front & back ridges (prevents light leak!)
    for g_name, gy, g_scale in (("FrontGable", cy - depth * 0.5 + 0.3, 1.0), ("BackGable", cy + depth * 0.5 - 0.3, 0.88)):
        g_bm = bmesh.new()
        g_pts = [(xn * width, max(0.2, h * g_scale - thickness)) for xn, h in pts]
        g_front, g_back = [], []
        g_thick = 0.35
        for lx, lh in g_pts:
            g_front.append(g_bm.verts.new((lx, -g_thick * 0.5, 0.0)))
            g_back.append(g_bm.verts.new((lx, g_thick * 0.5, 0.0)))
        top_f = [g_bm.verts.new((lx, -g_thick * 0.5, lh)) for lx, lh in g_pts]
        top_b = [g_bm.verts.new((lx, g_thick * 0.5, lh)) for lx, lh in g_pts]
        for i in range(len(g_pts) - 1):
            g_bm.faces.new((g_front[i], g_front[i + 1], top_f[i + 1], top_f[i]))
            g_bm.faces.new((g_back[i + 1], g_back[i], top_b[i], top_b[i + 1]))
            g_bm.faces.new((top_f[i], top_f[i + 1], top_b[i + 1], top_b[i]))
        cb.create_mesh_object(
            f"{name}_{g_name}",
            bm=g_bm,
            collection_name=collection,
            material=pbr_kit.get_material(trim_material_name),
            location=(cx, gy, base_z),
        )

    return roof_obj


def build_curved_canopy_roof(
    name: str,
    center: Sequence[float],
    width: float,
    depth: float,
    base_z: float,
    arch_rise: float = 8.0,
    thickness: float = 0.75,
    segments: int = 24,
    overhang: float = 6.0,
    material_name: str = "metal_aluminum",
    collection: str = "03_Hero",
) -> bpy.types.Object:
    """Build a sweeping aerodynamic vaulted wing roof (classic modern HSR hub / civic theater)."""
    peaks = []
    for i in range(segments + 1):
        u = i / segments
        xn = u - 0.5
        # Smooth cosine arch across X
        h = arch_rise * math.cos(xn * math.pi)
        peaks.append((xn, max(0.6, h)))
    return build_folded_ridge_roof(
        name=name,
        center=center,
        width=width,
        depth=depth,
        base_z=base_z,
        ridge_peaks=peaks,
        thickness=thickness,
        overhang_x=overhang,
        overhang_y=overhang,
        material_name=material_name,
        collection=collection,
    )


def build_curtain_wall(
    name: str,
    center: Sequence[float],
    width: float,
    height: float,
    bay_x: float = 3.0,
    bay_z: float = 4.0,
    facing: str = "-Y",
    add_warm_interior: bool = True,
    interior_depth: float = 4.5,
    collection: str = "03_Hero",
) -> List[bpy.types.Object]:
    """
    Build a monumental mullioned architectural glass curtain wall with recessed dark steel frames
    and an interior warm glowing concourse backing plane (essential for dusk/night realism).
    """
    cx, cy, cz = float(center[0]), float(center[1]), float(center[2])
    rot_map = {"-Y": 0.0, "+Y": math.pi, "+X": math.pi * 0.5, "-X": -math.pi * 0.5}
    rot_z = rot_map.get(facing, 0.0)
    normal_vec = Vector((math.sin(rot_z), -math.cos(rot_z), 0.0))

    objs = []
    # Glass panel
    glass = cb.make_box(
        f"{name}_Glass",
        center=(cx, cy, cz),
        size=(width, 0.08, height),
        collection_name=collection,
        material=pbr_kit.get_material("glass_lowe"),
        rotation_z=rot_z,
    )
    objs.append(glass)

    # Combined mullions + transoms in a single fast BMesh
    bm = bmesh.new()
    nx = max(2, int(round(width / bay_x)))
    nz = max(2, int(round(height / bay_z)))

    def _add_local_box(lx: float, ly: float, lz: float, sx: float, sy: float, sz: float):
        mat = Matrix.Translation((lx, ly, lz)) @ Matrix.Diagonal((sx, sy, sz, 1.0))
        bmesh.ops.create_cube(bm, size=1.0, matrix=mat)

    for ix in range(nx + 1):
        lx = -width * 0.5 + (width * ix / nx)
        is_major = (ix % 3 == 0) or ix in (0, nx)
        _add_local_box(lx, 0.0, 0.0, 0.28 if is_major else 0.11, 0.42 if is_major else 0.22, height)

    for iz in range(nz + 1):
        lz = -height * 0.5 + (height * iz / nz)
        is_edge = iz in (0, nz)
        _add_local_box(0.0, 0.0, lz, width, 0.35 if is_edge else 0.18, 0.32 if is_edge else 0.12)

    mullions = cb.create_mesh_object(
        f"{name}_Mullions",
        bm=bm,
        collection_name=collection,
        material=pbr_kit.get_material("metal_dark_frame"),
        location=(cx, cy, cz),
        rotation_euler=(0.0, 0.0, rot_z),
    )
    objs.append(mullions)

    # Warm glowing interior concourse slab/baffle behind glass
    if add_warm_interior:
        in_pos = Vector((cx, cy, cz)) - normal_vec * interior_depth
        warm_panel = cb.make_box(
            f"{name}_InteriorGlow",
            center=(in_pos.x, in_pos.y, in_pos.z),
            size=(width * 0.94, 0.25, height * 0.84),
            collection_name=collection,
            material=pbr_kit.get_material("warm_interior_glow"),
            rotation_z=rot_z,
        )
        objs.append(warm_panel)

    return objs


def build_station_hall_block(
    name: str,
    center: Sequence[float],
    width: float = 140.0,
    depth: float = 48.0,
    wall_height: float = 18.0,
    base_z: float = 0.0,
    roof_style: str = "folded_ridge",
    ridge_peaks: Optional[Sequence[Tuple[float, float]]] = None,
    signage_text: str = "",
    signage_color: str = "red",
    wall_material: str = "stone_travertine",
    roof_material: str = "roof_metal_warm",
    collection: str = "03_Hero",
) -> dict:
    """
    Complete Hero High-Speed Rail Station Hall builder:
    plinth steps + structural side wings + monumental glass curtain walls (front & back) +
    colonnade piers + signature roof (folded mountain ridge or curved vault) + glowing station sign.
    """
    cx, cy = float(center[0]), float(center[1])
    created = {}

    # Raised granite podium + grand front entry steps (grounds building firmly at Z=0)
    created["plinth"] = cb.make_box(
        f"{name}_Plinth",
        center=(cx, cy, base_z + 0.60),
        size=(width + 8.0, depth + 8.0, 1.20),
        collection_name=collection,
        material=pbr_kit.get_material("plaza_granite"),
        bevel=0.05,
    )
    for step_i in range(4):
        step_top = base_z + 1.02 - step_i * 0.24
        cb.make_box(
            f"{name}_Step_{step_i}",
            center=(cx, cy - depth * 0.5 - 4.4 - step_i * 0.65, base_z + step_top * 0.5),
            size=(width * 0.56 + step_i * 1.4, 0.72, step_top),
            collection_name=collection,
            material=pbr_kit.get_material("stone_travertine"),
        )

    hall_z0 = base_z + 1.20
    # Left & Right structural stone wings (frame the glass atrium cleanly)
    wing_w = width * 0.19
    for side, sx in (("West", -1.0), ("East", 1.0)):
        wx = cx + sx * (width * 0.5 - wing_w * 0.5)
        cb.make_box(
            f"{name}_{side}Wing",
            center=(wx, cy, hall_z0 + wall_height * 0.5),
            size=(wing_w, depth, wall_height),
            collection_name=collection,
            material=pbr_kit.get_material(wall_material),
            bevel=0.08,
        )
        # Recessed horizontal ribbon windows on wing front
        for fl in range(3):
            cb.make_box(
                f"{name}_{side}Win_{fl}",
                center=(wx, cy - depth * 0.5 - 0.06, hall_z0 + 3.2 + fl * 4.8),
                size=(wing_w * 0.76, 0.16, 2.2),
                collection_name=collection,
                material=pbr_kit.get_material("glass_lowe"),
            )

    # Central monumental glass atrium (front -Y and trackside +Y)
    glass_w = width - wing_w * 2.0
    created["front_curtain"] = build_curtain_wall(
        f"{name}_FrontCurtain",
        center=(cx, cy - depth * 0.5 + 0.2, hall_z0 + wall_height * 0.5),
        width=glass_w,
        height=wall_height,
        bay_x=3.2,
        bay_z=4.2,
        facing="-Y",
        add_warm_interior=True,
        interior_depth=5.5,
        collection=collection,
    )
    created["back_curtain"] = build_curtain_wall(
        f"{name}_BackCurtain",
        center=(cx, cy + depth * 0.5 - 0.2, hall_z0 + wall_height * 0.5),
        width=glass_w,
        height=wall_height,
        bay_x=3.2,
        bay_z=4.2,
        facing="+Y",
        add_warm_interior=True,
        interior_depth=5.5,
        collection=collection,
    )

    # Exterior monumental colonnade piers along front portico
    pier_count = max(6, int(glass_w // 10.5))
    for i in range(pier_count + 1):
        px = cx - glass_w * 0.5 + (glass_w * i / pier_count)
        cb.make_box(
            f"{name}_FrontPier_{i:02d}",
            center=(px, cy - depth * 0.5 - 3.2, hall_z0 + wall_height * 0.5),
            size=(0.95, 1.25, wall_height),
            collection_name=collection,
            material=pbr_kit.get_material(wall_material),
            bevel=0.05,
        )

    # Hero roof
    roof_z = hall_z0 + wall_height
    if roof_style == "curved_canopy":
        created["roof"] = build_curved_canopy_roof(
            f"{name}_Roof",
            center=(cx, cy, roof_z),
            width=width,
            depth=depth,
            base_z=roof_z,
            arch_rise=9.5,
            overhang=7.5,
            material_name=roof_material,
            collection=collection,
        )
    else:
        created["roof"] = build_folded_ridge_roof(
            f"{name}_Roof",
            center=(cx, cy, roof_z),
            width=width,
            depth=depth,
            base_z=roof_z,
            ridge_peaks=ridge_peaks,
            overhang_x=7.0,
            overhang_y=7.5,
            material_name=roof_material,
            collection=collection,
        )

    # Glowing extruded 3D station signage above front entrance fascia
    if signage_text:
        sign_z = roof_z + 1.4
        created["signage"] = build_signage_letters(
            f"{name}_Signage",
            text=signage_text,
            location=(cx, cy - depth * 0.5 - 7.7, sign_z),
            size=4.2,
            extrude=0.35,
            color=signage_color,
            collection=collection,
        )

    return created


# ---------------------------------------------------------------------------
# 3. HSR Tracks, Platforms, Canopies, Catenary & CR400 Bullet Train
# ---------------------------------------------------------------------------

def build_hsr_tracks_and_platforms(
    start_y: float = 34.0,
    track_length: float = 320.0,
    num_platforms: int = 3,
    platform_width: float = 11.0,
    side_platform_width: float = 7.5,
    track_spacing: float = 5.0,
    platform_spacing_extra: float = 2.6,
    base_z: float = 0.0,
    canopy_length: float = 240.0,
    collection: str = "03_Hero",
) -> dict:
    """
    Build an authentic Chinese HSR station track yard (N platforms, 2N-1 or 2N+1 tracks):
    - Exact 1.435m standard rail gauge on instanced concrete sleepers & gravel ballast
    - Side platform #1 + Island platforms #2..N at Z = rail_top + 1.25m with yellow safety lines
    - Centered precast/steel platform canopies (clearance 8.0m) + overhead catenary gantries
    Returns dict with `track_ys` and `rail_top_z` so CR400 trains snap cleanly onto rails.
    """
    gauge = 1.435
    rail_top_z = base_z + 0.42
    plat_top_z = rail_top_z + 1.25

    platform_ys: List[Tuple[float, float]] = []  # (center_y, width)
    track_ys: List[float] = []

    cursor_y = start_y
    for p_idx in range(num_platforms):
        pw = side_platform_width if p_idx == 0 else platform_width
        plat_cy = cursor_y + pw * 0.5
        platform_ys.append((plat_cy, pw))
        cursor_y += pw

        # Place 2 tracks after each platform (except last platform gets 1 outer track unless center mainline)
        if p_idx < num_platforms - 1:
            t1 = cursor_y + platform_spacing_extra
            t2 = t1 + track_spacing
            # Add extra express through-track in the middle pair for realistic 3台7线 feel!
            if num_platforms >= 3 and p_idx == 0:
                t3 = t2 + track_spacing
                track_ys.extend([t1, t2, t3])
                cursor_y = t3 + platform_spacing_extra
            else:
                track_ys.extend([t1, t2])
                cursor_y = t2 + platform_spacing_extra
        else:
            t_outer = cursor_y + platform_spacing_extra
            track_ys.append(t_outer)
            cursor_y = t_outer + 4.5

    yard_depth = cursor_y - start_y + 8.0
    yard_cy = start_y + yard_depth * 0.5 - 4.0

    # Ballast / concrete trackbed slab under the entire track yard
    cb.make_box(
        "HSR_TrackYard_Bed",
        center=(0.0, yard_cy, base_z + 0.08),
        size=(track_length + 40.0, yard_depth, 0.24),
        collection_name="01_Site",
        material=pbr_kit.get_material("ballast_gravel"),
    )

    # Shared sleeper mesh (instanced!)
    s_bm = bmesh.new()
    bmesh.ops.create_cube(s_bm, size=1.0)
    bmesh.ops.scale(s_bm, vec=(0.24, 2.45, 0.16), verts=s_bm.verts)
    sleeper_mesh = bpy.data.meshes.new("HSR_Sleeper_Mesh")
    s_bm.to_mesh(sleeper_mesh)
    s_bm.free()
    sleeper_mesh.materials.append(pbr_kit.get_material("concrete_arch"))

    # Build rails + instanced sleepers for each track
    for ti, ty in enumerate(track_ys):
        for side, dy in (("S", -gauge * 0.5), ("N", gauge * 0.5)):
            cb.make_box(
                f"HSR_Rail_{ti:02d}_{side}",
                center=(0.0, ty + dy, rail_top_z - 0.09),
                size=(track_length + 30.0, 0.075, 0.18),
                collection_name=collection,
                material=pbr_kit.get_material("steel_rail"),
            )
        # Instanced sleepers every 1.1m (clean visual density without bloat)
        x_start = -track_length * 0.5
        n_sleepers = int(track_length / 1.1)
        for si in range(0, n_sleepers, 2):
            sx = x_start + si * 1.1
            cb.instance_mesh(
                sleeper_mesh,
                f"HSR_Sleeper_{ti:02d}_{si:03d}",
                (sx, ty, base_z + 0.24),
                collection_name="04_Props",
            )

    # Shared platform canopy column mesh (instanced!)
    col_bm = bmesh.new()
    bmesh.ops.create_cube(col_bm, size=1.0)
    bmesh.ops.scale(col_bm, vec=(0.65, 0.65, 8.0), verts=col_bm.verts)
    col_mesh = bpy.data.meshes.new("HSR_CanopyCol_Mesh")
    col_bm.to_mesh(col_mesh)
    col_bm.free()
    col_mesh.materials.append(pbr_kit.get_material("concrete_arch"))

    # Build platforms + safety yellow lines + canopies
    for pi, (py, pw) in enumerate(platform_ys):
        cb.make_box(
            f"HSR_Platform_{pi+1}",
            center=(0.0, py, plat_top_z * 0.5),
            size=(canopy_length + 30.0, pw, plat_top_z),
            collection_name=collection,
            material=pbr_kit.get_material("plaza_granite"),
            bevel=0.04,
        )
        # Yellow safety edge lines
        for side, sy in (("S", -pw * 0.5 + 0.65), ("N", pw * 0.5 - 0.65)):
            if pi == 0 and side == "S":
                continue  # Side platform connects to station building on south edge
            cb.make_box(
                f"HSR_SafeLine_{pi+1}_{side}",
                center=(0.0, py + sy, plat_top_z + 0.01),
                size=(canopy_length + 28.0, 0.26, 0.02),
                collection_name=collection,
                material=pbr_kit.get_material("road_marking_yellow"),
            )

        # Precast wing canopy roof (clearance 8.0m above platform surface)
        canopy_z = plat_top_z + 8.0
        cb.make_box(
            f"HSR_CanopyRoof_{pi+1}",
            center=(0.0, py, canopy_z + 0.25),
            size=(canopy_length, pw + 1.4, 0.50),
            collection_name=collection,
            material=pbr_kit.get_material("metal_aluminum"),
            bevel=0.05,
        )
        # Warm linear LED strip under canopy
        cb.make_box(
            f"HSR_CanopyLight_{pi+1}",
            center=(0.0, py, canopy_z - 0.06),
            size=(canopy_length * 0.94, 0.45, 0.08),
            collection_name=collection,
            material=pbr_kit.get_material("warm_interior_glow"),
        )
        # Instanced columns along platform centerline
        n_cols = max(4, int(canopy_length // 16.0))
        for ci in range(n_cols + 1):
            cx = -canopy_length * 0.5 + 6.0 + ((canopy_length - 12.0) * ci / n_cols)
            cb.instance_mesh(
                col_mesh,
                f"HSR_CanopyCol_{pi+1}_{ci:02d}",
                (cx, py, plat_top_z + 4.0),
                collection_name="04_Props",
            )

    # Overhead catenary portal gantries across yard every 45m
    gantry_z = rail_top_z + 6.2
    for gi, gx in enumerate(range(int(-track_length * 0.45), int(track_length * 0.46), 48)):
        # Cross beam
        cb.make_box(
            f"HSR_CatenaryBeam_{gi:02d}",
            center=(float(gx), yard_cy, gantry_z),
            size=(0.35, yard_depth - 4.0, 0.45),
            collection_name="04_Props",
            material=pbr_kit.get_material("metal_dark_frame"),
        )
        for side, gy in (("S", start_y - 1.5), ("N", cursor_y - 2.5)):
            cb.make_box(
                f"HSR_CatenaryMast_{gi:02d}_{side}",
                center=(float(gx), gy, gantry_z * 0.5),
                size=(0.42, 0.42, gantry_z + 0.5),
                collection_name="04_Props",
                material=pbr_kit.get_material("metal_dark_frame"),
            )

    return {
        "track_ys": track_ys,
        "platform_ys": platform_ys,
        "rail_top_z": rail_top_z,
        "plat_top_z": plat_top_z,
        "yard_end_y": cursor_y,
    }


def build_cr400_train(
    name: str,
    center_x: float,
    track_y: float,
    rail_top_z: float,
    num_cars: int = 6,
    livery: str = "gold",
    collection: str = "03_Hero",
) -> List[bpy.types.Object]:
    """
    Build a sleek aerodynamic CR400 Fuxing bullet train consist snapped precisely onto `rail_top_z`.
    livery: 'gold' (CR400BF) | 'red' (CR400AF)
    """
    car_len = 24.5
    car_w = 3.34
    car_h = 3.85
    bogie_h = 0.42
    body_z = rail_top_z + bogie_h + car_h * 0.5
    stripe_mat = pbr_kit.get_material("train_gold_stripe" if livery == "gold" else "train_red_stripe")
    body_mat = pbr_kit.get_material("train_white")
    glass_mat = pbr_kit.get_material("metal_dark_frame")
    objs = []

    total_body_len = num_cars * (car_len + 0.35)
    start_x = center_x - total_body_len * 0.5 + car_len * 0.5

    # Middle & end coaches
    for ci in range(num_cars):
        cx = start_x + ci * (car_len + 0.35)
        # Lower bogie skirt (touches rail_top_z cleanly!)
        cb.make_box(
            f"{name}_Bogie_{ci}",
            center=(cx, track_y, rail_top_z + bogie_h * 0.5),
            size=(car_len * 0.88, car_w * 0.78, bogie_h),
            collection_name=collection,
            material=glass_mat,
        )
        # Main aerodynamic car body
        body = cb.make_box(
            f"{name}_Car_{ci}",
            center=(cx, track_y, body_z),
            size=(car_len, car_w, car_h),
            collection_name=collection,
            material=body_mat,
            bevel=0.35,
        )
        objs.append(body)
        # Continuous dark window ribbon on both sides
        cb.make_box(
            f"{name}_Windows_{ci}",
            center=(cx, track_y, body_z + 0.35),
            size=(car_len - 1.2, car_w + 0.05, 0.95),
            collection_name=collection,
            material=glass_mat,
        )
        # Iconic Fuxing livery stripe
        cb.make_box(
            f"{name}_Stripe_{ci}",
            center=(cx, track_y, body_z - 0.35),
            size=(car_len + 0.04, car_w + 0.06, 0.36),
            collection_name=collection,
            material=stripe_mat,
        )

    # Tapered aerodynamic nose cones at West (-X) and East (+X) ends
    for end_name, sign in (("WestNose", -1.0), ("EastNose", 1.0)):
        nose_x0 = center_x + sign * (total_body_len * 0.5)
        bm = bmesh.new()
        nose_len = 8.5
        # Create 4 tapered cross-sections along X
        sec_params = [
            (0.0, car_w * 0.48, car_h * 0.48, 0.0),
            (3.2, car_w * 0.42, car_h * 0.36, -0.35),
            (6.2, car_w * 0.28, car_h * 0.22, -0.82),
            (nose_len, car_w * 0.12, car_h * 0.08, -1.25),
        ]
        rings = []
        for dist, hw, hh, dz in sec_params:
            lx = sign * dist
            ring = [
                bm.verts.new((lx, -hw, dz - hh)),
                bm.verts.new((lx, hw, dz - hh)),
                bm.verts.new((lx, hw, dz + hh)),
                bm.verts.new((lx, -hw, dz + hh)),
            ]
            rings.append(ring)
        for ri in range(len(rings) - 1):
            r0, r1 = rings[ri], rings[ri + 1]
            for k in range(4):
                kn = (k + 1) % 4
                bm.faces.new((r0[k], r0[kn], r1[kn], r1[k]))
        bm.faces.new(rings[0][::-1])
        bm.faces.new(rings[-1])

        nose = cb.create_mesh_object(
            f"{name}_{end_name}",
            bm=bm,
            collection_name=collection,
            material=body_mat,
            location=(nose_x0, track_y, body_z),
            smooth=True,
        )
        objs.append(nose)
        # Glowing headlight / taillight bar
        light_mat = pbr_kit.get_material("signage_white_glow" if sign > 0 else "signage_red_glow")
        cb.make_box(
            f"{name}_{end_name}_Light",
            center=(nose_x0 + sign * (nose_len - 0.4), track_y, body_z - 1.15),
            size=(0.35, 1.1, 0.22),
            collection_name=collection,
            material=light_mat,
        )

    return objs


# ---------------------------------------------------------------------------
# 4. Campus & Urban Modular Architecture
# ---------------------------------------------------------------------------

def build_modular_building(
    name: str,
    center: Sequence[float],
    width: float = 48.0,
    depth: float = 18.0,
    floors: int = 5,
    floor_height: float = 3.8,
    base_z: float = 0.0,
    rotation_z: float = 0.0,
    roof_type: str = "flat_parapet",
    wall_material: str = "brick_campus",
    roof_material: str = "roof_tile_dark",
    lit_ratio: float = 0.35,
    seed: int = 7,
    collection: str = "03_Hero",
) -> List[bpy.types.Object]:
    """
    Build a detailed multi-story campus/urban building with plinth, recessed window bays,
    horizontal floor cornices, randomized warm lit interior windows, and parapet/gable roof.
    """
    cx, cy = float(center[0]), float(center[1])
    total_h = floors * floor_height
    rng = random.Random(seed)
    objs = []

    # Plinth + main structural shell
    shell = cb.make_box(
        f"{name}_Shell",
        center=(cx, cy, base_z + total_h * 0.5),
        size=(width, depth, total_h),
        collection_name=collection,
        material=pbr_kit.get_material(wall_material),
        rotation_z=rotation_z,
        bevel=0.06,
    )
    objs.append(shell)

    # Horizontal floor stringcourses (cornices) + window strips in clean local coords
    cos_r, sin_r = math.cos(rotation_z), math.sin(rotation_z)

    def _world(lx: float, ly: float, lz: float) -> Tuple[float, float, float]:
        return (cx + lx * cos_r - ly * sin_r, cy + lx * sin_r + ly * cos_r, base_z + lz)

    # Combine dark glass windows & warm lit windows into 2 fast BMeshes
    bm_dark = bmesh.new()
    bm_lit = bmesh.new()
    bm_trim = bmesh.new()

    def _box_in(bm: bmesh.types.BMesh, lx: float, ly: float, lz: float, sx: float, sy: float, sz: float):
        mat = Matrix.Translation((lx, ly, lz)) @ Matrix.Diagonal((sx, sy, sz, 1.0))
        bmesh.ops.create_cube(bm, size=1.0, matrix=mat)

    bay_w = 3.6
    nx = max(2, int((width - 2.4) // bay_w))
    for fl in range(floors):
        fz = fl * floor_height
        # Floor ledge band
        _box_in(bm_trim, 0.0, 0.0, fz + 0.14, width + 0.35, depth + 0.35, 0.26)
        # Front (-Y) and Back (+Y) windows
        for side_y in (-depth * 0.5 - 0.05, depth * 0.5 + 0.05):
            for ix in range(nx):
                lx = -(nx - 1) * bay_w * 0.5 + ix * bay_w
                target_bm = bm_lit if rng.random() < lit_ratio else bm_dark
                _box_in(target_bm, lx, side_y, fz + floor_height * 0.54, bay_w * 0.66, 0.14, floor_height * 0.56)

    # Parapet rim on roof
    _box_in(bm_trim, 0.0, 0.0, total_h + 0.45, width + 0.40, depth + 0.40, 0.90)

    objs.append(cb.create_mesh_object(
        f"{name}_Cornices", bm_trim, collection,
        material=pbr_kit.get_material("stone_travertine"),
        location=(cx, cy, base_z), rotation_euler=(0.0, 0.0, rotation_z),
    ))
    if bm_dark.verts:
        objs.append(cb.create_mesh_object(
            f"{name}_WinGlass", bm_dark, collection,
            material=pbr_kit.get_material("glass_lowe"),
            location=(cx, cy, base_z), rotation_euler=(0.0, 0.0, rotation_z),
        ))
    else:
        bm_dark.free()
    if bm_lit.verts:
        objs.append(cb.create_mesh_object(
            f"{name}_WinLit", bm_lit, collection,
            material=pbr_kit.get_material("warm_interior_glow"),
            location=(cx, cy, base_z), rotation_euler=(0.0, 0.0, rotation_z),
        ))
    else:
        bm_lit.free()

    # Optional pitched gable roof (classic Chinese university roof)
    if roof_type == "pitched":
        r_bm = bmesh.new()
        hw, hd, rh = width * 0.5 + 0.8, depth * 0.5 + 0.8, min(4.8, depth * 0.24)
        v = [
            r_bm.verts.new((-hw, -hd, 0.0)),
            r_bm.verts.new((hw, -hd, 0.0)),
            r_bm.verts.new((hw, hd, 0.0)),
            r_bm.verts.new((-hw, hd, 0.0)),
            r_bm.verts.new((-hw, 0.0, rh)),
            r_bm.verts.new((hw, 0.0, rh)),
        ]
        r_bm.faces.new((v[0], v[1], v[5], v[4]))
        r_bm.faces.new((v[2], v[3], v[4], v[5]))
        r_bm.faces.new((v[3], v[0], v[4]))
        r_bm.faces.new((v[1], v[2], v[5]))
        r_bm.faces.new((v[0], v[3], v[2], v[1]))
        objs.append(cb.create_mesh_object(
            f"{name}_PitchedRoof", r_bm, collection,
            material=pbr_kit.get_material(roof_material),
            location=_world(0.0, 0.0, total_h + 0.85),
            rotation_euler=(0.0, 0.0, rotation_z),
        ))

    return objs


def build_campus_gate(
    name: str = "Campus_MainGate",
    center: Sequence[float] = (0.0, -90.0, 0.0),
    width: float = 36.0,
    height: float = 11.5,
    signage_text: str = "",
    collection: str = "03_Hero",
) -> List[bpy.types.Object]:
    """Build a ceremonial university main gate portal with colonnade piers, roof beam, and glowing name."""
    cx, cy, cz = float(center[0]), float(center[1]), float(center[2])
    objs = []
    # Four monumental gate piers
    for idx, px in enumerate((-width * 0.45, -width * 0.18, width * 0.18, width * 0.45)):
        objs.append(cb.make_box(
            f"{name}_Pier_{idx}",
            center=(cx + px, cy, cz + height * 0.46),
            size=(2.2, 2.8, height * 0.92),
            collection_name=collection,
            material=pbr_kit.get_material("stone_travertine"),
            bevel=0.06,
        ))
    # Top cornice entablature & overhanging eaves
    objs.append(cb.make_box(
        f"{name}_Beam",
        center=(cx, cy, cz + height * 0.92),
        size=(width + 3.0, 4.2, 1.8),
        collection_name=collection,
        material=pbr_kit.get_material("stone_travertine"),
        bevel=0.05,
    ))
    objs.append(cb.make_box(
        f"{name}_Cap",
        center=(cx, cy, cz + height + 0.35),
        size=(width + 5.2, 5.4, 0.75),
        collection_name=collection,
        material=pbr_kit.get_material("roof_tile_dark"),
        bevel=0.05,
    ))
    if signage_text:
        objs.append(build_signage_letters(
            f"{name}_Sign", signage_text,
            location=(cx, cy - 2.35, cz + height * 0.92),
            size=2.4, extrude=0.22, color="white", collection=collection,
        ))
    return objs


def build_athletic_track_field(
    name: str = "Campus_AthleticField",
    center: Sequence[float] = (110.0, 20.0, 0.0),
    rotation_z: float = 0.0,
    collection: str = "01_Site",
) -> List[bpy.types.Object]:
    """Build a standard 400m red EPDM running track + inner green football turf + 4 floodlight masts."""
    cx, cy, cz = float(center[0]), float(center[1]), float(center[2])
    objs = []
    # Outer red track oval (approximated via beveled stadium slab)
    objs.append(cb.make_box(
        f"{name}_Track",
        center=(cx, cy, cz - 0.04),
        size=(96.0, 174.0, 0.12),
        collection_name=collection,
        material=pbr_kit.get_material("epdm_track_red"),
        rotation_z=rotation_z,
        bevel=0.02,
    ))
    # Inner football grass turf
    objs.append(cb.make_box(
        f"{name}_Turf",
        center=(cx, cy, cz - 0.01),
        size=(68.0, 106.0, 0.12),
        collection_name=collection,
        material=pbr_kit.get_material("grass_turf"),
        rotation_z=rotation_z,
    ))
    # 4 corner stadium floodlight masts
    for i, (dx, dy) in enumerate(((-52, -75), (52, -75), (-52, 75), (52, 75))):
        objs.append(cb.make_box(
            f"{name}_FloodMast_{i}",
            center=(cx + dx, cy + dy, cz + 12.0),
            size=(0.65, 0.65, 24.0),
            collection_name="04_Props",
            material=pbr_kit.get_material("metal_dark_frame"),
        ))
        objs.append(cb.make_box(
            f"{name}_FloodHead_{i}",
            center=(cx + dx, cy + dy, cz + 24.4),
            size=(3.2, 1.2, 1.4),
            collection_name="04_Props",
            material=pbr_kit.get_material("lamp_head_glow"),
        ))
    return objs


# ---------------------------------------------------------------------------
# 5. Extruded 3D Signage Letters (Supports Chinese & English!)
# ---------------------------------------------------------------------------

def build_signage_letters(
    name: str,
    text: str,
    location: Sequence[float],
    size: float = 3.8,
    extrude: float = 0.30,
    color: str = "red",
    facing: str = "-Y",
    collection: str = "03_Hero",
) -> bpy.types.Object:
    """Create extruded 3D emissive architectural signage using an auto-discovered CJK system font."""
    font_curve = bpy.data.curves.new(name=f"{name}_FontCurve", type="FONT")
    font_curve.body = text
    font_curve.size = size
    font_curve.extrude = extrude * 0.5
    font_curve.bevel_depth = min(0.03, size * 0.01)
    font_curve.align_x = "CENTER"
    font_curve.align_y = "CENTER"
    font_curve.space_character = 1.15

    cjk_font = cb.load_cjk_font()
    if cjk_font is not None:
        font_curve.font = cjk_font

    obj = bpy.data.objects.new(name, font_curve)
    obj.location = tuple(location)
    # Stand upright facing -Y (South)
    rot_z = {"-Y": 0.0, "+Y": math.pi, "+X": math.pi * 0.5, "-X": -math.pi * 0.5}.get(facing, 0.0)
    obj.rotation_euler = (math.pi * 0.5, 0.0, rot_z)

    mat = pbr_kit.get_material("signage_red_glow" if color == "red" else "signage_white_glow")
    cb.assign_material(obj, mat)
    cb.link_object(obj, collection)
    return obj


# ---------------------------------------------------------------------------
# 6. Instanced Streetlamps, Foliage, Benches & Horizon Backdrops
# ---------------------------------------------------------------------------

def build_streetlamps(
    positions: Sequence[Tuple[float, float, float]],
    height: float = 7.5,
    add_point_lights: bool = True,
    max_point_lights: int = 12,
    collection: str = "04_Props",
) -> List[bpy.types.Object]:
    """Place sleek architectural T-bar streetlamps using shared mesh instancing."""
    # Pole mesh
    p_bm = bmesh.new()
    # Vertical mast
    bmesh.ops.create_cube(
        p_bm, size=1.0,
        matrix=Matrix.Translation((0.0, 0.0, height * 0.5)) @ Matrix.Diagonal((0.22, 0.22, height, 1.0)),
    )
    # Sleek architectural horizontal T-bar canopy head
    bmesh.ops.create_cube(
        p_bm, size=1.0,
        matrix=Matrix.Translation((0.0, 0.0, height)) @ Matrix.Diagonal((3.2, 0.35, 0.16, 1.0)),
    )
    pole_mesh = bpy.data.meshes.new("ABW_StreetLamp_PoleMesh")
    p_bm.to_mesh(pole_mesh)
    p_bm.free()
    pole_mesh.materials.append(pbr_kit.get_material("metal_dark_frame"))

    # Glowing light strip mesh
    h_bm = bmesh.new()
    bmesh.ops.create_cube(
        h_bm, size=1.0,
        matrix=Matrix.Translation((0.0, 0.0, height - 0.10)) @ Matrix.Diagonal((2.8, 0.26, 0.08, 1.0)),
    )
    head_mesh = bpy.data.meshes.new("ABW_StreetLamp_HeadMesh")
    h_bm.to_mesh(head_mesh)
    h_bm.free()
    head_mesh.materials.append(pbr_kit.get_material("lamp_head_glow"))

    objs = []
    stride = max(1, len(positions) // max(1, max_point_lights))
    for idx, (x, y, z) in enumerate(positions):
        objs.append(cb.instance_mesh(pole_mesh, f"Lamp_Pole_{idx:03d}", (x, y, z), collection_name=collection))
        objs.append(cb.instance_mesh(head_mesh, f"Lamp_Head_{idx:03d}", (x, y, z), collection_name=collection))
        if add_point_lights and (idx % stride == 0):
            ldata = bpy.data.lights.new(f"Lamp_Light_{idx:03d}_Data", type="POINT")
            ldata.energy = 1400.0
            ldata.color = (1.0, 0.80, 0.52)
            ldata.shadow_soft_size = 0.8
            lobj = bpy.data.objects.new(f"Lamp_Light_{idx:03d}", ldata)
            lobj.location = (x, y, z + height - 0.55)
            cb.link_object(lobj, "05_Weather_Light")
    return objs


def build_instanced_trees(
    positions: Sequence[Tuple[float, float, float]],
    style: str = "deciduous",
    autumn: bool = False,
    seed: int = 101,
    collection: str = "04_Props",
) -> List[bpy.types.Object]:
    """
    Create stylized-realistic instanced trees (zero polygon bloat even at 500+ trees).
    style: 'deciduous' | 'pine'
    """
    rng = random.Random(seed)
    # Build shared trunk mesh
    t_bm = bmesh.new()
    bmesh.ops.create_cone(
        t_bm, cap_ends=True, cap_tris=False, segments=7,
        radius1=0.28, radius2=0.14, depth=3.4,
        matrix=Matrix.Translation((0.0, 0.0, 1.7)),
    )
    trunk_mesh = bpy.data.meshes.new(f"ABW_TreeTrunk_{style}_Mesh")
    t_bm.to_mesh(trunk_mesh)
    t_bm.free()
    trunk_mesh.materials.append(pbr_kit.get_material("tree_bark"))

    # Build shared multi-lobe crown mesh
    c_bm = bmesh.new()
    if style == "pine":
        for tier, (z, r, h) in enumerate(((3.4, 2.2, 3.2), (5.4, 1.7, 2.9), (7.2, 1.1, 2.6))):
            bmesh.ops.create_cone(
                c_bm, cap_ends=True, cap_tris=False, segments=8,
                radius1=r, radius2=0.06, depth=h,
                matrix=Matrix.Translation((0.0, 0.0, z)),
            )
    else:
        for dx, dy, dz, r in ((0.0, 0.0, 5.2, 2.3), (1.1, 0.7, 4.6, 1.6), (-1.1, -0.6, 4.7, 1.7), (0.3, -1.0, 5.6, 1.5)):
            bmesh.ops.create_icosphere(
                c_bm, subdivisions=2, radius=r,
                matrix=Matrix.Translation((dx, dy, dz)),
            )
    crown_mesh = bpy.data.meshes.new(f"ABW_TreeCrown_{style}_Mesh")
    c_bm.to_mesh(crown_mesh)
    c_bm.free()
    crown_mesh.materials.append(pbr_kit.get_material("foliage_autumn" if autumn else "foliage_green"))

    objs = []
    for idx, (x, y, z) in enumerate(positions):
        s = rng.uniform(0.78, 1.28)
        rz = rng.uniform(0.0, math.tau)
        objs.append(cb.instance_mesh(trunk_mesh, f"Tree_Trunk_{idx:03d}", (x, y, z), (0.0, 0.0, rz), (s, s, s), collection))
        objs.append(cb.instance_mesh(crown_mesh, f"Tree_Crown_{idx:03d}", (x, y, z), (0.0, 0.0, rz), (s, s, s), collection))
    return objs


def build_horizon_mountains(
    name: str = "Backdrop_MountainRidge",
    radius: float = 460.0,
    max_height: float = 135.0,
    arc_start_deg: float = -25.0,
    arc_end_deg: float = 205.0,
    seed: int = 17,
    collection: str = "01_Site",
) -> bpy.types.Object:
    """
    Build a sculpted distant mountain range arc behind the site so cameras NEVER see an empty void!
    Automatically catches snow on upper slopes when snow presets are enabled.
    """
    rng = random.Random(seed)
    bm = bmesh.new()

    segs_u = 48
    rings_r = [radius - 130.0, radius - 45.0, radius + 35.0, radius + 160.0]
    ring_heights = [0.0, 0.55, 1.0, 0.0]

    # Deterministic multi-frequency peak profile
    peaks = [rng.uniform(0.55, 1.0) for _ in range(segs_u + 1)]
    grid = []
    for ri, (rad, h_mul) in enumerate(zip(rings_r, ring_heights)):
        row = []
        for ui in range(segs_u + 1):
            t = ui / segs_u
            ang = math.radians(arc_start_deg + (arc_end_deg - arc_start_deg) * t)
            wave = (
                0.55
                + 0.25 * math.sin(t * math.pi * 5.0 + 0.6)
                + 0.20 * math.cos(t * math.pi * 11.0)
            )
            edge_taper = math.sin(t * math.pi) ** 0.45
            h = max_height * h_mul * peaks[ui] * wave * edge_taper
            if ri in (0, len(rings_r) - 1):
                h = -4.0
            x = rad * math.cos(ang)
            y = rad * math.sin(ang)
            row.append(bm.verts.new((x, y, h)))
        grid.append(row)

    for ri in range(len(grid) - 1):
        for ui in range(segs_u):
            bm.faces.new((grid[ri][ui], grid[ri][ui + 1], grid[ri + 1][ui + 1], grid[ri + 1][ui]))

    return cb.create_mesh_object(
        name=name,
        bm=bm,
        collection_name=collection,
        material=pbr_kit.get_material("mountain_rock"),
        smooth=False,
    )


def build_urban_skyline_ring(
    inner_radius: float = 220.0,
    outer_radius: float = 380.0,
    count: int = 56,
    min_height: float = 14.0,
    max_height: float = 68.0,
    seed: int = 88,
    collection: str = "01_Site",
) -> bpy.types.Object:
    """Build a single combined low-poly urban context skyline ring around the site."""
    rng = random.Random(seed)
    bm = bmesh.new()
    for _ in range(count):
        ang = rng.uniform(0.0, math.tau)
        dist = rng.uniform(inner_radius, outer_radius)
        bx = dist * math.cos(ang)
        by = dist * math.sin(ang)
        # Keep clear of immediate railway corridor along X if near Y in [25, 115]
        if 20.0 < by < 120.0 and abs(bx) < 260.0:
            by += 140.0
        bw = rng.uniform(16.0, 38.0)
        bd = rng.uniform(14.0, 32.0)
        bh = rng.uniform(min_height, max_height)
        mat = (
            Matrix.Translation((bx, by, bh * 0.5 - 0.5))
            @ Matrix.Rotation(rng.uniform(0.0, math.pi * 0.5), 4, "Z")
            @ Matrix.Diagonal((bw, bd, bh, 1.0))
        )
        bmesh.ops.create_cube(bm, size=1.0, matrix=mat)

    return cb.create_mesh_object(
        name="Backdrop_UrbanSkyline",
        bm=bm,
        collection_name=collection,
        material=pbr_kit.get_material("urban_massing"),
    )


# ---------------------------------------------------------------------------
# 7. Universal Real-World Builders: Commercial Malls, Towers, Lakes, Bridges, Pavilions & OSM
# ---------------------------------------------------------------------------

def build_led_billboard(
    name: str,
    center: Sequence[float],
    width: float = 22.0,
    height: float = 11.0,
    facing: str = "-Y",
    collection: str = "03_Hero",
) -> List[bpy.types.Object]:
    """Build a sleek commercial outdoor glowing LED media screen with dark metal bezel."""
    cx, cy, cz = float(center[0]), float(center[1]), float(center[2])
    rot_z = {"-Y": 0.0, "+Y": math.pi, "+X": math.pi * 0.5, "-X": -math.pi * 0.5}.get(facing, 0.0)
    frame = cb.make_box(
        f"{name}_Bezel",
        center=(cx, cy, cz),
        size=(width + 1.0, 0.65, height + 1.0),
        collection_name=collection,
        material=pbr_kit.get_material("metal_dark_frame"),
        rotation_z=rot_z,
        bevel=0.05,
    )
    nvec = Vector((math.sin(rot_z), -math.cos(rot_z), 0.0))
    screen_pos = Vector((cx, cy, cz)) + nvec * 0.34
    screen = cb.make_box(
        f"{name}_Screen",
        center=(screen_pos.x, screen_pos.y, screen_pos.z),
        size=(width, 0.08, height),
        collection_name=collection,
        material=pbr_kit.get_material("led_screen_glow"),
        rotation_z=rot_z,
    )
    return [frame, screen]


def build_glass_tower(
    name: str,
    center: Sequence[float],
    width: float = 30.0,
    depth: float = 30.0,
    floors: int = 24,
    floor_height: float = 3.9,
    base_z: float = 0.0,
    rotation_z: float = 0.0,
    lit_ratio: float = 0.42,
    seed: int = 23,
    collection: str = "03_Hero",
) -> List[bpy.types.Object]:
    """Build a modern glass office/hotel skyscraper tower with floor spandrels, glowing levels, and lit crown."""
    cx, cy = float(center[0]), float(center[1])
    total_h = floors * floor_height
    rng = random.Random(seed)
    objs = []

    # Recessed glass curtain core
    objs.append(cb.make_box(
        f"{name}_GlassCore",
        center=(cx, cy, base_z + total_h * 0.5),
        size=(width - 0.5, depth - 0.5, total_h),
        collection_name=collection,
        material=pbr_kit.get_material("glass_lowe"),
        rotation_z=rotation_z,
    ))

    # Combined aluminum horizontal spandrel bands + vertical corner fins + warm glowing office bands
    bm_frame = bmesh.new()
    bm_lit = bmesh.new()

    def _box(bm, lx, ly, lz, sx, sy, sz):
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((lx, ly, lz)) @ Matrix.Diagonal((sx, sy, sz, 1.0)))

    for fl in range(floors + 1):
        fz = fl * floor_height
        _box(bm_frame, 0.0, 0.0, fz, width + 0.2, depth + 0.2, 0.42)
        if fl < floors and rng.random() < lit_ratio:
            _box(bm_lit, 0.0, 0.0, fz + floor_height * 0.5, width - 1.4, depth - 1.4, floor_height * 0.62)

    # Vertical facade mullions along all 4 faces
    n_x = max(4, int(width // 4.5))
    for i in range(n_x + 1):
        lx = -width * 0.5 + width * i / n_x
        _box(bm_frame, lx, -depth * 0.5, total_h * 0.5, 0.28, 0.45, total_h)
        _box(bm_frame, lx, depth * 0.5, total_h * 0.5, 0.28, 0.45, total_h)
    n_y = max(4, int(depth // 4.5))
    for j in range(1, n_y):
        ly = -depth * 0.5 + depth * j / n_y
        _box(bm_frame, -width * 0.5, ly, total_h * 0.5, 0.45, 0.28, total_h)
        _box(bm_frame, width * 0.5, ly, total_h * 0.5, 0.45, 0.28, total_h)

    # Illuminated rooftop architectural crown
    _box(bm_frame, 0.0, 0.0, total_h + 2.6, width + 0.6, depth + 0.6, 5.2)
    _box(bm_lit, 0.0, 0.0, total_h + 4.9, width + 0.8, depth + 0.8, 0.55)

    objs.append(cb.create_mesh_object(
        f"{name}_Frame", bm_frame, collection,
        material=pbr_kit.get_material("metal_aluminum"),
        location=(cx, cy, base_z), rotation_euler=(0.0, 0.0, rotation_z),
    ))
    if bm_lit.verts:
        objs.append(cb.create_mesh_object(
            f"{name}_LitOffices", bm_lit, collection,
            material=pbr_kit.get_material("warm_interior_glow"),
            location=(cx, cy, base_z), rotation_euler=(0.0, 0.0, rotation_z),
        ))
    else:
        bm_lit.free()
    return objs


def build_commercial_podium(
    name: str,
    center: Sequence[float],
    width: float = 118.0,
    depth: float = 64.0,
    height: float = 24.0,
    base_z: float = 0.0,
    signage_text: str = "",
    add_led_screen: bool = True,
    add_towers: int = 1,
    collection: str = "03_Hero",
) -> dict:
    """
    Build a modern commercial shopping mall / mixed-use complex (e.g. 秦皇岛茂业天地 / 万象城):
    stepped travertine & aluminum mall podium + glowing storefront glass atrium + cantilevered entrance
    canopy + outdoor LED media screen + glowing brand signage + optional rising glass office towers.
    """
    cx, cy = float(center[0]), float(center[1])
    created = {}

    # Lower retail base (floors 1-3)
    h1 = height * 0.58
    created["podium_lower"] = cb.make_box(
        f"{name}_PodiumLower",
        center=(cx, cy, base_z + h1 * 0.5),
        size=(width, depth, h1),
        collection_name=collection,
        material=pbr_kit.get_material("stone_travertine"),
        bevel=0.12,
    )
    # Upper stepped terrace tier (floors 4-5)
    h2 = height - h1
    created["podium_upper"] = cb.make_box(
        f"{name}_PodiumUpper",
        center=(cx, cy + 2.5, base_z + h1 + h2 * 0.5),
        size=(width * 0.90, depth * 0.88, h2),
        collection_name=collection,
        material=pbr_kit.get_material("metal_aluminum"),
        bevel=0.10,
    )
    # Horizontal luminous architectural fascia strips
    for fl_idx, fz in enumerate((h1 * 0.45, h1, height - 0.5)):
        cb.make_box(
            f"{name}_FasciaStrip_{fl_idx}",
            center=(cx, cy - depth * 0.5 - 0.15, base_z + fz),
            size=(width * (0.98 if fl_idx < 2 else 0.88), 0.35, 0.45),
            collection_name=collection,
            material=pbr_kit.get_material("warm_interior_glow"),
        )

    # Grand recessed glass shopping atrium in center of front facade
    created["atrium"] = build_curtain_wall(
        f"{name}_AtriumCurtain",
        center=(cx, cy - depth * 0.5 - 0.05, base_z + h1 * 0.52),
        width=width * 0.42,
        height=h1 * 0.88,
        bay_x=3.0,
        bay_z=3.6,
        facing="-Y",
        add_warm_interior=True,
        interior_depth=4.0,
        collection=collection,
    )
    # Cantilevered main entrance canopy
    cb.make_box(
        f"{name}_EntranceCanopy",
        center=(cx, cy - depth * 0.5 - 4.2, base_z + 5.8),
        size=(width * 0.38, 8.5, 0.55),
        collection_name=collection,
        material=pbr_kit.get_material("metal_dark_frame"),
        bevel=0.05,
    )
    # Giant outdoor LED screen on the East front wing
    if add_led_screen:
        created["led"] = build_led_billboard(
            f"{name}_LED",
            center=(cx + width * 0.31, cy - depth * 0.5 - 0.45, base_z + height * 0.62),
            width=min(28.0, width * 0.24),
            height=min(13.0, height * 0.48),
            facing="-Y",
            collection=collection,
        )

    if signage_text:
        created["signage"] = build_signage_letters(
            f"{name}_Signage",
            text=signage_text,
            location=(cx, cy - depth * 0.5 - 0.85, base_z + height + 2.4),
            size=4.0,
            extrude=0.32,
            color="white",
            collection=collection,
        )

    # Rising office / hotel glass towers anchored cleanly on top of podium
    created["towers"] = []
    if add_towers >= 1:
        offsets = [(-width * 0.28, 6.0, 26)] if add_towers == 1 else [(-width * 0.28, 6.0, 28), (width * 0.28, 8.0, 22)]
        for ti, (dx, dy, fls) in enumerate(offsets):
            created["towers"].append(build_glass_tower(
                f"{name}_Tower_{ti+1}",
                center=(cx + dx, cy + dy),
                width=28.0,
                depth=26.0,
                floors=fls,
                floor_height=3.8,
                base_z=base_z + height,
                seed=31 + ti * 13,
                collection=collection,
            ))

    return created


def build_scenic_lake(
    name: str = "ScenicLake",
    center: Sequence[float] = (0.0, 20.0, 0.0),
    radius_x: float = 150.0,
    radius_y: float = 105.0,
    include_island: bool = True,
    include_boardwalk: bool = True,
    seed: int = 19,
    collection: str = "01_Site",
) -> dict:
    """
    Build an organic scenic urban lake & waterfront park (e.g. 太原晋阳湖 / 杭州西湖):
    curved natural water basin + stone shoreline rim + lakeside timber boardwalk promenade + optional central island.
    """
    cx, cy, cz = float(center[0]), float(center[1]), float(center[2])
    segs = 48

    def _shore_pt(i: int, r_scale: float = 1.0) -> Tuple[float, float]:
        ang = math.tau * i / segs
        wobble = 1.0 + 0.12 * math.sin(ang * 3.0 + seed) + 0.07 * math.cos(ang * 5.0 - seed * 0.5)
        return (cx + math.cos(ang) * radius_x * wobble * r_scale, cy + math.sin(ang) * radius_y * wobble * r_scale)

    # Water mirror disk (Z = +0.04 above base park ground so it sits cleanly inside stone embankment)
    w_bm = bmesh.new()
    v_center = w_bm.verts.new((cx, cy, cz + 0.04))
    rim_v = [w_bm.verts.new((*_shore_pt(i, 1.0), cz + 0.04)) for i in range(segs)]
    for i in range(segs):
        w_bm.faces.new((v_center, rim_v[i], rim_v[(i + 1) % segs]))
    water_obj = cb.create_mesh_object(
        f"{name}_Water", w_bm, collection, material=pbr_kit.get_material("water_reflect"),
    )

    # Raised granite shoreline embankment ring
    e_bm = bmesh.new()
    in_b, out_b, in_t, out_t = [], [], [], []
    for i in range(segs):
        ix, iy = _shore_pt(i, 0.99)
        ox, oy = _shore_pt(i, 1.06)
        in_b.append(e_bm.verts.new((ix, iy, cz - 0.3)))
        out_b.append(e_bm.verts.new((ox, oy, cz - 0.3)))
        in_t.append(e_bm.verts.new((ix, iy, cz + 0.42)))
        out_t.append(e_bm.verts.new((ox, oy, cz + 0.42)))
    for i in range(segs):
        j = (i + 1) % segs
        e_bm.faces.new((in_t[i], out_t[i], out_t[j], in_t[j]))
        e_bm.faces.new((in_b[i], in_t[i], in_t[j], in_b[j]))
        e_bm.faces.new((out_t[i], out_b[i], out_b[j], out_t[j]))
    embank_obj = cb.create_mesh_object(
        f"{name}_Embankment", e_bm, collection, material=pbr_kit.get_material("stone_travertine"),
    )

    boardwalk_obj = None
    if include_boardwalk:
        # Timber lakeside viewing boardwalk along the South (-Y) front shore
        bw_bm = bmesh.new()
        b_in, b_out = [], []
        for i in range(int(segs * 0.58), int(segs * 0.92)):
            idx = i % segs
            ix, iy = _shore_pt(idx, 0.94)
            ox, oy = _shore_pt(idx, 1.01)
            b_in.append((ix, iy))
            b_out.append((ox, oy))
        for k in range(len(b_in) - 1):
            p0, p1, p2, p3 = b_in[k], b_out[k], b_out[k + 1], b_in[k + 1]
            v_top = [bw_bm.verts.new((p[0], p[1], cz + 0.58)) for p in (p0, p1, p2, p3)]
            v_bot = [bw_bm.verts.new((p[0], p[1], cz + 0.22)) for p in (p0, p1, p2, p3)]
            bw_bm.faces.new(v_top)
            bw_bm.faces.new(v_bot[::-1])
            for m in range(4):
                mn = (m + 1) % 4
                bw_bm.faces.new((v_bot[m], v_bot[mn], v_top[mn], v_top[m]))
        boardwalk_obj = cb.create_mesh_object(
            f"{name}_Boardwalk", bw_bm, collection, material=pbr_kit.get_material("boardwalk_wood"),
        )

    island_center = (cx, cy + radius_y * 0.08, cz + 1.1)
    island_obj = None
    if include_island:
        i_bm = bmesh.new()
        irx, iry = radius_x * 0.22, radius_y * 0.22
        isegs = 24
        top_c = i_bm.verts.new((island_center[0], island_center[1], cz + 1.35))
        ring_t = []
        ring_b = []
        for i in range(isegs):
            ang = math.tau * i / isegs
            r_w = 1.0 + 0.1 * math.sin(ang * 3.0)
            px = island_center[0] + math.cos(ang) * irx * r_w
            py = island_center[1] + math.sin(ang) * iry * r_w
            ring_t.append(i_bm.verts.new((px, py, cz + 1.15)))
            ring_b.append(i_bm.verts.new((px * 1.06 - island_center[0] * 0.06, py * 1.06 - island_center[1] * 0.06, cz - 0.3)))
        for i in range(isegs):
            j = (i + 1) % isegs
            i_bm.faces.new((top_c, ring_t[i], ring_t[j]))
            i_bm.faces.new((ring_b[i], ring_b[j], ring_t[j], ring_t[i]))
        island_obj = cb.create_mesh_object(
            f"{name}_Island", i_bm, collection, material=pbr_kit.get_material("grass_turf"),
        )

    return {
        "water": water_obj,
        "embankment": embank_obj,
        "boardwalk": boardwalk_obj,
        "island": island_obj,
        "island_center": island_center,
        "south_shore_y": cy - radius_y,
    }


def build_arch_bridge(
    name: str = "Scenic_ArchBridge",
    start: Sequence[float] = (0.0, -82.0, 0.4),
    end: Sequence[float] = (0.0, 0.0, 1.1),
    width: float = 7.5,
    arch_height: float = 6.5,
    segments: int = 20,
    collection: str = "03_Hero",
) -> List[bpy.types.Object]:
    """Build a graceful parabolic pedestrian/scenic arch bridge with stone deck, steel ribs, and glowing rail strip."""
    p0 = Vector(start)
    p1 = Vector(end)
    span_vec = p1 - p0
    length = span_vec.length
    if length < 2.0:
        return []
    dir_xy = Vector((span_vec.x, span_vec.y, 0.0)).normalized()
    right_xy = Vector((-dir_xy.y, dir_xy.x, 0.0))

    bm_deck = bmesh.new()
    bm_rail = bmesh.new()
    bm_glow = bmesh.new()

    deck_thick = 0.75
    prev_ring = None
    for i in range(segments + 1):
        t = i / segments
        arch_z = 4.0 * arch_height * t * (1.0 - t)
        pos = p0.lerp(p1, t) + Vector((0.0, 0.0, arch_z))
        hw = width * 0.5
        v_bl = bm_deck.verts.new(pos - right_xy * hw - Vector((0, 0, deck_thick)))
        v_br = bm_deck.verts.new(pos + right_xy * hw - Vector((0, 0, deck_thick)))
        v_tr = bm_deck.verts.new(pos + right_xy * hw)
        v_tl = bm_deck.verts.new(pos - right_xy * hw)
        ring = (v_bl, v_br, v_tr, v_tl)
        if prev_ring is not None:
            for k in range(4):
                kn = (k + 1) % 4
                bm_deck.faces.new((prev_ring[k], prev_ring[kn], ring[kn], ring[k]))
        prev_ring = ring

        # Side railings + warm glowing architectural edge light
        if i < segments:
            t_next = (i + 1) / segments
            pos_n = p0.lerp(p1, t_next) + Vector((0.0, 0.0, 4.0 * arch_height * t_next * (1.0 - t_next)))
            seg_mid = (pos + pos_n) * 0.5
            seg_len = (pos_n - pos).length + 0.1
            ang_z = math.atan2(dir_xy.y, dir_xy.x)
            for side in (-1.0, 1.0):
                rpos = seg_mid + right_xy * (side * (hw - 0.18)) + Vector((0.0, 0.0, 0.65))
                mat_r = Matrix.Translation(rpos) @ Matrix.Rotation(ang_z, 4, "Z") @ Matrix.Diagonal((seg_len, 0.22, 1.15, 1.0))
                bmesh.ops.create_cube(bm_rail, size=1.0, matrix=mat_r)
                gpos = seg_mid + right_xy * (side * (hw + 0.06)) - Vector((0.0, 0.0, 0.22))
                mat_g = Matrix.Translation(gpos) @ Matrix.Rotation(ang_z, 4, "Z") @ Matrix.Diagonal((seg_len, 0.12, 0.18, 1.0))
                bmesh.ops.create_cube(bm_glow, size=1.0, matrix=mat_g)

    objs = [
        cb.create_mesh_object(f"{name}_Deck", bm_deck, collection, material=pbr_kit.get_material("stone_travertine")),
        cb.create_mesh_object(f"{name}_Railings", bm_rail, collection, material=pbr_kit.get_material("metal_dark_frame")),
        cb.create_mesh_object(f"{name}_EdgeGlow", bm_glow, collection, material=pbr_kit.get_material("warm_interior_glow")),
    ]
    return objs


def build_chinese_pavilion(
    name: str = "Scenic_Pavilion",
    center: Sequence[float] = (0.0, 20.0, 1.1),
    radius: float = 11.0,
    tiers: int = 2,
    collection: str = "03_Hero",
) -> List[bpy.types.Object]:
    """
    Build a traditional multi-tier Chinese octagonal lakeside pavilion/pagoda:
    carved stone terrace + vermilion lacquered colonnade + sweeping upturned tile eaves + warm interior lantern.
    """
    cx, cy, cz = float(center[0]), float(center[1]), float(center[2])
    objs = []

    # Octagonal stone terrace base (extends cleanly down by 1.2m so it sits firmly on island slopes)
    p_bm = bmesh.new()
    bmesh.ops.create_cone(
        p_bm, cap_ends=True, cap_tris=False, segments=8,
        radius1=radius * 1.15, radius2=radius * 1.05, depth=2.0,
        matrix=Matrix.Translation((cx, cy, cz + 0.2)),
    )
    objs.append(cb.create_mesh_object(f"{name}_Base", p_bm, collection, material=pbr_kit.get_material("stone_travertine")))

    cur_z = cz + 1.2
    cur_r = radius * 0.85
    for tier in range(tiers):
        col_h = 5.4 if tier == 0 else 4.2
        # 8 vermilion columns
        c_bm = bmesh.new()
        for k in range(8):
            ang = math.tau * k / 8.0 + math.pi / 8.0
            px, py = cx + math.cos(ang) * cur_r * 0.82, cy + math.sin(ang) * cur_r * 0.82
            bmesh.ops.create_cone(
                c_bm, cap_ends=True, cap_tris=False, segments=10,
                radius1=0.34, radius2=0.30, depth=col_h,
                matrix=Matrix.Translation((px, py, cur_z + col_h * 0.5)),
            )
        objs.append(cb.create_mesh_object(f"{name}_Cols_T{tier+1}", c_bm, collection, material=pbr_kit.get_material("vermilion_lacquer")))

        # Warm glowing inner core / lantern glow
        l_bm = bmesh.new()
        bmesh.ops.create_cone(
            l_bm, cap_ends=True, cap_tris=False, segments=8,
            radius1=cur_r * 0.52, radius2=cur_r * 0.52, depth=col_h * 0.78,
            matrix=Matrix.Translation((cx, cy, cur_z + col_h * 0.48)),
        )
        objs.append(cb.create_mesh_object(f"{name}_Glow_T{tier+1}", l_bm, collection, material=pbr_kit.get_material("warm_interior_glow")))

        # Sweeping upturned octagonal roof tier
        r_bm = bmesh.new()
        eave_z = cur_z + col_h
        peak_h = 3.8 if tier < tiers - 1 else 5.2
        bmesh.ops.create_cone(
            r_bm, cap_ends=True, cap_tris=False, segments=8,
            radius1=cur_r * 1.38, radius2=cur_r * (0.65 if tier < tiers - 1 else 0.08), depth=peak_h,
            matrix=Matrix.Translation((cx, cy, eave_z + peak_h * 0.5)),
        )
        objs.append(cb.create_mesh_object(f"{name}_Roof_T{tier+1}", r_bm, collection, material=pbr_kit.get_material("roof_tile_dark")))

        cur_z = eave_z + peak_h * 0.72
        cur_r *= 0.72

    # Golden spire finial
    objs.append(cb.make_box(
        f"{name}_Finial",
        center=(cx, cy, cur_z + 1.8),
        size=(0.55, 0.55, 2.8),
        collection_name=collection,
        material=pbr_kit.get_material("train_gold_stripe"),
    ))
    return objs


def build_from_osm_json(
    osm_json_path: str,
    exclude_hero_radius: float = 0.0,
    max_buildings: int = 160,
    collection: str = "01_Site",
) -> dict:
    """
    Universal Earth Builder: reads `osm_local.json` generated by `scripts/fetch_osm.py`
    for ANY real-world (lat, lon) on Earth and extrudes real roads, water bodies, and
    surrounding building polygons cleanly into Blender.
    Set `exclude_hero_radius > 0` to leave space at (0,0) for your bespoke Hero landmark!
    """
    import json
    with open(osm_json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    # Combine OSM buildings into one ultra-fast BMesh
    b_bm = bmesh.new()
    built_count = 0
    for b in data.get("buildings", [])[:max_buildings]:
        bcx, bcy = b["center"]
        if exclude_hero_radius > 0.0 and math.hypot(bcx, bcy) < exclude_hero_radius:
            continue
        poly = b.get("polygon", [])
        if len(poly) < 3:
            continue
        if poly[0] == poly[-1]:
            poly = poly[:-1]
        if len(poly) < 3:
            continue
        h = max(4.0, float(b.get("est_height_m", 12.0)))
        try:
            bot_v = [b_bm.verts.new((p[0], p[1], -0.2)) for p in poly]
            top_v = [b_bm.verts.new((p[0], p[1], h)) for p in poly]
            b_bm.faces.new(top_v)
            for i in range(len(poly)):
                j = (i + 1) % len(poly)
                b_bm.faces.new((bot_v[i], bot_v[j], top_v[j], top_v[i]))
            built_count += 1
        except Exception:
            continue

    bldg_obj = None
    if b_bm.verts:
        bldg_obj = cb.create_mesh_object(
            "OSM_Context_Buildings", b_bm, collection, material=pbr_kit.get_material("urban_massing"),
        )
    else:
        b_bm.free()

    # Combine OSM roads into flat asphalt ribbons at Z = 0.02
    r_bm = bmesh.new()
    road_count = 0
    for r in data.get("roads", [])[:220]:
        pts = r.get("points", [])
        w = 10.0 if r.get("type") in ("primary", "secondary", "trunk") else 6.0
        for i in range(len(pts) - 1):
            p0 = Vector((pts[i][0], pts[i][1], 0.02))
            p1 = Vector((pts[i + 1][0], pts[i + 1][1], 0.02))
            seg = p1 - p0
            if seg.length < 0.5:
                continue
            perp = Vector((-seg.y, seg.x, 0.0)).normalized() * (w * 0.5)
            v0 = r_bm.verts.new(p0 - perp)
            v1 = r_bm.verts.new(p0 + perp)
            v2 = r_bm.verts.new(p1 + perp)
            v3 = r_bm.verts.new(p1 - perp)
            try:
                r_bm.faces.new((v0, v1, v2, v3))
            except Exception:
                pass
        road_count += 1

    road_obj = None
    if r_bm.verts:
        road_obj = cb.create_mesh_object(
            "OSM_Roads", r_bm, collection, material=pbr_kit.get_material("asphalt_road"),
        )
    else:
        r_bm.free()

    # Water polygons
    w_bm = bmesh.new()
    water_count = 0
    for w in data.get("waters", [])[:30]:
        poly = w.get("polygon", [])
        if len(poly) >= 3 and poly[0] == poly[-1]:
            poly = poly[:-1]
        if len(poly) < 3:
            continue
        try:
            vs = [w_bm.verts.new((p[0], p[1], 0.05)) for p in poly]
            w_bm.faces.new(vs)
            water_count += 1
        except Exception:
            continue

    water_obj = None
    if w_bm.verts:
        water_obj = cb.create_mesh_object(
            "OSM_Waters", w_bm, collection, material=pbr_kit.get_material("water_reflect"),
        )
    else:
        w_bm.free()

    return {"buildings": built_count, "roads": road_count, "waters": water_count, "objs": (bldg_obj, road_obj, water_obj)}


# =============================================================================
# District & Supporting Infrastructure Builders (v1.4 — Holistic Context Rule)
# Ensures landmarks (HSR stations, towers, malls, parks) ALWAYS ship with real
# surrounding viaducts, municipal roads, rivers, bridges, parks, and traffic!
# =============================================================================


def _resample_polyline_3d(points: Sequence[Tuple[float, float, float]], step: float = 4.0) -> List[Vector]:
    """Subdivide a 3D polyline into evenly spaced Vectors for smooth viaducts/roads."""
    pts = [Vector((float(p[0]), float(p[1]), float(p[2]))) for p in points]
    if len(pts) < 2:
        return pts
    out = [pts[0]]
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        seg = b - a
        dist = seg.length
        if dist < 1e-4:
            continue
        n = max(1, int(math.ceil(dist / max(0.5, step))))
        for k in range(1, n + 1):
            out.append(a.lerp(b, k / float(n)))
    return out


def _polyline_tangents(pts: Sequence[Vector]) -> List[Vector]:
    n = len(pts)
    tangs = []
    for i in range(n):
        if i == 0:
            t = pts[1] - pts[0]
        elif i == n - 1:
            t = pts[-1] - pts[-2]
        else:
            t = pts[i + 1] - pts[i - 1]
        t_xy = Vector((t.x, t.y, 0.0))
        if t_xy.length < 1e-5:
            t_xy = Vector((1.0, 0.0, 0.0))
        tangs.append(t_xy.normalized())
    return tangs


def _create_car_prototype(name: str, is_bus: bool, mat_body: bpy.types.Material) -> bpy.types.Mesh:
    """Create a clean low-poly stylized vehicle mesh resting at Z = 0."""
    bm = bmesh.new()
    if is_bus:
        L, W, H = 11.2, 2.50, 3.10
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0, 0, H * 0.5 + 0.35)) @ Matrix.Diagonal((L, W, H, 1.0)))
        for wx in (-3.6, 3.6):
            for wy in (-W * 0.46, W * 0.46):
                bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((wx, wy, 0.42)) @ Matrix.Diagonal((0.88, 0.28, 0.84, 1.0)))
    else:
        L, W, H_low, H_cab = 4.50, 1.84, 0.82, 0.62
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0, 0, 0.30 + H_low * 0.5)) @ Matrix.Diagonal((L, W, H_low, 1.0)))
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((-0.18, 0, 0.30 + H_low + H_cab * 0.5)) @ Matrix.Diagonal((L * 0.52, W * 0.84, H_cab, 1.0)))
        for wx in (-1.35, 1.35):
            for wy in (-W * 0.47, W * 0.47):
                bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((wx, wy, 0.32)) @ Matrix.Diagonal((0.64, 0.22, 0.64, 1.0)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(mat_body)
    return mesh


def build_traffic_vehicles(
    centerline_pts: Sequence[Tuple[float, float, float]],
    lane_offsets: Sequence[float] = (-2.6, 2.6),
    spacing: float = 28.0,
    bus_ratio: float = 0.15,
    name_prefix: str = "Traffic",
    collection: str = "04_Props",
) -> List[bpy.types.Object]:
    """
    Populate instanced sedans & buses cleanly aligned to any 3D road or viaduct centerline.
    Wheels sit directly on surface Z with zero floating or clipping.
    """
    pts = _resample_polyline_3d(centerline_pts, step=4.0)
    if len(pts) < 2:
        return []
    tangs = _polyline_tangents(pts)

    # Palette of tasteful realistic vehicle paint materials
    palette = [
        ("ABW_Car_White", (0.82, 0.83, 0.85)),
        ("ABW_Car_Silver", (0.52, 0.55, 0.58)),
        ("ABW_Car_DarkBlue", (0.10, 0.17, 0.30)),
        ("ABW_Car_Graphite", (0.16, 0.17, 0.19)),
        ("ABW_Car_Crimson", (0.56, 0.10, 0.10)),
        ("ABW_Car_TaxiGold", (0.76, 0.52, 0.08)),
    ]
    car_meshes = []
    for mname, col_rgb in palette:
        mat = bpy.data.materials.get(mname)
        if mat is None:
            mat = bpy.data.materials.new(mname)
            nt = cb.ensure_node_tree(mat)
            bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if bsdf:
                cb.set_bsdf(
                    bsdf,
                    **{
                        "Base Color": (col_rgb[0], col_rgb[1], col_rgb[2], 1.0),
                        "Metallic": 0.35,
                        "Roughness": 0.24,
                    },
                )
        mesh_name = f"{mname}_Mesh"
        mesh = bpy.data.meshes.get(mesh_name) or _create_car_prototype(mesh_name, False, mat)
        car_meshes.append(mesh)

    bus_mat = pbr_kit.get_material("train_white")
    bus_mesh = bpy.data.meshes.get("ABW_CityBus_Mesh") or _create_car_prototype("ABW_CityBus_Mesh", True, bus_mat)

    rng = random.Random(hash(name_prefix) & 0xFFFFFFFF)
    objs = []
    accum = 0.0
    next_dist = spacing * 0.45
    idx = 0
    for i in range(len(pts) - 1):
        seg = pts[i + 1] - pts[i]
        seg_len = seg.length
        if seg_len < 1e-4:
            continue
        while accum + seg_len >= next_dist:
            t = (next_dist - accum) / seg_len
            pos = pts[i].lerp(pts[i + 1], t)
            tang = tangs[i]
            perp = Vector((-tang.y, tang.x, 0.0))
            yaw = math.atan2(tang.y, tang.x)
            # Slope pitch along viaduct ramps
            horiz = math.hypot(seg.x, seg.y)
            pitch = -math.atan2(seg.z, max(0.01, horiz))

            for lane_i, off in enumerate(lane_offsets):
                if rng.random() > 0.78:
                    continue
                is_bus = rng.random() < bus_ratio
                mesh = bus_mesh if is_bus else rng.choice(car_meshes)
                # Opposite lanes face opposite heading when negative/positive pair is used
                dir_sign = 1.0 if off >= 0 else -1.0
                c_pos = pos + perp * off
                c_yaw = yaw if dir_sign > 0 else yaw + math.pi
                c_pitch = pitch if dir_sign > 0 else -pitch
                obj = cb.instance_mesh(
                    mesh,
                    f"{name_prefix}_Veh_{idx:03d}",
                    location=(c_pos.x, c_pos.y, c_pos.z + 0.02),
                    rotation_euler=(0.0, c_pitch, c_yaw),
                    collection_name=collection,
                )
                objs.append(obj)
                idx += 1
            next_dist += spacing * rng.uniform(0.75, 1.35)
        accum += seg_len
    return objs


def build_elevated_viaduct(
    waypoints: Optional[Sequence[Tuple[float, float, float]]] = None,
    deck_width: float = 14.0,
    deck_thickness: float = 1.35,
    guardrail_height: float = 1.05,
    pier_spacing: float = 28.0,
    add_traffic: bool = True,
    name: str = "Dropoff_Viaduct",
    collection: str = "01_Site",
) -> List[bpy.types.Object]:
    """
    Build a continuous multi-lane elevated viaduct bridge & approach ramps (e.g. HSR station
    2nd-floor drop-off viaduct connecting municipal avenues to the station entrance).
    If `waypoints` is omitted, auto-builds a classic U-shaped station drop-off viaduct from
    +X approach ramp (Z=0) -> front drop-off deck (Y=-18, Z=7.0) -> -X exit ramp (Z=0).
    """
    if waypoints is None:
        # Classic U-shaped HSR station drop-off viaduct (East approach -> 2F drop-off -> West exit)
        waypoints = [
            (180.0, -160.0, 0.05),
            (180.0, -90.0, 3.2),
            (172.0, -40.0, 6.2),
            (145.0, -20.0, 7.0),
            (0.0, -18.0, 7.0),
            (-145.0, -20.0, 7.0),
            (-172.0, -40.0, 6.2),
            (-180.0, -90.0, 3.2),
            (-180.0, -160.0, 0.05),
        ]

    # Smooth Catmull-Rom interpolation across control points for graceful highway curves
    ctrl = [Vector((float(p[0]), float(p[1]), float(p[2]))) for p in waypoints]
    smooth_pts: List[Vector] = []
    n_ctrl = len(ctrl)
    sub = 8
    for i in range(n_ctrl - 1):
        p0 = ctrl[max(0, i - 1)]
        p1 = ctrl[i]
        p2 = ctrl[i + 1]
        p3 = ctrl[min(n_ctrl - 1, i + 2)]
        for k in range(sub):
            t = k / float(sub)
            t2, t3 = t * t, t * t * t
            pt = 0.5 * (
                (2.0 * p1)
                + (-p0 + p2) * t
                + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * t2
                + (-p0 + 3.0 * p1 - 3.0 * p2 + p3) * t3
            )
            pt.z = max(0.05, pt.z)
            smooth_pts.append(pt)
    smooth_pts.append(ctrl[-1])

    tangs = _polyline_tangents(smooth_pts)
    hw = deck_width * 0.5
    objs: List[bpy.types.Object] = []

    # 1. Asphalt Road Surface + Concrete Box Girder Underside
    deck_bm = bmesh.new()
    girder_bm = bmesh.new()
    rail_bm = bmesh.new()
    mark_bm = bmesh.new()

    ring_top = []
    ring_girder = []
    for p, t in zip(smooth_pts, tangs):
        perp = Vector((-t.y, t.x, 0.0))
        l_top = deck_bm.verts.new(p - perp * hw)
        r_top = deck_bm.verts.new(p + perp * hw)
        ring_top.append((l_top, r_top))

        g_hw = hw * 0.96
        g_bot_hw = hw * 0.72
        z_bot = max(-0.2, p.z - deck_thickness)
        gl_t = girder_bm.verts.new(p - perp * g_hw - Vector((0, 0, 0.04)))
        gr_t = girder_bm.verts.new(p + perp * g_hw - Vector((0, 0, 0.04)))
        gr_b = girder_bm.verts.new(Vector((p.x, p.y, z_bot)) + perp * g_bot_hw)
        gl_b = girder_bm.verts.new(Vector((p.x, p.y, z_bot)) - perp * g_bot_hw)
        ring_girder.append((gl_t, gr_t, gr_b, gl_b))

    for i in range(len(smooth_pts) - 1):
        a0, a1 = ring_top[i]
        b0, b1 = ring_top[i + 1]
        deck_bm.faces.new((a0, a1, b1, b0))

        g0 = ring_girder[i]
        g1 = ring_girder[i + 1]
        for k in range(4):
            kn = (k + 1) % 4
            girder_bm.faces.new((g0[k], g0[kn], g1[kn], g1[k]))

        # Concrete side guardrails on both edges
        p0, p1 = smooth_pts[i], smooth_pts[i + 1]
        t0, t1 = tangs[i], tangs[i + 1]
        perp0 = Vector((-t0.y, t0.x, 0.0))
        perp1 = Vector((-t1.y, t1.x, 0.0))
        for side in (-1.0, 1.0):
            in_off = side * (hw - 0.32)
            out_off = side * (hw + 0.04)
            z_off = Vector((0, 0, guardrail_height))
            v0 = rail_bm.verts.new(p0 + perp0 * in_off)
            v1 = rail_bm.verts.new(p0 + perp0 * out_off)
            v2 = rail_bm.verts.new(p0 + perp0 * out_off + z_off)
            v3 = rail_bm.verts.new(p0 + perp0 * in_off + z_off)
            w0 = rail_bm.verts.new(p1 + perp1 * in_off)
            w1 = rail_bm.verts.new(p1 + perp1 * out_off)
            w2 = rail_bm.verts.new(p1 + perp1 * out_off + z_off)
            w3 = rail_bm.verts.new(p1 + perp1 * in_off + z_off)
            rail_bm.faces.new((v3, v2, w2, w3))
            rail_bm.faces.new((v2, v1, w1, w2))
            rail_bm.faces.new((v0, v3, w3, w0))

        # Dashed white lane lines (every other segment)
        if i % 2 == 0:
            for lane_off in (-hw * 0.34, 0.0, hw * 0.34):
                m_w = 0.14
                q0 = p0 + perp0 * lane_off + Vector((0, 0, 0.03))
                q1 = p1 + perp1 * lane_off + Vector((0, 0, 0.03))
                mv0 = mark_bm.verts.new(q0 - perp0 * m_w)
                mv1 = mark_bm.verts.new(q0 + perp0 * m_w)
                mv2 = mark_bm.verts.new(q1 + perp1 * m_w)
                mv3 = mark_bm.verts.new(q1 - perp1 * m_w)
                mark_bm.faces.new((mv0, mv1, mv2, mv3))

    objs.append(cb.create_mesh_object(f"{name}_Deck_Asphalt", deck_bm, collection, material=pbr_kit.get_material("asphalt_road")))
    objs.append(cb.create_mesh_object(f"{name}_BoxGirder", girder_bm, collection, material=pbr_kit.get_material("concrete_arch")))
    objs.append(cb.create_mesh_object(f"{name}_Guardrails", rail_bm, collection, material=pbr_kit.get_material("concrete_arch")))
    objs.append(cb.create_mesh_object(f"{name}_LaneMarks", mark_bm, collection, material=pbr_kit.get_material("road_marking_white")))

    # 2. Grounded Concrete Piers along elevated portions (Z >= 2.0 m)
    pier_bm = bmesh.new()
    accum = 0.0
    next_pier = pier_spacing * 0.5
    for i in range(len(smooth_pts) - 1):
        a, b = smooth_pts[i], smooth_pts[i + 1]
        d = (b - a).length
        if accum + d >= next_pier:
            p = a.lerp(b, (next_pier - accum) / max(0.01, d))
            if p.z >= 2.0:
                t = tangs[i]
                yaw = math.atan2(t.y, t.x)
                pier_h = p.z - deck_thickness * 0.8 + 0.35
                # Twin-column or broad hammerhead pier reaching Z = -0.35 m
                mat_rot = Matrix.Translation((p.x, p.y, pier_h * 0.5 - 0.35)) @ Matrix.Rotation(yaw, 4, "Z")
                bmesh.ops.create_cube(pier_bm, size=1.0, matrix=mat_rot @ Matrix.Diagonal((1.8, deck_width * 0.56, pier_h, 1.0)))
                # Pier cap beam
                cap_z = p.z - deck_thickness * 0.75
                cap_mat = Matrix.Translation((p.x, p.y, cap_z)) @ Matrix.Rotation(yaw, 4, "Z")
                bmesh.ops.create_cube(pier_bm, size=1.0, matrix=cap_mat @ Matrix.Diagonal((2.4, deck_width * 0.82, 0.9, 1.0)))
            next_pier += pier_spacing
        accum += d

    if pier_bm.verts:
        objs.append(cb.create_mesh_object(f"{name}_Piers", pier_bm, collection, material=pbr_kit.get_material("concrete_arch")))
    else:
        pier_bm.free()

    if add_traffic:
        objs.extend(build_traffic_vehicles(
            [(p.x, p.y, p.z) for p in smooth_pts],
            lane_offsets=(-hw * 0.45, hw * 0.15),
            spacing=30.0,
            bus_ratio=0.10,
            name_prefix=f"{name}_Traffic",
            collection="04_Props",
        ))
    return objs


def build_urban_road_corridor(
    points_2d: Sequence[Tuple[float, float]],
    road_width: float = 22.0,
    sidewalk_width: float = 4.0,
    has_median: bool = True,
    crosswalk_ratios: Sequence[float] = (0.25, 0.75),
    add_lamps: bool = True,
    add_traffic: bool = True,
    name: str = "Urban_Avenue",
    collection: str = "01_Site",
) -> List[bpy.types.Object]:
    """
    Build a realistic multi-lane municipal avenue (asphalt roadbed, raised sidewalks,
    yellow center line or green median strip, dashed lane markings, zebra crosswalks,
    streetlamps, and instanced vehicles).
    """
    pts = _resample_polyline_3d([(p[0], p[1], 0.03) for p in points_2d], step=6.0)
    if len(pts) < 2:
        return []
    tangs = _polyline_tangents(pts)
    hw = road_width * 0.5
    objs: List[bpy.types.Object] = []

    road_bm = bmesh.new()
    walk_bm = bmesh.new()
    yel_bm = bmesh.new()
    wht_bm = bmesh.new()
    med_bm = bmesh.new()

    for i in range(len(pts) - 1):
        p0, p1 = pts[i], pts[i + 1]
        t0, t1 = tangs[i], tangs[i + 1]
        perp0 = Vector((-t0.y, t0.x, 0.0))
        perp1 = Vector((-t1.y, t1.x, 0.0))

        # Asphalt roadbed
        v0 = road_bm.verts.new(p0 - perp0 * hw)
        v1 = road_bm.verts.new(p0 + perp0 * hw)
        v2 = road_bm.verts.new(p1 + perp1 * hw)
        v3 = road_bm.verts.new(p1 - perp1 * hw)
        road_bm.faces.new((v0, v1, v2, v3))

        # Raised sidewalks on both sides
        for side in (-1.0, 1.0):
            in_e = side * hw
            out_e = side * (hw + sidewalk_width)
            z_sw = Vector((0, 0, 0.16))
            sw0 = walk_bm.verts.new(p0 + perp0 * in_e + z_sw)
            sw1 = walk_bm.verts.new(p0 + perp0 * out_e + z_sw)
            sw2 = walk_bm.verts.new(p1 + perp1 * out_e + z_sw)
            sw3 = walk_bm.verts.new(p1 + perp1 * in_e + z_sw)
            walk_bm.faces.new((sw0, sw1, sw2, sw3) if side > 0 else (sw1, sw0, sw3, sw2))

        # Center divider (landscaped median or double yellow line)
        if has_median and road_width >= 16.0:
            mw = 1.2
            mz = Vector((0, 0, 0.18))
            m0 = med_bm.verts.new(p0 - perp0 * mw + mz)
            m1 = med_bm.verts.new(p0 + perp0 * mw + mz)
            m2 = med_bm.verts.new(p1 + perp1 * mw + mz)
            m3 = med_bm.verts.new(p1 - perp1 * mw + mz)
            med_bm.faces.new((m0, m1, m2, m3))
        else:
            for yoff in (-0.18, 0.18):
                yw = 0.09
                q0 = p0 + perp0 * yoff + Vector((0, 0, 0.02))
                q1 = p1 + perp1 * yoff + Vector((0, 0, 0.02))
                y0 = yel_bm.verts.new(q0 - perp0 * yw)
                y1 = yel_bm.verts.new(q0 + perp0 * yw)
                y2 = yel_bm.verts.new(q1 + perp1 * yw)
                y3 = yel_bm.verts.new(q1 - perp1 * yw)
                yel_bm.faces.new((y0, y1, y2, y3))

        # Dashed white lane lines
        if i % 2 == 0:
            lane_offs = (-hw * 0.55, hw * 0.55) if road_width < 20.0 else (-hw * 0.68, -hw * 0.34, hw * 0.34, hw * 0.68)
            for loff in lane_offs:
                mw = 0.12
                q0 = p0 + perp0 * loff + Vector((0, 0, 0.02))
                q1 = p1 + perp1 * loff + Vector((0, 0, 0.02))
                w0 = wht_bm.verts.new(q0 - perp0 * mw)
                w1 = wht_bm.verts.new(q0 + perp0 * mw)
                w2 = wht_bm.verts.new(q1 + perp1 * mw)
                w3 = wht_bm.verts.new(q1 - perp1 * mw)
                wht_bm.faces.new((w0, w1, w2, w3))

    # Zebra crosswalk stripes at requested fractional ratios
    for ratio in crosswalk_ratios:
        idx = max(1, min(len(pts) - 2, int(ratio * (len(pts) - 1))))
        cp = pts[idx] + Vector((0, 0, 0.025))
        t = tangs[idx]
        perp = Vector((-t.y, t.x, 0.0))
        stripes = max(4, int(road_width / 1.4))
        for s in range(stripes):
            off = -hw + 1.1 + s * ((road_width - 2.2) / max(1, stripes - 1))
            sc = cp + perp * off
            sw = 0.30
            sl = 2.2
            c0 = wht_bm.verts.new(sc - t * sl - perp * sw)
            c1 = wht_bm.verts.new(sc - t * sl + perp * sw)
            c2 = wht_bm.verts.new(sc + t * sl + perp * sw)
            c3 = wht_bm.verts.new(sc + t * sl - perp * sw)
            wht_bm.faces.new((c0, c1, c2, c3))

    objs.append(cb.create_mesh_object(f"{name}_Asphalt", road_bm, collection, material=pbr_kit.get_material("asphalt_road")))
    objs.append(cb.create_mesh_object(f"{name}_Sidewalks", walk_bm, collection, material=pbr_kit.get_material("plaza_granite")))
    objs.append(cb.create_mesh_object(f"{name}_WhiteMarks", wht_bm, collection, material=pbr_kit.get_material("road_marking_white")))
    if yel_bm.verts:
        objs.append(cb.create_mesh_object(f"{name}_YellowMarks", yel_bm, collection, material=pbr_kit.get_material("road_marking_yellow")))
    else:
        yel_bm.free()
    if med_bm.verts:
        objs.append(cb.create_mesh_object(f"{name}_Median", med_bm, collection, material=pbr_kit.get_material("grass_turf")))
    else:
        med_bm.free()

    # Optional streetlamps along sidewalks
    if add_lamps:
        lamp_pts = []
        accum = 0.0
        next_l = 18.0
        for i in range(len(pts) - 1):
            a, b = pts[i], pts[i + 1]
            d = (b - a).length
            if accum + d >= next_l:
                p = a.lerp(b, (next_l - accum) / max(0.01, d))
                perp = Vector((-tangs[i].y, tangs[i].x, 0.0))
                for side in (-1.0, 1.0):
                    lp = p + perp * (side * (hw + 1.2))
                    lamp_pts.append((lp.x, lp.y, 0.16))
                next_l += 34.0
            accum += d
        if lamp_pts:
            objs.extend(build_streetlamps(lamp_pts, height=8.2, collection="04_Props"))

    if add_traffic:
        objs.extend(build_traffic_vehicles(
            [(p.x, p.y, p.z) for p in pts],
            lane_offsets=(-hw * 0.52, hw * 0.52),
            spacing=38.0,
            bus_ratio=0.18,
            name_prefix=f"{name}_Traffic",
            collection="04_Props",
        ))
    return objs


def build_river_corridor(
    river_y: float = 160.0,
    river_width: float = 180.0,
    river_length: float = 1400.0,
    curve_amplitude: float = 22.0,
    promenade_width: float = 16.0,
    park_belt_width: float = 48.0,
    water_z: float = 0.05,
    bank_z: float = 1.45,
    add_park_trees: bool = True,
    name: str = "Urban_River",
    collection: str = "01_Site",
) -> List[bpy.types.Object]:
    """
    Build a grand urban river flowing alongside a landmark (e.g. Pearl River beneath
    Canton Tower, Huangpu River beside Oriental Pearl, or any waterfront CBD):
    reflective river surface (sits cleanly above base ground Z=-0.08) + stepped stone
    embankments on both banks + riverside pedestrian promenades + waterfront park
    lawns & instanced riverside trees.
    """
    objs: List[bpy.types.Object] = []
    segs = 48
    half_len = river_length * 0.5
    half_w = river_width * 0.5

    xs = [(-half_len + river_length * (i / float(segs))) for i in range(segs + 1)]
    ys = [river_y + curve_amplitude * math.sin((x / river_length) * math.pi * 2.0) for x in xs]

    water_bm = bmesh.new()
    wall_bm = bmesh.new()
    prom_bm = bmesh.new()
    park_bm = bmesh.new()

    for i in range(segs):
        x0, x1 = xs[i], xs[i + 1]
        y0, y1 = ys[i], ys[i + 1]

        # Water ribbon
        wv0 = water_bm.verts.new((x0, y0 - half_w, water_z))
        wv1 = water_bm.verts.new((x1, y1 - half_w, water_z))
        wv2 = water_bm.verts.new((x1, y1 + half_w, water_z))
        wv3 = water_bm.verts.new((x0, y0 + half_w, water_z))
        water_bm.faces.new((wv0, wv1, wv2, wv3))

        # Both banks: stone embankment seawall -> promenade -> green waterfront park belt
        for side in (-1.0, 1.0):
            ey0 = y0 + side * half_w
            ey1 = y1 + side * half_w
            py0 = ey0 + side * promenade_width
            py1 = ey1 + side * promenade_width
            ky0 = py0 + side * park_belt_width
            ky1 = py1 + side * park_belt_width

            # Embankment vertical stone face (water_z - 0.3 -> bank_z) + outer step-down
            ew0 = wall_bm.verts.new((x0, ey0, water_z - 0.3))
            ew1 = wall_bm.verts.new((x1, ey1, water_z - 0.3))
            ew2 = wall_bm.verts.new((x1, ey1, bank_z))
            ew3 = wall_bm.verts.new((x0, ey0, bank_z))
            wall_bm.faces.new((ew0, ew1, ew2, ew3) if side < 0 else (ew1, ew0, ew3, ew2))

            # Riverside pedestrian promenade at bank_z
            p0 = prom_bm.verts.new((x0, ey0, bank_z))
            p1 = prom_bm.verts.new((x1, ey1, bank_z))
            p2 = prom_bm.verts.new((x1, py1, bank_z))
            p3 = prom_bm.verts.new((x0, py0, bank_z))
            prom_bm.faces.new((p0, p1, p2, p3) if side > 0 else (p1, p0, p3, p2))

            # Smooth outer stone wall down from promenade to park lawn
            ow0 = wall_bm.verts.new((x0, py0, 0.10))
            ow1 = wall_bm.verts.new((x1, py1, 0.10))
            ow2 = wall_bm.verts.new((x1, py1, bank_z))
            ow3 = wall_bm.verts.new((x0, py0, bank_z))
            wall_bm.faces.new((ow0, ow1, ow2, ow3) if side > 0 else (ow1, ow0, ow3, ow2))

            # Waterfront green park lawn belt
            k0 = park_bm.verts.new((x0, py0, 0.12))
            k1 = park_bm.verts.new((x1, py1, 0.12))
            k2 = park_bm.verts.new((x1, ky1, 0.12))
            k3 = park_bm.verts.new((x0, ky0, 0.12))
            park_bm.faces.new((k0, k1, k2, k3) if side > 0 else (k1, k0, k3, k2))

    objs.append(cb.create_mesh_object(f"{name}_WaterSurface", water_bm, collection, material=pbr_kit.get_material("water_reflect")))
    objs.append(cb.create_mesh_object(f"{name}_Embankments", wall_bm, collection, material=pbr_kit.get_material("concrete_arch")))
    objs.append(cb.create_mesh_object(f"{name}_Promenade", prom_bm, collection, material=pbr_kit.get_material("plaza_granite")))
    objs.append(cb.create_mesh_object(f"{name}_ParkBelt", park_bm, collection, material=pbr_kit.get_material("grass_turf")))

    # Riverside promenade lamps & park trees
    if add_park_trees:
        rng = random.Random(42)
        tree_pts = []
        lamp_pts = []
        for i in range(2, segs - 1, 2):
            for side in (-1.0, 1.0):
                tx = xs[i] + rng.uniform(-5.0, 5.0)
                ty_park = ys[i] + side * (half_w + promenade_width + rng.uniform(6.0, park_belt_width - 5.0))
                tree_pts.append((tx, ty_park, 0.12))
                if i % 4 == 0:
                    ty_lamp = ys[i] + side * (half_w + 3.2)
                    lamp_pts.append((xs[i], ty_lamp, bank_z))
        objs.extend(build_instanced_trees(tree_pts, style="deciduous", collection="04_Props"))
        if lamp_pts:
            objs.extend(build_streetlamps(lamp_pts, height=6.2, collection="04_Props"))
    return objs


def build_cable_stayed_bridge(
    center_x: float = 280.0,
    river_y: float = 160.0,
    span_length: float = 260.0,
    deck_width: float = 20.0,
    deck_arch_z: float = 12.0,
    pylon_height: float = 78.0,
    name: str = "River_CableBridge",
    collection: str = "03_Hero",
) -> List[bpy.types.Object]:
    """
    Build a signature urban cross-river cable-stayed bridge (e.g., Liede Bridge /
    Guangzhou Bridge spanning the Pearl River near Canton Tower).
    """
    objs: List[bpy.types.Object] = []
    segs = 32
    y_start = river_y - span_length * 0.5
    y_end = river_y + span_length * 0.5
    hw = deck_width * 0.5

    deck_bm = bmesh.new()
    girder_bm = bmesh.new()
    rail_bm = bmesh.new()

    pts = []
    for i in range(segs + 1):
        u = i / float(segs)
        y = y_start + span_length * u
        z = 0.25 + deck_arch_z * math.sin(u * math.pi)
        pts.append(Vector((center_x, y, z)))

    for i in range(segs):
        p0, p1 = pts[i], pts[i + 1]
        v0 = deck_bm.verts.new((p0.x - hw, p0.y, p0.z))
        v1 = deck_bm.verts.new((p0.x + hw, p0.y, p0.z))
        v2 = deck_bm.verts.new((p1.x + hw, p1.y, p1.z))
        v3 = deck_bm.verts.new((p1.x - hw, p1.y, p1.z))
        deck_bm.faces.new((v0, v1, v2, v3))

        # Box girder body
        gh = 1.6
        g0 = girder_bm.verts.new((p0.x - hw, p0.y, p0.z - 0.04))
        g1 = girder_bm.verts.new((p0.x + hw, p0.y, p0.z - 0.04))
        g2 = girder_bm.verts.new((p0.x + hw * 0.8, p0.y, p0.z - gh))
        g3 = girder_bm.verts.new((p0.x - hw * 0.8, p0.y, p0.z - gh))
        h0 = girder_bm.verts.new((p1.x - hw, p1.y, p1.z - 0.04))
        h1 = girder_bm.verts.new((p1.x + hw, p1.y, p1.z - 0.04))
        h2 = girder_bm.verts.new((p1.x + hw * 0.8, p1.y, p1.z - gh))
        h3 = girder_bm.verts.new((p1.x - hw * 0.8, p1.y, p1.z - gh))
        for k in range(4):
            kn = (k + 1) % 4
            girder_bm.faces.new(([g0, g1, g2, g3][k], [g0, g1, g2, g3][kn], [h0, h1, h2, h3][kn], [h0, h1, h2, h3][k]))

        for sx in (-hw + 0.25, hw - 0.25):
            r0 = rail_bm.verts.new((p0.x + sx, p0.y, p0.z))
            r1 = rail_bm.verts.new((p1.x + sx, p1.y, p1.z))
            r2 = rail_bm.verts.new((p1.x + sx, p1.y, p1.z + 1.2))
            r3 = rail_bm.verts.new((p0.x + sx, p0.y, p0.z + 1.2))
            rail_bm.faces.new((r0, r1, r2, r3))

    objs.append(cb.create_mesh_object(f"{name}_Deck", deck_bm, collection, material=pbr_kit.get_material("asphalt_road")))
    objs.append(cb.create_mesh_object(f"{name}_Girder", girder_bm, collection, material=pbr_kit.get_material("concrete_arch")))
    objs.append(cb.create_mesh_object(f"{name}_Railings", rail_bm, collection, material=pbr_kit.get_material("metal_aluminum")))

    # Sculptural A-Frame Pylons & Tension Stay Cables
    pylon_bm = bmesh.new()
    cable_bm = bmesh.new()
    pylon_ys = [river_y - span_length * 0.22, river_y + span_length * 0.22]
    for py in pylon_ys:
        # Twin angled legs converging at top (A-frame) grounded down to Z = -3.0 m
        for side in (-1.0, 1.0):
            base_pt = Vector((center_x + side * (hw + 2.2), py, -3.0))
            top_pt = Vector((center_x + side * 1.4, py, pylon_height))
            vec = top_pt - base_pt
            mid = (base_pt + top_pt) * 0.5
            quat = vec.normalized().to_track_quat("Z", "Y")
            m = Matrix.Translation(mid) @ quat.to_matrix().to_4x4() @ Matrix.Diagonal((2.8, 3.6, vec.length, 1.0))
            bmesh.ops.create_cube(pylon_bm, size=1.0, matrix=m)
        # Crossbeams at deck level & upper crown
        for cz, cw in ((deck_arch_z * 0.72, deck_width + 4.5), (pylon_height * 0.74, deck_width * 0.45), (pylon_height - 2.0, 5.5)):
            bmesh.ops.create_cube(pylon_bm, size=1.0, matrix=Matrix.Translation((center_x, py, cz)) @ Matrix.Diagonal((cw, 2.8, 2.6, 1.0)))

        # Fan of stay cables on both left/right edges toward span deck
        n_cables = 7
        for k in range(1, n_cables + 1):
            frac = k / float(n_cables)
            anchor_z = pylon_height * (0.52 + 0.42 * frac)
            for dir_y in (-1.0, 1.0):
                deck_y = py + dir_y * (14.0 + frac * (span_length * 0.21))
                u_d = max(0.02, min(0.98, (deck_y - y_start) / span_length))
                deck_z = 0.25 + deck_arch_z * math.sin(u_d * math.pi)
                for side in (-1.0, 1.0):
                    c_top = Vector((center_x + side * (hw * 0.35 * (1.0 - frac * 0.65)), py, anchor_z))
                    c_bot = Vector((center_x + side * (hw - 0.4), deck_y, deck_z + 0.5))
                    cv = c_bot - c_top
                    cm = (c_top + c_bot) * 0.5
                    cq = cv.normalized().to_track_quat("Z", "Y")
                    bmesh.ops.create_cone(
                        cable_bm, cap_ends=False, segments=6,
                        radius1=0.14, radius2=0.14, depth=cv.length,
                        matrix=Matrix.Translation(cm) @ cq.to_matrix().to_4x4(),
                    )

    objs.append(cb.create_mesh_object(f"{name}_Pylons", pylon_bm, collection, material=pbr_kit.get_material("concrete_arch")))
    objs.append(cb.create_mesh_object(f"{name}_StayCables", cable_bm, collection, material=pbr_kit.get_material("metal_aluminum")))
    return objs


def build_landmark_tower(
    center: Tuple[float, float] = (0.0, 0.0),
    total_height: float = 320.0,
    base_rx: float = 32.0,
    base_ry: float = 24.0,
    waist_ratio: float = 0.46,
    twist_deg: float = 135.0,
    spire_height: float = 85.0,
    n_columns: int = 24,
    name: str = "Landmark_Tower",
    collection: str = "03_Hero",
) -> List[bpy.types.Object]:
    """
    Build an iconic twisted hyperbolic lattice observation tower (e.g. Canton Tower /
    "小蛮腰" or city landmark TV tower) with stepped entry plinth, criss-cross steel
    diagrid exoskeleton, glazed central core, illuminated observation decks, and spire!
    """
    cx, cy = float(center[0]), float(center[1])
    body_h = max(80.0, total_height - spire_height)
    objs: List[bpy.types.Object] = []

    # 1. Stepped circular architectural plinth base grounded to Z = -0.5 m
    plinth_bm = bmesh.new()
    for r_mult, z0, z1 in ((1.65, -0.5, 2.4), (1.35, 2.4, 6.0), (1.12, 6.0, 10.0)):
        h = z1 - z0
        bmesh.ops.create_cone(
            plinth_bm, cap_ends=True, cap_tris=False, segments=48,
            radius1=base_rx * r_mult, radius2=base_rx * r_mult * 0.98, depth=h,
            matrix=Matrix.Translation((cx, cy, z0 + h * 0.5)),
        )
    objs.append(cb.create_mesh_object(f"{name}_Plinth", plinth_bm, collection, material=pbr_kit.get_material("stone_travertine")))

    # Helper for twisted hyperboloid radius profile (narrow waist around 62% height)
    def tower_point(u: float, angle_rad: float, twist_sign: float = 1.0) -> Vector:
        # Hyperbolic waist curve
        waist_u = 0.62
        d = (u - waist_u) / max(waist_u, 1.0 - waist_u)
        scale = waist_ratio + (1.0 - waist_ratio) * (d * d) * (1.0 if u < waist_u else 0.68)
        tw = math.radians(twist_deg) * u * twist_sign
        a = angle_rad + tw
        rx = base_rx * scale
        ry = base_ry * scale
        return Vector((cx + rx * math.cos(a), cy + ry * math.sin(a), 10.0 + u * (body_h - 10.0)))

    # 2. Inner Concrete/Glazed Core Cylinder + Glowing Observation Decks
    core_bm = bmesh.new()
    glow_bm = bmesh.new()
    core_r = min(base_rx, base_ry) * waist_ratio * 0.62
    bmesh.ops.create_cone(
        core_bm, cap_ends=True, cap_tris=False, segments=28,
        radius1=core_r * 1.15, radius2=core_r * 0.85, depth=body_h,
        matrix=Matrix.Translation((cx, cy, body_h * 0.5)),
    )
    # Multi-tier observation decks / glowing rings
    for deck_u, deck_h in ((0.22, 4.5), (0.62, 5.5), (0.88, 7.0), (0.985, 6.0)):
        p_ref = tower_point(deck_u, 0.0, 1.0)
        dr = math.hypot(p_ref.x - cx, p_ref.y - cy) * 0.95
        dz = 10.0 + deck_u * (body_h - 10.0)
        bmesh.ops.create_cone(
            core_bm, cap_ends=True, cap_tris=False, segments=36,
            radius1=dr, radius2=dr * 0.96, depth=deck_h,
            matrix=Matrix.Translation((cx, cy, dz)),
        )
        bmesh.ops.create_cone(
            glow_bm, cap_ends=True, cap_tris=False, segments=36,
            radius1=dr * 1.02, radius2=dr * 1.02, depth=deck_h * 0.42,
            matrix=Matrix.Translation((cx, cy, dz)),
        )
    objs.append(cb.create_mesh_object(f"{name}_Core", core_bm, collection, material=pbr_kit.get_material("glass_lowe")))
    objs.append(cb.create_mesh_object(f"{name}_DeckGlow", glow_bm, collection, material=pbr_kit.get_material("led_screen_glow")))

    # 3. Iconic Twisted Criss-Cross Steel Exoskeleton Columns & Horizontal Rings
    steel_bm = bmesh.new()
    levels = 20
    # Helical columns (both CW and CCW for authentic lattice diagrid!)
    for twist_sign in (1.0, -1.0):
        col_r = 0.52 if twist_sign > 0 else 0.34
        step_cols = 1 if twist_sign > 0 else 2
        for ci in range(0, n_columns, step_cols):
            base_ang = (ci / float(n_columns)) * math.tau
            for lv in range(levels):
                u0 = lv / float(levels)
                u1 = (lv + 1) / float(levels)
                p0 = tower_point(u0, base_ang, twist_sign)
                p1 = tower_point(u1, base_ang, twist_sign)
                seg = p1 - p0
                mid = (p0 + p1) * 0.5
                q = seg.normalized().to_track_quat("Z", "Y")
                bmesh.ops.create_cone(
                    steel_bm, cap_ends=False, segments=6,
                    radius1=col_r, radius2=col_r, depth=seg.length * 1.02,
                    matrix=Matrix.Translation(mid) @ q.to_matrix().to_4x4(),
                )

    # Horizontal structural steel rings
    for lv in range(1, levels + 1):
        u = lv / float(levels)
        ring_pts = [tower_point(u, (ci / float(n_columns)) * math.tau, 1.0) for ci in range(n_columns)]
        for ci in range(n_columns):
            p0 = ring_pts[ci]
            p1 = ring_pts[(ci + 1) % n_columns]
            seg = p1 - p0
            mid = (p0 + p1) * 0.5
            q = seg.normalized().to_track_quat("Z", "Y")
            bmesh.ops.create_cone(
                steel_bm, cap_ends=False, segments=6,
                radius1=0.38, radius2=0.38, depth=seg.length * 1.04,
                matrix=Matrix.Translation(mid) @ q.to_matrix().to_4x4(),
            )

    # Rooftop tapered broadcast spire mast
    spire_base_z = body_h
    bmesh.ops.create_cone(
        steel_bm, cap_ends=True, cap_tris=False, segments=16,
        radius1=3.2, radius2=0.35, depth=spire_height,
        matrix=Matrix.Translation((cx, cy, spire_base_z + spire_height * 0.5)),
    )
    objs.append(cb.create_mesh_object(f"{name}_SteelDiagrid_Spire", steel_bm, collection, material=pbr_kit.get_material("metal_aluminum")))
    return objs


def build_city_plaza_park(
    center: Tuple[float, float] = (0.0, -140.0),
    width: float = 220.0,
    depth: float = 180.0,
    include_fountain: bool = True,
    tree_count: int = 70,
    name: str = "Civic_Park_Plaza",
    collection: str = "01_Site",
) -> List[bpy.types.Object]:
    """
    Build a landscaped civic plaza & park (e.g. Canton Tower Park / Station West
    Square Garden) with central circular fountain & sculpture, radial stone paths,
    green lawn quadrants, pedestrian streetlamps, and instanced park trees.
    """
    cx, cy = float(center[0]), float(center[1])
    objs: List[bpy.types.Object] = []

    # Base lawn bed + cross & perimeter stone walkways
    objs.append(cb.make_box(
        f"{name}_ParkLawn",
        center=(cx, cy, 0.04),
        size=(width, depth, 0.08),
        collection_name=collection,
        material=pbr_kit.get_material("grass_turf"),
    ))
    objs.append(cb.make_box(
        f"{name}_AxisWalk_NS",
        center=(cx, cy, 0.09),
        size=(18.0, depth, 0.06),
        collection_name=collection,
        material=pbr_kit.get_material("plaza_granite"),
    ))
    objs.append(cb.make_box(
        f"{name}_AxisWalk_EW",
        center=(cx, cy, 0.09),
        size=(width, 14.0, 0.06),
        collection_name=collection,
        material=pbr_kit.get_material("plaza_granite"),
    ))

    # Central circular plaza & reflective fountain centerpiece
    if include_fountain:
        f_bm = bmesh.new()
        bmesh.ops.create_cone(
            f_bm, cap_ends=True, cap_tris=False, segments=48,
            radius1=28.0, radius2=28.0, depth=0.14,
            matrix=Matrix.Translation((cx, cy, 0.08)),
        )
        objs.append(cb.create_mesh_object(f"{name}_CenterCircle", f_bm, collection, material=pbr_kit.get_material("stone_travertine")))

        pool_bm = bmesh.new()
        bmesh.ops.create_cone(
            pool_bm, cap_ends=True, cap_tris=False, segments=48,
            radius1=16.5, radius2=16.5, depth=0.35,
            matrix=Matrix.Translation((cx, cy, 0.20)),
        )
        objs.append(cb.create_mesh_object(f"{name}_FountainWater", pool_bm, collection, material=pbr_kit.get_material("water_reflect")))

        rim_bm = bmesh.new()
        bmesh.ops.create_cone(
            rim_bm, cap_ends=True, cap_tris=False, segments=16,
            radius1=2.2, radius2=0.6, depth=6.5,
            matrix=Matrix.Translation((cx, cy, 3.35)),
        )
        objs.append(cb.create_mesh_object(f"{name}_FountainSculpture", rim_bm, collection, material=pbr_kit.get_material("train_gold_stripe")))

    # Natural scattered park trees outside central walkways & fountain
    rng = random.Random(hash(name) & 0xFFFFFFFF)
    tpts = []
    attempts = 0
    while len(tpts) < tree_count and attempts < tree_count * 8:
        attempts += 1
        tx = cx + rng.uniform(-width * 0.46, width * 0.46)
        ty = cy + rng.uniform(-depth * 0.46, depth * 0.46)
        if abs(tx - cx) < 12.5 or abs(ty - cy) < 10.5 or math.hypot(tx - cx, ty - cy) < 31.0:
            continue
        tpts.append((tx, ty, 0.08))
    if tpts:
        objs.extend(build_instanced_trees(tpts, style="deciduous", collection="04_Props"))

    # Warm pedestrian lamps lining the main N-S promenade
    lpts = []
    for dy in range(-int(depth * 0.42), int(depth * 0.43), 24):
        if abs(dy) < 30:
            continue
        lpts.append((cx - 10.5, cy + dy, 0.10))
        lpts.append((cx + 10.5, cy + dy, 0.10))
    if lpts:
        objs.extend(build_streetlamps(lpts, height=5.2, collection="04_Props"))
    return objs


def build_discovered_context(
    osm_json_path: str,
    exclude_hero_radius: float = 45.0,
    max_buildings: int = 200,
    add_park_trees: bool = True,
    collection: str = "01_Site",
) -> dict:
    """
    Data-Driven Auto-Context Builder ("搜出来旁边有什么，就自动建什么"):
    Reads `osm_local.json` generated by `scripts/discover_context.py` for ANY real-world
    place on Earth and automatically builds EVERYTHING real discovered around the hero:
      - Surrounding building footprints (excluding `exclude_hero_radius` at center for your Hero)
      - Municipal roads scaled by real lane counts
      - Elevated bridges & viaduct decks (`bridges_viaducts`) raised cleanly with grounded piers
      - Rivers, canals & lakes (both closed water polygons and wide linear river waterways!)
      - Parks, gardens & civic plazas (turf / stone paving + optional instanced park trees)
      - Railways & transit corridors
    """
    import json
    with open(osm_json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    created = {"buildings": 0, "roads": 0, "bridges_viaducts": 0, "waters": 0, "parks_plazas": 0, "railways": 0, "objs": []}

    # 1. Surrounding Buildings (outside hero footprint)
    b_bm = bmesh.new()
    for b in data.get("buildings", [])[:max_buildings]:
        bcx, bcy = b["center"]
        if exclude_hero_radius > 0.0 and math.hypot(bcx, bcy) < exclude_hero_radius:
            continue
        poly = b.get("polygon", [])
        if len(poly) >= 3 and poly[0] == poly[-1]:
            poly = poly[:-1]
        if len(poly) < 3:
            continue
        h = max(4.0, float(b.get("est_height_m", 14.0)))
        try:
            bot_v = [b_bm.verts.new((p[0], p[1], -0.25)) for p in poly]
            top_v = [b_bm.verts.new((p[0], p[1], h)) for p in poly]
            b_bm.faces.new(top_v)
            for i in range(len(poly)):
                j = (i + 1) % len(poly)
                b_bm.faces.new((bot_v[i], bot_v[j], top_v[j], top_v[i]))
            created["buildings"] += 1
        except Exception:
            continue
    if b_bm.verts:
        created["objs"].append(cb.create_mesh_object("Discovered_Context_Buildings", b_bm, collection, material=pbr_kit.get_material("urban_massing")))
    else:
        b_bm.free()

    # Helper to ribbonize 2D polylines into a BMesh at height z with width w
    def _ribbon_bm(bm, pts, w, z):
        for i in range(len(pts) - 1):
            p0 = Vector((pts[i][0], pts[i][1], z))
            p1 = Vector((pts[i + 1][0], pts[i + 1][1], z))
            seg = p1 - p0
            if seg.length < 0.5:
                continue
            perp = Vector((-seg.y, seg.x, 0.0)).normalized() * (w * 0.5)
            v0 = bm.verts.new(p0 - perp)
            v1 = bm.verts.new(p0 + perp)
            v2 = bm.verts.new(p1 + perp)
            v3 = bm.verts.new(p1 - perp)
            try:
                bm.faces.new((v0, v1, v2, v3))
            except Exception:
                pass

    # 2. Ground Municipal Roads scaled by lane count
    r_bm = bmesh.new()
    for r in data.get("roads", [])[:300]:
        pts = r.get("points", [])
        lanes = max(2, int(r.get("lanes", 2)))
        w = min(28.0, max(6.0, lanes * 3.5))
        _ribbon_bm(r_bm, pts, w, 0.03)
        created["roads"] += 1
    if r_bm.verts:
        created["objs"].append(cb.create_mesh_object("Discovered_Roads", r_bm, collection, material=pbr_kit.get_material("asphalt_road")))
    else:
        r_bm.free()

    # 3. Elevated Bridges & Viaducts (deck + girder + piers!)
    br_deck_bm = bmesh.new()
    br_pier_bm = bmesh.new()
    for br in data.get("bridges_viaducts", [])[:120]:
        pts = br.get("points", [])
        if len(pts) < 2:
            continue
        lanes = max(2, int(br.get("lanes", 2)))
        layer = max(1, int(br.get("layer", 1)))
        w = min(24.0, max(6.0, lanes * 3.5))
        deck_z = min(14.0, 5.5 + (layer - 1) * 3.5)
        _ribbon_bm(br_deck_bm, pts, w, deck_z)
        # Drop grounded piers every ~30m
        accum = 0.0
        for i in range(len(pts) - 1):
            a = Vector((pts[i][0], pts[i][1], 0.0))
            b = Vector((pts[i + 1][0], pts[i + 1][1], 0.0))
            seg = b - a
            d = seg.length
            accum += d
            if accum >= 28.0 or i == 0:
                mid = (a + b) * 0.5
                yaw = math.atan2(seg.y, seg.x) if d > 0.1 else 0.0
                ph = deck_z + 0.25
                mat = Matrix.Translation((mid.x, mid.y, ph * 0.5 - 0.30)) @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Diagonal((1.4, w * 0.62, ph, 1.0))
                bmesh.ops.create_cube(br_pier_bm, size=1.0, matrix=mat)
                accum = 0.0
        created["bridges_viaducts"] += 1
    if br_deck_bm.verts:
        created["objs"].append(cb.create_mesh_object("Discovered_Viaducts_Bridges_Deck", br_deck_bm, collection, material=pbr_kit.get_material("asphalt_road")))
    else:
        br_deck_bm.free()
    if br_pier_bm.verts:
        created["objs"].append(cb.create_mesh_object("Discovered_Viaducts_Bridges_Piers", br_pier_bm, collection, material=pbr_kit.get_material("concrete_arch")))
    else:
        br_pier_bm.free()

    # 4. Discovered Waterways (both closed water polygons AND wide linear rivers/canals!)
    w_bm = bmesh.new()
    for w_item in data.get("waters", [])[:60]:
        poly = w_item.get("polygon", [])
        if len(poly) >= 3 and poly[0] == poly[-1]:
            poly = poly[:-1]
        if len(poly) >= 3:
            try:
                vs = [w_bm.verts.new((p[0], p[1], 0.06)) for p in poly]
                w_bm.faces.new(vs)
                created["waters"] += 1
            except Exception:
                pass
        else:
            pts = w_item.get("points", [])
            est_w = max(12.0, float(w_item.get("est_width_m", 36.0)))
            if len(pts) >= 2:
                _ribbon_bm(w_bm, pts, est_w, 0.06)
                created["waters"] += 1
    if w_bm.verts:
        created["objs"].append(cb.create_mesh_object("Discovered_Waterways_Rivers", w_bm, collection, material=pbr_kit.get_material("water_reflect")))
    else:
        w_bm.free()

    # 5. Discovered Parks, Gardens & Civic Plazas
    park_bm = bmesh.new()
    plaza_bm = bmesh.new()
    tree_pts = []
    rng = random.Random(77)
    for pk in data.get("parks_plazas", [])[:80]:
        poly = pk.get("polygon", [])
        if len(poly) >= 3 and poly[0] == poly[-1]:
            poly = poly[:-1]
        if len(poly) < 3:
            continue
        is_plaza = pk.get("type") in ("plaza", "square")
        target_bm = plaza_bm if is_plaza else park_bm
        z_h = 0.09 if is_plaza else 0.07
        try:
            vs = [target_bm.verts.new((p[0], p[1], z_h)) for p in poly]
            target_bm.faces.new(vs)
            created["parks_plazas"] += 1
            if add_park_trees and not is_plaza:
                cx_p, cy_p = pk.get("center", (0.0, 0.0))
                if exclude_hero_radius <= 0.0 or math.hypot(cx_p, cy_p) >= exclude_hero_radius * 0.8:
                    for p in poly[::max(1, len(poly) // 4)][:4]:
                        tx = p[0] * 0.65 + cx_p * 0.35 + rng.uniform(-3.0, 3.0)
                        ty = p[1] * 0.65 + cy_p * 0.35 + rng.uniform(-3.0, 3.0)
                        tree_pts.append((tx, ty, z_h))
        except Exception:
            continue
    if park_bm.verts:
        created["objs"].append(cb.create_mesh_object("Discovered_Parks_Green", park_bm, collection, material=pbr_kit.get_material("grass_turf")))
    else:
        park_bm.free()
    if plaza_bm.verts:
        created["objs"].append(cb.create_mesh_object("Discovered_Plazas", plaza_bm, collection, material=pbr_kit.get_material("plaza_granite")))
    else:
        plaza_bm.free()
    if tree_pts:
        created["objs"].extend(build_instanced_trees(tree_pts[:160], style="deciduous", collection="04_Props"))

    # 6. Discovered Railways / Tram Lines
    rail_bm = bmesh.new()
    for rw in data.get("railways", [])[:100]:
        pts = rw.get("points", [])
        if len(pts) >= 2:
            _ribbon_bm(rail_bm, pts, 4.2, 0.08)
            created["railways"] += 1
    if rail_bm.verts:
        created["objs"].append(cb.create_mesh_object("Discovered_Railways_Tracks", rail_bm, collection, material=pbr_kit.get_material("ballast_gravel")))
    else:
        rail_bm.free()

    return created


