import json
from pathlib import Path

payload = json.loads(Path("data/processed/full_audit_payload.json").read_text())

p1 = """<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8" /><meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>What Melbourne’s Air-Quality Network Cannot See — 2025 Audit</title>
<link href="https://googleapis.com" rel="stylesheet">
<link rel="stylesheet" href="https://unpkg.com" />
<script src="https://unpkg.com"></script>
<style>
  :root { --bg: #F6F8F7; --surface: #FFFFFF; --ink: #0E1F2F; --muted: #4A5E6D; --rule: #D5DFDA; --magenta: #D90368; --seasonal: #CBD5E1; }
  * { box-sizing: border-box; }
  body { margin: 0; background: var(--bg); color: var(--ink); font-family: 'Atkinson Hyperlegible Next', sans-serif; line-height: 1.55; padding: 2rem 1.5rem 4rem; }
  .container { max-width: 1120px; margin: 0 auto; }
  header { border-top: 3px solid var(--ink); border-bottom: 1px solid var(--rule); padding: 1.25rem 0 1rem; margin-bottom: 1.25rem; }
  .kicker { font-family: 'Atkinson Hyperlegible Mono', monospace; font-size: 0.76rem; letter-spacing: 0.08em; text-transform: uppercase; color: var(--muted); }
  h1 { font-size: 2.15rem; line-height: 1.15; margin: 0.35rem 0 0.5rem; }
  .tabs { display: flex; gap: 0.4rem; flex-wrap: wrap; border-bottom: 1.5px solid var(--ink); padding-bottom: 0.75rem; margin-bottom: 1.5rem; }
  .tab { font-family: 'Atkinson Hyperlegible Mono', monospace; font-size: 0.8rem; padding: 0.42rem 0.85rem; border: 1px solid var(--ink); background: var(--surface); color: var(--ink); cursor: pointer; }
  .tab.active { background: var(--ink); color: #FFFFFF; }
  .panel { display: none; }
  .panel.active { display: block; }
  .card { background: var(--surface); border: 1px solid var(--rule); padding: 1.4rem 1.65rem; margin-bottom: 1.5rem; }
  h2 { font-size: 1.28rem; margin: 0 0 0.3rem; }
  .subtitle { font-size: 0.9rem; color: var(--muted); margin: 0 0 0.9rem; }
  .controls { display: flex; gap: 0.45rem; flex-wrap: wrap; margin-bottom: 0.85rem; }
  .btn { font-family: 'Atkinson Hyperlegible Mono', monospace; font-size: 0.78rem; padding: 0.3rem 0.68rem; border: 1px solid var(--ink); background: var(--surface); color: var(--ink); cursor: pointer; }
  .btn.active { background: var(--ink); color: #FFFFFF; }
  .swatch { display: inline-block; width: 15px; height: 11px; vertical-align: middle; margin-right: 6px; border: 1px solid #94A3B8; }
  .swatch.valid { background: #FFFFFF; }
  .swatch.seasonal { background: var(--seasonal); }
  .swatch.gap { border-color: var(--magenta); background: repeating-linear-gradient(-45deg, #D90368, #D90368 3px, #FFFFFF 3px, #FFFFFF 6px); }
  .source { font-family: 'Atkinson Hyperlegible Mono', monospace; font-size: 0.73rem; color: var(--muted); margin-top: 0.75rem; border-top: 1px solid #EEF2F0; padding-top: 0.5rem; }
  .grid-2 { display: grid; grid-template-columns: 1.1fr 0.9fr; gap: 1.5rem; }
  .kpi-row { display: grid; grid-template-columns: repeat(4, 1fr); gap: 1rem; margin-bottom: 1.25rem; }
  @media (max-width: 860px) { .grid-2, .kpi-row { grid-template-columns: 1fr; } }
  .kpi { background: #F8FAFC; border: 1px solid var(--rule); padding: 0.85rem 1rem; }
  .kpi-val { font-family: 'Atkinson Hyperlegible Mono', monospace; font-size: 1.35rem; font-weight: 600; }
  .kpi-lbl { font-size: 0.8rem; color: var(--muted); margin-top: 0.2rem; }
  table { width: 100%; border-collapse: collapse; font-size: 0.84rem; margin-top: 0.5rem; }
  th, td { text-align: left; padding: 0.48rem 0.6rem; border-bottom: 1px solid #E2E8F0; }
  th { font-family: 'Atkinson Hyperlegible Mono', monospace; font-size: 0.75rem; color: var(--muted); background: #F8FAFC; }
  .mono { font-family: 'Atkinson Hyperlegible Mono', monospace; }
  .fail { color: var(--magenta); font-weight: 600; }
  #map { height: 430px; width: 100%; border: 1px solid var(--rule); }
</style></head>
"""

