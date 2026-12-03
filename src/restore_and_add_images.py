import re
from pathlib import Path

# Rebuild cleanly from our deterministic pipeline
import subprocess, sys
subprocess.run([sys.executable, "src/build_final_site.py"], check=True)

html = Path("index.html").read_text()

# 1. Remove ALL pulsing pink dots completely
html = re.sub(r'<span class="live-dot"></span>', '', html)

# 2. Add clean editorial image styling
img_css = """
  .editorial-figure {
    margin: 0 0 1.4rem 0;
    border: 1px solid #D5DFDA;
    background: #FFFFFF;
    overflow: hidden;
  }
  .editorial-figure img {
    width: 100%;
    height: 230px;
    object-fit: cover;
    display: block;
    filter: contrast(1.03) saturate(0.92);
  }
  .editorial-caption {
    font-family: 'Space Mono', monospace;
    font-size: 0.72rem;
    color: #4A5E6D;
    padding: 0.5rem 0.85rem;
    background: #FAFBFB;
    border-top: 1px solid #EEF2F0;
  }
  .inline-banner {
    display: grid;
    grid-template-columns: 240px 1fr;
    gap: 1.25rem;
    align-items: center;
    background: #FAFBFB;
    border: 1px solid #D5DFDA;
    padding: 1rem;
    margin-bottom: 1.25rem;
  }
  .inline-banner img {
    width: 100%;
    height: 140px;
    object-fit: cover;
    border: 1px solid #D5DFDA;
    display: block;
  }
  @media (max-width: 720px) { .inline-banner { grid-template-columns: 1fr; } }
</style>
"""
html = html.replace("</style>", img_css)

# 3. Embed Melbourne Urban Airshed banner right above "What This Research Is About"
hero_fig = """
  <figure class="editorial-figure">
    <img src="https://unsplash.com" alt="Melbourne city skyline and Yarra River urban airshed" loading="lazy" />
    <figcaption class="editorial-caption">Greater Melbourne urban airshed (Yarra Valley basin): dispersion patterns across inner industrial corridors and outer growth suburbs require continuous multi-site particulate monitoring.</figcaption>
  </figure>
"""
html = html.replace('  <section class="card" style="background:#FAFBFB;border-left:4px solid #0E1F2F;">', hero_fig + '\n  <section class="card" style="background:#FAFBFB;border-left:4px solid #0E1F2F;">')

# 4. Embed Atmospheric Monitoring Instrumentation context card inside Tab 01
instrument_fig = """
      <div class="inline-banner">
        <img src="https://unsplash.com" alt="Precision environmental telemetry and regulatory monitoring equipment" loading="lazy" />
        <div>
          <strong style="font-size:0.95rem;">Why Channel-Level Auditing Matters</strong>
          <p style="font-size:0.86rem;color:#4A5E6D;margin:0.35rem 0 0;">EPA Victoria stations house separate physical instruments inside each enclosure, a Beta Attenuation Monitor (BAM) for PM2.5, a TEOM microbalance for PM10, and a UV photometer for O3. One instrument can fail for months while the station's weather mast continues reporting.</p>
        </div>
      </div>
"""
html = html.replace('<div class="controls" id="pol-btns">', instrument_fig + '\n      <div class="controls" id="pol-btns">')

Path("index.html").write_text(html)
print("Restored centered layout, removed pink dots, and added contextual Melbourne & instrumentation photography!")
