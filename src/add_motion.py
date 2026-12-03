from pathlib import Path

html = Path("index.html").read_text()

# 1. Add tactile motion CSS (staggered SVG pop-in, magnetic hover cards, sticky glass nav, live pulse dot)
motion_css = """
  .tabs { position: sticky; top: 0; z-index: 500; background: rgba(246, 248, 247, 0.92); backdrop-filter: blur(8px); padding-top: 0.65rem; }
  .kpi-strip { display: grid; grid-template-columns: repeat(4, 1fr); gap: 0.9rem; margin-bottom: 1.4rem; }
  @media (max-width: 820px) { .kpi-strip { grid-template-columns: 1fr 1fr; } }
  .kpi-box { background: #FFFFFF; border: 1px solid #D5DFDA; padding: 0.9rem 1.1rem; transition: transform 0.22s cubic-bezier(0.22,1,0.36,1), box-shadow 0.22s ease; }
  .kpi-box:hover { transform: translateY(-3px); box-shadow: 0 10px 24px rgba(14,31,47,0.08); border-color: #0E1F2F; }
  .kpi-num { font-family: 'Space Mono', monospace; font-size: 1.55rem; font-weight: 700; color: #0E1F2F; }
  .kpi-num.alert { color: #D90368; }
  .kpi-cap { font-size: 0.8rem; color: #4A5E6D; margin-top: 0.15rem; }
  .live-dot { display: inline-block; width: 8px; height: 8px; border-radius: 50%; background: #D90368; margin-right: 7px; animation: pulseRing 1.8s infinite; }
  @keyframes pulseRing { 0% { box-shadow: 0 0 0 0 rgba(217,3,104,0.65); } 70% { box-shadow: 0 0 0 8px rgba(217,3,104,0); } 100% { box-shadow: 0 0 0 0 rgba(217,3,104,0); } }
  svg rect, svg circle { transition: transform 0.25s ease, opacity 0.25s ease, r 0.15s ease; }
  svg circle:hover { r: 5.5; stroke: #0E1F2F; stroke-width: 1.5; cursor: crosshair; }
  .slider-box { background: #F8FAFC; border: 1px solid #D5DFDA; padding: 0.75rem 1rem; margin-bottom: 1rem; display: flex; align-items: center; gap: 1rem; flex-wrap: wrap; }
</style>
"""
html = html.replace("</style>", motion_css)

# 2. Add pulsing live indicator + animated KPI roll-up strip above the tabs
kpi_strip_html = """
  <div class="kpi-strip">
    <div class="kpi-box"><div class="kpi-num alert" data-target="17.3" data-suffix="%">0.0%</div><div class="kpi-cap">Footscray PM2.5 annual uptime</div></div>
    <div class="kpi-box"><div class="kpi-num" data-target="300.5" data-suffix="d">0.0d</div><div class="kpi-cap">Longest single channel blackout</div></div>
    <div class="kpi-box"><div class="kpi-num" data-target="54.6" data-suffix=" km">0.0 km</div><div class="kpi-cap">Max SA2 distance to &ge;75% monitor</div></div>
    <div class="kpi-box"><div class="kpi-num alert" data-target="35.4" data-suffix="%">0.0%</div><div class="kpi-cap">Box Hill elevated-hour IDW error</div></div>
  </div>
  <nav class="tabs">
"""
html = html.replace('<div class="kicker">', '<div class="kicker"><span class="live-dot"></span>')
html = html.replace('  <nav class="tabs">', kpi_strip_html)

# 3. Add interactive Uptime Cutoff Slider (50% - 95%) inside Tab 02
slider_html = """
      <div class="slider-box">
        <label for="uptime-slider" style="font-family:'Space Mono',monospace;font-size:0.8rem;font-weight:700;">Reliability Cutoff: <span id="cutoff-val" style="color:#D90368;">75%</span></label>
        <input id="uptime-slider" type="range" min="0" max="3" step="1" value="1" style="accent-color:#D90368;cursor:pointer;" />
        <span id="cutoff-stats" style="font-family:'Space Mono',monospace;font-size:0.78rem;color:#0E1F2F;">6 qualifying metro stations · 12.75 km pop-weighted mean distance</span>
      </div>
      <div class="grid-map">
"""
html = html.replace('      <div class="grid-map">', slider_html)

