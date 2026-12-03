import json
from pathlib import Path

payload = json.loads(Path("data/processed/full_audit_payload.json").read_text())

c1 = """<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8" /><meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>What Melbourne's Air-Quality Network Cannot See: 2025 Audit</title>
<link href="https://googleapis.com" rel="stylesheet">
<link rel="stylesheet" href="https://unpkg.com" />
<script src="https://unpkg.com"></script>
<style>
  :root { --bg: #F6F8F7; --surface: #FFFFFF; --ink: #0E1F2F; --muted: #4A5E6D; --rule: #D5DFDA; --magenta: #D90368; }
  * { box-sizing: border-box; }
  body { margin: 0; background: var(--bg); color: var(--ink); font-family: 'Atkinson Hyperlegible Next', sans-serif; line-height: 1.55; padding: 2rem 1.5rem 4rem; }
  .container { max-width: 1140px; margin: 0 auto; }
  header { border-top: 3px solid var(--ink); border-bottom: 1px solid var(--rule); padding: 1.2rem 0 1rem; margin-bottom: 1.2rem; }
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
  .grid-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 1.5rem; }
  .grid-map { display: grid; grid-template-columns: 1.2fr 0.8fr; gap: 1.5rem; }
  @media (max-width: 880px) { .grid-2, .grid-map { grid-template-columns: 1fr; } }
  .source { font-family: 'Atkinson Hyperlegible Mono', monospace; font-size: 0.73rem; color: var(--muted); margin-top: 0.75rem; border-top: 1px solid #EEF2F0; padding-top: 0.5rem; }
  #map { height: 450px; width: 100%; border: 1px solid var(--rule); background: #F1F5F9; }
  .pop-bar { display: flex; height: 28px; width: 100%; border: 1px solid var(--ink); margin: 0.75rem 0; font-family: 'Atkinson Hyperlegible Mono', monospace; font-size: 0.75rem; }
  .pop-seg { display: flex; align-items: center; justify-content: center; overflow: hidden; white-space: nowrap; }
</style></head>
"""

