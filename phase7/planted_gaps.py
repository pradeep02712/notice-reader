"""Does the app notice when a piece of the page is missing? From each saved page one piece at a time (a paragraph, heading, list item or table cell) is taken
out, and all three checks for missing text run again on the same OCR readings. The checks were tuned on many of these pages, so this shows their limits, not
a fair score. Run: python planted_gaps.py [--misses]"""
import copy, json, pathlib, re, sys
from concurrent.futures import ProcessPoolExecutor
H = pathlib.Path(__file__).resolve().parent; R = H.parent; sys.path[:0] = [str(R / "engine")]
import engine, gaps
def pages():
    P = {}
    for f, k in (("phase4/phase4_results.json", "ours"), ("phase5/phase5_results.json", "new")):
        for n, d in json.loads((R / f).read_text(encoding="utf-8"))[k].items(): P[n] = (d["raw"]["html"], "", d["raw"]["ocr"], d["raw"].get("extra", []))
    for g in (0, 1):
        D = json.loads((H / f"rehearsal_{g}.json").read_text(encoding="utf-8"))
        for n, v in zip(D["app"], D["saved"].values()):
            if n not in P: P[n] = (v["html"], v.get("added", ""), v["ocr"], v.get("extra", []))
    return P
def warn(B, ocr, extra, words_only=False):
    a = set(gaps.find_gaps(" ".join(x for _, x in engine.pieces(B)), ocr + extra))
    return a if words_only else a | set(engine.left_out(B, ocr)) | {str(x) for x in engine.cross_check(B, ocr, (), extra)["missing"]}
def one(a):
    n, (h, added, ocr, extra) = a; B = engine.convert(h, [], added=added)["blocks"]; first = warn(B, ocr, extra); out = []
    for (bi, at), t in list(engine.pieces(B)):
        w = len(re.findall(r"[A-Za-z]{2,}", t))
        if not w and not re.search(r"\d", t): continue
        C = B[:bi] + [copy.deepcopy(B[bi])] + B[bi + 1:]; b = C[bi]
        if at is None: b["text"] = ""
        elif at == "cap": b["caption"] = ""
        elif isinstance(at, int): b["items"][at] = ""
        elif at[0] == "note": b["notes"][at[1]] = ""
        else: b["grid"][at[0]][at[1]]["text"] = ""
        out.append((w, bool(warn(C, ocr, extra) - first), t, b["t"], n))
    return n, sorted(first), out
if __name__ == "__main__":
    P = pages()
    with ProcessPoolExecutor(6) as ex: D = list(ex.map(one, P.items(), chunksize=3))
    print(len(P), "pages; warned about missing text with nothing removed:", {n: f for n, f, _ in D if f}); A = [x for _, _, v in D for x in v]
    say = lambda name, s: print(f"{name}: noticed {sum(x[1] for x in s)} of {len(s)} ({100 * sum(x[1] for x in s) / max(1, len(s)):.0f}%)"); T = [x for x in A if x[3] != "table"]; C = [x for x in A if x[3] == "table"]
    for lo, hi in ((0, 3), (4, 9), (10, 19), (20, 39), (40, 9999)): say(f"text outside tables, {lo}-{hi if hi < 9999 else 'more'} words", [x for x in T if lo <= x[0] <= hi])
    say("table cells", C); say("text outside tables that holds a date, time, amount or e-mail address", [x for x in T if any(v[2] in ("date", "time", "amount", "email address") for v in engine.values(x[2]))])
    if "--misses" in sys.argv: [print("  ", x[4], x[0], x[2][:130]) for x in T if not x[1]]