# 4. Add animated counter roll-up, scatter hover HUD, and live slider controller
motion_js = """
<script>
(function() {
  // Smooth KPI number roll-up animation
  document.querySelectorAll(".kpi-num[data-target]").forEach(el => {
    const target = parseFloat(el.dataset.target), suffix = el.dataset.suffix || "", steps = 32;
    let step = 0;
    const timer = setInterval(() => {
      step++;
      const ease = 1 - Math.pow(1 - step / steps, 3);
      el.textContent = (target * ease).toFixed(1) + suffix;
      if (step >= steps) { el.textContent = target.toFixed(1) + suffix; clearInterval(timer); }
    }, 24);
  });

  // Scatter point hover HUD across Tabs 03 & 04
  const hud = document.getElementById("hover-hud");
  document.addEventListener("mousemove", e => {
    if (e.target && e.target.tagName === "circle" && hud) {
      const idwBox = e.target.closest("#idw-scatter");
      const o3Box = e.target.closest("#scatter-alph, #scatter-moor");
      if (idwBox) {
        const cx = parseFloat(e.target.getAttribute("cx")), cy = parseFloat(e.target.getAttribute("cy"));
        const actual = (((cx - 42) / 280) * 35).toFixed(1);
        const pred = (((298 - cy) / 280) * 35).toFixed(1);
        hud.innerHTML = `<strong>Hourly Observation</strong><br>Actual PM2.5: <strong>${actual} ug/m3</strong><br>IDW Predicted: <strong>${pred} ug/m3</strong>`;
        hud.style.opacity = "1"; hud.style.left = (e.clientX + 14) + "px"; hud.style.top = (e.clientY - 38) + "px";
      } else if (o3Box) {
        const cx = parseFloat(e.target.getAttribute("cx")), cy = parseFloat(e.target.getAttribute("cy"));
        const temp = (((cx - 44) / 296) * 42).toFixed(1);
        const o3 = (((316 - cy) / 296) * 70).toFixed(1);
        hud.innerHTML = `<strong>Paired Hourly Reading</strong><br>Temp (DBT): <strong>${temp} &deg;C</strong><br>Ozone (O3): <strong>${o3} ppb</strong>`;
        hud.style.opacity = "1"; hud.style.left = (e.clientX + 14) + "px"; hud.style.top = (e.clientY - 38) + "px";
      }
    }
  });
  document.addEventListener("mouseout", e => {
    if (e.target && e.target.tagName === "circle" && hud) hud.style.opacity = "0";
  });

  // Interactive Reliability Cutoff Slider (50%, 75%, 90%, 95%)
  const slider = document.getElementById("uptime-slider");
  if (slider && typeof DATA !== "undefined") {
    const levels = DATA.sensitivity;
    const uptimes = {};
    DATA.uptime.filter(u => u.parameter_name === "PM2.5").forEach(u => { uptimes[u.location_name] = u.adjusted_uptime_pct; });

    slider.addEventListener("input", () => {
      const item = levels[parseInt(slider.value, 10)];
      document.getElementById("cutoff-val").textContent = item.threshold_pct + "%";
      document.getElementById("cutoff-stats").textContent =
        `${item.qualifying_metro_sites} qualifying metro stations · ${item.pop_weighted_mean_km} km pop-weighted mean distance (max ${item.max_sa2_km} km)`;

      document.querySelectorAll("#melb-svg-map .station-node").forEach(node => {
        const pct = uptimes[node.dataset.name] || 0;
        const pass = pct >= item.threshold_pct;
        node.style.opacity = pass ? "1" : "0.28";
      });
    });
  }
})();
</script>
"""

html = html.replace("</body>", motion_js + "\n</body>")
Path("index.html").write_text(html)
print("Injected live KPI roll-ups, scatter HUD tooltips, sticky nav, and threshold slider into index.html!")
