"""
discover_context.py — Automatic Real-World Surrounding Facility Discovery Engine (v1.4).

Philosophy ("搜出来旁边有什么，就建什么"):
Instead of hardcoding a fixed list of buildings for every landmark on Earth, this script
automatically resolves ANY real-world place name (or lat/lon), queries real surrounding
OpenStreetMap geography within `radius_m`, and discovers what ACTUALLY exists around that
landmark:
  - Waterways (rivers, lakes, canals, coastline)
  - Parks, plazas, squares, gardens & greenbelts
  - Bridges, viaducts & elevated ramps (`bridge=yes` / `layer > 0`)
  - Municipal roads, avenues, pedestrian streets & railways
  - Nearby named landmarks & surrounding building footprints

Outputs:
  1. `context_discovery.json` — structured list of discovered surrounding elements with
     compass direction, distance (m), dimensions, and suggested modeling role.
  2. `context_discovery.md`   — crisp human/Agent checklist for Module 1 blueprint planning.
  3. `osm_local.json`         — 1:1 local metric geometry (roads, bridges/viaducts,
     railways, waterways, parks, buildings) ready for `arch_kit.build_discovered_context()`.

Pure Python stdlib (zero pip installs required!).
"""

from __future__ import annotations

import argparse
import json
import math
import os
import urllib.parse
import urllib.request
from typing import Dict, List, Optional, Tuple


USER_AGENT = "ai-blender-world-skill/1.4 (https://github.com/gujiangxin7-lang/ai-blender-world)"
NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
OVERPASS_ENDPOINTS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
]


def _http_get_json(url: str, timeout: int = 25) -> object:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept-Language": "zh-CN,zh,en"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def geocode_place(place_name: str) -> Tuple[float, float, str]:
    """Resolve any place name on Earth (Chinese or English) to (lat, lon, display_name)."""
    q = urllib.parse.urlencode({"q": place_name, "format": "json", "limit": 3, "accept-language": "zh-CN,en"})
    data = _http_get_json(f"{NOMINATIM_URL}?{q}", timeout=20)
    if not isinstance(data, list) or not data:
        raise RuntimeError(f"Could not geocode place: {place_name!r}")
    hit = data[0]
    return float(hit["lat"]), float(hit["lon"]), str(hit.get("display_name", place_name))


def latlon_to_local_m(lat: float, lon: float, lat0: float, lon0: float) -> Tuple[float, float]:
    r_earth = 6378137.0
    x = math.radians(lon - lon0) * r_earth * math.cos(math.radians(lat0))
    y = math.radians(lat - lat0) * r_earth
    return (round(x, 2), round(y, 2))


def compass_direction(x: float, y: float) -> str:
    if math.hypot(x, y) < 25.0:
        return "正中心/紧邻"
    ang = math.degrees(math.atan2(y, x))  # 0=E, 90=N, -90=S, 180=W
    dirs = [
        (-22.5, 22.5, "东侧 (+X)"),
        (22.5, 67.5, "东北侧 (+X,+Y)"),
        (67.5, 112.5, "北侧 (+Y)"),
        (112.5, 157.5, "西北侧 (-X,+Y)"),
        (-67.5, -22.5, "东南侧 (+X,-Y)"),
        (-112.5, -67.5, "南侧 (-Y)"),
        (-157.5, -112.5, "西南侧 (-X,-Y)"),
    ]
    for lo, hi, label in dirs:
        if lo <= ang < hi:
            return label
    return "西侧 (-X)"


def fetch_overpass_context(lat: float, lon: float, radius_m: int = 600) -> dict:
    """Query comprehensive surrounding infrastructure & natural features around (lat, lon)."""
    query = f"""
    [out:json][timeout:35];
    (
      way["building"](around:{radius_m},{lat},{lon});
      way["highway"](around:{radius_m},{lat},{lon});
      way["railway"](around:{radius_m},{lat},{lon});
      way["natural"="water"](around:{radius_m},{lat},{lon});
      way["waterway"](around:{radius_m},{lat},{lon});
      relation["natural"="water"](around:{radius_m},{lat},{lon});
      way["leisure"~"park|garden|pitch|plaza"](around:{radius_m},{lat},{lon});
      way["landuse"~"grass|recreation_ground|meadow|forest|plaza"](around:{radius_m},{lat},{lon});
      way["place"="square"](around:{radius_m},{lat},{lon});
      node["tourism"~"attraction|viewpoint|museum"](around:{radius_m},{lat},{lon});
    );
    out body;
    >;
    out skel qt;
    """
    encoded = urllib.parse.urlencode({"data": query}).encode("utf-8")
    last_err = None
    for endpoint in OVERPASS_ENDPOINTS:
        try:
            req = urllib.request.Request(endpoint, data=encoded, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=45) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except Exception as exc:
            last_err = exc
    raise RuntimeError(f"All Overpass endpoints failed: {last_err}")


