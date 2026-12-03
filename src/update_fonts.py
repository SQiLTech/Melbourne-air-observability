from pathlib import Path

html = Path("index.html").read_text()

old_fonts = "family=Atkinson+Hyperlegible+Mono:wght@400;600&family=Atkinson+Hyperlegible+Next:wght@400;600;700"
new_fonts = "family=Fraunces:opsz,wght@9..144,600;9..144,700&family=Plus+Jakarta+Sans:wght@400;500;600;700&family=Space+Mono:wght@400;700"

html = html.replace(old_fonts, new_fonts)
html = html.replace("'Atkinson Hyperlegible Next', sans-serif", "'Plus Jakarta Sans', -apple-system, sans-serif")
html = html.replace("Atkinson Hyperlegible Mono", "Space Mono")

serif_rule = "  h1, h2 { font-family: 'Fraunces', Georgia, serif; letter-spacing: -0.015em; }\n"
html = html.replace("  h1 {", serif_rule + "  h1 {")

Path("index.html").write_text(html)
print("Applied Fraunces + Plus Jakarta Sans + Space Mono typography to index.html!")
