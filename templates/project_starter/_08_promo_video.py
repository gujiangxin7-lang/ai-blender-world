"""_08_promo_video.py — Module 8 (Optional): Director's Cut / One-Take / Hybrid Promo Video Stage."""

import os
import promo_video


def build(bp: dict, ctx: dict, draft: bool = False) -> dict:
    pcfg = bp.get("promo_video", {})
    archetype = bp.get("archetype", "custom_site")

    # Smart auto selection based on viral benchmarks if user didn't force a style/duration
    style = pcfg.get("style", "auto")
    if style == "auto":
        style = "hybrid" if archetype in ("waterfront_park", "campus") else "director_cut"

    default_dur = 20.0 if archetype in ("waterfront_park", "campus") else 15.0
    out_mp4 = os.path.join(ctx["out_dir"], "promo_video.mp4")

    return promo_video.generate_promo_video(
        out_mp4=out_mp4,
        style=style,
        duration_sec=float(pcfg.get("duration_sec", default_dur)),
        fps=int(pcfg.get("fps", 30)),
        ratio=pcfg.get("ratio", "16:9"),
        wipe_style=pcfg.get("wipe_style", "diagonal"),
        custom_shots=pcfg.get("custom_shots"),
        draft=draft or bool(pcfg.get("draft", False)),
    )
