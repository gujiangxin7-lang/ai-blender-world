"""_01_site.py — Module 2a: Ground, Plaza, Approach Road & 360° Horizon Backdrop."""

import arch_kit as ak


def build(bp: dict, ctx: dict) -> dict:
    s = bp["site"]
    site_info = ak.build_ground_plaza(
        site_width=s.get("width_m", 520.0),
        site_depth=s.get("depth_m", 460.0),
        plaza_width=s.get("plaza_width_m", 180.0),
        plaza_depth=s.get("plaza_depth_m", 100.0),
        plaza_center_y=s.get("plaza_center_y", -78.0),
        road_width=s.get("road_width_m", 18.0),
        include_reflecting_pool=s.get("include_reflecting_pool", True),
        collection="01_Site",
    )

    backdrop = s.get("backdrop_type", "both")
    if backdrop in ("mountains", "both"):
        ak.build_horizon_mountains(
            name="Backdrop_MountainRidge",
            radius=max(360.0, s.get("width_m", 520.0) * 0.82),
            max_height=s.get("backdrop_height_m", 130.0),
            collection="01_Site",
        )
    if backdrop in ("urban", "both"):
        ak.build_urban_skyline_ring(
            inner_radius=max(210.0, s.get("plaza_width_m", 180.0) * 1.15),
            outer_radius=max(340.0, s.get("width_m", 520.0) * 0.65),
            count=48,
            collection="01_Site",
        )
    return site_info
