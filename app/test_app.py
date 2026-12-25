"""Checks the whole app in a real browser with saved Patram readings (no GPU). Run: python test_app.py [axe.min.js]"""
import io, json, pathlib, sys, tempfile, threading, time, urllib.request
from PIL import Image
import reader, web
from pictures import picture
from reader import BadFile, engine
ROOT = pathlib.Path(__file__).resolve().parent.parent; P1 = ROOT / "phase1"
R = json.load(open(P1 / "phase1_results.json", encoding="utf-8")); D = {}; T = pathlib.Path(tempfile.mkdtemp())
for n in R["parse"]:
    picture(n).save(T / f"{n}.png"); im = reader.open_pages((T / f"{n}.png").read_bytes())[0]
    D[reader.page_key(im)] = {"html": R["parse"][n]["text"], "ocr": [v for k, v in R["ocr"][n].items() if k.startswith("psm")]}
class Fake(reader.Saved):
    def __init__(s): s.d = D
    def ask(s, im, q): return "The last date is 18.12.2026." if "last" in q else "The last date is 19.12.2026."
def bad(data, part):
    try: reader.open_pages(data)
    except BadFile as e: assert part in str(e), (part, str(e)); return
    raise AssertionError("accepted a bad file: " + part)
# 1. files
I = [picture(n) for n in ("n04", "n01")]
b = io.BytesIO(); I[0].save(b, "PDF", save_all=True, append_images=I[1:], resolution=200); pdf = b.getvalue()
ims = reader.open_pages(pdf); assert len(ims) == 2 and abs(ims[0].width - I[0].width) <= 2, [x.size for x in ims]
bad(b"", "empty"); bad(b"hello", "could not be opened"); bad(b"%PDF-1.4 broken", "damaged"); bad(b"x" * (reader.MAX_BYTES + 1), "larger than")
b = io.BytesIO(); Image.new("RGB", (50, 50)).save(b, "PNG"); bad(b.getvalue(), "too small")
b = io.BytesIO(); s = [Image.new("RGB", (300, 300), "white")] * 21; s[0].save(b, "PDF", save_all=True, append_images=s[1:]); bad(b.getvalue(), "21 pages")
from pypdf import PdfReader, PdfWriter
w = PdfWriter(clone_from=PdfReader(io.BytesIO(pdf))); w.encrypt("secret"); b = io.BytesIO(); w.write(b); bad(b.getvalue(), "password")
# 2. several pages, one unreadable
imgs = [reader.open_pages((T / f"{n}.png").read_bytes())[0] for n in ("n04", "n01")] + [Image.new("RGB", (900, 900), "white")]
doc = reader.read_document(imgs, Fake()); assert doc["ok"] and len(doc["pages"]) == 3 and "error" in doc["pages"][2] and "Page 3 of 3" in doc["html"] and "could not be read" in doc["html"]
import re
def order(h): L = [int(x) for x in re.findall(r"<h([1-6])", h)]; return L.count(1) == 1 and L[0] == 1 and all(y <= x + 1 for x, y in zip(L, L[1:]))
assert order(doc["html"]), "heading order"; ids = re.findall(r'id="([^"]+)"', doc["html"]); assert len(ids) == len(set(ids)), "ids must be unique"
assert all(a in ids for a in re.findall(r'href="#([^"]+)"', doc["html"])), "every link in the page must lead somewhere"
assert not reader.read_document([imgs[2]], Fake())["ok"]
a = reader.answer(imgs[1], "x", Fake(), D[reader.page_key(imgs[1])]["ocr"]); assert a["unclear"] == ["19.12.2026"], a
# 3. browser: keyboard only, then automatic accessibility checks
web.start(Fake); port = 7871; from werkzeug.serving import make_server
srv = make_server("127.0.0.1", port, web.app, threaded=True); threading.Thread(target=srv.serve_forever, daemon=True).start()
from playwright.sync_api import sync_playwright
axe = pathlib.Path(sys.argv[1]).read_text(encoding="utf-8") if len(sys.argv) > 1 else None; shots = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else None; found = []
with sync_playwright() as p:
    br = p.chromium.launch(); ctx = br.new_context(viewport={"width": 1100, "height": 900}, bypass_csp=True); pg = ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    def check(name):
        if shots: pg.screenshot(path=str(shots / f"app_{name}.png"))
        assert pg.evaluate("document.documentElement.scrollWidth<=innerWidth"), "page scrolls sideways: " + name
        if axe:
            pg.evaluate(axe); v = pg.evaluate("axe.run({runOnly:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa','best-practice']})"); found.extend((name, x["id"], x["nodes"][0]["html"][:120]) for x in v["violations"])
    U = f"http://127.0.0.1:{port}"
    def tab_to(text):
        for _ in range(40):
            pg.keyboard.press("Tab")
            if pg.evaluate("(document.activeElement.innerText||'').trim()") == text: return
        raise AssertionError("cannot reach by keyboard: " + text)
    for n in ("n04", "n01"):
        pg.goto(U); 
        if n == "n04": check("home")
        pg.set_input_files("#file", str(T / f"{n}.png")); tab_to("Read this notice"); pg.keyboard.press("Enter"); pg.wait_for_selector("#o:not([hidden])", timeout=15000)
        assert "Finished" in pg.inner_text("#s"); check("status"); tab_to("Open the notice"); pg.keyboard.press("Enter"); pg.wait_for_selector("#chk"); check("notice_" + n)
        for wd in (360,): pg.set_viewport_size({"width": wd, "height": 800}); check(f"notice_{n}_{wd}"); pg.set_viewport_size({"width": 1100, "height": 900})
    tab_to("Ask a question about this notice"); pg.keyboard.press("Enter"); pg.fill("#q", "What is the last date?"); pg.keyboard.press("Enter"); pg.wait_for_selector("#a"); assert pg.evaluate("document.activeElement.id") == "a", "focus must move to the answer"
    assert "were found" in pg.inner_text("main"); check("answer"); pg.fill("#q", "wrong"); pg.keyboard.press("Enter"); pg.wait_for_function("document.body.innerText.includes('Please confirm: 19.12.2026')")
    pg.goto(U); f = shots / "bad.pdf" if shots else pathlib.Path("bad.pdf"); f.write_bytes(b"%PDF-1.4 x"); pg.set_input_files("#file", str(f)); pg.click("button"); assert "damaged" in pg.inner_text("[role=alert]"); check("error"); f.unlink()
    assert pg.goto(U + "/notice/nope").status == 404; check("404")
    noj = br.new_context(java_script_enabled=False).new_page(); noj.goto(U); noj.set_input_files("#file", str(T / "n01.png")); noj.click("button"); end = time.time() + 15          # a busy computer needs longer
    while "Open the notice" not in noj.inner_text("main") and time.time() < end: time.sleep(.5); noj.goto(noj.url)
    assert "Open the notice" in noj.inner_text("main"), "must work without scripts"
    assert not errs, errs; br.close()
k = len(web.JOBS); web.sweep(time.time()); assert k and len(web.JOBS) == k; web.sweep(time.time() + web.KEEP + 60); assert not web.JOBS, "old notices must be deleted"
srv.shutdown(); print("axe:", "not run" if not axe else found or "no violations"); print("APP CHECKS PASSED" if not found else "ACCESSIBILITY PROBLEMS FOUND")