c2 = """<body><div class="container">
  <header>
    <div class="kicker">Observability Survey Sheet · Greater Melbourne · 2025 Validated Archive</div>
    <h1>What Melbourne's Air-Quality Network Cannot See</h1>
    <p>Auditing EPA Victoria's 8,760-hour 2025 record across reliability, spatial coverage, outage reconstruction, and environmental thresholds.</p>
  </header>

  <nav class="tabs">
    <button class="tab active" data-tab="t1">01 · Network Reliability</button>
    <button class="tab" data-tab="t2">02 · Geographic Coverage</button>
    <button class="tab" data-tab="t3">03 · Reconstruction Accuracy</button>
    <button class="tab" data-tab="t4">04 · Environmental Interactions</button>
  </nav>

  <div id="t1" class="panel active">
    <section class="card">
      <h2>Monthly Channel Completeness (%) &amp; Marginal Unplanned Missingness</h2>
      <p class="subtitle">Each cell shows adjusted monthly uptime (% excluding scheduled winter O₃ shutdowns). Right marginal bars show unplanned missing % against the 25% max-gap cutoff (75% benchmark).</p>
      <div class="controls" id="pol-btns">
        <button class="btn active" data-pol="ALL">All Channels (19)</button>
        <button class="btn" data-pol="PM2.5">PM2.5</button>
        <button class="btn" data-pol="PM10">PM10</button>
        <button class="btn" data-pol="O3">O3</button>
      </div>
      <div id="heatmap-marginal"></div>
      <div class="source">Source: EPA Victoria 2025 Validated Hourly Averages (DataVic, CC BY 4.0). Footscray PM2.5 logged a 300.5-day continuous gap (17.3% uptime; only 58 complete 24h days).</div>
    </section>
  </div>

  <div id="t2" class="panel">
    <section class="card">
      <h2>Only 19.7% of Greater Melbourne lives within 5 km of a reliable PM2.5 monitor</h2>
      <p class="subtitle">Share of Greater Melbourne's 5,435,590 residents (30 June 2025 ERP) by Euclidean distance (EPSG:7855) to nearest &ge;75% uptime PM2.5 station.</p>
      <div class="pop-bar">
        <div class="pop-seg" style="width:19.7%;background:#0E1F2F;color:#FFF;">&le;5km: 19.7%</div>
        <div class="pop-seg" style="width:26.7%;background:#475569;color:#FFF;">5-10km: 26.7%</div>
        <div class="pop-seg" style="width:36.2%;background:#CBD5E1;color:#0E1F2F;">10-20km: 36.2%</div>
        <div class="pop-seg" style="width:17.4%;background:#D90368;color:#FFF;">&gt;20km: 17.4%</div>
      </div>
      <div class="grid-map">
        <div>
          <div id="map"></div>
          <div class="source">Concentric pink rings show 5 km and 10 km coverage buffers around &ge;75% reliable PM2.5 stations. Dashed hollow rings mark &lt;75% sites (Footscray 17.3%, Box Hill 73.0%).</div>
        </div>
        <div>
          <h3 style="margin-top:0;font-size:1.05rem;">Top 10 Underserved SA2 Corridors (PM2.5)</h3>
          <p class="subtitle">Ranked by Population × Distance (EPSG:7855).</p>
          <div id="sa2-bars"></div>
        </div>
      </div>
    </section>
  </div>

  <div id="t3" class="panel">
    <section class="card">
      <h2>Actual vs. IDW Predicted PM2.5 &amp; Prediction Error Distribution</h2>
      <p class="subtitle">Select a target station to inspect leave-one-out spatial reconstruction (IDW, p=2). Inner-city stations show negative bias (peak underestimation), while outer stations show wide residual spread.</p>
      <div class="controls" id="idw-btns">
        <button class="btn active" data-site="Footscray">Footscray (17.3% uptime)</button>
        <button class="btn" data-site="Box Hill">Box Hill (73.0% uptime)</button>
        <button class="btn" data-site="Melbourne CBD">Melbourne CBD (98.2%)</button>
        <button class="btn" data-site="Brighton">Brighton (98.1%)</button>
      </div>
      <div id="idw-metrics" style="font-family:'Atkinson Hyperlegible Mono',monospace;font-size:0.84rem;margin-bottom:0.8rem;"></div>
      <div class="grid-2">
        <div id="idw-scatter"></div>
        <div id="idw-hist"></div>
      </div>
      <div class="source">Left: Actual vs. IDW Predicted PM2.5 (&mu;g/m³) with 1:1 ideal diagonal and &plusmn;5 &mu;g/m³ bands. Right: Prediction error (Predicted &minus; Actual) histogram with Mean Bias Error line.</div>
    </section>
  </div>

  <div id="t4" class="panel">
    <section class="card">
      <h2>How Sensor Outages Distort Compound Heat + Ozone Thresholds</h2>
      <p class="subtitle">Comparing Dry Bulb Temperature (&deg;C) vs. Ozone (ppb) joint &ge;90th-percentile exceedances (top-right magenta quadrant) at high-uptime Alphington vs. outage-affected Mooroolbark.</p>
      <div class="grid-2">
        <div id="scatter-alph"></div>
        <div id="scatter-moor"></div>
      </div>
      <div class="source">Source: Paired valid hourly O₃ and Dry Bulb Temperature (DBT) readings from EPA Victoria 2025 archive. Co-occurrence does not imply direct causation; Mooroolbark's partial-year sample (n=511 hrs) skews its 90th-percentile cutoffs upward.</div>
    </section>
  </div>
</div>
"""

