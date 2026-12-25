"""How long must a screen-reader user listen before the answer is spoken? A calculation from saved outputs, not a test with people. Run: python listening.py [--pages]
Questions and accepted answers: the key written before the final test (last date, time, fee, contact, place or website). 30 notices.
Way 1: listen from the top. Way 2: step through the headings, then listen from the heading that stands last before the answer; this user always picks the right heading,
which is the best case, the same for every tool. A tool without headings has only way 1. Our own Reading check is spoken like the rest, and an answer inside it does not count.
Way 3, for dates, times and amounts on our page: follow the link in the Reading check to the list at the end and listen until the answer. "Notice Reader before" is the app as it
was before this measurement, with the whole Reading check at the top; the measurement is what made us change it, so these pages were not new for the change.
Speech: 180 words a minute; every two digits count as one word; headings, lists and tables are announced as NVDA does ("heading level 2", "row 3 column 2")."""
import json, pathlib, re, statistics as st, sys
from concurrent.futures import ProcessPoolExecutor
H = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parent / "engine")]
import engine          # today's code, before score_test brings in the folder with the frozen one
assert "frozen" not in engine.__file__
from bs4 import BeautifulSoup, NavigableString
WPM = 180; Q = {"last_date": "Last date", "time": "Time", "fee_or_amount": "Fee or amount", "contact": "Contact", "where_or_website": "Place or website"}
cost = lambda s: len(re.findall(r"[^\W\d_]+|\d{1,2}", s)) * 60 / WPM
flat = lambda s: re.sub(r"[\W_]+", "", re.sub(r"(\d)\s?(st|nd|rd|th)\b", r"\1", s.lower()))
def speech(out, kind):
    """[(text, is a heading, counts as page text)] in the order a screen reader speaks it."""
    if kind == "text": return [(l, False, True) for l in out.split("\n") if l.strip()]
    s = BeautifulSoup(out, "html.parser"); o = []
    for t in s(["style", "script", "head", "title"]): t.decompose()
    def walk(n, ok):
        for c in n.children:
            if type(c) is NavigableString:
                if c.strip(): o.append((" ".join(c.split()), False, ok))
            elif not getattr(c, "name", None): continue
            elif re.fullmatch("h[1-6]", c.name): o.append((" ".join(c.get_text(" ").split()) + f" heading level {c.name[1]}", True, ok))
            elif c.name in ("ul", "ol"): o.append((f"list with {len(c.find_all('li', recursive=False))} items", False, False)); walk(c, ok)
            elif c.name == "table":
                R = [r for r in c.find_all("tr") if r.find_parent("table") is c]; o.append((f"table with {len(R)} rows", False, False))
                for i, r in enumerate(R, 1):
                    for j, x in enumerate(r.find_all(["td", "th"], recursive=False), 1): o.append((f"row {i} column {j}" if j == 1 else f"column {j}", False, False)); o.append((" ".join(x.get_text(" ").split()), False, ok))
            elif not c.find(["p", "table", "ul", "ol", "div", "section", "h1", "h2", "h3", "h4", "h5", "h6", "li", "nav"]): t = " ".join(c.get_text(" ").split()); t and o.append((t, False, ok))
            else: walk(c, ok and "check" not in (c.get("class") or []))
    walk(s, True); return o
def times(S, want):
    """Seconds until the answer has been spoken, for way 1 and way 2, or None when it is not on the page."""
    want = [flat(w) for w in want]; run, at = "", []
    for i, (t, _, ok) in enumerate(S):
        if ok: f = flat(t); run += f; at += [i] * len(f)
    ends = [at[k + len(w) - 1] for w in want for k in [run.find(w)] if k >= 0]
    if not ends: return None
    e = min(ends); inside = lambda i: next((cost(S[i][0][:k]) for k in range(1, len(S[i][0]) + 1) if any(w in flat(S[i][0][:k]) for w in want)), cost(S[i][0]))          # stop inside a long paragraph
    one = sum(cost(S[i][0]) for i in range(e)) + inside(e); hs = [i for i in range(e + 1) if S[i][1]]
    if not hs: return one, one
    h = hs[-1]; two = sum(cost(S[i][0]) for i in hs[:-1]) + (inside(e) if h == e else cost(S[h][0]) + sum(cost(S[i][0]) for i in range(h + 1, e)) + inside(e)); return one, min(one, two)
