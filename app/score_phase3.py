"""Scores the live Kaggle run. Usage: python score_phase3.py phase3_results.json
Re-renders the saved Patram and OCR readings with the current engine, so it needs no GPU."""
import json, pathlib, re, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent / "engine")]
import engine, evaluate
import truth_phase3 as K
R = json.load(open(sys.argv[1], encoding="utf-8")); norm = evaluate.norm
def page(raw, extra=True): return engine.convert(raw["html"], raw["ocr"], boxes=raw["boxes"], cut=raw["cut"], extra=raw["extra"] if extra else ())
def score(k, r):
    rows = evaluate.page_rows(engine.render(r["blocks"], r["report"], r["report"]["handwriting"], 0)); s = {"rows": 0, "right": 0, "right_marked": 0, "wrong_marked": 0, "silent": []}
    for w in K.ROWS.get(k, []):
        s["rows"] += 1; hit = [x for x in rows if all(norm(c) in x[0] for c in w)]
        if hit: s["right"] += 1; s["right_marked"] += hit[0][1]
        else:
            near = max(rows, key=lambda x: sum(norm(c) in x[0] for c in w), default=None)
            if near and near[1]: s["wrong_marked"] += 1
            else: s["silent"].append(w[-2:])
    import html as H; txt = norm(H.unescape(engine.UNCLEAR_RX.sub("", re.sub(r"<[^>]+>", " ", engine.render(r["blocks"], r["report"], r["report"]["handwriting"], 0)))))
    s["facts"] = f'{sum(norm(f) in txt for f in K.FACTS.get(k, []))}/{len(K.FACTS.get(k, []))}'; s["lost"] = [f for f in K.FACTS.get(k, []) if norm(f) not in txt]
    return s
if __name__ == "__main__":
    for f, raws in R["raw"].items():
        d = R["docs"][f]; print(f"\n## {f}: {d['state']}, {d['pages']} pages, {d['seconds']} s, per page {d['page_s']}")
        for i, raw in enumerate(raws or [], 1):
            if not raw: print(i, "NOT READ"); continue
            r = page(raw); q = r["report"]; old = page(raw, False)["report"]
            print(i, "careful re-read" if raw["careful"] else "", {k: v for k, v in score((f, i), r).items() if v not in (0, [], "0/0")}, f"| marked {len(q['unclear'])} of {q['checked']} (without clean-up reading {len(old['unclear'])}):", [(x["text"], x["other"]) for x in q["unclear"]][:8], "| rows:", [(x["label"][:40], x["kind"]) for x in q["rows"]][:6], "| missing:", q["missing"], "| left out:", q["left_out"][:4], "| lists:", [b["marks"] for b in r["blocks"] if any(b.get("marks", []))])
    for a in R["asks"]: print("ASK", a[0][:20], a[2], "->", a[3].split("Answer: ", 1)[-1][:120], a[4], "s")
    print("load", R["load_s"], "s, peak GB", R.get("peak_gb"))
    p2 = json.load(open(pathlib.Path(__file__).resolve().parent.parent / "engine" / "phase2_results.json", encoding="utf-8"))
    n0 = n1 = 0
    for n, t in R["extra"].items():
        o = p2["ocr"][n]; A = dict(boxes=list(p2["boxes"][n].values())); h = p2["parse"]["short_prefill"][n]["text"]; x, y = (engine.convert(h, [o["psm3"], o["psm6"]], extra=e, **A)["report"] for e in ((), [t])); n0 += len(x["unclear"]); n1 += len(y["unclear"])
        if len(x["unclear"]) != len(y["unclear"]): print(" clean-up", n, len(x["unclear"]), "->", len(y["unclear"]), [f["text"] for f in y["unclear"]])
    print("marks on the 20 pages:", n0, "->", n1)
