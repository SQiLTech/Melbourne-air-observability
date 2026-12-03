import subprocess
import sys

steps = [
    "src/render_four_charts.py",
    "src/build_svg_map.py",
    "src/make_map_interactive.py",
    "src/add_narrative_glossary.py",
    "src/update_fonts.py",
    "src/add_interactivity.py",
    "src/add_motion.py",
]

for script in steps:
    print(f"Running {script}...")
    subprocess.run([sys.executable, script], check=True)

from pathlib import Path
import re

html = Path("index.html").read_text()
html = html.replace("What This Research Is About (In Plain English)", "What This Research Is About")
html = html.replace('x="58"', 'x="84"')
html = html.replace("c3981abd...392c456c", "c3981abdffcee913c4e414855350ada646a1cc9ec160981f99bab99b392c456c")
html = html.replace("449ba92c...4fca6fee", "449ba92c9eacc59f8d3b6bd02a6c49b30cdc850634ac1f9ad50bb1454fca6fee")
html = html.replace("f35d0ca0...1f6a0a8", "f35d0ca0caaf70b0933871747210e62ac3ff5f7ab7fb4876c92bb1f6e1f6a0a8")
html = html.replace('<td class="mono">', '<td class="mono" style="font-size:0.74rem;word-break:break-all;">')

Path("index.html").write_text(html)
print(f"\nCompiled finalized index.html ({Path('index.html').stat().st_size:,} bytes) successfully!")
