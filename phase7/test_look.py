"""Extra look at the final test, written after seeing the results: what the gap check added, and the pages without x22, where our app crashed. Not the locked score. Run: python test_look.py"""
import re, statistics as st
from concurrent.futures import ProcessPoolExecutor
import score_test as T, score as S
P = T.P; R = [n for n in P if n != "x22"]
cut = lambda h: re.sub(r'<h2 id="added">.*?(?=</section>|</main>)', "", h, flags=re.S)
SETS = {"ours": {n: T.app[n]["html"] for n in P}, "without the pieces read again": {n: cut(T.app[n]["html"]) for n in P}, "Patram alone": {n: T.alone[n]["html"] for n in P}}
def one(k): return k, S.total(SETS[k], "html")[1]
if __name__ == "__main__":
    with ProcessPoolExecutor(3) as p: D = dict(p.map(one, SETS))
    miss = lambda k, n: len(D[k][n]["lost"]) + len(D[k][n]["bad"])
    for k in D:
        for name, ps in (("30 pages", P), ("29 pages, x22 left out", R)): print(f"{k}, {name}: facts {sum(len(T.key7.K[n]['facts']) - len(D[k][n]['lost']) for n in ps)}/{sum(len(T.key7.K[n]['facts']) for n in ps)}, rows {sum(len(T.key7.K[n]['rows']) - len(D[k][n]['bad']) for n in ps)}/{sum(len(T.key7.K[n]['rows']) for n in ps)}, nothing missed {sum(not miss(k, n) for n in ps)}/{len(ps)}")
    for n in P:
        g = [x for w in ("lost", "bad") for x in D["without the pieces read again"][n][w] if x not in D["ours"][n][w]]
        if g: print("the gap check won back", n, g)
    print("ours better on", [n for n in P if miss("ours", n) < miss("Patram alone", n)], "worse on", [n for n in P if miss("ours", n) > miss("Patram alone", n)])
    for k, o in (("ours", T.app), ("alone", T.alone)): print(k, "seconds a page without x22: mean", round(st.mean(o[n]["s"] for n in R), 1), "median", round(st.median(o[n]["s"] for n in R), 1))
    print("where our time goes, mean s over 29 pages", {k: round(sum(c["s"] for n in R for c in T.app[n]["calls"] if c["for"].startswith(k)) / 29, 1) for k in ("page", "facts", "part", "ocr", "paddle")})
    print("marks", {n: [re.sub("<.*?>", "", m) for m in re.findall(r"<mark.*?</mark>", T.app[n]["html"])] for n in P if "<mark" in T.app[n]["html"]})