def _way_stats(pts: List[Tuple[float, float]]) -> Tuple[Tuple[float, float], float, float]:
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    cx = sum(xs) / len(xs)
    cy = sum(ys) / len(ys)
    dist = math.hypot(cx, cy)
    span = math.hypot(max(xs) - min(xs), max(ys) - min(ys))
    return (round(cx, 1), round(cy, 1)), round(dist, 1), round(span, 1)


def _est_height(tags: dict) -> float:
    h_raw = tags.get("height") or tags.get("building:height")
    if h_raw:
        try:
            return float(str(h_raw).lower().replace("m", "").strip())
        except ValueError:
            pass
    lv = tags.get("building:levels")
    if lv:
        try:
            return max(4.0, float(lv) * 3.6)
        except ValueError:
            pass
    btype = tags.get("building", "")
    if btype in ("train_station", "station", "transportation"):
        return 22.0
    if btype in ("commercial", "retail", "office", "hotel"):
        return 24.0
    if btype in ("tower", "skyscraper"):
        return 120.0
    return 14.0


def parse_discovered_context(raw: dict, lat0: float, lon0: float, place_name: str, radius_m: int) -> Tuple[dict, dict]:
    """
    Convert raw Overpass JSON into:
      - `osm_local` (rich local metric geometry separated by category for 3D modeling)
      - `discovery` (structured summary of discovered named & notable surrounding features)
    """
    nodes: Dict[int, Tuple[float, float]] = {}
    for el in raw.get("elements", []):
        if el.get("type") == "node":
            nodes[el["id"]] = latlon_to_local_m(el["lat"], el["lon"], lat0, lon0)

    buildings = []
    roads = []
    bridges_viaducts = []
    railways = []
    waters = []
    parks_plazas = []
    nearby_pois = []

    named_registry: Dict[str, Dict[str, dict]] = {
        "waterways": {},
        "parks_plazas": {},
        "bridges_viaducts": {},
        "roads": {},
        "railways": {},
        "nearby_landmarks": {},
    }

    def register_feature(cat: str, name: str, center: Tuple[float, float], dist_m: float, span_m: float, subtype: str):
        key = name.strip() if name else f"未命名{subtype}"
        prev = named_registry[cat].get(key)
        if prev is None or span_m > prev["span_m"]:
            named_registry[cat][key] = {
                "name": key,
                "subtype": subtype,
                "direction": compass_direction(center[0], center[1]),
                "center_m": list(center),
                "distance_m": dist_m,
                "span_m": span_m,
            }

    for el in raw.get("elements", []):
        tags = el.get("tags", {})
        if not tags:
            continue
        el_name = tags.get("name:zh") or tags.get("name") or tags.get("name:en") or ""

        if el.get("type") == "node":
            if tags.get("tourism") and el_name:
                pt = nodes.get(el["id"])
                if pt:
                    d = round(math.hypot(pt[0], pt[1]), 1)
                    nearby_pois.append({"name": el_name, "type": tags["tourism"], "center_m": list(pt), "distance_m": d})
                    register_feature("nearby_landmarks", el_name, pt, d, 20.0, tags["tourism"])
            continue

        if el.get("type") != "way":
            continue
        pts = [nodes[nid] for nid in el.get("nodes", []) if nid in nodes]
        if len(pts) < 2:
            continue
        center, dist_m, span_m = _way_stats(pts)
        is_closed = len(pts) >= 4 and pts[0] == pts[-1]

        # 1. Buildings
        if "building" in tags and len(pts) >= 3:
            h = _est_height(tags)
            buildings.append({
                "id": el["id"],
                "name": el_name,
                "type": tags.get("building", "yes"),
                "est_height_m": round(h, 1),
                "center": list(center),
                "polygon": pts,
            })
            if el_name and dist_m > 20.0:
                register_feature("nearby_landmarks", el_name, center, dist_m, span_m, tags.get("building", "building"))

        # 2. Roads vs Bridges / Viaducts
        elif "highway" in tags:
            hw = tags["highway"]
            if hw in ("footway", "path", "steps", "cycleway", "service", "track") and not el_name and not tags.get("bridge"):
                continue
            is_bridge = str(tags.get("bridge", "")).lower() not in ("", "no") or str(tags.get("layer", "0")).lstrip("+") in ("1", "2", "3")
            lanes = 2
            try:
                lanes = int(str(tags.get("lanes", "")).split(";")[0])
            except Exception:
                if hw in ("motorway", "trunk", "primary"):
                    lanes = 6
                elif hw in ("secondary", "tertiary"):
                    lanes = 4
            item = {
                "id": el["id"],
                "name": el_name,
                "type": hw,
                "lanes": lanes,
                "layer": int(tags.get("layer", 0)) if str(tags.get("layer", "0")).lstrip("+-").isdigit() else (1 if is_bridge else 0),
                "is_bridge": is_bridge,
                "points": pts,
            }
            if is_bridge:
                bridges_viaducts.append(item)
                if el_name or span_m >= 35.0:
                    register_feature("bridges_viaducts", el_name or f"高架/桥梁_{hw}", center, dist_m, span_m, f"bridge/{hw}")
            else:
                roads.append(item)
                if el_name or hw in ("motorway", "trunk", "primary", "secondary"):
                    register_feature("roads", el_name or f"干道_{hw}", center, dist_m, span_m, hw)

        # 3. Railways & Transit
        elif "railway" in tags:
            rw = tags["railway"]
            if rw in ("rail", "highspeed", "light_rail", "tram", "platform"):
                railways.append({"id": el["id"], "name": el_name, "type": rw, "points": pts})
                if el_name or span_m >= 40.0:
                    register_feature("railways", el_name or f"轨道_{rw}", center, dist_m, span_m, rw)

        # 4. Waterways (rivers, lakes, canals)
        elif tags.get("natural") == "water" or "waterway" in tags:
            wtype = tags.get("waterway") or tags.get("water") or "water"
            w_width = 0.0
            try:
                w_width = float(str(tags.get("width", "0")).lower().replace("m", "").strip())
            except ValueError:
                w_width = 40.0 if wtype == "river" else 14.0
            waters.append({
                "id": el["id"],
                "name": el_name,
                "type": wtype,
                "is_polygon": is_closed,
                "est_width_m": w_width,
                "polygon": pts if is_closed else [],
                "points": pts,
            })
            if el_name or span_m >= 30.0:
                register_feature("waterways", el_name or f"水系_{wtype}", center, dist_m, span_m, wtype)

        # 5. Parks, Plazas, Gardens & Greenbelts
        elif tags.get("leisure") in ("park", "garden", "pitch", "plaza") or tags.get("landuse") in ("grass", "recreation_ground", "meadow", "forest", "plaza") or tags.get("place") == "square":
            ptype = tags.get("leisure") or tags.get("landuse") or tags.get("place") or "park"
            if len(pts) >= 3:
                parks_plazas.append({
                    "id": el["id"],
                    "name": el_name,
                    "type": ptype,
                    "center": list(center),
                    "polygon": pts,
                })
                if el_name or span_m >= 35.0:
                    register_feature("parks_plazas", el_name or f"绿地广场_{ptype}", center, dist_m, span_m, ptype)

    # Sort each discovered category by prominence (named first, then span)
    def top_items(d: Dict[str, dict], limit: int = 12) -> List[dict]:
        items = list(d.values())
        items.sort(key=lambda x: (0 if not x["name"].startswith("未命名") else 1, -x["span_m"]))
        return items[:limit]

    discovered_summary = {
        "place_name": place_name,
        "origin_lat": lat0,
        "origin_lon": lon0,
        "radius_m": radius_m,
        "counts": {
            "buildings": len(buildings),
            "roads": len(roads),
            "bridges_viaducts": len(bridges_viaducts),
            "railways": len(railways),
            "waters": len(waters),
            "parks_plazas": len(parks_plazas),
        },
        "discovered_surroundings": {
            "waterways": top_items(named_registry["waterways"], 8),
            "parks_plazas": top_items(named_registry["parks_plazas"], 10),
            "bridges_viaducts": top_items(named_registry["bridges_viaducts"], 10),
            "roads": top_items(named_registry["roads"], 12),
            "railways": top_items(named_registry["railways"], 8),
            "nearby_landmarks": top_items(named_registry["nearby_landmarks"], 10),
        },
    }

    osm_local = {
        "origin_lat": lat0,
        "origin_lon": lon0,
        "radius_m": radius_m,
        "place_name": place_name,
        "buildings": buildings,
        "roads": roads,
        "bridges_viaducts": bridges_viaducts,
        "railways": railways,
        "waters": waters,
        "parks_plazas": parks_plazas,
    }
    return osm_local, discovered_summary


