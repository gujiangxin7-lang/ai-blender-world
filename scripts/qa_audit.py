"""
qa_audit.py — Automated Geometry Hard Audit + 4-View Massing Sheet + Hero Camera Renderer.

Crucial cross-model equalizer: gives text-only / weaker models (Doubao / DeepSeek) exact
[PASS]/[FAIL] geometry diagnostics (floating objects, scale bugs, missing materials, empty
horizon, poly budget) while producing consistent multi-angle PNGs for visual before/after QA.
"""

from __future__ import annotations

import math
import os
from typing import Dict, List, Optional, Sequence, Tuple

import bpy
from mathutils import Vector

import compat_bpy as cb


# Name prefixes legitimately allowed above ground (roofs, canopies, signs, lamps, particles, wires)
ELEVATED_EXEMPT_KEYWORDS = (
    "roof", "canopy", "sign", "lamp", "light", "catenary", "beam", "rib", "particle",
    "window", "win", "curtain", "mullion", "interior", "cap", "stripe", "nose", "car",
    "bogie", "crown", "floodhead", "backdrop", "mountain", "skyline", "pitched", "cornice",
    "fascia", "led", "bezel", "screen", "finial", "railing", "edgeglow", "deck",
    "litoffice", "glow", "boardwalk", "cols", "gable", "frame", "viaduct", "girder",
    "guardrail", "lanemark", "cable", "staycable", "pylon", "spire", "diagrid",
    "veh", "traffic", "sculpture", "whitemark", "yellowmark", "sidewalk", "median",
)


def _world_bbox(obj: bpy.types.Object) -> Tuple[Vector, Vector]:
    corners = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    min_v = Vector((min(c.x for c in corners), min(c.y for c in corners), min(c.z for c in corners)))
    max_v = Vector((max(c.x for c in corners), max(c.y for c in corners), max(c.z for c in corners)))
    return min_v, max_v


def setup_camera_rig(cameras_spec: Sequence[dict], collection: str = "06_Cameras") -> List[bpy.types.Object]:
    """Create named cameras aimed cleanly at their target coordinates."""
    created = []
    for idx, spec in enumerate(cameras_spec):
        cname = spec.get("name", f"Cam_{idx+1:02d}")
        loc = spec.get("location", (0.0, -140.0, 28.0))
        target = spec.get("target", (0.0, 0.0, 12.0))
        lens = float(spec.get("lens_mm", 32.0))

        cam_obj = bpy.data.objects.get(cname)
        if cam_obj is None:
            cam_data = bpy.data.cameras.new(f"{cname}_Data")
            cam_obj = bpy.data.objects.new(cname, cam_data)
            cb.link_object(cam_obj, collection)
        cam_obj.data.lens = lens
        cam_obj.data.clip_start = 0.2
        cam_obj.data.clip_end = 2500.0
        cam_obj.location = tuple(loc)
        cb.aim_object_at(cam_obj, target)
        created.append(cam_obj)

    if created:
        bpy.context.scene.camera = created[0]
    return created


