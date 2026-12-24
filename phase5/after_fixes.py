"""python after_fixes.py: the 40 Phase 4 pages scored again after the Phase 5 fixes, from the saved readings (no GPU).
These pages had been SEEN when the fixes were made, so this is not a fair test. The first-look score is in ../phase4/RESULTS.md.
Patram's and Tesseract's readings are the ones saved in Phase 4; PaddleOCR's are its saved plain-text readings of the same pages."""
import json, pathlib, re, sys
H = pathlib.Path(__file__).resolve().parent; ROOT = H.parent; sys.path[:0] = [str(ROOT / "engine"), str(ROOT / "phase4")]
import engine as E, score as S
R = json.loads((ROOT / "phase4/phase4_results.json").read_text(encoding="utf-8"))["ours"]; P = json.loads((ROOT / "phase4/phase4_ppocr.json").read_text(encoding="utf-8"))["pages"]
def pages(paddle=True): return {n: E.convert(d["raw"]["html"], ocr=d["raw"]["ocr"], boxes=d["raw"]["boxes"], cut=d["raw"]["cut"], extra=d["raw"]["extra"] + ([P[n]] if paddle else [])) for n, d in R.items()}
def show(name, outs):
    T, D = S.total(outs, "html"); m = {n: len(S.UNCLEAR.findall(h)) for n, h in outs.items()}; whole = sum(not d["lost"] and not d["bad"] for d in D.values())
    print(f"{name:44} facts {T['facts_right']}/{T['facts']}  rows {T['rows_right']}/{T['rows']}  titles {T['title_right']}/{T['title']}  pages with nothing missed {whole}/40  marks {sum(m.values())} {({n: v for n, v in m.items() if v})}")
if __name__ == "__main__":
    show("First look (frozen, the fair score)", {n: d["html"] for n, d in R.items()})
    a = pages(False); show("After fixes, pages seen, no PaddleOCR", {n: r["html"] for n, r in a.items()})
    b = pages(); show("After fixes, pages seen, with PaddleOCR", {n: r["html"] for n, r in b.items()})
    for n, r in b.items():
        for f in r["report"]["unclear"]: print("  ", n, "value", f["text"], "->", f.get("other"))
        for f in r["report"]["rows"]: print("  ", n, "row", f["label"], "|", f["kind"], "|", f.get("merged") or f.get("edge") or f["other"])
        for f in r["report"]["labels"]: print("  ", n, "label", f["text"], "|", f["says"], "|", f["label"][:60])
