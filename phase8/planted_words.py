"""Does the page notice a changed word, such as "may" for "must"? Changed one at a time in saved readings. No GPU. Run: python planted_words.py [--show]
Practice: 75 pages on which the rule was made. Final: the notices of the final test. The kinds of change and these pages come from the audit that found the weakness, so this is a check of the repair, not a test on new pages."""
import collections, pathlib, random, re, sys
from concurrent.futures import ProcessPoolExecutor
R = pathlib.Path(__file__).resolve().parent.parent; sys.path[:0] = [str(R / "phase7"), str(R / "engine")]
import engine, meaning, planted_gaps, planted_meaning as pm
def both(s): d = dict(x.split(">") for x in s.split()); return dict(d, **{b: a for a, b in d.items() if b not in d})
KIND = {"must, shall, may, should": both("must>may shall>may should>may"), "weekday": both("monday>tuesday wednesday>thursday friday>monday saturday>sunday"), "number in words": both("one>two three>four five>six seven>eight ten>twenty fifteen>fifty thirty>forty hundred>thousand lakh>crore"),
        "class or number in Roman numerals": both("ix>xi x>xii viii>vii ii>iii iv>vi"), "opposites (first/last, all/some, open/closed ...)": both("first>last all>some open>closed online>offline male>female boys>girls regular>private"), "and / or": both("and>or")}
def case(new, old): return new.upper() if old.isupper() else new.capitalize() if old[0].isupper() else new
def marks(T, rd): return meaning.swapped(T, rd) + meaning.wrong_day(T, lambda s: [(a, b, v) for a, b, k, v in engine.values(s) if k == "date"])
def one(a):
    s, n, v = a; T = pm.texts(v); rd = list(v[2]) + list(v[3]); rng = random.Random(n); out = []
    for k, d in KIND.items():
        H = [(p, m) for p, t in enumerate(T) for m in re.finditer(r"\b(" + "|".join(d) + r")\b", t, re.I)]
        for p, m in rng.sample(H, min(4, len(H))):
            w = case(d[m[0].lower()], m[0]); U = T[:p] + [T[p][:m.start()] + w + T[p][m.end():]] + T[p + 1:]
            out.append((k, any(f["piece"] == p and f["start"] <= m.start() < f["end"] for f in marks(U, rd)), T[p][max(0, m.start() - 30):m.end() + 25] + " -> " + w))
    return s, n, [(T[f["piece"]][f["start"]:f["end"]], f.get("says") or f["day"]) for f in marks(T, rd)], out
if __name__ == "__main__":
    J = [("practice", n, v) for n, v in planted_gaps.pages().items()] + [("final", n, v) for n, v in pm.final().items()]
    with ProcessPoolExecutor(8) as ex: X = list(ex.map(one, J, chunksize=2))
    for s in ("practice", "final"):
        Y = [x for x in X if x[0] == s]; print(f"{s}: {len(Y)} pages | marks with nothing changed: {sum(len(x[2]) for x in Y)}", [(x[1], *f) for x in Y for f in x[2]]); tot = []
        for k in KIND: l = [h for x in Y for q, h, _ in x[3] if q == k]; tot += l; print(f"   {k}: marked {sum(l)} of {len(l)}")
        print(f"   all: marked {sum(tot)} of {len(tot)} ({100 * sum(tot) / len(tot):.0f}%)")
        if "--show" in sys.argv: print("   not marked:", [t for x in Y for _, h, t in x[3] if not h][:40])