def run_audit(
    out_dir: str,
    max_triangles: int = 2_000_000,
    min_horizon_radius: float = 200.0,
    blueprint_path: Optional[str] = None,
) -> dict:
    """
    Execute 9 automated hard checks (QA-01..QA-09) and write `qa_report.txt`.
    Returns summary dict `{passed: bool, fails: [...], warns: [...], stats: {...}}`.
    """
    os.makedirs(out_dir, exist_ok=True)
    scene = bpy.context.scene
    depsgraph = bpy.context.evaluated_depsgraph_get()

    lines: List[str] = []
    fails: List[str] = []
    warns: List[str] = []

    def record(code: str, status: str, msg: str) -> None:
        line = f"[{status}] {code}: {msg}"
        lines.append(line)
        if status == "FAIL":
            fails.append(line)
        elif status == "WARN":
            warns.append(line)

    # QA-01: Metric Units
    us = scene.unit_settings
    if us.system == "METRIC" and abs(us.scale_length - 1.0) < 1e-4:
        record("QA-01 Metric Unit", "PASS", f"system={us.system}, scale_length={us.scale_length}")
    else:
        record("QA-01 Metric Unit", "FAIL", f"Expected METRIC scale=1.0, got {us.system} scale={us.scale_length}")

    mesh_objs = [o for o in scene.objects if o.type in ("MESH", "FONT") and not o.hide_render]
    cam_objs = [o for o in scene.objects if o.type == "CAMERA"]

    bad_scale = []
    floating = []
    buried = []
    no_mat = []
    degenerate = []
    total_tris = 0
    max_xy = 0.0

    # Precompute world bboxes for real support-contact checks (so piers/wings resting cleanly on a plinth pass!)
    bboxes = {}
    for obj in mesh_objs:
        bboxes[obj.name] = _world_bbox(obj)

    for obj in mesh_objs:
        # QA-02: Non-uniform distorted scale on Hero objects
        in_hero = any(c.name == "03_Hero" for c in obj.users_collection)
        sx, sy, sz = obj.scale
        if in_hero and (abs(sx - sy) > 0.05 or abs(sx - sz) > 0.05):
            bad_scale.append(f"{obj.name} scale=({sx:.2f},{sy:.2f},{sz:.2f})")

        # Bounding box & horizon extent
        min_v, max_v = bboxes[obj.name]
        dims = max_v - min_v
        if dims.x < 1e-4 and dims.y < 1e-4 and dims.z < 1e-4:
            degenerate.append(obj.name)

        max_xy = max(max_xy, abs(min_v.x), abs(max_v.x), abs(min_v.y), abs(max_v.y))

        # QA-03: Ground or structural support contact check for non-exempt objects
        lname = obj.name.lower()
        is_exempt = any(k in lname for k in ELEVATED_EXEMPT_KEYWORDS)
        if not is_exempt and min_v.z > 0.35:
            cx_o = (min_v.x + max_v.x) * 0.5
            cy_o = (min_v.y + max_v.y) * 0.5
            supported = False
            for other_name, (omin, omax) in bboxes.items():
                if other_name == obj.name:
                    continue
                if omin.x - 0.5 <= cx_o <= omax.x + 0.5 and omin.y - 0.5 <= cy_o <= omax.y + 0.5:
                    if abs(omax.z - min_v.z) <= 0.30 or (omin.z <= min_v.z <= omax.z + 0.15):
                        supported = True
                        break
            if not supported:
                floating.append(f"{obj.name} (min_z={min_v.z:.2f}m)")

        # QA-04: Unintended full burial underground
        if max_v.z < -0.5 and "ground" not in lname and "base" not in lname:
            buried.append(f"{obj.name} (max_z={max_v.z:.2f}m)")

        # QA-05: Missing material slot
        if obj.type == "MESH" and (not obj.data.materials or obj.data.materials[0] is None):
            no_mat.append(obj.name)

        # Triangle count (via evaluated mesh for accuracy)
        if obj.type == "MESH":
            eval_obj = obj.evaluated_get(depsgraph)
            mesh_eval = eval_obj.data
            if hasattr(mesh_eval, "loop_triangles"):
                mesh_eval.calc_loop_triangles()
                total_tris += len(mesh_eval.loop_triangles)

    # Record QA-02..QA-09
    if not bad_scale:
        record("QA-02 Transform Hygiene", "PASS", "All hero objects have clean uniform scale.")
    else:
        record("QA-02 Transform Hygiene", "FAIL", f"Non-uniform scale on {len(bad_scale)} hero objects: {', '.join(bad_scale[:5])}")

    if not floating:
        record("QA-03 Ground Contact", "PASS", "Zero unexpected floating grounded objects detected.")
    else:
        record("QA-03 Ground Contact", "FAIL", f"{len(floating)} floating objects: {', '.join(floating[:6])}")

    if not buried:
        record("QA-04 Ground Burial", "PASS", "No structures accidentally buried underground.")
    else:
        record("QA-04 Ground Burial", "FAIL", f"{len(buried)} buried objects: {', '.join(buried[:5])}")

    if not no_mat:
        record("QA-05 Material Coverage", "PASS", f"All {len(mesh_objs)} visible objects have assigned materials.")
    else:
        record("QA-05 Material Coverage", "FAIL", f"{len(no_mat)} objects missing material: {', '.join(no_mat[:6])}")

    if max_xy >= min_horizon_radius:
        record("QA-06 Horizon Completeness", "PASS", f"Scene extent reaches {max_xy:.1f}m (>= {min_horizon_radius:.0f}m backdrop).")
    else:
        record("QA-06 Horizon Completeness", "FAIL", f"Scene extent only {max_xy:.1f}m (< {min_horizon_radius:.0f}m); horizon looks like an empty void!")

    if len(cam_objs) >= 4:
        record("QA-07 Camera Rig", "PASS", f"{len(cam_objs)} cameras configured ({', '.join(c.name for c in cam_objs[:5])}).")
    else:
        record("QA-07 Camera Rig", "FAIL", f"Only {len(cam_objs)} cameras found; minimum 4 named viewpoints required.")

    if total_tris <= max_triangles:
        record("QA-08 Polygon Budget", "PASS", f"{total_tris:,} triangles (budget <= {max_triangles:,}).")
    else:
        record("QA-08 Polygon Budget", "WARN", f"{total_tris:,} triangles exceeds budget ({max_triangles:,}); increase instancing.")

    if not degenerate:
        record("QA-09 Mesh Validity", "PASS", "Zero degenerate empty meshes.")
    else:
        record("QA-09 Mesh Validity", "FAIL", f"{len(degenerate)} degenerate meshes: {', '.join(degenerate[:5])}")

    # QA-10: Discovered Surrounding Context Coverage Check ("搜出来旁边有什么，就要建什么")
    context_keywords = (
        "road", "asphalt", "viaduct", "bridge", "river", "water", "lake", "park",
        "plaza", "lawn", "promenade", "embankment", "track", "platform", "traffic",
        "veh", "lamp", "tree", "skyline", "mountain", "osm", "discovered", "市政",
        "高架", "广场", "公园", "珠江", "水", "站台", "路", "桥", "绿", "车",
    )
    context_hits = [o.name for o in mesh_objs if any(k in o.name.lower() for k in context_keywords)]
    missing_discovered = []
    if blueprint_path and os.path.exists(blueprint_path):
        try:
            import json
            with open(blueprint_path, "r", encoding="utf-8") as bf:
                bp = json.load(bf)
            cat_match = {
                "waterways": ("water", "river", "lake", "pond", "fountain", "水", "河", "湖", "江"),
                "parks_plazas": ("park", "plaza", "lawn", "garden", "turf", "tree", "广场", "公园", "绿"),
                "bridges_viaducts": ("bridge", "viaduct", "ramp", "overpass", "高架", "桥", "匝道"),
                "roads": ("road", "asphalt", "ave", "street", "highway", "路", "街", "道"),
                "railways": ("rail", "track", "platform", "train", "站台", "铁", "轨"),
            }
            all_names_low = [o.name.lower() for o in mesh_objs]
            ds = bp.get("discovered_surroundings", {})
            if isinstance(ds, dict):
                for cat, kws in cat_match.items():
                    if ds.get(cat) and not any(any(k in n for k in kws) for n in all_names_low):
                        missing_discovered.append(cat)
        except Exception:
            pass

    if missing_discovered:
        record(
            "QA-10 Discovered Context",
            "FAIL",
            f"Blueprint discovered surrounding categories missing from 3D scene: {', '.join(missing_discovered)} — build what search discovered!",
        )
    elif len(context_hits) >= 4:
        record("QA-10 Discovered Context", "PASS", f"Surrounding context built ({len(context_hits)} infrastructure/landscape objects).")
    else:
        record(
            "QA-10 Discovered Context",
            "WARN",
            f"Only {len(context_hits)} context objects found — run discover_context.py / full-web search and model what surrounds this landmark!",
        )

    header = [
        "=============================================================",
        "  ai-blender-world Automated QA Audit Report",
        f"  Blender {'.'.join(map(str, cb.blender_version()))} | Engine: {scene.render.engine}",
        f"  Objects: {len(mesh_objs)} | Cameras: {len(cam_objs)} | Triangles: {total_tris:,}",
        f"  Summary: {'ALL GATES PASSED' if not fails else f'{len(fails)} FAIL(S) — FIX BEFORE DELIVERY'}",
        "=============================================================",
    ]
    report_text = "\n".join(header + lines) + "\n"
    report_path = os.path.join(out_dir, "qa_report.txt")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(report_text)

    print(report_text)
    return {
        "passed": len(fails) == 0,
        "fails": fails,
        "warns": warns,
        "report_path": report_path,
        "stats": {"objects": len(mesh_objs), "cameras": len(cam_objs), "triangles": total_tris, "max_xy": max_xy},
    }


