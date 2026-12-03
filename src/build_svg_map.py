import json
from pathlib import Path

data = json.loads(Path("data/processed/full_audit_payload.json").read_text())

W, H = 560, 460
min_lon, max_lon, min_lat, max_lat = 144.32, 145.95, -38.52, -37.38
proj_x = lambda lon: ((lon - min_lon) / (max_lon - min_lon)) * W
proj_y = lambda lat: H - ((lat - min_lat) / (max_lat - min_lat)) * H
km_to_px = lambda km: (km / 88.0) * (W / (max_lon - min_lon))

parts = [f'<svg viewBox="0 0 {W} {H}" width="100%" style="background:#F8FAFC;border:1px solid #D5DFDA;display:block;">']

for feat in data["sa2_geojson"]["features"]:
    geom = feat["geometry"]
    polys = [geom["coordinates"]] if geom["type"] == "Polygon" else geom["coordinates"]
    for poly in polys:
        ring = poly[0]
        if ring and isinstance(ring[0][0], list):
            ring = ring[0]
        pts = " ".join(f"{'M' if i == 0 else 'L'}{proj_x(p[0]):.1f},{proj_y(p[1]):.1f}" for i, p in enumerate(ring))
        parts.append(f'<path d="{pts} Z" fill="#E2E8F0" stroke="#FFFFFF" stroke-width="0.6"/>')

for st in [u for u in data["uptime"] if u["parameter_name"] == "PM2.5"]:
    cx, cy = proj_x(st["longitude"]), proj_y(st["latitude"])
    r5, r10 = km_to_px(5), km_to_px(10)
    ok = st["meets_75pct_benchmark"]
    if ok:
        parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r10:.1f}" fill="#D90368" fill-opacity="0.14" stroke="#D90368" stroke-width="0.6"/>')
        parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r5:.1f}" fill="#D90368" fill-opacity="0.24" stroke="#D90368" stroke-width="0.8"/>')
        parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="3.5" fill="#0E1F2F"/>')
    else:
        parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r10:.1f}" fill="none" stroke="#D90368" stroke-width="1.2" stroke-dasharray="3,3"/>')
        parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="3.5" fill="#FFFFFF" stroke="#D90368" stroke-width="1.8"/>')
    color = "#0E1F2F" if ok else "#D90368"
    parts.append(f'<text x="{cx+6:.1f}" y="{cy+3:.1f}" font-family="Atkinson Hyperlegible Mono, monospace" font-size="9.5" font-weight="600" fill="{color}">{st["location_name"]}</text>')

parts.append(f'<g transform="translate(16, 395)"><circle cx="24" cy="24" r="{km_to_px(10):.1f}" fill="#D90368" fill-opacity="0.16" stroke="#D90368" stroke-width="0.7"/><circle cx="24" cy="24" r="{km_to_px(5):.1f}" fill="#D90368" fill-opacity="0.26"/><text x="58" y="20" font-family="Atkinson Hyperlegible Mono, monospace" font-size="9.5" fill="#0E1F2F">5 km &amp; 10 km buffers (&ge;75% site)</text><text x="58" y="34" font-family="Atkinson Hyperlegible Mono, monospace" font-size="9.5" fill="#D90368">Dashed ring: &lt;75% offline site</text></g></svg>')

svg_map = "\n".join(parts)
html = Path("index.html").read_text()
html = html.replace('<div id="map"></div>', svg_map)
Path("index.html").write_text(html)
print("Injected static SVG map directly into index.html! Path count:", svg_map.count("<path"))
