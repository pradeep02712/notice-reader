"""The repaired app against the app of the final test, on the same 30 notices. NOT a fair score: the repairs were made after seeing these pages. Run: python score_recheck.py"""
import json, re, statistics as st
from concurrent.futures import ProcessPoolExecutor
import score_test as T, score as S
P = T.P; D = [json.loads((T.H / f"recheck_{g}.json").read_text(encoding="utf-8")) for g in (0, 1)]; new = {n: v for d in D for n, v in d["app"].items()}
SETS = {"final test": {n: T.app[n]["html"] for n in P}, "repaired": {n: new[n].get("html", "") for n in P}}
def one(k): return k, S.total(SETS[k], "html")
if __name__ == "__main__":
    with ProcessPoolExecutor(2) as p: R = dict(p.map(one, SETS))
    for k, (t, d) in R.items(): a = T.app if k == "final test" else new; print(k, t, "nothing missed", sum(not x["lost"] and not x["bad"] for x in d.values()), "mean s", round(st.mean(a[n]["s"] for n in P), 1), "median", round(st.median(a[n]["s"] for n in P), 1))
    for n in P:
        a, b = (R[k][1][n] for k in SETS); f = lambda x: x["lost"] + x["bad"]
        won, lost = [x for x in f(a) if x not in f(b)], [x for x in f(b) if x not in f(a)]
        if won or lost: print(n, "won back", len(won), "| newly missed", lost)
    print("peak GB", [d["peak_gb"] for d in D], "errors", {n: v["error"] for n, v in new.items() if "error" in v}, "not read", [n for n in P if any("error" in r for r in new[n].get("reports", []))])
    print("read twice", {n: [c["s"] for c in new[n]["calls"] if c["for"] == "page"] for n in P if sum(c["for"] == "page" for c in new[n]["calls"]) > 1}); print("PaddleOCR missing on", [n for n in P if not any(c["for"] == "paddle ok" for c in new[n]["calls"])], "slowest", max(c["s"] for n in P for c in new[n]["calls"] if c["for"].startswith("paddle")))
    print("warned of repeats", [n for n in P if "A column or a repeated entry may be missing" in new[n].get("html", "")], "key facts shown", sum("Key facts" in new[n].get("html", "") for n in P))
