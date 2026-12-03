from pathlib import Path

html = Path("index.html").read_text()

# 1. Add tactile CSS transitions, hover states, and floating cursor tooltip HUD
interactive_css = """
  .card { transition: transform 0.2s ease, box-shadow 0.2s ease; }
  .card:hover { box-shadow: 0 8px 24px rgba(14, 31, 47, 0.06); }
  .tab, .btn { transition: all 0.16s ease; }
  .tab:hover, .btn:hover { transform: translateY(-1px); box-shadow: 0 3px 8px rgba(14, 31, 47, 0.1); }
  .panel.active { animation: fadeSlide 0.28s ease-out; }
  @keyframes fadeSlide { from { opacity: 0; transform: translateY(6px); } to { opacity: 1; transform: translateY(0); } }
  #hover-hud {
    position: fixed; pointer-events: none; z-index: 9999;
    background: #0E1F2F; color: #FFFFFF;
    font-family: 'Space Mono', monospace; font-size: 0.74rem;
    padding: 0.45rem 0.7rem; border-radius: 3px;
    box-shadow: 0 6px 18px rgba(14,31,47,0.22);
    opacity: 0; transition: opacity 0.1s ease; max-width: 290px; line-height: 1.4;
  }
  .sa2-poly { transition: fill 0.15s ease, fill-opacity 0.15s ease; cursor: pointer; }
  .sa2-poly:hover { fill: #94A3B8 !important; fill-opacity: 0.75 !important; }
  .search-bar {
    display: flex; gap: 0.5rem; align-items: center; margin-bottom: 0.75rem; flex-wrap: wrap;
  }
  .search-input {
    font-family: 'Space Mono', monospace; font-size: 0.8rem;
    padding: 0.38rem 0.7rem; border: 1px solid #0E1F2F; background: #FFFFFF; color: #0E1F2F; width: 240px;
  }
</style>
"""

html = html.replace("</style>", interactive_css)
html = html.replace("<body>", '<body>\n<div id="hover-hud"></div>')

# 2. Add interactive Suburb Search + Live Sightline controls above the Map
map_controls = """
          <div class="search-bar">
            <input id="sa2-search" class="search-input" type="text" placeholder="Search suburb (e.g. Clayton)..." list="sa2-list" />
            <datalist id="sa2-list"></datalist>
            <button id="clear-sa2" class="btn">Reset</button>
          </div>
          <svg id="melb-svg-map"
"""
html = html.replace('<svg id="melb-svg-map"', map_controls)

