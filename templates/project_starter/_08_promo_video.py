"""_08_promo_video.py — Module 8 (Optional): One-Click 3-Act Promo Video Generator."""

import os
import promo_video


def build(bp: dict, ctx: dict, draft: bool = False) -> dict:
    pcfg = bp.get("promo_video", {})
    ratio = pcfg.get("ratio", "16:9")
    out_mp4 = os.path.join(ctx["out_dir"], "promo_video.mp4")
    return promo_video.generate_promo_video(
        out_mp4=out_mp4,
        duration_sec=float(pcfg.get("duration_sec", 10.0)),
        fps=int(pcfg.get("fps", 30)),
        ratio=ratio,
        wipe_style=pcfg.get("wipe_style", "diagonal"),
        draft=draft or bool(pcfg.get("draft", False)),
    )
