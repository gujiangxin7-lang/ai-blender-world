"""
fetch_osm.py — Free OpenStreetMap Footprint & Road Fetcher + 2D Site Verification Map.

Standalone standard-library Python script (NO API key required, zero mandatory pip installs!).
Queries Overpass API around a real (lat, lon), projects buildings & roads into local metric (X, Y)
coordinates centered at (0, 0), saves `osm_local.json`, and generates `site_check_v1.svg`
(plus `site_check_v1.png` if Pillow is installed) so you can verify 2D footprints before 3D modeling.

Usage:
  python scripts/fetch_osm.py --lat 36.221 --lon 113.178 --radius 450 --out ./site_data
"""

from __future__ import annotations

import argparse
import json
import math
import os
import urllib.parse
import urllib.request
from typing import Dict, List, Tuple


OVERPASS_URLS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
]


def latlon_to_local_m(lat: float, lon: float, lat0: float, lon0: float) -> Tuple[float, float]:
    """Equirectangular local tangent-plane projection in meters."""
    r_earth = 6378137.0
    x = math.radians(lon - lon0) * r_earth * math.cos(math.radians(lat0))
    y = math.radians(lat - lat0) * r_earth
    return (round(x, 2), round(y, 2))


def query_overpass(lat: float, lon: float, radius: int) -> dict:
    ql = f"""
    [out:json][timeout:25];
    (
      way["building"](around:{radius},{lat},{lon});
      way["highway"](around:{radius},{lat},{lon});
      way["railway"](around:{radius},{lat},{lon});
      way["natural"="water"](around:{radius},{lat},{lon});
    );
    (._;>;);
    out body;
    """
    payload = urllib.parse.urlencode({"data": ql}).encode("utf-8")
    last_err = None
    for url in OVERPASS_URLS:
        try:
            req = urllib.request.Request(
                url,
                data=payload,
                headers={"User-Agent": "ai-blender-world/1.0 (OSM site fetcher)"},
            )
            with urllib.request.urlopen(req, timeout=30) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except Exception as exc:
            last_err = exc
    raise RuntimeError(f"Overpass API failed: {last_err}")


def parse_osm(raw: dict, lat0: float, lon0: float) -> dict:
    nodes: Dict[int, Tuple[float, float]] = {}
    for el in raw.get("elements", []):
        if el.get("type") == "node":
            nodes[el["id"]] = latlon_to_local_m(el["lat"], el["lon"], lat0, lon0)

    buildings, roads, railways, waters = [], [], [], []
    for el in raw.get("elements", []):
        if el.get("type") != "way":
            continue
        pts = [nodes[nid] for nid in el.get("nodes", []) if nid in nodes]
        if len(pts) < 2:
            continue
        tags = el.get("tags", {})
        if "building" in tags and len(pts) >= 3:
            levels = 3
            try:
                levels = int(float(tags.get("building:levels", 3)))
            except Exception:
                pass
            xs = [p[0] for p in pts]
            ys = [p[1] for p in pts]
            buildings.append({
                "id": el["id"],
                "name": tags.get("name", ""),
                "type": tags.get("building", "yes"),
                "levels": levels,
                "est_height_m": round(levels * 3.6, 1),
                "center": [round(sum(xs) / len(xs), 2), round(sum(ys) / len(ys), 2)],
                "size": [round(max(xs) - min(xs), 2), round(max(ys) - min(ys), 2)],
                "polygon": pts,
            })
        elif "railway" in tags:
            railways.append({"id": el["id"], "type": tags["railway"], "points": pts})
        elif "highway" in tags:
            roads.append({"id": el["id"], "type": tags["highway"], "name": tags.get("name", ""), "points": pts})
        elif tags.get("natural") == "water":
            waters.append({"id": el["id"], "name": tags.get("name", ""), "polygon": pts})

    return {
        "origin": {"lat": lat0, "lon": lon0},
        "counts": {
            "buildings": len(buildings),
            "roads": len(roads),
            "railways": len(railways),
            "waters": len(waters),
        },
        "buildings": buildings,
        "roads": roads,
        "railways": railways,
        "waters": waters,
    }


