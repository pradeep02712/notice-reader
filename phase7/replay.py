"""The saved readings of the final test, turned into pages by today's code: does anything differ from the pages made in the test, apart from the key facts? No GPU. Run: python replay.py"""
import json, pathlib, re, sys
from concurrent.futures import ProcessPoolExecutor
H = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(H.parent / "engine")]
import engine
def go(g):
    d = json.loads((H / f"test_{g}.json").read_text(encoding="utf-8")); V = list(d["saved"].values()); out = []; i = 0
    body = lambda h: re.sub(r'<section class="check facts".*?</section>', "", h[h.index("<main>"):], flags=re.S)
    for n, a in d["app"].items():
        k = len(a["reports"]); ok = [r for r in a["reports"] if "error" not in r]
        if len(ok) < k: out.append((n, "not read in the test")); continue
        ps = [engine.convert(v["html"], v["ocr"], boxes=v["boxes"], cut=v["cut"], extra=v["extra"], added=v.get("added", "")) for v in V[i:i + k]]; i += k
        out.append((n, "same" if body(engine.render_document(ps)) == body(a["html"]) else "DIFFERS " + str([p["report"]["repeats"] for p in ps])))
    return out
if __name__ == "__main__":
    with ProcessPoolExecutor(2) as p: R = [x for y in p.map(go, (0, 1)) for x in y]
    print(sum(r == "same" for _, r in R), "of", len(R), "the same;", [x for x in R if x[1] != "same"])
