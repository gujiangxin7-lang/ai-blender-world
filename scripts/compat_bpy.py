"""
compat_bpy.py — Blender 4.0 to 5.3+ Cross-Version Safety Layer for ai-blender-world.

Eliminates the #1 failure mode of LLM-generated Blender Python scripts:
deprecated APIs, renamed sockets, changed render engine enums, and context-sensitive bpy.ops.
Verified against Blender 5.3.1 while remaining backward-compatible with Blender 4.0–4.5.
"""

from __future__ import annotations

import math
import os
from typing import Iterable, Optional, Sequence, Tuple

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector


# ---------------------------------------------------------------------------
# Version & Scene Setup
# ---------------------------------------------------------------------------

def blender_version() -> Tuple[int, int, int]:
    return tuple(bpy.app.version[:3])


def reset_scene_metric(fps: int = 30) -> bpy.types.Scene:
    """Reset to an empty metric scene (1.0 m scale, Z-up)."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    scene.unit_settings.length_unit = "METERS"
    scene.render.fps = fps
    return scene


def ensure_collection(name: str, parent: Optional[bpy.types.Collection] = None) -> bpy.types.Collection:
    """Get or create a named collection cleanly."""
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        target_parent = parent or bpy.context.scene.collection
        target_parent.children.link(col)
    return col


def link_object(obj: bpy.types.Object, collection_name: str = "03_Hero") -> bpy.types.Object:
    """Link an object exclusively to the requested collection."""
    col = ensure_collection(collection_name)
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)
    return obj


def set_render_engine(scene: bpy.types.Scene, preferred: str = "EEVEE") -> str:
    """
    Safely configure render engine across Blender 4.0–5.3+.
    preferred: 'EEVEE' | 'CYCLES' | 'WORKBENCH'
    """
    enum_ids = [
        item.identifier
        for item in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items
    ]
    sub_ids = [getattr(cls, "bl_idname", None) for cls in bpy.types.RenderEngine.__subclasses__()]
    available = set(enum_ids) | {s for s in sub_ids if s}

    pref = preferred.upper()
    candidates = []
    if pref in ("EEVEE", "BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        candidates = ["BLENDER_EEVEE", "BLENDER_EEVEE_NEXT", "CYCLES"]
    elif pref == "CYCLES":
        candidates = ["CYCLES", "BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"]
    else:
        candidates = ["BLENDER_WORKBENCH", "BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"]

    chosen = None
    for cand in candidates:
        if cand in available:
            try:
                scene.render.engine = cand
                chosen = cand
                break
            except Exception:
                continue

    if chosen is None:
        chosen = scene.render.engine

    # Quality & denoising defaults
    if chosen == "CYCLES":
        scene.cycles.samples = 64
        scene.cycles.use_adaptive_sampling = True
        if hasattr(scene.cycles, "use_denoising"):
            scene.cycles.use_denoising = True
        # Prefer GPU if configured, otherwise safe CPU
        try:
            prefs = bpy.context.preferences.addons.get("cycles")
            if prefs and prefs.preferences.has_active_device():
                scene.cycles.device = "GPU"
            else:
                scene.cycles.device = "CPU"
        except Exception:
            scene.cycles.device = "CPU"
    else:
        eevee = getattr(scene, "eevee", None)
        if eevee is not None:
            if hasattr(eevee, "taa_render_samples"):
                eevee.taa_render_samples = 48
            if hasattr(eevee, "use_raytracing"):
                eevee.use_raytracing = True
            if hasattr(eevee, "use_shadows"):
                eevee.use_shadows = True

    return chosen


def configure_color_management(scene: bpy.types.Scene, exposure: float = 0.0, look: str = "None") -> None:
    """Set AgX (fallback Filmic) color management safely."""
    vs = scene.view_settings
    for vt in ("AgX", "Filmic", "Standard"):
        try:
            vs.view_transform = vt
            break
        except Exception:
            continue
    vs.exposure = exposure
    vs.gamma = 1.0
    if look and look != "None":
        try:
            vs.look = look
        except Exception:
            try:
                vs.look = "None"
            except Exception:
                pass


# ---------------------------------------------------------------------------
# Shader & Node Tree Helpers (Blender 4.0–5.3+ Safe)
# ---------------------------------------------------------------------------

def ensure_node_tree(datablock) -> bpy.types.NodeTree:
    """Return node_tree for Material or World without triggering Blender 6.0 deprecation warnings."""
    nt = getattr(datablock, "node_tree", None)
    if nt is None and hasattr(datablock, "use_nodes"):
        datablock.use_nodes = True
        nt = datablock.node_tree
    return nt


def get_bsdf_input(bsdf: bpy.types.Node, name: str):
    """Cross-version Principled BSDF socket lookup with 3.x -> 4.x/5.x aliases."""
    aliases = {
        "Specular": ("Specular IOR Level", "Specular"),
        "Specular IOR Level": ("Specular IOR Level", "Specular"),
        "Subsurface": ("Subsurface Weight", "Subsurface"),
        "Subsurface Weight": ("Subsurface Weight", "Subsurface"),
        "Transmission": ("Transmission Weight", "Transmission"),
        "Transmission Weight": ("Transmission Weight", "Transmission"),
        "Coat": ("Coat Weight", "Clearcoat"),
        "Coat Weight": ("Coat Weight", "Clearcoat"),
        "Coat Roughness": ("Coat Roughness", "Clearcoat Roughness"),
        "Emission": ("Emission Color", "Emission"),
        "Emission Color": ("Emission Color", "Emission"),
    }
    for cand in aliases.get(name, (name,)):
        sock = bsdf.inputs.get(cand)
        if sock is not None:
            return sock
    return None


def set_bsdf(bsdf: bpy.types.Node, **kwargs) -> None:
    """Safely assign Principled BSDF values by modern socket names."""
    for key, val in kwargs.items():
        sock = get_bsdf_input(bsdf, key)
        if sock is None:
            continue
        if sock.type == "RGBA" and isinstance(val, (tuple, list)) and len(val) == 3:
            val = (val[0], val[1], val[2], 1.0)
        try:
            sock.default_value = val
        except Exception:
            pass


def mix_rgba(
    nt: bpy.types.NodeTree,
    factor_socket=None,
    color_a=None,
    color_b=None,
    blend_type: str = "MIX",
    clamp_factor: bool = True,
    location: Tuple[float, float] = (0.0, 0.0),
) -> Tuple[bpy.types.Node, bpy.types.NodeSocket]:
    """
    Create a Blender 4.x/5.x ShaderNodeMix in RGBA mode safely.
    Solves the notorious bug where mix.inputs['A'] grabs FLOAT instead of RGBA!
    Returns (mix_node, rgba_output_socket).
    """
    node = nt.nodes.new("ShaderNodeMix")
    node.data_type = "RGBA"
    node.blend_type = blend_type
    node.clamp_factor = clamp_factor
    node.location = location

    rgba_inputs = [s for s in node.inputs if s.type == "RGBA"]
    fac_in = node.inputs[0]
    in_a, in_b = rgba_inputs[0], rgba_inputs[1]
    out_rgba = next(s for s in node.outputs if s.type == "RGBA")

    if factor_socket is not None:
        if isinstance(factor_socket, (int, float)):
            fac_in.default_value = float(factor_socket)
        else:
            nt.links.new(factor_socket, fac_in)

    for target, val in ((in_a, color_a), (in_b, color_b)):
        if val is None:
            continue
        if hasattr(val, "node"):
            nt.links.new(val, target)
        elif isinstance(val, (tuple, list)):
            rgba = tuple(val) + (1.0,) if len(val) == 3 else tuple(val[:4])
            target.default_value = rgba

    return node, out_rgba


def mix_float(
    nt: bpy.types.NodeTree,
    factor_socket=None,
    val_a=0.0,
    val_b=1.0,
    clamp_factor: bool = True,
    location: Tuple[float, float] = (0.0, 0.0),
) -> Tuple[bpy.types.Node, bpy.types.NodeSocket]:
    """Create a Blender 4.x/5.x ShaderNodeMix in FLOAT mode safely."""
    node = nt.nodes.new("ShaderNodeMix")
    node.data_type = "FLOAT"
    node.clamp_factor = clamp_factor
    node.location = location

    float_inputs = [s for s in node.inputs if s.type == "VALUE"]
    fac_in, in_a, in_b = float_inputs[0], float_inputs[1], float_inputs[2]
    out_val = next(s for s in node.outputs if s.type == "VALUE")

    for target, val in ((fac_in, factor_socket), (in_a, val_a), (in_b, val_b)):
        if val is None:
            continue
        if hasattr(val, "node"):
            nt.links.new(val, target)
        else:
            target.default_value = float(val)

    return node, out_val


def create_physical_sky(world_nt: bpy.types.NodeTree, location: Tuple[float, float] = (-500, 200)) -> bpy.types.Node:
    """
    Create a physical Sky Texture node compatible with both Blender 4.x ('NISHITA')
    and Blender 5.3+ ('MULTIPLE_SCATTERING').
    """
    sky = world_nt.nodes.new("ShaderNodeTexSky")
    sky.location = location
    valid_types = [
        item.identifier for item in sky.bl_rna.properties["sky_type"].enum_items
    ]
    for pref in ("MULTIPLE_SCATTERING", "NISHITA", "SINGLE_SCATTERING", "HOSEK_WILKIE"):
        if pref in valid_types:
            sky.sky_type = pref
            break
    return sky


# ---------------------------------------------------------------------------
# Fast Headless-Safe BMesh & Instancing Helpers
# ---------------------------------------------------------------------------

def create_mesh_object(
    name: str,
    bm: bmesh.types.BMesh,
    collection_name: str = "03_Hero",
    material: Optional[bpy.types.Material] = None,
    location: Sequence[float] = (0.0, 0.0, 0.0),
    rotation_euler: Sequence[float] = (0.0, 0.0, 0.0),
    smooth: bool = False,
    bevel_width: float = 0.0,
    bevel_segments: int = 1,
    recalc_normals: bool = True,
) -> bpy.types.Object:
    """Convert a BMesh into a linked Blender object with clean normals, box UV, optional bevel."""
    if recalc_normals and bm.faces:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    if bevel_width > 0.0 and bm.edges:
        try:
            bmesh.ops.bevel(
                bm,
                geom=list(bm.edges),
                offset=bevel_width,
                segments=bevel_segments,
                affect="EDGES",
                clamp_overlap=True,
            )
        except Exception:
            pass

    # Simple cubic projection UVs in BMesh (no context/edit-mode needed!)
    uv_layer = bm.loops.layers.uv.verify()
    for face in bm.faces:
        n = face.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for loop in face.loops:
            co = loop.vert.co
            if az >= ax and az >= ay:
                loop[uv_layer].uv = (co.x * 0.25, co.y * 0.25)
            elif ax >= ay:
                loop[uv_layer].uv = (co.y * 0.25, co.z * 0.25)
            else:
                loop[uv_layer].uv = (co.x * 0.25, co.z * 0.25)

    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()

    if smooth and len(mesh.polygons) > 0:
        mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))

    obj = bpy.data.objects.new(name, mesh)
    obj.location = tuple(location)
    obj.rotation_euler = tuple(rotation_euler)
    if material is not None:
        assign_material(obj, material)

    link_object(obj, collection_name)
    return obj


def make_box(
    name: str,
    center: Sequence[float],
    size: Sequence[float],
    collection_name: str = "03_Hero",
    material: Optional[bpy.types.Material] = None,
    rotation_z: float = 0.0,
    bevel: float = 0.0,
) -> bpy.types.Object:
    """Create an exact metric box centered at `center` with dimensions `(w, d, h)` and clean scale=(1,1,1)."""
    w, d, h = float(size[0]), float(size[1]), float(size[2])
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(w, d, h), verts=bm.verts)
    return create_mesh_object(
        name=name,
        bm=bm,
        collection_name=collection_name,
        material=material,
        location=center,
        rotation_euler=(0.0, 0.0, rotation_z),
        bevel_width=bevel,
    )


def assign_material(obj: bpy.types.Object, mat: bpy.types.Material) -> None:
    if obj.data is None or not hasattr(obj.data, "materials"):
        return
    if len(obj.data.materials) == 0:
        obj.data.materials.append(mat)
    else:
        obj.data.materials[0] = mat


def instance_mesh(
    base_mesh: bpy.types.Mesh,
    name: str,
    location: Sequence[float],
    rotation_euler: Sequence[float] = (0.0, 0.0, 0.0),
    scale: Sequence[float] = (1.0, 1.0, 1.0),
    collection_name: str = "04_Props",
) -> bpy.types.Object:
    """Create a lightweight shared-mesh instance (critical for trees, lamps, sleepers, seats)."""
    obj = bpy.data.objects.new(name, base_mesh)
    obj.location = tuple(location)
    obj.rotation_euler = tuple(rotation_euler)
    obj.scale = tuple(scale)
    link_object(obj, collection_name)
    return obj


def aim_object_at(obj: bpy.types.Object, target: Sequence[float]) -> None:
    """Point a camera or spotlight cleanly at a 3D world coordinate."""
    direction = Vector(target) - obj.location
    if direction.length < 1e-6:
        return
    rot_quat = direction.to_track_quat("-Z", "Y")
    obj.rotation_euler = rot_quat.to_euler()


def load_cjk_font() -> Optional[bpy.types.VectorFont]:
    """Auto-discover a CJK system font so Chinese station/school signage extrudes properly."""
    candidates = [
        # Windows
        r"C:\Windows\Fonts\msyhbd.ttc",
        r"C:\Windows\Fonts\msyh.ttc",
        r"C:\Windows\Fonts\simhei.ttf",
        r"C:\Windows\Fonts\Dengb.ttf",
        r"C:\Windows\Fonts\Deng.ttf",
        r"C:\Windows\Fonts\simsun.ttc",
        # macOS
        "/System/Library/Fonts/PingFang.ttc",
        "/System/Library/Fonts/STHeiti Medium.ttc",
        # Linux
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
        "/usr/share/fonts/truetype/noto/NotoSansCJK-Bold.ttc",
        "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
    ]
    for path in candidates:
        if os.path.exists(path):
            try:
                return bpy.data.fonts.load(path, check_existing=True)
            except Exception:
                continue
    return None