def write_svg_check_map(data: dict, radius: int, svg_path: str) -> None:
    """Write a crisp 2D verification overlay (`site_check_v1.svg`) with zero external dependencies."""
    size = 1000
    scale = (size * 0.46) / max(50, radius)

    def to_px(x: float, y: float) -> Tuple[float, float]:
        return (size * 0.5 + x * scale, size * 0.5 - y * scale)

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 {size} {size}">',
        '<rect width="100%" height="100%" fill="#11161f"/>',
        f'<circle cx="{size/2}" cy="{size/2}" r="{radius*scale:.1f}" fill="none" stroke="#283447" stroke-dasharray="6,6"/>',
    ]

    for w in data["waters"]:
        pstr = " ".join(f"{to_px(x, y)[0]:.1f},{to_px(x, y)[1]:.1f}" for x, y in w["polygon"])
        lines.append(f'<polygon points="{pstr}" fill="#1f4e79" opacity="0.7"/>')

    for r in data["roads"]:
        pstr = " ".join(f"{to_px(x, y)[0]:.1f},{to_px(x, y)[1]:.1f}" for x, y in r["points"])
        lines.append(f'<polyline points="{pstr}" fill="none" stroke="#4a90e2" stroke-width="2.5" opacity="0.65"/>')

    for rl in data["railways"]:
        pstr = " ".join(f"{to_px(x, y)[0]:.1f},{to_px(x, y)[1]:.1f}" for x, y in rl["points"])
        lines.append(f'<polyline points="{pstr}" fill="none" stroke="#f5a623" stroke-width="3.0" stroke-dasharray="8,4"/>')

    for b in data["buildings"]:
        pstr = " ".join(f"{to_px(x, y)[0]:.1f},{to_px(x, y)[1]:.1f}" for x, y in b["polygon"])
        lines.append(f'<polygon points="{pstr}" fill="#e67e22" fill-opacity="0.55" stroke="#ffd180" stroke-width="1.2"/>')
        if b["name"]:
            cx, cy = to_px(b["center"][0], b["center"][1])
            lines.append(
                f'<text x="{cx:.1f}" y="{cy:.1f}" fill="#ffffff" font-size="11" text-anchor="middle" font-family="sans-serif">{b["name"]}</text>'
            )

    # Origin crosshair
    lines.append(f'<circle cx="{size/2}" cy="{size/2}" r="6" fill="#ff3b30"/>')
    lines.append(
        f'<text x="20" y="34" fill="#d9e2ec" font-size="16" font-family="sans-serif">'
        f'Site Check v1 | Origin ({data["origin"]["lat"]}, {data["origin"]["lon"]}) | '
        f'Buildings: {data["counts"]["buildings"]} | Roads: {data["counts"]["roads"]} | Rail: {data["counts"]["railways"]}'
        f'</text>'
    )
    lines.append("</svg>")

    with open(svg_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


def main() -> None:
    parser = argparse.ArgumentParser(description="Fetch free OSM footprints & roads for ai-blender-world.")
    parser.add_argument("--lat", type=float, required=True, help="Center latitude (WGS84)")
    parser.add_argument("--lon", type=float, required=True, help="Center longitude (WGS84)")
    parser.add_argument("--radius", type=int, default=450, help="Search radius in meters (default 450)")
    parser.add_argument("--out", type=str, default="./site_data", help="Output folder")
    args = parser.parse_args()

    os.makedirs(args.out, exist_ok=True)
    print(f"[fetch_osm] Querying OSM around ({args.lat}, {args.lon}) r={args.radius}m ...")
    raw = query_overpass(args.lat, args.lon, args.radius)
    parsed = parse_osm(raw, args.lat, args.lon)

    json_path = os.path.join(args.out, "osm_local.json")
    svg_path = os.path.join(args.out, "site_check_v1.svg")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(parsed, f, ensure_ascii=False, indent=2)
    write_svg_check_map(parsed, args.radius, svg_path)

    print(f"[fetch_osm] Saved {json_path} ({parsed['counts']})")
    print(f"[fetch_osm] Saved 2D verification map: {svg_path}")


if __name__ == "__main__":
    main()
