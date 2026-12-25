"""Does the page notice a lost or added "not", and an invented sentence? Planted one at a time in saved readings. No GPU. Run: python planted_meaning.py [--show]
Practice: 75 pages on which the rules were tuned. Final: the 30 notices of the final test, run with finished rules; the pages had been seen, but not for this check."""
import json, pathlib, random, re, sys
from concurrent.futures import ProcessPoolExecutor
H = pathlib.Path(__file__).resolve().parent; R = H.parent; sys.path[:0] = [str(H), str(R / "engine")]
import engine, meaning, planted_gaps
def final():
    P = {}
    for g in (0, 1):
        D = json.loads((H / f"test_{g}.json").read_text(encoding="utf-8")); V = list(D["saved"].values()); i = 0
        for n, a in D["app"].items():
            k = len(a["reports"])
            if any("error" in r for r in a["reports"]): continue
            if n[0] == "x": P[n] = (V[i]["html"], V[i].get("added", ""), V[i]["ocr"], V[i].get("extra", []))
            i += k
    return P
def texts(v): B = engine.convert(v[0], [], added=v[1])["blocks"]; return [t for (b, _), t in engine.pieces(B) if not B[b].get("added")]
def one(a):
    s, n, v, other = a; T = texts(v); rd = list(v[2]) + list(v[3]); rng = random.Random(n); base, inv = meaning.lost_words(T, rd), meaning.invented(T, rd)
    r = {"set": s, "n": n, "false_word": [(T[f["piece"]][f["start"]:f["end"]], f["says"]) for f in base], "false_sent": [T[f["piece"]][f["start"]:f["end"]] for f in inv], "drop": [], "add": [], "sent": []}
    def hit(U, p): return any(f["piece"] == p for f in meaning.lost_words(U, rd)[0:]) and True
    old = {f["piece"] for f in base}
    for p, t in enumerate(T):
        M = list(meaning.TOKEN.finditer(t)); W = [m[0].lower() for m in M]
        for i, m in enumerate(M):
            if meaning._small(W, i) and p not in old: U = T[:p] + [t[:m.start()] + t[m.end():].lstrip()] + T[p + 1:]; r["drop"].append((hit(U, p), t[max(0, m.start() - 30):m.end() + 30]))
        at = [i for i, w in enumerate(W) if w in ("is", "are", "be", "will", "shall", "may") and 0 < i < len(W) - 1 and W[i + 1] != "not"]
        if at and p not in old: m = M[rng.choice(at)]; r["add"].append((hit(T[:p] + [t[:m.end()] + " not" + t[m.end():]] + T[p + 1:], p), t[max(0, m.start() - 30):m.end() + 30]))
    for x in rng.sample(other, min(8, len(other))): r["sent"].append((any(f["piece"] == len(T) for f in meaning.invented(T + [x], rd)), x))
    return r
if __name__ == "__main__":
    A, B = planted_gaps.pages(), final(); pool = lambda P: {n: [t[a:b] for t in texts(v) for a, b in meaning.sentences(t) if 6 <= len(meaning.toks(t[a:b])) <= 30 and not engine.HINDI.search(t[a:b])] for n, v in P.items()}
    J = []
    for s, P in (("practice", A), ("final", B)): Q = pool(P); J += [(s, n, v, [x for m, l in Q.items() if m != n for x in l]) for n, v in P.items()]
    with ProcessPoolExecutor(8) as ex: X = list(ex.map(one, J, chunksize=2))
    for s in ("practice", "final"):
        Y = [r for r in X if r["set"] == s]; f = lambda k: (lambda l: f"{sum(h for h, _ in l)} of {len(l)} ({100 * sum(h for h, _ in l) / max(1, len(l)):.0f}%)")([x for r in Y for x in r[k]])
        print(f"{s}: {len(Y)} pages | small word taken out, marked: {f('drop')} | 'not' put in, marked: {f('add')} | sentence from another notice put in, marked: {f('sent')} | with nothing planted: {sum(len(r['false_word']) for r in Y)} word marks, {sum(len(r['false_sent']) for r in Y)} sentence marks")
        for r in Y:
            if r["false_word"] or r["false_sent"]: print("   ", r["n"], r["false_word"], r["false_sent"])
        if "--show" in sys.argv:
            for k in ("drop", "add", "sent"): print("  not marked,", k, [t for r in Y for h, t in r[k] if not h][:25])