def render_discovery_markdown(summary: dict, resolved_display: str) -> str:
    lines = [
        f"# 自动周边配套扫描报告：{summary['place_name']}",
        "",
        f"- **解析定位**：`{resolved_display}`",
        f"- **中心原点**：`({summary['origin_lat']:.6f}, {summary['origin_lon']:.6f})` | **扫描半径**：`{summary['radius_m']} m`",
        f"- **原始地理要素统计**：建筑 `{summary['counts']['buildings']}`、道路 `{summary['counts']['roads']}`、桥梁/高架 `{summary['counts']['bridges_viaducts']}`、铁路/轨交 `{summary['counts']['railways']}`、水系 `{summary['counts']['waters']}`、公园/广场 `{summary['counts']['parks_plazas']}`",
        "",
        "> **建什么由真实搜索结果决定**：请把下方扫描到的真实周边配套（以及抖音/小红书/B站/百度/谷歌补充查到的配套）写入 `blueprint.json -> discovered_surroundings`，并在建模阶段全部落实，绝不遗漏！",
        "",
    ]
    cat_titles = [
        ("waterways", "1. 周边河流 / 湖泊 / 水系"),
        ("parks_plazas", "2. 周边公园 / 广场 / 绿地"),
        ("bridges_viaducts", "3. 周边高架桥 / 跨河桥 / 匝道"),
        ("roads", "4. 周边市政主干道与公路"),
        ("railways", "5. 周边铁路 / 有轨电车 / 站场"),
        ("nearby_landmarks", "6. 紧邻地标与配套建筑"),
    ]
    ds = summary["discovered_surroundings"]
    for key, title in cat_titles:
        items = ds.get(key, [])
        lines.append(f"## {title}")
        if not items:
            lines.append("- *(当前 OSM 半径内未标注，建议结合抖音/小红书/百度/卫星图二次确认)*")
        else:
            for it in items:
                lines.append(
                    f"- **{it['name']}** (`{it['subtype']}`) — 位于 **{it['direction']}**，距中心约 `{it['distance_m']} m`，尺度/跨度约 `{it['span_m']} m`"
                )
        lines.append("")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Auto-discover real surrounding facilities around ANY place on Earth.")
    parser.add_argument("--place", type=str, default="", help="Place name to geocode & scan (e.g. '广州塔', '长治东站')")
    parser.add_argument("--lat", type=float, default=None, help="Optional explicit latitude")
    parser.add_argument("--lon", type=float, default=None, help="Optional explicit longitude")
    parser.add_argument("--radius", type=int, default=600, help="Surrounding scan radius in meters (default 600)")
    parser.add_argument("--out", type=str, default="./site_data", help="Output directory")
    args = parser.parse_args()

    os.makedirs(args.out, exist_ok=True)
    if args.lat is not None and args.lon is not None:
        lat, lon = args.lat, args.lon
        display = args.place or f"{lat:.5f}, {lon:.5f}"
    elif args.place:
        print(f"[discover_context] Geocoding '{args.place}'...", flush=True)
        lat, lon, display = geocode_place(args.place)
        print(f"[discover_context] Resolved -> ({lat:.6f}, {lon:.6f}) {display}", flush=True)
    else:
        raise SystemExit("Provide either --place '<名称>' or --lat <LAT> --lon <LON>.")

    print(f"[discover_context] Querying OpenStreetMap within {args.radius}m...", flush=True)
    raw = fetch_overpass_context(lat, lon, args.radius)
    osm_local, summary = parse_discovered_context(raw, lat, lon, args.place or display, args.radius)

    osm_path = os.path.join(args.out, "osm_local.json")
    disc_json = os.path.join(args.out, "context_discovery.json")
    disc_md = os.path.join(args.out, "context_discovery.md")

    with open(osm_path, "w", encoding="utf-8") as f:
        json.dump(osm_local, f, ensure_ascii=False, indent=2)
    with open(disc_json, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    with open(disc_md, "w", encoding="utf-8") as f:
        f.write(render_discovery_markdown(summary, display))

    print(f"[discover_context] Saved: {disc_md}")
    print(f"[discover_context] Saved: {disc_json}")
    print(f"[discover_context] Saved: {osm_path}")
    print(f"[discover_context] Counts: {summary['counts']}")


if __name__ == "__main__":
    main()
