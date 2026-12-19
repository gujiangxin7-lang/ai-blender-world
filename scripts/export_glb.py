"""
export_glb.py — Module 7: Clean Blender -> Three.js GLB Exporter + Web Viewer Bundler.

Automates all 5 Golden Rules distilled from the Douyin Blender->Three.js pipeline:
  1. Metric units (1.0m) + clean rotation/scale preparation
  2. Flatten procedural/weather shader tricks into glTF 2.0 Principled BSDF PBR
  3. Strip lights, cameras, hidden helpers, massing blocks, and weather particles
  4. Export GLB with -Z Forward, +Y Up (export_yup=True)
  5. Exclude lights & cameras so Three.js owns environment lighting, shadows, and weather UI
"""

from __future__ import annotations

import os
import shutil
from typing import Iterable, Optional, Sequence

import bpy

import compat_bpy as cb
import pbr_kit


EXPORT_COLLECTIONS_DEFAULT = ("01_Site", "03_Hero", "04_Props")


def _convert_font_objects_to_mesh(objs: Sequence[bpy.types.Object]) -> list:
    """Convert extruded 3D FONT signage into clean mesh copies so Three.js displays Chinese text."""
    depsgraph = bpy.context.evaluated_depsgraph_get()
    temp_meshes = []
    converted = []
    for obj in objs:
        if obj.type != "FONT":
            converted.append(obj)
            continue
        eval_obj = obj.evaluated_get(depsgraph)
        mesh = bpy.data.meshes.new_from_object(eval_obj, preserve_all_data_layers=True, depsgraph=depsgraph)
        mesh_obj = bpy.data.objects.new(f"{obj.name}_ExportMesh", mesh)
        mesh_obj.matrix_world = obj.matrix_world.copy()
        cb.link_object(mesh_obj, "03_Hero")
        temp_meshes.append((mesh_obj, mesh))
        converted.append(mesh_obj)
    return converted, temp_meshes


def export_threejs_glb(
    out_glb_path: str,
    export_collections: Iterable[str] = EXPORT_COLLECTIONS_DEFAULT,
    copy_viewer_template: bool = True,
    viewer_template_dir: Optional[str] = None,
    flatten_materials: bool = True,
) -> str:
    """
    Prepare and export the architectural scene as a clean Three.js-ready `.glb`,
    optionally copying `templates/threejs_viewer/index.html` right next to it.
    NOTE: Call AFTER saving your editable `.blend` file, since `flatten_materials=True`
    simplifies procedural shader graphs into clean glTF PBR values.
    """
    out_dir = os.path.dirname(os.path.abspath(out_glb_path))
    os.makedirs(out_dir, exist_ok=True)

    scene = bpy.context.scene
    # Rule 1: Enforce metric units
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0

    # Rule 2: Flatten procedural PBR nodes into clean Principled BSDF for glTF 2.0
    if flatten_materials:
        n_flat = pbr_kit.flatten_for_gltf_export()
        print(f"[export_glb] Flattened {n_flat} architectural materials for glTF 2.0 PBR.")

    # Rule 3: Gather ONLY clean visible geometry from architectural collections
    allowed = set(export_collections)
    candidates = []
    for obj in scene.objects:
        if obj.hide_render or obj.hide_viewport:
            continue
        if obj.type not in ("MESH", "FONT"):
            continue
        if obj.name.startswith("ABW_Particle_"):
            continue
        if any(c.name in allowed for c in obj.users_collection):
            candidates.append(obj)

    export_objs, temp_meshes = _convert_font_objects_to_mesh(candidates)

    # Apply rotation & scale cleanly on single-user meshes without breaking instancing
    for obj in export_objs:
        if obj.type == "MESH" and obj.data.users == 1:
            sx, sy, sz = obj.scale
            if abs(sx - 1.0) > 1e-4 or abs(sy - 1.0) > 1e-4 or abs(sz - 1.0) > 1e-4:
                obj.data.transform(obj.matrix_basis.to_3x3().to_4x4())
                obj.scale = (1.0, 1.0, 1.0)
                obj.rotation_euler = (0.0, 0.0, 0.0)

    # Select exclusively export_objs
    for o in scene.objects:
        o.select_set(False)
    for o in export_objs:
        o.select_set(True)

    # Rules 4 & 5: Export GLB with -Z Forward / +Y Up, NO lights, NO cameras
    export_kwargs = {
        "filepath": os.path.abspath(out_glb_path),
        "export_format": "GLB",
        "use_selection": True,
        "export_yup": True,
        "export_apply": True,
        "export_lights": False,
        "export_cameras": False,
        "export_materials": "EXPORT",
        "export_texcoords": True,
        "export_normals": True,
    }
    # Filter kwargs defensively against Blender version's glTF operator RNA
    valid_props = {p.identifier for p in bpy.ops.export_scene.gltf.get_rna_type().properties}
    safe_kwargs = {k: v for k, v in export_kwargs.items() if k in valid_props}

    bpy.ops.export_scene.gltf(**safe_kwargs)
    size_mb = os.path.getsize(out_glb_path) / (1024 * 1024)
    print(f"[export_glb] Exported {len(export_objs)} objects -> {out_glb_path} ({size_mb:.2f} MB)")

    # Clean up temporary converted font meshes
    for mobj, mesh in temp_meshes:
        bpy.data.objects.remove(mobj, do_unlink=True)
        bpy.data.meshes.remove(mesh, do_unlink=True)

    # Copy ready-to-run Three.js interactive viewer + weather console
    if copy_viewer_template:
        if viewer_template_dir is None:
            repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            viewer_template_dir = os.path.join(repo_root, "templates", "threejs_viewer")
        src_html = os.path.join(viewer_template_dir, "index.html")
        if os.path.exists(src_html):
            dst_html = os.path.join(out_dir, "index.html")
            shutil.copy2(src_html, dst_html)
            print(f"[export_glb] Bundled Three.js viewer -> {dst_html}")

    return out_glb_path
