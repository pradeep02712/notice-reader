"""Candidates -> the 40 test pages t01..t40, at 200 dpi exactly as the app opens them. Usage: python make_pages.py scratch_dir
Screened by eye on small previews, for language and kind only: kept if mainly English and a notice, circular, annexure or form page.
Left out: Hindi, Marathi, Punjabi, Tamil pages; brochures, posters, certificates, screenshots; lists naming private people (21, 40, 65); 3 files that did not download."""
import json, sys, pathlib, io
H = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(H.parent / "app")]; import reader
import pypdfium2 as pdfium
OUT = {1, 7, 10, 13, 17, 20, 21, 22, 24, 29, 30, 32, 36, 40, 41, 49, 51, 52, 54, 57, 58, 59, 60, 64, 65, 66, 67, 69}
C = [c for c in json.load(open(sys.argv[1] + "/p4/candidates.json")) if "page" in c and c["i"] not in OUT][:40]
src = {}
for k, c in enumerate(C, 1):
    doc = pdfium.PdfDocument(c["pdf"]); p = doc[c["page"] - 1]; w, h = p.get_size()
    im = p.render(scale=min(reader.DPI / 72, 4000 / max(w, h))).to_pil().convert("RGB"); im.thumbnail((2400, 2400))
    n = f"t{k:02d}"; im.save(H / "pages" / f"{n}.jpg", quality=92); src[n] = {"url": c["url"], "page": c["page"], "of": c["pages"], "from": c["from"], "candidate": c["i"], "size": im.size}
json.dump(src, open(H / "pages/sources.json", "w"), indent=1); print(len(src), {n: (v["candidate"], v["size"]) for n, v in src.items()})
