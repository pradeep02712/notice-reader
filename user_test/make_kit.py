"""python make_kit.py: builds the files for the screen-reader test in user_test/materials from the saved readings and page pictures.
Needs phase4/pages (run fetch_pages.py first if the pictures are not there). No GPU."""
import json, pathlib, sys
from PIL import Image
H = pathlib.Path(__file__).resolve().parent; R = H.parent; sys.path[:0] = [str(R / "engine")]
import engine as E
O = json.loads((R / "phase4/phase4_results.json").read_text(encoding="utf-8"))["ours"]; P = json.loads((R / "phase4/phase4_ppocr.json").read_text(encoding="utf-8"))["pages"]
M = H / "materials"; M.mkdir(exist_ok=True)
KIT = {"notice-1": "t23", "notice-2": "t10", "table-1": "t31", "table-2": "t08", "warning": "t13"}
for name, n in KIT.items():
    r = O[n]["raw"]; h = E.convert(r["html"], ocr=r["ocr"], boxes=r["boxes"], cut=r["cut"], extra=r["extra"] + [P[n]])["html"]
    (M / f"{name}-our-page.html").write_text(h, encoding="utf-8")
    if name != "warning": Image.open(R / f"phase4/pages/{n}.jpg").convert("RGB").save(M / f"{name}-scan.pdf", resolution=200, title="", author="")          # a picture-only PDF, like the original
    print(name, n, "marks:", h.count("<mark"))