def _stitch_2x2_native(img_paths: Sequence[str], out_path: str) -> str:
    """Stitch 4 equal-sized PNGs into a 2x2 contact sheet natively using Blender's image API (zero pip deps!)."""
    loaded = [bpy.data.images.load(p, check_existing=False) for p in img_paths]
    w, h = loaded[0].size[0], loaded[0].size[1]
    sheet = bpy.data.images.new("ABW_ContactSheet", width=w * 2, height=h * 2, alpha=False)

    # Pixels are bottom-to-top rows of RGBA floats
    out_px = [0.0] * (w * 2 * h * 2 * 4)
    # Placements: [0]=top-left (NE), [1]=top-right (NW), [2]=bottom-left (SE), [3]=bottom-right (SW)
    offsets = [(0, h), (w, h), (0, 0), (w, 0)]
    for img, (ox, oy) in zip(loaded, offsets):
        src = list(img.pixels[:])
        for row in range(h):
            src_start = row * w * 4
            dst_start = ((oy + row) * (w * 2) + ox) * 4
            out_px[dst_start : dst_start + w * 4] = src[src_start : src_start + w * 4]
        bpy.data.images.remove(img)

    sheet.pixels[:] = out_px
    sheet.filepath_raw = out_path
    sheet.file_format = "PNG"
    sheet.save()
    bpy.data.images.remove(sheet)
    return out_path