p2 = """<body><div class="container">
  <header>
    <div class="kicker">Observability Survey Sheet · Greater Melbourne · 2025 Validated Archive</div>
    <h1>What Melbourne’s Air-Quality Network Cannot See</h1>
    <p>Auditing EPA Victoria’s 8,760-hour 2025 record at the <strong>site × pollutant × hour</strong> level reveals multi-month channel blackouts, outer-suburb monitoring deserts, and systematic peak underestimation during outages.</p>
  </header>

  <nav class="tabs">
    <button class="tab active" data-tab="t1">01 · Network Reliability</button>
    <button class="tab" data-tab="t2">02 · Geographic Coverage &amp; Map</button>
    <button class="tab" data-tab="t3">03 · Outage Reconstruction</button>
    <button class="tab" data-tab="t4">04 · Methodology &amp; Provenance</button>
  </nav>

  <div id="t1" class="panel active">
    <section class="card">
      <h2>Footscray failed the 75% uptime benchmark across every criteria pollutant in 2025</h2>
      <p class="subtitle">White track indicates normal operation (&ge;18 valid hrs/day); hatched magenta marks unplanned blackouts (&ge;6 missing hrs/day); grey marks scheduled winter O₃ switch-offs (May–Sep).</p>
      <div class="controls" id="strip-filters">
        <button class="btn active" data-pol="ALL">All Channels (19)</button>
        <button class="btn" data-pol="PM2.5">PM2.5</button>
        <button class="btn" data-pol="PM10">PM10</button>
        <button class="btn" data-pol="O3">O3</button>
      </div>
      <div style="display:flex;gap:1.2rem;font-size:0.84rem;margin-bottom:0.8rem;flex-wrap:wrap;">
        <span><i class="swatch valid"></i>Valid day (&ge;18h)</span>
        <span><i class="swatch seasonal"></i>Seasonal O₃ switch-off</span>
        <span><i class="swatch gap"></i>Unplanned gap (&ge;6h missing)</span>
      </div>
      <div id="strip-chart"></div>
      <div class="source">Source: EPA Victoria 2025 Validated Hourly Averages (DataVic, CC BY 4.0). 75% represents an analytical data-completeness benchmark aligned with standard Australian air-quality reporting practice.</div>
    </section>
    <section class="card">
      <h2>Consecutive Outage Streaks &amp; Complete 24-Hour Days</h2>
      <p class="subtitle">Annual percentages hide multi-month blackouts: Footscray PM2.5 experienced a 300.5-day continuous gap and logged only 58 complete 24-hour days in 2025.</p>
      <div id="streak-table"></div>
    </section>
  </div>

  <div id="t2" class="panel">
    <div class="kpi-row">
      <div class="kpi"><div class="kpi-val">19.7%</div><div class="kpi-lbl">Melbourne pop. within 5 km of a &ge;75% PM2.5 site</div></div>
      <div class="kpi"><div class="kpi-val">46.4%</div><div class="kpi-lbl">Melbourne pop. within 10 km</div></div>
      <div class="kpi"><div class="kpi-val">82.6%</div><div class="kpi-lbl">Melbourne pop. within 20 km</div></div>
      <div class="kpi"><div class="kpi-val">95.4%</div><div class="kpi-lbl">Within 30 km (~250k residents &gt;30 km)</div></div>
    </div>
    <div class="grid-2">
      <section class="card">
        <h2>Greater Melbourne PM2.5 Coverage Map (EPSG:7855)</h2>
        <p class="subtitle">SA2 polygons shaded by distance to nearest &ge;75% PM2.5 monitor. Ink dots = compliant (&ge;75%) sites; magenta rings = &lt;75% sites (Footscray, Box Hill).</p>
        <div id="map"></div>
        <div class="source">Source: ABS ASGS Ed. 3 GDA2020 SA2 boundaries + 30 June 2025 ERP (5,435,590 Greater Melbourne residents).</div>
      </section>
      <section class="card">
        <h2>Top 10 Underserved SA2s (Ranked by Residents × km)</h2>
        <p class="subtitle">Bars ranked by population-weighted blindspot score; labels show distance (km) to nearest &ge;75% metro station.</p>
        <div class="controls" id="bar-filters">
          <button class="btn active" data-pol="PM2.5">PM2.5</button>
          <button class="btn" data-pol="PM10">PM10</button>
          <button class="btn" data-pol="O3">O3</button>
        </div>
        <div id="bar-chart"></div>
      </section>
    </div>
    <section class="card">
      <h2>Reliability Threshold Sensitivity Analysis (PM2.5)</h2>
      <p class="subtitle">How Greater Melbourne’s qualifying station count and population-weighted mean distance shift when tightening the uptime cutoff from 50% to 95%.</p>
      <div id="sens-table"></div>
    </section>
  </div>

  <div id="t3" class="panel">
    <section class="card">
      <h2>Spatial interpolation (IDW, p=2) systematically biases PM2.5 estimates during outages</h2>
      <p class="subtitle">Leave-one-out spatial reconstruction across all 8 Greater Melbourne PM2.5 monitors in 2025. Inner-city sites show negative Mean Bias Error (underprediction), while outer-edge sites like Melton drop to r = 0.484.</p>
      <div id="idw-table"></div>
      <div class="source">Controlled 7-day peak-week blackout simulation (May 2025): IDW underestimated maximum hourly PM2.5 by +17.87 &mu;g/m³ at Brighton and +9.69 &mu;g/m³ at Melbourne CBD.</div>
    </section>
  </div>

  <div id="t4" class="panel">
    <section class="card">
      <h2>Methodology, Limitations &amp; Cryptographic Provenance</h2>
      <p><strong>1. Uptime &amp; Gap Taxonomy:</strong> Each station channel is evaluated against a complete 8,760-hour 2025 calendar spine. Because EPA Victoria’s annual DataVic extract omits invalid/missing rows rather than storing NULLs, absent timestamps are classified into <em>seasonal switch-off</em> (winter O₃ equipment shutdowns, May–Sep), <em>announced maintenance</em>, or <em>unplanned outage</em>.</p>
      <p><strong>2. Spatial Projection &amp; Distance Check:</strong> All GDA2020 geographic geometries (<code>EPSG:7844</code>) are transformed into projected GDA2020 / MGA Zone 55 (<code>EPSG:7855</code>) in DuckDB Spatial so distances are computed in metres, verified via automated <code>pytest</code> checks between fixed Flinders Street and Footscray station coordinates.</p>
      <p><strong>3. Honest Limitations:</strong> Regulatory compliance monitors measure ambient neighbourhood air rather than individual personal exposure. Data completeness does not guarantee calibration accuracy, and straight-line Euclidean distances across Port Phillip Bay are noted where applicable.</p>
      <table>
        <thead><tr><th>Dataset</th><th>Release / Version</th><th>Licence</th><th>SHA-256 Checksum</th></tr></thead>
        <tbody>
          <tr><td>EPA Victoria 2025 Hourly Averages</td><td>Validated 2026-07-13</td><td>CC BY 4.0</td><td class="mono">c3981abd...392c456c</td></tr>
          <tr><td>ABS ASGS Ed. 3 GDA2020 Boundaries</td><td>SA2_2021_AUST_GDA2020</td><td>CC BY 4.0</td><td class="mono">449ba92c...4fca6fee</td></tr>
          <tr><td>ABS Regional Population 2024–25</td><td>Released 2026-03-31</td><td>CC BY 4.0</td><td class="mono">f35d0ca0...1f6a0a8</td></tr>
        </tbody>
      </table>
    </section>
  </div>
</div>
"""

