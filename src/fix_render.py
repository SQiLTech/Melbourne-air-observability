from pathlib import Path

src = Path("src/render_four_charts.py").read_text()
# Keep only the clean c1 and c2 sections before c3_a
clean_top = src[:src.index("c3_a =")]

c3_clean = '''c3 = r"""<script>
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
    const lbl = ch.location_name + " \u00b7 " + ch.parameter_name, y = topPad + r * rowH, fail = !ch.meets_75pct_benchmark;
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
'''

Path("src/render_four_charts.py").write_text(clean_top + c3_clean)
