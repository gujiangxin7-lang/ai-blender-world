"""_05_weather_light.py — Module 5: Physical Weather, Sky, Lighting & Timeline Presets."""

import weather_kit as wk


def build(bp: dict, ctx: dict, quick_clay: bool = False) -> dict:
    wcfg = bp.get("weather", {})
    primary = "clear_day" if quick_clay else wcfg.get("primary_preset", "golden_hour")

    if not quick_clay and wcfg.get("multi_weather_timeline", False):
        mapping = wk.setup_multi_weather_timeline(primary_preset=primary)
        print(f"[_05_weather_light] Multi-weather timeline bound: {mapping}")
        return {"primary": primary, "timeline": mapping}

    cfg = wk.apply_weather_preset(
        preset_name=primary,
        site_radius=max(120.0, bp["site"].get("plaza_width_m", 180.0) * 0.85),
        spawn_particles=not quick_clay,
    )
    print(f"[_05_weather_light] Applied weather preset: {primary} ({cfg['label']})")
    return {"primary": primary, "config": cfg}