p3 = """<script>
const DATA = __PAYLOAD__;
const MONTHS = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"];
const MONTH_STARTS = new Array(1, 32, 60, 91, 121, 152, 182, 213, 244, 274, 305, 335);

function renderStrips(pol) {
  const channels = DATA.uptime.filter(u => pol === "ALL" || u.parameter_name === pol);
  const byChannel = {};
  DATA.strips.forEach(d => { (byChannel[d.channel] = byChannel[d.channel] || []).push(d); });
  const leftPad = 175, rightPad = 68, topPad = 24, rowH = 26, trackH = 14, width = 1000, plotW = width - leftPad - rightPad;
  let svg = `<svg viewBox="0 0 ${width} ${topPad + channels.length * rowH + 10}" width="100%" style="display:block;"><defs><pattern id="hatch" width="6" height="6" patternTransform="rotate(-45 0 0)" patternUnits="userSpaceOnUse"><rect width="6" height="6" fill="#FFFFFF"/><line x1="0" y1="0" x2="0" y2="6" stroke="#D90368" stroke-width="3"/></pattern></defs>`;
  MONTH_STARTS.forEach((doy, idx) => {
    const x = leftPad + ((doy - 1) / 365) * plotW;
    svg += `<line x1="${x}" y1="${topPad - 6}" x2="${x}" y2="${topPad + channels.length * rowH}" stroke="#E2E8F0"/><text x="${x + 4}" y="14" font-family="Atkinson Hyperlegible Mono, monospace" font-size="11" fill="#4A5E6D">${MONTHS[idx]}</text>`;
  });
  channels.forEach((ch, idx) => {
    const label = `${ch.location_name} · ${ch.parameter_name}`, y = topPad + idx * rowH, isFail = !ch.meets_75pct_benchmark;
    svg += `<text x="${leftPad - 10}" y="${y + 11}" text-anchor="end" font-family="Atkinson Hyperlegible Mono, monospace" font-size="11.5" font-weight="${isFail ? '600' : '400'}" fill="${isFail ? '#D90368' : '#0E1F2F'}">${label}</text>`;
    svg += `<rect x="${leftPad}" y="${y}" width="${plotW}" height="${trackH}" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="0.8"/>`;
    const dayW = plotW / 365;
    (byChannel[label] || []).forEach(d => {
      if (d.status === "valid") return;
      svg += `<rect x="${(leftPad + (d.doy - 1) * dayW).toFixed(2)}" y="${y + 0.5}" width="${Math.ceil(dayW + 0.4)}" height="${trackH - 1}" fill="${d.status === "gap" ? "url(#hatch)" : "#CBD5E1"}"/>`;
    });
    svg += `<text x="${leftPad + plotW + 8}" y="${y + 11}" font-family="Atkinson Hyperlegible Mono, monospace" font-size="11" font-weight="600" fill="${isFail ? '#D90368' : '#0E1F2F'}">${ch.adjusted_uptime_pct.toFixed(1)}%</text>`;
  });
  document.getElementById("strip-chart").innerHTML = svg + `</svg>`;
}

function renderBars(pol) {
  const rows = DATA.blindspots.filter(b => b.parameter_name === pol).slice(0, 10);
  const maxScore = Math.max(...rows.map(r => r.pop_weighted_blindspot_score));
  const leftPad = 165, rightPad = 175, topPad = 10, rowH = 30, barH = 16, width = 560, plotW = width - leftPad - rightPad;
  let svg = `<svg viewBox="0 0 ${width} ${topPad + rows.length * rowH + 10}" width="100%" style="display:block;">`;
  rows.forEach((r, idx) => {
    const y = topPad + idx * rowH, bw = (r.pop_weighted_blindspot_score / maxScore) * plotW;
    svg += `<text x="${leftPad - 10}" y="${y + 12}" text-anchor="end" font-size="11.5" fill="#0E1F2F">${r.sa2_name}</text>`;
    svg += `<rect x="${leftPad}" y="${y}" width="${bw.toFixed(1)}" height="${barH}" fill="#0E1F2F"/>`;
    svg += `<text x="${leftPad + bw + 6}" y="${y + 12}" font-family="Atkinson Hyperlegible Mono, monospace" font-size="10" fill="#4A5E6D">${r.dist_to_station_km.toFixed(1)} km (${r.erp_2025.toLocaleString()} pop)</text>`;
  });
  document.getElementById("bar-chart").innerHTML = svg + `</svg>`;
}

document.getElementById("streak-table").innerHTML = `<table><thead><tr><th>Station</th><th>Channel</th><th>Adj. Uptime</th><th>Unplanned Gap (h)</th><th>Longest Streak</th><th>Complete 24h Days</th></tr></thead><tbody>` +
  DATA.uptime.map(u => `<tr><td>${u.location_name}</td><td class="mono">${u.parameter_name}</td><td class="mono ${u.meets_75pct_benchmark ? '' : 'fail'}">${u.adjusted_uptime_pct.toFixed(1)}%</td><td class="mono">${u.unplanned_gap_hours}</td><td class="mono">${u.max_gap_days} days</td><td class="mono">${u.complete_days} / 365</td></tr>`).join("") + `</tbody></table>`;

document.getElementById("sens-table").innerHTML = `<table><thead><tr><th>Uptime Threshold</th><th>Qualifying Metro PM2.5 Sites</th><th>Pop-Weighted Mean Distance</th><th>Max SA2 Distance</th></tr></thead><tbody>` +
  DATA.sensitivity.map(s => `<tr><td class="mono">&ge; ${s.threshold_pct}%</td><td class="mono">${s.qualifying_metro_sites}</td><td class="mono">${s.pop_weighted_mean_km} km</td><td class="mono">${s.max_sa2_km} km</td></tr>`).join("") + `</tbody></table>`;

document.getElementById("idw-table").innerHTML = `<table><thead><tr><th>Target Station</th><th>Valid Hours (n)</th><th>MAE (&mu;g/m³)</th><th>RMSE (&mu;g/m³)</th><th>Mean Bias Error</th><th>Elevated MAPE (&ge;5)</th><th>Pearson r</th></tr></thead><tbody>` +
  DATA.idw_eval.map(r => `<tr><td>${r.site}</td><td class="mono">${r.n_hours}</td><td class="mono">${r.mae.toFixed(2)}</td><td class="mono">${r.rmse.toFixed(2)}</td><td class="mono ${r.mbe < 0 ? 'fail' : ''}">${r.mbe > 0 ? '+' : ''}${r.mbe.toFixed(2)}</td><td class="mono">${r.elevated_mape.toFixed(1)}%</td><td class="mono">${r.r.toFixed(3)}</td></tr>`).join("") + `</tbody></table>`;

let mapInit = false;
function initMap() {
  if (mapInit) return; mapInit = true;
  const map = L.map("map").setView([-37.85, 145.05], 9);
  L.tileLayer("https://{s}://{z}/{x}/{y}{r}.png", { attribution: "&copy; OpenStreetMap &copy; CARTO" }).addTo(map);
  const getColor = km => km > 30 ? "#881337" : km > 20 ? "#D90368" : km > 10 ? "#64748B" : "#CBD5E1";
  L.geoJSON(DATA.sa2_geojson, {
    style: f => ({ fillColor: getColor(f.properties.km), weight: 0.6, color: "#FFFFFF", fillOpacity: 0.65 }),
    onEachFeature: (f, l) => l.bindPopup(`<strong>${f.properties.sa2}</strong><br>2025 ERP: ${f.properties.pop.toLocaleString()}<br>Nearest &ge;75% PM2.5: ${f.properties.station} (${f.properties.km} km)`)
  }).addTo(map);
  DATA.uptime.filter(u => u.parameter_name === "PM2.5").forEach(st => {
    L.circleMarker([st.latitude, st.longitude], {
      radius: 7, color: st.meets_75pct_benchmark ? "#0E1F2F" : "#D90368", fillColor: st.meets_75pct_benchmark ? "#0E1F2F" : "#FFFFFF", fillOpacity: 1, weight: 2.5
    }).bindPopup(`<strong>${st.location_name} (PM2.5)</strong><br>2025 Uptime: ${st.adjusted_uptime_pct.toFixed(1)}%`).addTo(map);
  });
}

document.querySelectorAll(".tab").forEach(t => t.addEventListener("click", () => {
  document.querySelectorAll(".tab, .panel").forEach(el => el.classList.remove("active"));
  t.classList.add("active"); document.getElementById(t.dataset.tab).classList.add("active");
  if (t.dataset.tab === "t2") setTimeout(initMap, 50);
}));
document.querySelectorAll("#strip-filters .btn").forEach(b => b.addEventListener("click", () => {
  document.querySelectorAll("#strip-filters .btn").forEach(x => x.classList.remove("active"));
  b.classList.add("active"); renderStrips(b.dataset.pol);
}));
document.querySelectorAll("#bar-filters .btn").forEach(b => b.addEventListener("click", () => {
  document.querySelectorAll("#bar-filters .btn").forEach(x => x.classList.remove("active"));
  b.classList.add("active"); renderBars(b.dataset.pol);
}));
renderStrips("ALL"); renderBars("PM2.5");
</script></body></html>
"""

Path("index.html").write_text((p1 + p2 + p3).replace("__PAYLOAD__", json.dumps(payload)))
print("Successfully wrote upgraded 4-tab index.html with interactive Leaflet map")
