"""python check_axe.py path/to/axe.min.js: automatic accessibility check (axe-core, WCAG 2 A and AA) of the 40 pages our app made."""
import json, sys, pathlib
from playwright.sync_api import sync_playwright
H = pathlib.Path(__file__).resolve().parent; R = json.loads((H / "phase4_results.json").read_text(encoding="utf-8"))["ours"]; axe = pathlib.Path(sys.argv[1]).read_text(encoding="utf-8")
bad = {}; tables = heads = 0
with sync_playwright() as p:
    b = p.chromium.launch(); g = b.new_page(viewport={"width": 1280, "height": 900})
    for n, d in R.items():
        g.set_content(d["html"]); g.evaluate(axe)
        v = g.evaluate("axe.run({runOnly:['wcag2a','wcag2aa','wcag21a','wcag21aa']}).then(r=>r.violations.map(x=>[x.id,x.nodes.length,x.nodes[0].html.slice(0,160)]))")
        if v: bad[n] = v
        t, h = g.evaluate("[document.querySelectorAll('table').length,[...document.querySelectorAll('table')].filter(t=>t.querySelector('th')).length]"); tables += t; heads += h
    b.close()
print(len(R), "pages,", len(bad), "with violations", bad); print("tables", tables, "with header cells", heads)
