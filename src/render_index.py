import json
from pathlib import Path

payload = json.loads(Path("data/processed/report_payload.json").read_text())

part1 = """<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8" /><meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>What Melbourne’s Air-Quality Network Cannot See — 2025 Audit</title>
<link href="https://googleapis.com" rel="stylesheet">
<style>
  :root { --bg: #F6F8F7; --surface: #FFFFFF; --ink: #0E1F2F; --muted: #4A5E6D; --rule: #D5DFDA; --magenta: #D90368; --seasonal: #CBD5E1; }
  * { box-sizing: border-box; }
  body { margin: 0; background: var(--bg); color: var(--ink); font-family: 'Atkinson Hyperlegible Next', sans-serif; line-height: 1.55; padding: 2.2rem 1.5rem 4rem; }
  .container { max-width: 1080px; margin: 0 auto; }
  header { border-top: 3px solid var(--ink); border-bottom: 1px solid var(--rule); padding: 1.3rem 0 1.1rem; margin-bottom: 1.75rem; }
  .kicker { font-family: 'Atkinson Hyperlegible Mono', monospace; font-size: 0.78rem; letter-spacing: 0.08em; text-transform: uppercase; color: var(--muted); }
  h1 { font-size: 2.2rem; line-height: 1.15; margin: 0.35rem 0 0.55rem; }
  .card { background: var(--surface); border: 1px solid var(--rule); padding: 1.4rem 1.65rem; margin-bottom: 1.5rem; }
  h2 { font-size: 1.28rem; margin: 0 0 0.3rem; }
  .subtitle { font-size: 0.9rem; color: var(--muted); margin: 0 0 0.9rem; }
  .controls { display: flex; gap: 0.45rem; flex-wrap: wrap; margin-bottom: 0.9rem; }
  .btn { font-family: 'Atkinson Hyperlegible Mono', monospace; font-size: 0.78rem; padding: 0.32rem 0.7rem; border: 1px solid var(--ink); background: var(--surface); color: var(--ink); cursor: pointer; }
  .btn.active { background: var(--ink); color: #FFFFFF; }
  .legend { display: flex; gap: 1.2rem; font-size: 0.84rem; margin-bottom: 0.8rem; flex-wrap: wrap; }
  .swatch { display: inline-block; width: 15px; height: 11px; vertical-align: middle; margin-right: 6px; border: 1px solid #94A3B8; }
  .swatch.valid { background: #FFFFFF; }
  .swatch.seasonal { background: var(--seasonal); }
  .swatch.gap { border-color: var(--magenta); background: repeating-linear-gradient(-45deg, #D90368, #D90368 3px, #FFFFFF 3px, #FFFFFF 6px); }
  .source { font-family: 'Atkinson Hyperlegible Mono', monospace; font-size: 0.73rem; color: var(--muted); margin-top: 0.75rem; border-top: 1px solid #EEF2F0; padding-top: 0.5rem; }
  .grid-2 { display: grid; grid-template-columns: 1.15fr 0.85fr; gap: 1.5rem; }
  @media (max-width: 860px) { .grid-2 { grid-template-columns: 1fr; } }
  .stat-list { list-style: none; padding: 0; margin: 0.4rem 0 0; }
  .stat-list li { padding: 0.7rem 0; border-bottom: 1px solid #EEF2F0; font-size: 0.93rem; }
  .mono { font-family: 'Atkinson Hyperlegible Mono', monospace; font-weight: 600; }
  .fail { color: var(--magenta); }
</style></head>
"""

