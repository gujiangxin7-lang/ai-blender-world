"""_04_props_foliage.py — Module 4: Instanced Streetlamps, Foliage & Scale Cues."""

import arch_kit as ak


def build(bp: dict, ctx: dict) -> dict:
    s = bp["site"]
    pw = s.get("plaza_width_m", 180.0)
    pd = s.get("plaza_depth_m", 100.0)
    py = s.get("plaza_center_y", -78.0)
    weather = bp.get("weather", {}).get("primary_preset", "golden_hour")

    # Symmetrical architectural T-bar streetlamps lining the front plaza & boulevard
    lamp_positions = []
    for side in (-1.0, 1.0):
        for i in range(5):
            lx = side * (pw * 0.24)
            ly = py - pd * 0.42 + i * (pd * 0.20)
            lamp_positions.append((lx, ly, 0.0))
        for j in range(4):
            lx = side * (pw * 0.46)
            ly = py - pd * 0.38 + j * (pd * 0.24)
            lamp_positions.append((lx, ly, 0.0))

    lamps = ak.build_streetlamps(lamp_positions, height=8.0, add_point_lights=True, max_point_lights=10)

    # Instanced perimeter tree rows framing the plaza cleanly without blocking the main facade
    tree_positions = []
    for side in (-1.0, 1.0):
        for i in range(9):
            tx = side * (pw * 0.50 + 8.0)
            ty = py - pd * 0.45 + i * (pd * 0.12)
            tree_positions.append((tx, ty, -0.05))
        for k in range(6):
            tx = side * (pw * 0.56 + 18.0)
            ty = py - pd * 0.35 + k * (pd * 0.16)
            tree_positions.append((tx, ty, -0.05))

    is_winter = weather in ("snow_sunset", "heavy_snow")
    is_autumn = weather in ("golden_hour", "pink_dusk")
    trees = ak.build_instanced_trees(
        tree_positions,
        style="pine" if is_winter else "deciduous",
        autumn=is_autumn,
    )
    return {"lamps": len(lamps), "trees": len(trees)}
