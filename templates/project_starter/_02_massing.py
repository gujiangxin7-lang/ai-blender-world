"""_02_massing.py — Module 2b: Rapid White-Box Massing for 4-View Scale Verification."""

import compat_bpy as cb
import pbr_kit


def build(bp: dict, ctx: dict) -> list:
    mat = pbr_kit.get_material("white_massing")
    objs = []
    for st in bp.get("hero_structures", []):
        cx, cy, cz = st["center"]
        w, d, h = st["size"]
        objs.append(
            cb.make_box(
                f"Massing_{st['id']}",
                center=(cx, cy, cz + h * 0.5),
                size=(w, d, h),
                collection_name="02_Massing",
                material=mat,
            )
        )
    return objs