part2 = """<body><div class="container">
  <header>
    <div class="kicker">Observability Survey Sheet · Greater Melbourne · 2025 Validated Archive</div>
    <h1>What Melbourne’s Air-Quality Network Cannot See</h1>
    <p>Auditing EPA Victoria’s 8,760-hour 2025 record at the <strong>site × pollutant × hour</strong> level reveals channel-specific blackouts across inner-west industrial corridors and outer-ring growth suburbs.</p>
  </header>
  <section class="card">
    <h2>Footscray failed the 75% uptime benchmark across every criteria pollutant in 2025</h2>
    <p class="subtitle">White track indicates normal operation (&ge;18 valid hrs/day); hatched magenta bars mark unplanned outages (&ge;6 missing hrs/day); grey marks scheduled winter O₃ switch-offs.</p>
    <div class="controls" id="strip-filters">
      <button class="btn active" data-pol="ALL">All Channels (19)</button>
      <button class="btn" data-pol="PM2.5">PM2.5</button>
      <button class="btn" data-pol="PM10">PM10</button>
      <button class="btn" data-pol="O3">O3</button>
    </div>
    <div class="legend">
      <span><i class="swatch valid"></i>Valid day (&ge;18h)</span>
      <span><i class="swatch seasonal"></i>Seasonal O₃ switch-off</span>
      <span><i class="swatch gap"></i>Unplanned gap (&ge;6h missing)</span>
    </div>
    <div id="strip-chart"></div>
    <div class="source">Source: EPA Victoria 2025 Validated Hourly Averages (DataVic, CC BY 4.0). Footscray PM2.5 recorded 17.33% annual uptime (1,518 / 8,760 hrs); Box Hill PM2.5 recorded 73.03%.</div>
  </section>
  <div class="grid-2">
    <section class="card">
      <h2>Fast-growing outer corridors sit 23–50 km from a reliable monitor</h2>
      <p class="subtitle">Top 10 Greater Melbourne SA2s ranked by population-weighted distance (Residents × km) to nearest &ge;75% uptime station.</p>
      <div class="controls" id="bar-filters">
        <button class="btn active" data-pol="PM2.5">PM2.5</button>
        <button class="btn" data-pol="PM10">PM10</button>
        <button class="btn" data-pol="O3">O3</button>
      </div>
      <div id="bar-chart"></div>
      <div class="source">Source: ABS ASGS Ed. 3 GDA2020 SA2 centroids projected to EPSG:7855 + ABS Regional Population 2024–25 (30 June 2025 ERP).</div>
    </section>
    <section class="card">
      <h2>Spatial interpolation misses 34–35% of elevated PM2.5 during outages</h2>
      <p class="subtitle">Leave-one-out Inverse Distance Weighting (IDW) benchmark across Greater Melbourne stations in 2025.</p>
      <ul class="stat-list">
        <li><strong>Footscray Real-Gap Reconstruction:</strong><br><span class="mono fail">34.0% MAPE</span> on elevated hours (&ge;5 &mu;g/m³) · <span class="mono">2.80 &mu;g/m³</span> overall MAE (<span class="mono">n = 1,518</span> valid hrs).</li>
        <li><strong>Box Hill Real-Gap Reconstruction:</strong><br><span class="mono fail">35.4% MAPE</span> on elevated hours (&ge;5 &mu;g/m³) · <span class="mono">3.18 &mu;g/m³</span> overall MAE (<span class="mono">n = 6,397</span> valid hrs).</li>
        <li><strong>Controlled 7-Day Peak Blackout (May 2025):</strong><br>Underestimated maximum hourly PM2.5 by <span class="mono fail">+17.87 &mu;g/m³</span> at Brighton and <span class="mono fail">+9.69 &mu;g/m³</span> at Melbourne CBD.</li>
        <li><strong>Compound Heat + Ozone Distortion:</strong><br>Alphington recorded <span class="mono">495 hrs (6.02%)</span> of co-occurring &ge;90th-percentile O₃ &amp; temperature, whereas Mooroolbark’s outage skewed its thresholds to <span class="mono">40.0 ppb</span> and <span class="mono">31.68 °C</span>.</li>
      </ul>
      <div class="source">Source: DuckDB spatial &amp; temporal audit of EPA Victoria 2025 validated observations (EPSG:7855).</div>
    </section>
  </div>
</div>
"""

part3 = """<script>
const DATA = __PAYLOAD__;
const MONTHS = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"];
const MONTH_STARTS = [1, 32, 60, 91, 121, 152, 182, 213, 244, 274, 305, 335];

function renderStrips(pol) {
  const channels = DATA.uptime.filter(u => pol === "ALL" || u.parameter_name === pol);
  const byChannel = {};
  DATA.strips.forEach(d => { (byChannel[d.channel] = byChannel[d.channel] || []).push(d); });
  const leftPad = 175, rightPad = 68, topPad = 24, rowH = 26, trackH = 14, width = 1000;
  const plotW = width - leftPad - rightPad, height = topPad + channels.length * rowH + 10;
  let svg = `<svg viewBox="0 0 ${width} ${height}" width="100%" style="display:block;"><defs><pattern id="hatch" width="6" height="6" patternTransform="rotate(-45 0 0)" patternUnits="userSpaceOnUse"><rect width="6" height="6" fill="#FFFFFF"/><line x1="0" y1="0" x2="0" y2="6" stroke="#D90368" stroke-width="3"/></pattern></defs>`;
  MONTH_STARTS.forEach((doy, idx) => {
    const x = leftPad + ((doy - 1) / 365) * plotW;
    svg += `<line x1="${x}" y1="${topPad - 6}" x2="${x}" y2="${height - 8}" stroke="#E2E8F0"/><text x="${x + 4}" y="14" font-family="Atkinson Hyperlegible Mono, monospace" font-size="11" fill="#4A5E6D">${MONTHS[idx]}</text>`;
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
  const leftPad = 175, rightPad = 155, topPad = 10, rowH = 30, barH = 16, width = 580, plotW = width - leftPad - rightPad;
  let svg = `<svg viewBox="0 0 ${width} ${topPad + rows.length * rowH + 10}" width="100%" style="display:block;">`;
  rows.forEach((r, idx) => {
    const y = topPad + idx * rowH, bw = (r.pop_weighted_blindspot_score / maxScore) * plotW;
    svg += `<text x="${leftPad - 10}" y="${y + 12}" text-anchor="end" font-size="12" fill="#0E1F2F">${r.sa2_name}</text>`;
    svg += `<rect x="${leftPad}" y="${y}" width="${bw.toFixed(1)}" height="${barH}" fill="#0E1F2F"/>`;
    svg += `<text x="${leftPad + bw + 7}" y="${y + 12}" font-family="Atkinson Hyperlegible Mono, monospace" font-size="10.5" fill="#4A5E6D">${r.dist_to_station_km.toFixed(1)} km · ${r.nearest_reliable_station}</text>`;
  });
  document.getElementById("bar-chart").innerHTML = svg + `</svg>`;
}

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

Path("index.html").write_text((part1 + part2 + part3).replace("__PAYLOAD__", json.dumps(payload)))
print("Successfully wrote index.html")
