"""_03_hero_arch.py — Module 3: Universal Hero Architecture Dispatcher via arch_kit Builders."""

import os
import arch_kit as ak


def build(bp: dict, ctx: dict) -> dict:
    archetype = bp.get("archetype", "custom_site")
    result = {"structures": {}, "special": {}}

    # Optional: Import real 1:1 OpenStreetMap surroundings for ANY place on Earth
    osm_path = bp.get("special_systems", {}).get("osm_json_path")
    if osm_path and os.path.exists(osm_path):
        result["special"]["osm"] = ak.build_from_osm_json(
            osm_json_path=osm_path,
            exclude_hero_radius=float(bp.get("special_systems", {}).get("osm_exclude_radius", 65.0)),
        )

    # Optional: Scenic lake, arch bridge & lakeside pavilion (e.g. waterfront_park)
    lake_cfg = bp.get("special_systems", {}).get("scenic_lake")
    if lake_cfg:
        lake = ak.build_scenic_lake(
            name=lake_cfg.get("name", "ScenicLake"),
            center=lake_cfg.get("center", [0.0, 20.0, 0.0]),
            radius_x=float(lake_cfg.get("radius_x", 150.0)),
            radius_y=float(lake_cfg.get("radius_y", 105.0)),
            include_island=lake_cfg.get("include_island", True),
            include_boardwalk=lake_cfg.get("include_boardwalk", True),
        )
        result["special"]["lake"] = lake
        if lake_cfg.get("add_arch_bridge", True):
            ic = lake["island_center"]
            ak.build_arch_bridge(
                start=(ic[0], lake["south_shore_y"] + 4.0, 0.45),
                end=(ic[0], ic[1] - 18.0, ic[2]),
                width=7.5,
                arch_height=6.2,
            )
        if lake_cfg.get("add_pavilion", True):
            ak.build_chinese_pavilion(center=lake["island_center"], radius=11.0, tiers=2)

    # Dispatch hero structures cleanly by builder type or archetype
    for st in bp.get("hero_structures", []):
        cx, cy, cz = st["center"]
        w, d, h = st["size"]
        kind = st.get("builder", archetype)

        if kind == "hsr_station" and st.get("tier") == "hero":
            result["structures"][st["id"]] = ak.build_station_hall_block(
                name=st["name"],
                center=(cx, cy, cz),
                width=w, depth=d, wall_height=h, base_z=cz,
                roof_style=st.get("roof_style", "folded_ridge"),
                ridge_peaks=st.get("ridge_peaks"),
                signage_text=st.get("signage_text", ""),
                signage_color=st.get("signage_color", "red"),
                wall_material=st.get("wall_material", "stone_travertine"),
                roof_material=st.get("roof_material", "roof_metal_warm"),
            )
        elif kind == "commercial_complex" and st.get("tier") == "hero":
            result["structures"][st["id"]] = ak.build_commercial_podium(
                name=st["name"],
                center=(cx, cy, cz),
                width=w, depth=d, height=h, base_z=cz,
                signage_text=st.get("signage_text", ""),
                add_led_screen=st.get("add_led_screen", True),
                add_towers=int(st.get("add_towers", 2)),
            )
        elif kind == "glass_tower":
            floors = max(6, int(round(h / 3.9)))
            result["structures"][st["id"]] = ak.build_glass_tower(
                name=st["name"], center=(cx, cy), width=w, depth=d,
                floors=floors, floor_height=h / floors, base_z=cz,
            )
        elif kind == "chinese_pavilion":
            result["structures"][st["id"]] = ak.build_chinese_pavilion(
                name=st["name"], center=(cx, cy, cz), radius=max(6.0, w * 0.5),
            )
        elif kind == "campus_gate":
            result["structures"][st["id"]] = ak.build_campus_gate(
                name=st["name"], center=(cx, cy, cz), width=w, height=h,
                signage_text=st.get("signage_text", ""),
            )
        else:
            floors = max(2, int(round(h / 3.8)))
            result["structures"][st["id"]] = ak.build_modular_building(
                name=st["name"], center=(cx, cy), width=w, depth=d,
                floors=floors, floor_height=h / floors, base_z=cz,
                roof_type=st.get("roof_style", "flat_parapet"),
                wall_material=st.get("wall_material", "brick_campus"),
                roof_material=st.get("roof_material", "roof_tile_dark"),
            )

    # Optional: HSR station track yard + CR400 trains
    tracks_cfg = bp.get("special_systems", {}).get("tracks")
    if tracks_cfg:
        yard = ak.build_hsr_tracks_and_platforms(
            start_y=tracks_cfg.get("start_y", 29.0),
            track_length=tracks_cfg.get("track_length", 320.0),
            num_platforms=tracks_cfg.get("num_platforms", 3),
            platform_width=tracks_cfg.get("platform_width", 11.0),
            canopy_length=tracks_cfg.get("canopy_length", 230.0),
        )
        result["special"]["tracks"] = yard
        for tr in tracks_cfg.get("trains", []):
            ti = min(len(yard["track_ys"]) - 1, max(0, int(tr.get("track_index", 0))))
            ak.build_cr400_train(
                name=tr.get("name", f"CR400_{ti}"),
                center_x=float(tr.get("center_x", 0.0)),
                track_y=yard["track_ys"][ti],
                rail_top_z=yard["rail_top_z"],
                num_cars=int(tr.get("num_cars", 6)),
                livery=tr.get("livery", "gold"),
            )

    # Optional: Campus 400m athletic field
    field_cfg = bp.get("special_systems", {}).get("athletic_field")
    if field_cfg:
        ak.build_athletic_track_field(center=field_cfg.get("center", [110.0, 20.0, 0.0]))

    return result
