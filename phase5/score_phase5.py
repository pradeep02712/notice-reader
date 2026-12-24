"""python score_phase5.py [--misses]: scores the Phase 5 GPU run from its saved outputs (no GPU).
1. 12 fresh notices: code, key and scorer frozen first (frozen/SHA256.txt). 2. 100 random tables of the public PubTabNet benchmark."""
import json, pathlib, random, re, statistics as st, sys
H = pathlib.Path(__file__).resolve().parent; R = H.parent; sys.path[:0] = [str(H), str(R / "phase4")]
import key_new; sys.modules["key"] = key_new
import functools, score as S, teds as T; T.lev = functools.lru_cache(None)(T.lev)          # same numbers, only faster
D = json.loads((H / "phase5_results.json").read_text(encoding="utf-8")); mean = st.mean
def notices():
    N = D["new"]; print(f"12 FRESH NOTICES (first look), pages read: {len(N)}")
    for name, o in (("Our system", {n: d["html"] for n, d in N.items()}), ("Patram alone", {n: d["reads"][0]["html"] for n, d in N.items()}), ("Tesseract (psm 6)", {n: d["raw"]["ocr"][1] for n, d in N.items()}), ("PaddleOCR plain text", {n: (d["raw"]["extra"] + [""])[1] for n, d in N.items()})):
        X, L = S.total(o, "html" if name in ("Our system", "Patram alone") else "text"); whole = sum(not d["lost"] and not d["bad"] for d in L.values())
        print(f"  {name:22} facts {X['facts_right']}/{X['facts']}  rows {X['rows_right']}/{X['rows']}  titles as headings {X['title_right']}/{X['title']}  pages with nothing missed {whole}/{len(L)}")
        if "--misses" in sys.argv: [print("      missed", n, x) for n, d in L.items() for x in d["lost"] + d["bad"]]
    m = {n: re.findall(r"<mark[^>]*>(.*?)</mark>", d["html"]) for n, d in N.items()}; s = [d["seconds"] for d in N.values()]
    print("  marks", sum(map(len, m.values())), {n: v for n, v in m.items() if v}); print(f"  seconds a page: mean {mean(s):.1f}, median {st.median(s):.1f}, max {max(s):.1f}; PaddleOCR's part: {mean([x for d in N.values() for x in d['paddle_s']]):.1f}; read twice: {[n for n, d in N.items() if len(d['reads']) > 1]}")
def job(a):
    n, k, h, t = a; return n, k, T.teds(h, t), T.teds(h, t, True), T.teds(h, t, True, False)
def bench():
    B = {n: d for n, d in D["bench"].items() if "html" in d}; P = D.get("structure", {}).get("pages", {}); J = []
    for n, d in B.items(): J += [(n, "Our system", d["html"], d["truth"]), (n, "Patram alone", d["reads"][0]["html"], d["truth"]), (n, "PP-StructureV3", P.get(n, ""), d["truth"])]
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor() as ex: Q = list(ex.map(job, sorted(J, key=lambda j: -len(j[3]))))
    print(f"\nPUBTABNET, {len(B)} random validation tables (seed 6060). TEDS, 1 = perfect"); rng = random.Random(1)
    for k in ("Our system", "Patram alone", "PP-StructureV3"):
        q = [x for x in Q if x[1] == k]; v = [x[3] for x in q]; b = sorted(mean(rng.choices(v, k=len(v))) for _ in range(2000))
        print(f"  {k:16} strict {mean(x[2] for x in q):.3f}  merged cells repeated {mean(v):.3f} (95% range {b[50]:.3f}-{b[1950]:.3f})  structure only {mean(x[4] for x in q):.3f}  no table found {sum(x[3] == 0 for x in q)}")
    V = {(x[0], x[1]): x for x in Q}; print("  Table by table, our system minus the other (95% range)")
    for k, i, name in (("PP-StructureV3", 3, "repeated"), ("PP-StructureV3", 2, "strict"), ("Patram alone", 3, "repeated"), ("Patram alone", 2, "strict")):
        v = [V[n, "Our system"][i] - V[n, k][i] for n in B]; b = sorted(mean(rng.choices(v, k=len(v))) for _ in range(4000)); print(f"    {k:15} {name:9} {mean(v):+.3f} ({b[100]:+.3f} to {b[3900]:+.3f})  better on {sum(x > .001 for x in v)}, worse on {sum(x < -.001 for x in v)}")
    s = [d["seconds"] for d in B.values()]; p = list(D.get("structure", {}).get("seconds", {}).values()); print(f"  seconds a table: ours mean {mean(s):.1f}, median {st.median(s):.1f}; PP-StructureV3 mean {mean(p) if p else 0:.1f}; read twice {sum(len(d['reads']) > 1 for d in B.values())}; cut off {sum(d['reads'][-1]['cut'] for d in B.values())}; marks {sum(d['html'].count('<mark') for d in B.values())}")
    if "--misses" in sys.argv: [print("     ", *x) for x in sorted((x for x in Q if x[1] == "Our system"), key=lambda x: x[3])[:15]]
if __name__ == "__main__":
    notices(); bench(); print("\n", {k: D.get(k) for k in ("load_s", "peak_gb_notices", "smi", "models", "errors")})
