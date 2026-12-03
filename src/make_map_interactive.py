import json
from pathlib import Path

data = json.loads(Path("data/processed/full_audit_payload.json").read_text())

W, H = 560, 460
min_lon, max_lon, min_lat, max_lat = 144.32, 145.95, -38.52, -37.38
proj_x = lambda lon: ((lon - min_lon) / (max_lon - min_lon)) * W
proj_y = lambda lat: H - ((lat - min_lat) / (max_lat - min_lat)) * H
km_to_px = lambda km: (km / 88.0) * (W / (max_lon - min_lon))

parts = [
    f'<svg id="melb-svg-map" viewBox="0 0 {W} {H}" width="100%" style="background:#F8FAFC;border:1px solid #D5DFDA;display:block;">'
]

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
    name = st["location_name"]
    cx, cy = proj_x(st["longitude"]), proj_y(st["latitude"])
    r5, r10 = km_to_px(5), km_to_px(10)
    ok = st["meets_75pct_benchmark"]
    uptime_pct = st["adjusted_uptime_pct"]
    gap_days = st["max_gap_days"]
    status_txt = f"{uptime_pct:.1f}% uptime · longest gap {gap_days}d ({'≥75% Compliant' if ok else 'Below 75% Benchmark'})"

    parts.append(f'<g class="station-node" data-name="{name}" data-info="{status_txt}" style="cursor:pointer;">')
    if ok:
        parts.append(f'<circle class="ring-10" cx="{cx:.1f}" cy="{cy:.1f}" r="{r10:.1f}" fill="#D90368" fill-opacity="0.14" stroke="#D90368" stroke-width="0.7"/>')
        parts.append(f'<circle class="ring-5" cx="{cx:.1f}" cy="{cy:.1f}" r="{r5:.1f}" fill="#D90368" fill-opacity="0.24" stroke="#D90368" stroke-width="0.9"/>')
        parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="4" fill="#0E1F2F"/>')
    else:
        parts.append(f'<circle class="ring-10" cx="{cx:.1f}" cy="{cy:.1f}" r="{r10:.1f}" fill="#D90368" fill-opacity="0.03" stroke="#D90368" stroke-width="1.3" stroke-dasharray="3,3"/>')
        parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="4" fill="#FFFFFF" stroke="#D90368" stroke-width="2"/>')

    anchor = "end" if name == "Footscray" else "start"
    dx = -7 if anchor == "end" else 7
    color = "#0E1F2F" if ok else "#D90368"
    parts.append(f'<text text-anchor="{anchor}" x="{cx+dx:.1f}" y="{cy+3:.1f}" font-family="Atkinson Hyperlegible Mono, monospace" font-size="9.5" font-weight="600" fill="{color}">{name}</text>')
    parts.append('</g>')

parts.append(f'<g id="map-legend" transform="translate(16, 395)"><circle cx="24" cy="24" r="{km_to_px(10):.1f}" fill="#D90368" fill-opacity="0.16" stroke="#D90368" stroke-width="0.7"/><circle cx="24" cy="24" r="${km_to_px(5):.1f}" fill="#D90368" fill-opacity="0.26"/><text x="84" y="20" font-family="Atkinson Hyperlegible Mono, monospace" font-size="9.5" fill="#0E1F2F">5 km &amp; 10 km buffers (&ge;75% site)</text><text x="84" y="34" font-family="Atkinson Hyperlegible Mono, monospace" font-size="9.5" fill="#D90368">Dashed ring: &lt;75% offline site</text></g></svg>')
parts.append('<div id="station-readout" style="font-family:\'Atkinson Hyperlegible Mono\',monospace;font-size:0.78rem;padding:0.5rem 0.75rem;margin-top:0.5rem;background:#F8FAFC;border:1px solid #D5DFDA;color:#0E1F2F;">Tap any station circle on the map to bring its 5 km / 10 km buffer to the front.</div>')

interactive_js = """
<script>
document.querySelectorAll("#melb-svg-map .station-node").forEach(node => {
  node.addEventListener("click", () => {
    const svg = document.getElementById("melb-svg-map");
    const legend = document.getElementById("map-legend");
    document.querySelectorAll("#melb-svg-map .station-node").forEach(n => {
      n.querySelectorAll("circle.ring-10, circle.ring-5").forEach(c => c.setAttribute("stroke-width", "0.8"));
    });
    node.querySelectorAll("circle.ring-10, circle.ring-5").forEach(c => c.setAttribute("stroke-width", "2.2"));
    svg.insertBefore(node, legend);
    document.getElementById("station-readout").innerHTML = "<strong>" + node.dataset.name + " (PM2.5)</strong> &middot; " + node.dataset.info;
  });
});
</script>
"""

html = Path("index.html").read_text()
start = html.index("<svg viewBox=\"0 0 560 460\"")
end = html.index("</svg>", start) + 6
html = html[:start] + "\n".join(parts) + html[end:]
html = html.replace("</body>", interactive_js + "\n</body>")
Path("index.html").write_text(html)
print("Updated index.html with tappable bring-to-front station buffers!")
