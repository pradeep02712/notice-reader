"""Does PaddleOCR, as an extra checker, hide real mistakes? One digit (or one letter of an e-mail address) is changed at a time in
Patram's saved readings of the 40 pages, and we count how often the page marks it. Run: python planted.py [--engine folder]"""
import functools, json, os, pathlib, random, sys
from concurrent.futures import ProcessPoolExecutor
H = pathlib.Path(__file__).resolve().parent; ROOT = H.parent
ENG = sys.argv[sys.argv.index("--engine") + 1] if "--engine" in sys.argv else str(ROOT / "engine")
sys.path[:0] = [ENG, str(ROOT / "engine")]
def letters(evaluate, src, ocr, extra, seed):
    """The same idea for e-mail addresses: one letter dropped or changed."""
    rng = random.Random(seed); from engine import to_blocks, pieces, values, cross_check
    tot = hit = 0; base = {f["text"] for f in cross_check(to_blocks(src)[0], ocr, extra=extra)["unclear"]}
    for a in sorted({s[x:y] for _, s in pieces(to_blocks(src)[0]) for x, y, k, _ in values(s) if k == "email address"} - base):
        i = rng.choice([i for i, c in enumerate(a) if c.isalpha() and 0 < i < len(a) - 1 and a[i - 1] not in "@." and a[i + 1] not in "@."])
        new = a[:i] + (a[i + 1:] if rng.random() < .5 else rng.choice([c for c in "abcdefghiklmnoprstu" if c != a[i].lower()]) + a[i + 1:])
        c = cross_check(to_blocks(src.replace(a, new, 1))[0], ocr, extra=extra)["unclear"]; tot += 1; hit += any(f["text"] == new for f in c)
    return tot, hit
@functools.lru_cache
def load(p): return json.loads((ROOT / p).read_text(encoding="utf-8"))
def job(a):
    n, seed, use = a; import evaluate
    r = load("phase4/phase4_results.json")["ours"][n]["raw"]; e = list(r["extra"])
    if use: e.append(load("phase4/phase4_ppocr.json")["pages"][n])
    d = evaluate.injected(r["html"], r["ocr"], seed, e); return use, d[:3], letters(evaluate, r["html"], r["ocr"], e, seed), [(n, *q) for q in d[3]]
if __name__ == "__main__":
    P = [f"t{i:02d}" for i in range(1, 41)]; T = {u: [0] * 5 for u in (False, True)}; quiet = {False: [], True: []}
    with ProcessPoolExecutor(max(2, (os.cpu_count() or 4) - 2)) as ex:
        for use, d, l, q in ex.map(job, [(n, s, u) for u in (False, True) for s in range(3) for n in P]):
            T[use] = [x + y for x, y in zip(T[use], (*d, *l))]; quiet[use] += q
    for u in T:
        t, h, a, lt, lh = T[u]; print(f"{'with' if u else 'without'} PaddleOCR: digits {t} changed, {h} marked exactly ({100*h/t:.1f}%), {a} noticed on the page ({100*a/t:.1f}%); e-mail letters {lt} changed, {lh} marked ({100*lh/max(lt,1):.1f}%)"); print("   missed:", quiet[u][:12])