c3 = """<script>
const DATA = __PAYLOAD__;
const MONTHS = new Array("Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec");

function cellColor(pct) {
  if (pct === null || pct === undefined) return "#E2E8F0";
  if (pct < 50) return "#D90368";
  if (pct < 75) return "#F472B6";
  if (pct < 90) return "#94A3B8";
  if (pct < 97) return "#334155";
  return "#0E1F2F";
}

function renderHeatmap(pol) {
  const chans = DATA.uptime.filter(u => pol === "ALL" || u.parameter_name === pol);
  const grid = {};
  DATA.monthly.forEach(m => { grid[m.channel + "_" + m.month_num] = m.adj_pct; });
  const lPad = 175, cellW = 46, rowH = 26, topPad = 26, barGap = 18, barW = 190, w = lPad + 12 * cellW + barGap + barW + 55;
  let svg = `<svg viewBox="0 0 ${w} ${topPad + chans.length * rowH + 16}" width="100%" style="display:block;">`;
  MONTHS.forEach((m, i) => { svg += `<text x="${lPad + i * cellW + cellW/2}" y="16" text-anchor="middle" font-family="Atkinson Hyperlegible Mono" font-size="11" fill="#4A5E6D">${m}</text>`; });
  const barX0 = lPad + 12 * cellW + barGap;
  svg += `<text x="${barX0}" y="16" font-family="Atkinson Hyperlegible Mono" font-size="10.5" fill="#4A5E6D">Unplanned Missing %</text>`;
  const x25 = barX0 + 0.25 * barW;
  svg += `<line x1="${x25}" y1="${topPad - 4}" x2="${x25}" y2="${topPad + chans.length * rowH}" stroke="#D90368" stroke-dasharray="3,3" stroke-width="1.2"/>`;
  chans.forEach((ch, r) => {
    const lbl = ch.location_name + " · " + ch.parameter_name, y = topPad + r * rowH, fail = !ch.meets_75pct_benchmark;
    svg += `<text x="${lPad - 10}" y="${y + 15}" text-anchor="end" font-family="Atkinson Hyperlegible Mono" font-size="11" font-weight="${fail?'600':'400'}" fill="${fail?'#D90368':'#0E1F2F'}">${lbl}</text>`;
    for (let m = 1; m <= 12; m++) {
      const val = grid[lbl + "_" + m], bg = cellColor(val), fg = (val !== null && val >= 75) ? "#FFFFFF" : "#0E1F2F";
      svg += `<rect x="${lPad + (m-1)*cellW + 1}" y="${y + 1}" width="${cellW - 2}" height="${rowH - 3}" fill="${bg}"/>`;
      svg += `<text x="${lPad + (m-1)*cellW + cellW/2}" y="${y + 15}" text-anchor="middle" font-family="Atkinson Hyperlegible Mono" font-size="9.5" fill="${fg}">${val !== null ? Math.round(val) + "%" : ", "}</text>`;
    }
    const missPct = Math.max(0, 100 - ch.adjusted_uptime_pct), bw = (missPct / 100) * barW;
    svg += `<rect x="${barX0}" y="${y + 4}" width="${barW}" height="${rowH - 9}" fill="#F1F5F9"/>`;
    svg += `<rect x="${barX0}" y="${y + 4}" width="${bw.toFixed(1)}" height="${rowH - 9}" fill="${fail ? '#D90368' : '#64748B'}"/>`;
    svg += `<text x="${barX0 + bw + 5}" y="${y + 15}" font-family="Atkinson Hyperlegible Mono" font-size="10" fill="${fail?'#D90368':'#0E1F2F'}">${missPct.toFixed(1)}%</text>`;
  });
  document.getElementById("heatmap-marginal").innerHTML = svg + `</svg>`;
}

function renderIdw(site) {
  const d = DATA.scatter_idw[site];
  document.getElementById("idw-metrics").innerHTML = `<strong>${site}</strong> · MAE: ${d.mae} &mu;g/m³ · RMSE: ${d.rmse} &mu;g/m³ · Mean Bias Error: <span style="color:${d.mbe<0?'#D90368':'#0E1F2F'}">${d.mbe>0?'+':''}${d.mbe} &mu;g/m³</span>`;
  const maxV = 35, pad = 42, size = 340, plot = size - pad - 18;
  const sc = v => pad + (Math.min(maxV, Math.max(0, v)) / maxV) * plot;
  const scY = v => (size - pad) - (Math.min(maxV, Math.max(0, v)) / maxV) * plot;
  let sSvg = `<svg viewBox="0 0 ${size} ${size}" width="100%" style="border:1px solid #E2E8F0;background:#FAFBFB;">`;
  sSvg += `<line x1="${pad}" y1="${size-pad}" x2="${size-18}" y2="18" stroke="#0E1F2F" stroke-width="1.2"/>`;
  sSvg += `<line x1="${pad}" y1="${scY(5)}" x2="${sc(30)}" y2="18" stroke="#94A3B8" stroke-dasharray="3,3"/>`;
  sSvg += `<line x1="${sc(5)}" y1="${size-pad}" x2="${size-18}" y2="${scY(30)}" stroke="#94A3B8" stroke-dasharray="3,3"/>`;
  d.points.forEach(p => { sSvg += `<circle cx="${sc(p.x).toFixed(1)}" cy="${scY(p.y).toFixed(1)}" r="2.3" fill="#D90368" fill-opacity="0.45"/>`; });
  sSvg += `<text x="${size/2}" y="${size-8}" text-anchor="middle" font-family="Atkinson Hyperlegible Mono" font-size="10.5">Actual PM2.5 (&mu;g/m³)</text>`;
  sSvg += `<text x="12" y="${size/2}" transform="rotate(-90 12 ${size/2})" text-anchor="middle" font-family="Atkinson Hyperlegible Mono" font-size="10.5">IDW Predicted (&mu;g/m³)</text></svg>`;
  document.getElementById("idw-scatter").innerHTML = sSvg;

  const maxC = Math.max(...d.hist_counts), bw = plot / d.hist_counts.length;
  let hSvg = `<svg viewBox="0 0 ${size} ${size}" width="100%" style="border:1px solid #E2E8F0;background:#FAFBFB;">`;
  d.hist_counts.forEach((c, i) => {
    const bh = (c / maxC) * (plot - 15);
    hSvg += `<rect x="${(pad + i*bw + 1).toFixed(1)}" y="${(size - pad - bh).toFixed(1)}" width="${(bw - 2).toFixed(1)}" height="${bh.toFixed(1)}" fill="#475569"/>`;
  });
  const xZero = pad + 0.5 * plot, xBias = pad + ((d.mbe + 20) / 40) * plot;
  hSvg += `<line x1="${xZero}" y1="18" x2="${xZero}" y2="${size-pad}" stroke="#0E1F2F" stroke-width="1.2"/>`;
  hSvg += `<line x1="${xBias}" y1="18" x2="${xBias}" y2="${size-pad}" stroke="#D90368" stroke-dasharray="4,3" stroke-width="1.5"/>`;
  hSvg += `<text x="${size/2}" y="${size-8}" text-anchor="middle" font-family="Atkinson Hyperlegible Mono" font-size="10.5">Prediction Error: Predicted &minus; Actual (&mu;g/m³)</text></svg>`;
  document.getElementById("idw-hist").innerHTML = hSvg;
}

function renderO3Temp(site, targetId) {
  const d = DATA.o3_temp[site], pad = 44, size = 360, plot = size - pad - 20;
  const scX = t => pad + (Math.min(42, Math.max(0, t)) / 42) * plot;
  const scY = o => (size - pad) - (Math.min(70, Math.max(0, o)) / 70) * plot;
  let svg = `<svg viewBox="0 0 ${size} ${size}" width="100%" style="border:1px solid #E2E8F0;background:#FAFBFB;">`;
  const qx = scX(d.temp_p90), qy = scY(d.o3_p90);
  svg += `<rect x="${qx}" y="20" width="${size - 20 - qx}" height="${qy - 20}" fill="#D90368" fill-opacity="0.08"/>`;
  svg += `<line x1="${qx}" y1="20" x2="${qx}" y2="${size-pad}" stroke="#D90368" stroke-dasharray="3,3"/>`;
  svg += `<line x1="${pad}" y1="${qy}" x2="${size-20}" y2="${qy}" stroke="#D90368" stroke-dasharray="3,3"/>`;
  d.points.forEach(p => {
    const hi = p.t >= d.temp_p90 && p.o3 >= d.o3_p90;
    svg += `<circle cx="${scX(p.t).toFixed(1)}" cy="${scY(p.o3).toFixed(1)}" r="2.4" fill="${hi ? '#D90368' : '#64748B'}" fill-opacity="${hi ? '0.85' : '0.4'}"/>`;
  });
  svg += `<text x="${pad + 6}" y="34" font-family="Atkinson Hyperlegible Mono" font-size="11" font-weight="600" fill="#0E1F2F">${site} (n=${d.n_paired} paired hrs)</text>`;
  svg += `<text x="${pad + 6}" y="49" font-family="Atkinson Hyperlegible Mono" font-size="10" fill="#D90368">Joint &ge;P90: ${d.joint_hrs} hrs (T&ge;${d.temp_p90}°C, O₃&ge;${d.o3_p90}ppb)</text>`;
  svg += `<text x="${size/2}" y="${size-8}" text-anchor="middle" font-family="Atkinson Hyperlegible Mono" font-size="10.5">Dry Bulb Temperature (°C)</text>`;
  svg += `<text x="13" y="${size/2}" transform="rotate(-90 13 ${size/2})" text-anchor="middle" font-family="Atkinson Hyperlegible Mono" font-size="10.5">Ozone O₃ (ppb)</text></svg>`;
  document.getElementById(targetId).innerHTML = svg;
}

let mapReady = false;
function initRingMap() {
  if (mapReady) return; mapReady = true;
  const map = L.map("map").setView([-37.84, 145.03], 9);
  L.tileLayer("https://{s}://{z}/{x}/{y}{r}.png", { attribution: "&copy; OpenStreetMap &copy; CARTO" }).addTo(map);
  L.geoJSON(DATA.sa2_geojson, { style: { fillColor: "#E2E8F0", weight: 0.7, color: "#94A3B8", fillOpacity: 0.45 } }).addTo(map);
  DATA.uptime.filter(u => u.parameter_name === "PM2.5").forEach(st => {
    if (st.meets_75pct_benchmark) {
      L.circle([st.latitude, st.longitude], { radius: 10000, color: "#D90368", weight: 0.6, fillColor: "#D90368", fillOpacity: 0.12 }).addTo(map);
      L.circle([st.latitude, st.longitude], { radius: 5000, color: "#D90368", weight: 0.8, fillColor: "#D90368", fillOpacity: 0.22 }).addTo(map);
      L.circleMarker([st.latitude, st.longitude], { radius: 4.5, color: "#0E1F2F", fillColor: "#0E1F2F", fillOpacity: 1 }).bindPopup(`<strong>${st.location_name}</strong> · ${st.adjusted_uptime_pct}% uptime`).addTo(map);
    } else {
      L.circle([st.latitude, st.longitude], { radius: 10000, color: "#D90368", weight: 1.2, dashArray: "4,4", fillOpacity: 0 }).bindPopup(`<strong>${st.location_name} (FAILED 75%)</strong> · ${st.adjusted_uptime_pct}% uptime`).addTo(map);
    }
  });
  const top10 = DATA.blindspots.filter(b => b.parameter_name === "PM2.5").slice(0, 10);
  const maxS = Math.max(...top10.map(r => r.pop_weighted_blindspot_score));
  let bSvg = `<svg viewBox="0 0 420 340" width="100%">`;
  top10.forEach((r, i) => {
    const y = i * 32 + 6, bw = (r.pop_weighted_blindspot_score / maxS) * 185;
    bSvg += `<text x="145" y="${y+13}" text-anchor="end" font-size="11" fill="#0E1F2F">${r.sa2_name}</text>`;
    bSvg += `<rect x="152" y="${y+2}" width="${bw.toFixed(1)}" height="15" fill="#0E1F2F"/>`;
    bSvg += `<text x="${157 + bw}" y="${y+13}" font-family="Atkinson Hyperlegible Mono" font-size="9.5" fill="#4A5E6D">${r.dist_to_station_km}km</text>`;
  });
  document.getElementById("sa2-bars").innerHTML = bSvg + `</svg>`;
}

document.querySelectorAll(".tab").forEach(t => t.addEventListener("click", () => {
  document.querySelectorAll(".tab, .panel").forEach(el => el.classList.remove("active"));
  t.classList.add("active"); document.getElementById(t.dataset.tab).classList.add("active");
  if (t.dataset.tab === "t2") setTimeout(initRingMap, 50);
}));
document.querySelectorAll("#pol-btns .btn").forEach(b => b.addEventListener("click", () => {
  document.querySelectorAll("#pol-btns .btn").forEach(x => x.classList.remove("active"));
  b.classList.add("active"); renderHeatmap(b.dataset.pol);
}));
document.querySelectorAll("#idw-btns .btn").forEach(b => b.addEventListener("click", () => {

cat << 'EOF' >> src/render_four_charts.py

c3 = r"""<script>
const DATA = __PAYLOAD__;
const MONTHS = new Array("Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec");
function cellColor(p) {
  if (p === null || p === undefined) return "#E2E8F0";
  return p < 50 ? "#D90368" : p < 75 ? "#F472B6" : p < 90 ? "#94A3B8" : p < 97 ? "#334155" : "#0E1F2F";
}
function renderHeatmap(pol) {
  const chans = DATA.uptime.filter(u => pol === "ALL" || u.parameter_name === pol);
  const grid = {}; DATA.monthly.forEach(m => { grid[m.channel + "_" + m.month_num] = m.adj_pct; });
  const lPad = 175, cellW = 46, rowH = 26, topPad = 26, barGap = 18, barW = 190, w = lPad + 12 * cellW + barGap + barW + 55;
  let svg = `<svg viewBox="0 0 ${w} ${topPad + chans.length * rowH + 16}" width="100%" style="display:block;">`;
  MONTHS.forEach((m, i) => { svg += `<text x="${lPad + i * cellW + cellW/2}" y="16" text-anchor="middle" font-family="Atkinson Hyperlegible Mono" font-size="11" fill="#4A5E6D">${m}</text>`; });
  const barX0 = lPad + 12 * cellW + barGap, x25 = barX0 + 0.25 * barW;
  svg += `<text x="${barX0}" y="16" font-family="Atkinson Hyperlegible Mono" font-size="10.5" fill="#4A5E6D">Unplanned Missing %</text>`;
  svg += `<line x1="${x25}" y1="${topPad - 4}" x2="${x25}" y2="${topPad + chans.length * rowH}" stroke="#D90368" stroke-dasharray="3,3" stroke-width="1.2"/>`;
  chans.forEach((ch, r) => {
    const lbl = ch.location_name + " · " + ch.parameter_name, y = topPad + r * rowH, fail = !ch.meets_75pct_benchmark;
    svg += `<text x="${lPad - 10}" y="${y + 15}" text-anchor="end" font-family="Atkinson Hyperlegible Mono" font-size="11" font-weight="${fail?'600':'400'}" fill="${fail?'#D90368':'#0E1F2F'}">${lbl}</text>`;
    for (let m = 1; m <= 12; m++) {
      const val = grid[lbl + "_" + m], bg = cellColor(val), fg = (val !== null && val >= 75) ? "#FFFFFF" : "#0E1F2F";
      svg += `<rect x="${lPad + (m-1)*cellW + 1}" y="${y + 1}" width="${cellW - 2}" height="${rowH - 3}" fill="${bg}"/>`;
      svg += `<text x="${lPad + (m-1)*cellW + cellW/2}" y="${y + 15}" text-anchor="middle" font-family="Atkinson Hyperlegible Mono" font-size="9.5" fill="${fg}">${val !== null ? Math.round(val) + "%" : "-"}</text>`;
    }
    const missPct = Math.max(0, 100 - ch.adjusted_uptime_pct), bw = (missPct / 100) * barW;
    svg += `<rect x="${barX0}" y="${y + 4}" width="${barW}" height="${rowH - 9}" fill="#F1F5F9"/>`;
    svg += `<rect x="${barX0}" y="${y + 4}" width="${bw.toFixed(1)}" height="${rowH - 9}" fill="${fail ? '#D90368' : '#64748B'}"/>`;
    svg += `<text x="${barX0 + bw + 5}" y="${y + 15}" font-family="Atkinson Hyperlegible Mono" font-size="10" fill="${fail?'#D90368':'#0E1F2F'}">${missPct.toFixed(1)}%</text>`;
  });
  document.getElementById("heatmap-marginal").innerHTML = svg + `</svg>`;
}
function renderIdw(site) {
  const d = DATA.scatter_idw[site], pad = 42, size = 340, plot = size - pad - 18, maxV = 35;
  document.getElementById("idw-metrics").innerHTML = `<strong>${site}</strong> &middot; MAE: ${d.mae} &mu;g/m&sup3; &middot; RMSE: ${d.rmse} &mu;g/m&sup3; &middot; Mean Bias: <span style="color:${d.mbe<0?'#D90368':'#0E1F2F'}">${d.mbe>0?'+':''}${d.mbe} &mu;g/m&sup3;</span>`;
  const sc = v => pad + (Math.min(maxV, Math.max(0, v)) / maxV) * plot, scY = v => (size - pad) - (Math.min(maxV, Math.max(0, v)) / maxV) * plot;
  let sSvg = `<svg viewBox="0 0 ${size} ${size}" width="100%" style="border:1px solid #E2E8F0;background:#FAFBFB;"><line x1="${pad}" y1="${size-pad}" x2="${size-18}" y2="18" stroke="#0E1F2F" stroke-width="1.2"/><line x1="${pad}" y1="${scY(5)}" x2="${sc(30)}" y2="18" stroke="#94A3B8" stroke-dasharray="3,3"/><line x1="${sc(5)}" y1="${size-pad}" x2="${size-18}" y2="${scY(30)}" stroke="#94A3B8" stroke-dasharray="3,3"/>`;
  d.points.forEach(p => { sSvg += `<circle cx="${sc(p.x).toFixed(1)}" cy="${scY(p.y).toFixed(1)}" r="2.3" fill="#D90368" fill-opacity="0.45"/>`; });
  sSvg += `<text x="${size/2}" y="${size-8}" text-anchor="middle" font-family="Atkinson Hyperlegible Mono" font-size="10.5">Actual PM2.5 (ug/m3)</text><text x="12" y="${size/2}" transform="rotate(-90 12 ${size/2})" text-anchor="middle" font-family="Atkinson Hyperlegible Mono" font-size="10.5">IDW Predicted (ug/m3)</text></svg>`;
  document.getElementById("idw-scatter").innerHTML = sSvg;
  const maxC = Math.max(...d.hist_counts), bw = plot / d.hist_counts.length;
  let hSvg = `<svg viewBox="0 0 ${size} ${size}" width="100%" style="border:1px solid #E2E8F0;background:#FAFBFB;">`;
  d.hist_counts.forEach((c, i) => { const bh = (c / maxC) * (plot - 15); hSvg += `<rect x="${(pad + i*bw + 1).toFixed(1)}" y="${(size - pad - bh).toFixed(1)}" width="${(bw - 2).toFixed(1)}" height="${bh.toFixed(1)}" fill="#475569"/>`; });
  hSvg += `<line x1="${pad + 0.5*plot}" y1="18" x2="${pad + 0.5*plot}" y2="${size-pad}" stroke="#0E1F2F" stroke-width="1.2"/><line x1="${pad + ((d.mbe + 20)/40)*plot}" y1="18" x2="${pad + ((d.mbe + 20)/40)*plot}" y2="${size-pad}" stroke="#D90368" stroke-dasharray="4,3" stroke-width="1.5"/><text x="${size/2}" y="${size-8}" text-anchor="middle" font-family="Atkinson Hyperlegible Mono" font-size="10.5">Prediction Error: Predicted - Actual (ug/m3)</text></svg>`;
  document.getElementById("idw-hist").innerHTML = hSvg;
}
function renderO3Temp(site, targetId) {
  const d = DATA.o3_temp[site], pad = 44, size = 360, plot = size - pad - 20;
  const scX = t => pad + (Math.min(42, Math.max(0, t)) / 42) * plot, scY = o => (size - pad) - (Math.min(70, Math.max(0, o)) / 70) * plot;
  const qx = scX(d.temp_p90), qy = scY(d.o3_p90);
  let svg = `<svg viewBox="0 0 ${size} ${size}" width="100%" style="border:1px solid #E2E8F0;background:#FAFBFB;"><rect x="${qx}" y="20" width="${size - 20 - qx}" height="${qy - 20}" fill="#D90368" fill-opacity="0.08"/><line x1="${qx}" y1="20" x2="${qx}" y2="${size-pad}" stroke="#D90368" stroke-dasharray="3,3"/><line x1="${pad}" y1="${qy}" x2="${size-20}" y2="${qy}" stroke="#D90368" stroke-dasharray="3,3"/>`;
  d.points.forEach(p => { const hi = p.t >= d.temp_p90 && p.o3 >= d.o3_p90; svg += `<circle cx="${scX(p.t).toFixed(1)}" cy="${scY(p.o3).toFixed(1)}" r="2.4" fill="${hi ? '#D90368' : '#64748B'}" fill-opacity="${hi ? '0.85' : '0.4'}"/>`; });
  svg += `<text x="${pad + 6}" y="34" font-family="Atkinson Hyperlegible Mono" font-size="11" font-weight="600" fill="#0E1F2F">${site} (n=${d.n_paired} hrs)</text><text x="${pad + 6}" y="49" font-family="Atkinson Hyperlegible Mono" font-size="10" fill="#D90368">Joint >=P90: ${d.joint_hrs} hrs (T>=${d.temp_p90}C, O3>=${d.o3_p90}ppb)</text><text x="${size/2}" y="${size-8}" text-anchor="middle" font-family="Atkinson Hyperlegible Mono" font-size="10.5">Dry Bulb Temperature (C)</text><text x="13" y="${size/2}" transform="rotate(-90 13 ${size/2})" text-anchor="middle" font-family="Atkinson Hyperlegible Mono" font-size="10.5">Ozone O3 (ppb)</text></svg>`;
  document.getElementById(targetId).innerHTML = svg;
}
function renderSvgMap() {
  const W = 560, H = 460, minLon = 144.32, maxLon = 145.95, minLat = -38.52, maxLat = -37.38;
  const projX = lon => ((lon - minLon) / (maxLon - minLon)) * W, projY = lat => H - ((lat - minLat) / (maxLat - minLat)) * H;
  const kmToPx = km => (km / 88.0) * (W / (maxLon - minLon));
  let svg = `<svg viewBox="0 0 ${W} ${H}" width="100%" style="background:#F8FAFC;border:1px solid #D5DFDA;display:block;">`;
  DATA.sa2_geojson.features.forEach(f => {
    const polys = f.geometry.type === "Polygon" ? [f.geometry.coordinates] : f.geometry.coordinates;
    polys.forEach(poly => { const d = poly[0].map((pt, i) => `${i===0?'M':'L'}${projX(pt[0]).toFixed(1)},${projY(pt[1]).toFixed(1)}`).join(" ") + "Z"; svg += `<path d="${d}" fill="#E2E8F0" stroke="#FFFFFF" stroke-width="0.6"/>`; });
  });
  DATA.uptime.filter(u => u.parameter_name === "PM2.5").forEach(st => {
    const cx = projX(st.longitude).toFixed(1), cy = projY(st.latitude).toFixed(1), r5 = kmToPx(5).toFixed(1), r10 = kmToPx(10).toFixed(1);
    if (st.meets_75pct_benchmark) {
      svg += `<circle cx="${cx}" cy="${cy}" r="${r10}" fill="#D90368" fill-opacity="0.14" stroke="#D90368" stroke-width="0.6"/><circle cx="${cx}" cy="${cy}" r="${r5}" fill="#D90368" fill-opacity="0.24" stroke="#D90368" stroke-width="0.8"/><circle cx="${cx}" cy="${cy}" r="3.5" fill="#0E1F2F"/>`;
    } else {
      svg += `<circle cx="${cx}" cy="${cy}" r="${r10}" fill="none" stroke="#D90368" stroke-width="1.2" stroke-dasharray="3,3"/><circle cx="${cx}" cy="${cy}" r="3.5" fill="#FFFFFF" stroke="#D90368" stroke-width="1.8"/>`;
    }
    svg += `<text x="${Number(cx)+6}" y="${Number(cy)+3}" font-family="Atkinson Hyperlegible Mono" font-size="9.5" font-weight="600" fill="${st.meets_75pct_benchmark?'#0E1F2F':'#D90368'}">${st.location_name}</text>`;
  });
  svg += `<g transform="translate(16, 395)"><circle cx="24" cy="24" r="${kmToPx(10).toFixed(1)}" fill="#D90368" fill-opacity="0.16" stroke="#D90368" stroke-width="0.7"/><circle cx="24" cy="24" r="${kmToPx(5).toFixed(1)}" fill="#D90368" fill-opacity="0.26"/><text x="58" y="20" font-family="Atkinson Hyperlegible Mono" font-size="9.5" fill="#0E1F2F">5 km &amp; 10 km buffers (&ge;75% site)</text><text x="58" y="34" font-family="Atkinson Hyperlegible Mono" font-size="9.5" fill="#D90368">Dashed ring: &lt;75% offline site</text></g>`;
  document.getElementById("map").outerHTML = svg + `</svg>`;
  const top10 = DATA.blindspots.filter(b => b.parameter_name === "PM2.5").slice(0, 10), maxS = Math.max(...top10.map(r => r.pop_weighted_blindspot_score));
  let bSvg = `<svg viewBox="0 0 420 340" width="100%">`;
  top10.forEach((r, i) => { const y = i * 32 + 6, bw = (r.pop_weighted_blindspot_score / maxS) * 185; bSvg += `<text x="145" y="${y+13}" text-anchor="end" font-size="11" fill="#0E1F2F">${r.sa2_name}</text><rect x="152" y="${y+2}" width="${bw.toFixed(1)}" height="15" fill="#0E1F2F"/><text x="${157 + bw}" y="${y+13}" font-family="Atkinson Hyperlegible Mono" font-size="9.5" fill="#4A5E6D">${r.dist_to_station_km}km</text>`; });
  document.getElementById("sa2-bars").innerHTML = bSvg + `</svg>`;
}
document.querySelectorAll(".tab").forEach(t => t.addEventListener("click", () => { document.querySelectorAll(".tab, .panel").forEach(el => el.classList.remove("active")); t.classList.add("active"); document.getElementById(t.dataset.tab).classList.add("active"); }));
document.querySelectorAll("#pol-btns .btn").forEach(b => b.addEventListener("click", () => { document.querySelectorAll("#pol-btns .btn").forEach(x => x.classList.remove("active")); b.classList.add("active"); renderHeatmap(b.dataset.pol); }));
document.querySelectorAll("#idw-btns .btn").forEach(b => b.addEventListener("click", () => { document.querySelectorAll("#idw-btns .btn").forEach(x => x.classList.remove("active")); b.classList.add("active"); renderIdw(b.dataset.site); }));
renderHeatmap("ALL"); renderSvgMap(); renderIdw("Footscray"); renderO3Temp("Alphington", "scatter-alph"); renderO3Temp("Mooroolbark", "scatter-moor");
</script></body></html>"""
Path("index.html").write_text((c1 + c2 + c3).replace("__PAYLOAD__", json.dumps(payload)))
print("DONE")
