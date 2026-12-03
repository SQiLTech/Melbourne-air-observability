import re
from pathlib import Path

html = Path("index.html").read_text()

# Extract panels & scripts from the current index.html
overview = re.search(r'<div id="t0"[^>]*>(.*?)</div>\s*<div id="t1"', html, re.S).group(1)
t1 = re.search(r'<div id="t1"[^>]*>(.*?)</div>\s*<div id="t2"', html, re.S).group(1)
t2 = re.search(r'<div id="t2"[^>]*>(.*?)</div>\s*<div id="t3"', html, re.S).group(1)
t3 = re.search(r'<div id="t3"[^>]*>(.*?)</div>\s*<div id="t4"', html, re.S).group(1)
t4 = re.search(r'<div id="t4"[^>]*>(.*?)</div>\s*</main>', html, re.S).group(1)
scripts = "\n".join(re.findall(r'<script>.*?</script>', html, re.S))

page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8" /><meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>What Melbourne's Air-Quality Network Cannot See: 2025 Audit</title>
<link href="https://googleapis.com" rel="stylesheet">
<style>
  :root {{ --bg: #F6F8F7; --surface: #FFFFFF; --ink: #0E1F2F; --muted: #4A5E6D; --rule: #D5DFDA; --magenta: #D90368; }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; background: var(--bg); color: var(--ink); font-family: 'Plus Jakarta Sans', -apple-system, sans-serif; line-height: 1.55; padding: 2rem 1.5rem 4rem; }}
  .container {{ max-width: 1120px; margin: 0 auto; }}
  header {{ border-top: 3px solid var(--ink); border-bottom: 1px solid var(--rule); padding: 1.2rem 0 1rem; margin-bottom: 1.2rem; }}
  .kicker {{ font-family: 'Space Mono', monospace; font-size: 0.76rem; letter-spacing: 0.08em; text-transform: uppercase; color: var(--muted); }}
  h1, h2 {{ font-family: 'Fraunces', Georgia, serif; letter-spacing: -0.015em; }}
  h1 {{ font-size: 2.15rem; line-height: 1.15; margin: 0.35rem 0 0.5rem; }}
  h2 {{ font-size: 1.3rem; margin: 0 0 0.35rem; }}
  .subtitle {{ font-size: 0.9rem; color: var(--muted); margin: 0 0 0.9rem; }}
  .editorial-figure {{ margin: 0 0 1.4rem 0; border: 1px solid var(--rule); background: var(--surface); overflow: hidden; }}
  .editorial-figure img {{ width: 100%; height: 220px; object-fit: cover; display: block; }}
  .editorial-caption {{ font-family: 'Space Mono', monospace; font-size: 0.72rem; color: var(--muted); padding: 0.5rem 0.85rem; background: #FAFBFB; border-top: 1px solid #EEF2F0; }}
  .inline-banner {{ display: grid; grid-template-columns: 230px 1fr; gap: 1.2rem; align-items: center; background: #FAFBFB; border: 1px solid var(--rule); padding: 1rem; margin-bottom: 1.2rem; }}
  .inline-banner img {{ width: 100%; height: 135px; object-fit: cover; border: 1px solid var(--rule); display: block; }}
  .kpi-strip {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 0.9rem; margin-bottom: 1.4rem; }}
  .kpi-box {{ background: var(--surface); border: 1px solid var(--rule); padding: 0.9rem 1.1rem; transition: transform 0.2s ease, box-shadow 0.2s ease; }}
  .kpi-box:hover {{ transform: translateY(-3px); box-shadow: 0 8px 20px rgba(14,31,47,0.07); border-color: var(--ink); }}
  .kpi-num {{ font-family: 'Space Mono', monospace; font-size: 1.55rem; font-weight: 700; color: var(--ink); }}
  .kpi-num.alert {{ color: var(--magenta); }}
  .kpi-cap {{ font-size: 0.8rem; color: var(--muted); margin-top: 0.15rem; }}
  .tabs {{ position: sticky; top: 0; z-index: 500; background: rgba(246,248,247,0.92); backdrop-filter: blur(8px); display: flex; gap: 0.4rem; flex-wrap: wrap; border-bottom: 1.5px solid var(--ink); padding: 0.65rem 0 0.75rem; margin-bottom: 1.5rem; }}
  .tab, .btn {{ font-family: 'Space Mono', monospace; font-size: 0.78rem; padding: 0.4rem 0.8rem; border: 1px solid var(--ink); background: var(--surface); color: var(--ink); cursor: pointer; transition: all 0.15s ease; }}
  .tab:hover, .btn:hover {{ transform: translateY(-1px); box-shadow: 0 3px 8px rgba(14,31,47,0.1); }}
  .tab.active, .btn.active {{ background: var(--ink); color: #FFFFFF; }}
  .panel {{ display: none; }}
  .panel.active {{ display: block; animation: fadeSlide 0.28s ease-out; }}
  @keyframes fadeSlide {{ from {{ opacity: 0; transform: translateY(6px); }} to {{ opacity: 1; transform: translateY(0); }} }}
  .card {{ background: var(--surface); border: 1px solid var(--rule); padding: 1.45rem 1.7rem; margin-bottom: 1.5rem; transition: box-shadow 0.2s ease; }}
  .card:hover {{ box-shadow: 0 8px 24px rgba(14,31,47,0.05); }}
  .controls, .search-bar {{ display: flex; gap: 0.45rem; flex-wrap: wrap; margin-bottom: 0.9rem; align-items: center; }}
  .search-input {{ font-family: 'Space Mono', monospace; font-size: 0.78rem; padding: 0.36rem 0.7rem; border: 1px solid var(--ink); background: #FFFFFF; color: var(--ink); width: 240px; }}
  .grid-2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 1.5rem; }}
  .grid-map {{ display: grid; grid-template-columns: 1.2fr 0.8fr; gap: 1.5rem; }}
  .source {{ font-family: 'Space Mono', monospace; font-size: 0.73rem; color: var(--muted); margin-top: 0.8rem; border-top: 1px solid #EEF2F0; padding-top: 0.55rem; }}
  .pop-bar {{ display: flex; height: 28px; width: 100%; border: 1px solid var(--ink); margin: 0.75rem 0 1rem; font-family: 'Space Mono', monospace; font-size: 0.74rem; }}
  .pop-seg {{ display: flex; align-items: center; justify-content: center; overflow: hidden; white-space: nowrap; }}
  .slider-box {{ background: #F8FAFC; border: 1px solid var(--rule); padding: 0.75rem 1rem; margin-bottom: 1rem; display: flex; align-items: center; gap: 1rem; flex-wrap: wrap; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 0.85rem; margin-top: 0.5rem; }}
  th, td {{ text-align: left; padding: 0.52rem 0.65rem; border-bottom: 1px solid #E2E8F0; }}
  th {{ font-family: 'Space Mono', monospace; font-size: 0.74rem; color: var(--muted); background: #F8FAFC; }}
  .mono {{ font-family: 'Space Mono', monospace; }}
  #hover-hud {{ position: fixed; pointer-events: none; z-index: 9999; background: #0E1F2F; color: #FFFFFF; font-family: 'Space Mono', monospace; font-size: 0.74rem; padding: 0.45rem 0.7rem; border-radius: 3px; box-shadow: 0 6px 18px rgba(14,31,47,0.22); opacity: 0; transition: opacity 0.1s ease; max-width: 290px; line-height: 1.4; }}
  .sa2-poly {{ transition: fill 0.15s ease, fill-opacity 0.15s ease; cursor: pointer; }}
  .sa2-poly:hover {{ fill: #94A3B8 !important; fill-opacity: 0.75 !important; }}
  svg circle:hover {{ r: 5.5; stroke: #0E1F2F; stroke-width: 1.5; cursor: crosshair; }}
  @media (max-width: 860px) {{ .grid-2, .grid-map, .kpi-strip, .inline-banner {{ grid-template-columns: 1fr; }} }}
</style></head>
<body>
<div id="hover-hud"></div>
<div class="container">
  <header>
    <div class="kicker">Observability Survey Sheet · Greater Melbourne · 2025 Validated Archive</div>
    <h1>What Melbourne's Air-Quality Network Cannot See</h1>
    <p>Auditing EPA Victoria's 8,760-hour 2025 record across reliability, spatial coverage, outage reconstruction, and environmental thresholds.</p>
  </header>

  <figure class="editorial-figure">
    <img src="https://unsplash.com" alt="Melbourne urban airshed and Yarra River basin" />
    <figcaption class="editorial-caption">Greater Melbourne urban airshed (Yarra Valley basin): dispersion across inner industrial corridors and outer growth suburbs requires continuous multi-site particulate monitoring.</figcaption>
  </figure>

  {overview}

  <div class="kpi-strip">
    <div class="kpi-box"><div class="kpi-num alert" data-target="17.3" data-suffix="%">0.0%</div><div class="kpi-cap">Footscray PM2.5 annual uptime</div></div>
    <div class="kpi-box"><div class="kpi-num" data-target="300.5" data-suffix="d">0.0d</div><div class="kpi-cap">Longest single channel blackout</div></div>
    <div class="kpi-box"><div class="kpi-num" data-target="54.6" data-suffix=" km">0.0 km</div><div class="kpi-cap">Max SA2 distance to &ge;75% monitor</div></div>
    <div class="kpi-box"><div class="kpi-num alert" data-target="35.4" data-suffix="%">0.0%</div><div class="kpi-cap">Box Hill elevated-hour IDW error</div></div>
  </div>

  <nav class="tabs">
    <button class="tab active" data-tab="t1">01 · Network Reliability</button>
    <button class="tab" data-tab="t2">02 · Geographic Coverage</button>
    <button class="tab" data-tab="t3">03 · Reconstruction Accuracy</button>
    <button class="tab" data-tab="t4">04 · Environmental Interactions &amp; Glossary</button>
  </nav>

  <div id="t1" class="panel active">
    <div class="inline-banner">
      <img src="https://unsplash.com" alt="Atmospheric monitoring equipment" />
      <div>
        <strong>Why Channel-Level Auditing Matters</strong>
        <p style="font-size:0.86rem;color:#4A5E6D;margin:0.3rem 0 0;">EPA Victoria enclosures house separate physical instruments, a Beta Attenuation Monitor (BAM) for PM2.5, a TEOM microbalance for PM10, and a UV photometer for O3. One sensor can fail for months while the station's weather mast continues reporting.</p>
      </div>
    </div>
    {t1}
  </div>
  <div id="t2" class="panel">{t2}</div>
  <div id="t3" class="panel">{t3}</div>
  <div id="t4" class="panel">{t4}</div>
</div>
{scripts}
</body></html>
"""

Path("index.html").write_text(page)
print("Restored centered layout with zero pink dots and added contextual Melbourne & instrumentation photography!")
