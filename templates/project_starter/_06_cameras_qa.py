"""_06_cameras_qa.py — Module 6: Camera Rig, Automated Geometry Hard Audit & Stills."""

import qa_audit


def build(bp: dict, ctx: dict, render_stills: bool = True) -> dict:
    qa_audit.setup_camera_rig(bp.get("cameras", []))
    max_tris = bp.get("export_web", {}).get("max_triangles", 2_000_000)
    audit = qa_audit.run_audit(out_dir=ctx["out_dir"], max_triangles=max_tris)

    if render_stills:
        qa_audit.render_four_view_massing(
            out_dir=ctx["renders_dir"],
            target=(0.0, 0.0, 12.0),
            distance=240.0,
            tile_size=(480, 320),
        )
        qa_audit.render_hero_cameras(
            out_dir=ctx["renders_dir"],
            resolution=(1280, 720),
        )
    return audit
