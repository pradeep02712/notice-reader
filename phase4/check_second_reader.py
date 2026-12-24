"""What if PaddleOCR were allowed to confirm values, as the app's third OCR reading already is? Uses saved readings and the frozen engine. Not part of the score."""
import json, re, sys, pathlib
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H / "frozen"))
import engine as E, score as S
R = json.loads((H / "phase4_results.json").read_text(encoding="utf-8"))["ours"]; P = json.loads((H / "phase4_ppocr.json").read_text(encoding="utf-8"))["pages"]
def run(add):
    outs = {}
    for n, d in R.items():
        r = d["raw"]; outs[n] = E.convert(r["html"], ocr=r["ocr"], boxes=r["boxes"], cut=r["cut"], extra=list(r["extra"]) + ([P[n]] if add else []))["html"]
    return outs
for add in (False, True):
    o = run(add); T, _ = S.total(o, "html"); m = {n: len(S.UNCLEAR.findall(h)) for n, h in o.items()}
    print("with PaddleOCR" if add else "as frozen", "facts", T["facts_right"], "rows", T["rows_right"], "titles", T["title_right"], "marks", sum(m.values()), {n: v for n, v in m.items() if v})
    print("   wrong e-mails still marked:", [bool(re.search(r"<mark[^>]*>" + re.escape(x), o[n])) for n, x in (("t16", "oavsbsr.od"), ("t27", "oavsbsr.od"), ("t27", "cbsemmediapr"), ("t27", "callcentre@cbsehiksha"))])