def by_list(out, want):
    """Way 3: everything up to the end of the Reading check, then the list."""
    s = BeautifulSoup(out, "html.parser"); box, lst = s.select_one("section[aria-labelledby=chk]"), s.select_one("section[aria-labelledby=dates]")
    if not box or not lst: return None
    want = [flat(w) for w in want]; first = 0
    for x in s.find("main").descendants:
        if x is box: break
        if type(x) is NavigableString and x.strip(): first += cost(x)
    t = first + cost(box.get_text(" ") + " heading level 2") + cost("Dates, times and amounts heading level 2 " + lst.find("p").get_text(" ") + f" list with {len(lst.find_all('li'))} items")
    for li in lst.find_all("li"):
        x = li.get_text(" "); t += cost(x + " link")
        if any(w in flat(x) for w in want): return t
    return None
def job(a): name, n, out, kind, F = a; S = speech(out, kind); return name, n, {q: (t + (min(filter(None, (t[1], by_list(out, F[q]) if kind == "html" else None))),) if (t := times(S, F[q])) else None) for q in Q if F.get(q)}, sum(cost(t) for t, _, _ in S)
def outputs():
    import score_test as T
    new = {n: v for g in (0, 1) for n, v in json.loads((H / f"recheck_{g}.json").read_text(encoding="utf-8"))["app"].items()}
    now = {}
    for g in (0, 1):
        d = json.loads((H / f"recheck_{g}.json").read_text(encoding="utf-8")); V = list(d["saved"].values()); i = 0
        for n, a in d["app"].items():
            ps = [engine.convert(v["html"], v["ocr"], boxes=v["boxes"], cut=v["cut"], extra=v["extra"], added=v.get("added", "")) for v in V[i:i + len(a["reports"])]]; i += len(ps); now[n] = engine.render_document(ps)
        assert i == len(V)
    return T.key7.F, T.P, [("Notice Reader", now, "html"), ("Notice Reader before", {n: new[n].get("html", "") for n in T.P}, "html")] + [(s, o, k) for s, o, k, _ in T.SYS[1:]]
if __name__ == "__main__":
    F, P, SYS = outputs(); SYS = [x for x in SYS if x[0] != "Tesseract"] + [x for x in SYS if x[0] == "Tesseract"]
    with ProcessPoolExecutor(8) as ex: X = list(ex.map(job, [(s, n, o.get(n) or "", k, F[n]) for s, o, k in SYS for n in P], chunksize=4))
    D = {s: {(n, q): v for a, n, d, _ in X if a == s for q, v in d.items()} for s, _, _ in SYS}; every = [k for k in D[SYS[0][0]] if all(D[s][k] for s in ("Notice Reader", "Patram alone, asked plainly", "PaddleOCR text"))]
    print(f"{len(D[SYS[0][0]])} questions on {len(P)} notices; {len(every)} are answered by our page, Patram alone and PaddleOCR, and only those are timed\n")
    print("| | Answer is on the page | Median seconds, from the top | Mean | Median seconds, by headings | Mean | Median seconds, best of the ways | Mean | Whole page, median |\n|---|---|---|---|---|---|---|---|---|")
    for s, _, _ in SYS:
        v = [D[s][k] for k in every if D[s][k]]; print(f"| {s} | {sum(bool(x) for x in D[s].values())} | {st.median(x[0] for x in v):.0f} | {st.mean(x[0] for x in v):.0f} | {st.median(x[1] for x in v):.0f} | {st.mean(x[1] for x in v):.0f} | {st.median(x[2] for x in v):.0f} | {st.mean(x[2] for x in v):.0f} | {st.median(w for a, _, _, w in X if a == s):.0f} |" + (f" (timed on {len(v)})" if len(v) < len(every) else ""))
    for q, l in Q.items():
        ks = [k for k in every if k[1] == q]
        if ks: print(f"{l:18} n={len(ks):2}  best way, median:", "  ".join(f"{s.split(',')[0]} {st.median(D[s][k][2] for k in ks if D[s][k]):.0f}" for s, _, _ in SYS))
    ks = [k for k in every if k[1] in ("last_date", "time", "fee_or_amount")]; print(f"\nDates, times and fees together, {len(ks)} questions, best way: median (mean) " + "  ".join(f"{s.split(',')[0]} {st.median(v):.0f} ({st.mean(v):.0f})" for s, _, _ in SYS for v in [[D[s][k][2] for k in ks if D[s][k]]]))
    for s in ("Patram alone, asked plainly", "PaddleOCR text"): d = [D["Notice Reader"][k][2] - D[s][k][2] for k in ks]; print(f"Notice Reader against {s}: sooner on {sum(x < -1 for x in d)}, later on {sum(x > 1 for x in d)}, within a second on {sum(abs(x) <= 1 for x in d)}")
    if "--pages" in sys.argv:
        for k in every: print(k, {s: tuple(round(z) for z in D[s][k]) if D[s][k] else None for s, _, _ in SYS})