def render_four_view_massing(
    out_dir: str,
    target: Sequence[float] = (0.0, 0.0, 10.0),
    distance: float = 220.0,
    elevation_deg: float = 32.0,
    tile_size: Tuple[int, int] = (480, 320),
) -> str:
    """Render NE / NW / SE / SW 4-viewpoint preview and stitch into `qa_4view.png`."""
    os.makedirs(out_dir, exist_ok=True)
    scene = bpy.context.scene
    prev_cam = scene.camera
    prev_rx, prev_ry = scene.render.resolution_x, scene.render.resolution_y

    scene.render.resolution_x, scene.render.resolution_y = tile_size
    scene.render.image_settings.file_format = "PNG"

    cam_data = bpy.data.cameras.new("ABW_QA4_CamData")
    cam_data.lens = 28.0
    cam_data.clip_end = 2500.0
    cam = bpy.data.objects.new("ABW_QA4_Cam", cam_data)
    cb.link_object(cam, "06_Cameras")
    scene.camera = cam

    el = math.radians(elevation_deg)
    views = [("NE", 45.0), ("NW", 135.0), ("SE", -45.0), ("SW", -135.0)]
    tile_paths = []
    tx, ty, tz = float(target[0]), float(target[1]), float(target[2])

    for label, az_deg in views:
        az = math.radians(az_deg)
        cam.location = (
            tx + distance * math.cos(el) * math.cos(az),
            ty + distance * math.cos(el) * math.sin(az),
            tz + distance * math.sin(el),
        )
        cb.aim_object_at(cam, target)
        p = os.path.join(out_dir, f"_tmp_4view_{label}.png")
        scene.render.filepath = p
        bpy.ops.render.render(write_still=True)
        tile_paths.append(p)

    sheet_path = os.path.join(out_dir, "qa_4view.png")
    _stitch_2x2_native(tile_paths, sheet_path)

    # Clean temp tiles & helper camera
    for p in tile_paths:
        try:
            os.remove(p)
        except OSError:
            pass
    bpy.data.objects.remove(cam, do_unlink=True)
    bpy.data.cameras.remove(cam_data, do_unlink=True)

    scene.camera = prev_cam
    scene.render.resolution_x, scene.render.resolution_y = prev_rx, prev_ry
    print(f"[qa_audit] Saved 4-view sheet: {sheet_path}")
    return sheet_path


def render_hero_cameras(
    out_dir: str,
    camera_names: Optional[Sequence[str]] = None,
    resolution: Tuple[int, int] = (1280, 720),
    suffix: str = "",
) -> List[str]:
    """Render all named hero cameras at consistent framing (for before/after comparison)."""
    os.makedirs(out_dir, exist_ok=True)
    scene = bpy.context.scene
    scene.render.resolution_x, scene.render.resolution_y = resolution
    scene.render.image_settings.file_format = "PNG"

    cams = [
        o for o in scene.objects
        if o.type == "CAMERA" and (camera_names is None or o.name in camera_names)
    ]
    cams.sort(key=lambda o: o.name)

    rendered = []
    for cam in cams:
        scene.camera = cam
        out_path = os.path.join(out_dir, f"{cam.name}{suffix}.png")
        scene.render.filepath = out_path
        bpy.ops.render.render(write_still=True)
        rendered.append(out_path)
        print(f"[qa_audit] Rendered {out_path}")
    return rendered
