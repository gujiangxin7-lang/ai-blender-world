"""_07_export_glb.py — Module 7 (Optional): Clean Three.js GLB Export + Web Viewer Bundle."""

import os
import export_glb


def build(bp: dict, ctx: dict) -> str:
    web_dir = os.path.join(ctx["out_dir"], "web")
    glb_path = os.path.join(web_dir, "scene.glb")
    return export_glb.export_threejs_glb(
        out_glb_path=glb_path,
        copy_viewer_template=True,
        flatten_materials=True,
    )
