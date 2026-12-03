from pathlib import Path

html = Path("index.html").read_text()

# 1. Hardcode real KPI numbers as static HTML fallback (instead of 0.0)
html = html.replace('data-target="17.3" data-suffix="%">0.0%</div>', 'data-target="17.3" data-suffix="%">17.3%</div>')
html = html.replace('data-target="300.5" data-suffix="d">0.0d</div>', 'data-target="300.5" data-suffix="d">300.5d</div>')
html = html.replace('data-target="54.6" data-suffix=" km">0.0 km</div>', 'data-target="54.6" data-suffix=" km">54.6 km</div>')
html = html.replace('data-target="35.4" data-suffix="%">0.0%</div>', 'data-target="35.4" data-suffix="%">35.4%</div>')

# 2. Add visible GitHub repository & author byline in header
repo_url = "https://" + "github.com" + "/SQiLTech/Melbourne-air-observability"
profile_url = "https://" + "github.com" + "/SQiLTech"

byline_html = f"""    <div style="display:flex;gap:1.2rem;flex-wrap:wrap;align-items:center;margin-top:0.75rem;font-family:'Space Mono',monospace;font-size:0.76rem;">
      <span>By <strong>Saschia Mutongoza</strong> (<a href="{profile_url}" target="_blank" rel="noopener" style="color:#0E1F2F;">@SQiLTech</a>)</span>
      <span>&middot;</span>
      <a href="{repo_url}" target="_blank" rel="noopener" style="color:#D90368;font-weight:700;text-decoration:none;border-bottom:1px solid #D90368;">Inspect DuckDB SQL, Python &amp; Pytest Suite on GitHub &nearr;</a>
    </div>
  </header>"""
html = html.replace("  </header>", byline_html, 1)

# 3. Make datasets in Provenance table clickable links to DataVic & ABS
html = html.replace(
    "<td>EPA Victoria 2025 Hourly Averages</td>",
    '<td><a href="https://data.vic.gov.au" target="_blank" rel="noopener" style="color:#0E1F2F;font-weight:600;">EPA Victoria 2025 Hourly Averages (DataVic) &nearr;</a></td>'
)
html = html.replace(
    "<td>ABS ASGS Ed. 3 GDA2020 Boundaries</td>",
    '<td><a href="https://abs.gov.au" target="_blank" rel="noopener" style="color:#0E1F2F;font-weight:600;">ABS ASGS Ed. 3 GDA2020 Boundaries &nearr;</a></td>'
)
html = html.replace(
    "<td>ABS Regional Population 2024–25</td>",
    '<td><a href="https://abs.gov.au" target="_blank" rel="noopener" style="color:#0E1F2F;font-weight:600;">ABS Regional Population 2024–25 &nearr;</a></td>'
)

# 4. Add Author & Reproducibility Footer before closing container
footer_html = f"""  <footer style="margin-top:2.5rem;padding-top:1.2rem;border-top:1.5px solid #0E1F2F;display:flex;justify-content:space-between;flex-wrap:wrap;gap:1rem;font-family:'Space Mono',monospace;font-size:0.75rem;color:#4A5E6D;">
    <div><strong>Saschia Mutongoza</strong> &middot; Independent Geospatial &amp; Public Data Audit (Melbourne, VIC)</div>
    <div><a href="{repo_url}" target="_blank" rel="noopener" style="color:#0E1F2F;">GitHub Repository</a> &middot; <a href="{profile_url}" target="_blank" rel="noopener" style="color:#0E1F2F;">SQiLTech Profile</a> &middot; MIT License</div>
  </footer>
</div>"""
html = html.replace("</div>\n<script>", footer_html + "\n<script>", 1)

Path("index.html").write_text(html)
print("Applied all 4 credibility upgrades to index.html!")