# 3. Add rich client-side interactivity: HUD tooltips, suburb spotlight + sightline, and heatmap hover
live_js = """
<script>
(function() {
  const hud = document.getElementById("hover-hud");
  const showHud = (e, htmlText) => {
    hud.innerHTML = htmlText;
    hud.style.opacity = "1";
    hud.style.left = Math.min(window.innerWidth - 305, e.clientX + 14) + "px";
    hud.style.top = Math.max(10, e.clientY - 38) + "px";
  };
  const hideHud = () => { hud.style.opacity = "0"; };

  // Populate SA2 suburb search datalist & bind polygon hover/search spotlight
  const svg = document.getElementById("melb-svg-map");
  if (svg && typeof DATA !== "undefined") {
    const pm25Lookup = {};
    DATA.blindspots.filter(b => b.parameter_name === "PM2.5").forEach(b => { pm25Lookup[b.sa2_name] = b; });

    const dl = document.getElementById("sa2-list");
    Object.keys(pm25Lookup).sort().forEach(name => {
      const opt = document.createElement("option");
      opt.value = name;
      dl.appendChild(opt);
    });

    // Attach metadata to each SA2 path in order of features
    const paths = svg.querySelectorAll("path");
    let pIdx = 0;
    DATA.sa2_geojson.features.forEach(f => {
      const props = f.properties;
      const polys = f.geometry.type === "Polygon" ? [f.geometry.coordinates] : f.geometry.coordinates;
      polys.forEach(() => {
        const el = paths[pIdx++];
        if (!el) return;
        el.classList.add("sa2-poly");
        el.dataset.sa2 = props.sa2;
        el.addEventListener("mousemove", e => {
          showHud(e, `<strong>${props.sa2}</strong><br>2025 Pop: ${props.pop.toLocaleString()}<br>Nearest &ge;75% PM2.5: ${props.station} (${props.km} km)`);
        });
        el.addEventListener("mouseleave", hideHud);
        el.addEventListener("click", () => {
          document.getElementById("sa2-search").value = props.sa2;
          spotlightSuburb(props.sa2);
        });
      });
    });

    const minLon = 144.32, maxLon = 145.95, minLat = -38.52, maxLat = -37.38, W = 560, H = 460;
    const projX = lon => ((lon - minLon) / (maxLon - minLon)) * W;
    const projY = lat => H - ((lat - minLat) / (maxLat - minLat)) * H;
    const stationCoords = {};
    DATA.uptime.filter(u => u.parameter_name === "PM2.5").forEach(u => {
      stationCoords[u.location_name] = [projX(u.longitude), projY(u.latitude)];
    });

    function spotlightSuburb(name) {
      svg.querySelectorAll(".spotlight-el").forEach(e => e.remove());
      paths.forEach(p => {
        if (p.dataset.sa2 && p.dataset.sa2.toLowerCase() === name.toLowerCase()) {
          p.style.fill = "#D90368";
          p.style.fillOpacity = "0.55";
          const bb = p.getBBox();
          const cx = bb.x + bb.width / 2, cy = bb.y + bb.height / 2;
          const info = pm25Lookup[p.dataset.sa2];
          if (info && stationCoords[info.nearest_reliable_station]) {
            const [sx, sy] = stationCoords[info.nearest_reliable_station];
            const line = document.createElementNS("http://w3.org", "line");
            line.setAttribute("x1", cx); line.setAttribute("y1", cy);
            line.setAttribute("x2", sx); line.setAttribute("y2", sy);
            line.setAttribute("stroke", "#0E1F2F"); line.setAttribute("stroke-width", "1.8");
            line.setAttribute("stroke-dasharray", "4,3"); line.classList.add("spotlight-el");
            svg.appendChild(line);
            document.getElementById("station-readout").innerHTML =
              `<strong>${info.sa2_name}</strong> (${info.erp_2025.toLocaleString()} pop) &rarr; Nearest &ge;75% PM2.5: <strong>${info.nearest_reliable_station}</strong> (<strong>${info.dist_to_station_km} km</strong> away)`;
          }
        } else {
          p.style.fill = "";
          p.style.fillOpacity = "";
        }
      });
    }

    document.getElementById("sa2-search").addEventListener("input", e => spotlightSuburb(e.target.value));
    document.getElementById("clear-sa2").addEventListener("click", () => {
      document.getElementById("sa2-search").value = "";
      spotlightSuburb("");
      document.getElementById("station-readout").textContent = "Tap any station circle or suburb polygon to inspect coverage and distance.";
    });
  }

  // Hover tooltips on Heatmap cells
  document.addEventListener("mousemove", e => {
    if (e.target && e.target.tagName === "rect" && e.target.closest("#heatmap-marginal")) {
      const w = parseFloat(e.target.getAttribute("width"));
      if (w > 40 && w < 50) {
        const txt = e.target.nextElementSibling ? e.target.nextElementSibling.textContent : "";
        const rowY = e.target.getAttribute("y");
        let chName = "";
        e.target.parentElement.querySelectorAll("text").forEach(t => {
          if (Math.abs(parseFloat(t.getAttribute("y")) - (parseFloat(rowY) + 14)) < 2 && t.getAttribute("text-anchor") === "end") {
            chName = t.textContent;
          }
        });
        if (chName) showHud(e, `<strong>${chName}</strong><br>Monthly Adjusted Uptime: <strong>${txt}</strong>`);
      }
    }
  });
  document.addEventListener("mouseout", e => {
    if (e.target && e.target.closest && e.target.closest("#heatmap-marginal")) hideHud();
  });
})();
</script>
"""

html = html.replace("</body>", live_js + "\n</body>")
Path("index.html").write_text(html)
print("Upgraded index.html with live cursor HUD, suburb search + sightline spotlight, and interactive transitions!")
