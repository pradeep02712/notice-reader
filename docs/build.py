"""Builds the public demo page (docs/index.html and docs/pages/) from saved Patram readings. No GPU, no tracking, nothing loaded from elsewhere. Run: python docs/build.py"""
import html, json, pathlib, re, sys
R = pathlib.Path(__file__).resolve().parent.parent; D = R / "docs"; sys.path[:0] = [str(R / "app"), str(R / "engine")]
import reader
from bs4 import BeautifulSoup
B = "https://www.cbse.gov.in/cbsenew/documents/"; esc = html.escape; saved = reader.Saved(R / "app/samples/readings.json")
from importlib import util
f = (R / "fetch_pages.py").read_text(encoding="utf-8"); (D / "pages").mkdir(exist_ok=True)
SAMPLES = [("date_sheet", "Class 10 date sheet, 2026", "4 pages, one long exam table"), ("diabetes_circular", "Exam facilities for students with Type-1 diabetes", "2 pages, a circular with a numbered list"), ("payment_circular", "Release of exam payments", "2 pages, a circular with a last date")]
SRC = {n: B + m for n, m in re.findall(r'"(\w+)(?:\.pdf)?": "([^"]+\.pdf)"', f)}
cards, ocr = "", ""
for n, t, what in SAMPLES:
    ims = reader.open_pages((R / f"app/samples/{n}.pdf").read_bytes()); d = reader.read_document(ims, saved)
    back = '\n</main>\n<footer><p><a href="../index.html">Back to the demo</a></p></footer>'; (D / f"pages/{n}.html").write_text(d["html"].replace("\n</main>", back, 1), encoding="utf-8")
    if n == "date_sheet":
        p2 = saved.second(ims[1])[0][1]; s = BeautifulSoup(d["html"], "html.parser"); day = ""
        for tr in s.select("section[aria-labelledby=p2] tr"):
            c = [x.get_text(" ", strip=True) for x in tr.find_all(["th", "td"])]; day = c[0] if len(c) == 1 else day
            if c[-1] == "SCIENCE": ours = f"Table 1 on page 2. {day}. Time, {c[0].replace(' - ', ' to ')}. Subject code, {c[1]}. Subject, {c[2]}."
        ocr = re.sub(r"[^\w\s:.,()&-]+|_+", " ", p2); ocr = " ".join(ocr.split())[:420]
    src = f' · <a href="{SRC[n]}">the original scan at cbse.gov.in</a>' if n in SRC else ""
    cards += f'<li><h3>{esc(t)}</h3><p>{esc(what)}</p><p><a href="pages/{n}.html">Read our page: {esc(t)}</a>{src}</p></li>'
CSS = "body{max-width:52rem;margin:0 auto;padding:1.5rem 1rem;font:1.1rem/1.6 system-ui,sans-serif;color:#111;background:#fff}h1{line-height:1.2}a{color:#0b3d91}button{font:inherit;font-weight:700;background:#0b3d91;color:#fff;border:2px solid #0b3d91;padding:.5rem 1rem;min-height:44px;cursor:pointer}:focus-visible{outline:4px solid #b34700;outline-offset:2px}.heard h2{font-size:1.25rem;margin:.5rem 0}.heard{border-left:6px solid #0b3d91;padding:.2rem 1rem;margin:1.5rem 0}.heard blockquote{margin:.5rem 0;font-family:ui-monospace,monospace;font-size:1rem;overflow-wrap:anywhere}ul.cards{list-style:none;padding:0}.cards li{border:2px solid #111;padding:.2rem 1rem;margin:1rem 0}table{border-collapse:collapse}th,td{border:1px solid #555;padding:.4rem .6rem;text-align:left}.scroll{overflow-x:auto}"
def heard(title, text, note):
    b = f'<button type="button" data-say="{esc(text)}">Play it: {esc(title)}</button>' if text else ""
    return f'<div class="heard"><h2>{esc(title)}</h2><blockquote>{esc(text) or "(silence: the file holds no text at all)"}</blockquote><p>{esc(note)}</p>{b}</div>'
JS = "const s=window.speechSynthesis;document.querySelectorAll('[data-say]').forEach(b=>{if(!s){b.hidden=true;return}b.onclick=()=>{const on=s.speaking&&b.dataset.on;s.cancel();document.querySelectorAll('[data-on]').forEach(x=>delete x.dataset.on);if(on)return;const u=new SpeechSynthesisUtterance(b.dataset.say);u.lang='en-IN';u.onend=()=>delete b.dataset.on;b.dataset.on=1;s.speak(u)}})"
T = json.loads((D / "results.json").read_text(encoding="utf-8")) if (D / "results.json").exists() else None
tab = ("<h2>What we measured</h2><p>" + esc(T["note"]) + '</p><div class="scroll" role="region" tabindex="0" aria-label="Results table"><table><thead><tr>' + "".join(f'<th scope="col">{esc(x)}</th>' for x in T["head"]) + "</tr></thead><tbody>" + "".join("<tr>" + "".join(f'<th scope="row">{esc(x)}</th>' if i == 0 else f"<td>{esc(x)}</td>" for i, x in enumerate(r)) + "</tr>" for r in T["rows"]) + "</tbody></table></div>") if T else ""
page = f'''<!DOCTYPE html><html lang="en-IN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Notice Reader: scanned notices a blind reader can use</title><style>{CSS}</style></head><body><main>
<h1>On which day is the Science exam?</h1>
<p>The Class 10 date sheet was published as a picture of paper. Here is what a screen reader has to work with, before and after Notice Reader. The buttons speak with your browser's own voice.</p>
{heard("The original file", "", "A screen reader finds nothing to read.")}
{heard("The same page after plain OCR", ocr, "The words are there, but the table is gone: no day beside Science. This is the start of page 2, as Tesseract reads it.")}
{heard("Notice Reader", ours, "A real table. The day, time and code are announced with the subject. Doubtful values are marked.")}
<h2>Read three real notices</h2><p>These pages were made earlier by Patram 1.5 on a GPU and saved. This demo does not read new files.</p><ul class="cards">{cards}</ul>
{tab}
<h2>Read your own notice</h2><p>Reading a new notice needs a GPU. The steps, the code and every test result are in the <a href="https://github.com/pradeep02712/notice-reader">repository on GitHub</a>. A mistake can go unnoticed, so check important dates with whoever sent the notice.</p>
</main><footer><p>Made for the BharatGen Patram Innovision Hackathon 2026. Patram 1.5 is by BharatGen.</p></footer><script>{JS}</script></body></html>'''
(D / "index.html").write_text(page, encoding="utf-8"); print("docs/index.html", len(page), "characters;", ours); print("OCR:", ocr[:300]); print(SRC)
