"""Does Patram see words crossed out by hand? Usage on a GPU: crossed.py OUT PAGES_X PAGES_Y
46 untouched pages (x24 has real crossed-out words, the others none that we know of) are asked one question each. On 20 of them a pen line is drawn through a few printed words; these are asked and also read in the app's normal way, to see whether Patram writes <del>.
Rule fixed before the run: the question goes into the app only if it names the words on at least 14 of the 20 drawn pages, and claims crossed-out words on at most 1 of the 45 untouched pages other than x24."""
import json, pathlib, random, re, sys, time
H = pathlib.Path(__file__).resolve().parent; R = H.parent; sys.path[:0] = [str(R / "app"), str(R / "engine")]
import reader
from PIL import ImageDraw
Q = "Look for printed words that someone has crossed out by hand with a pen line drawn through them. Underlined words, signatures and stamps do not count. If there are none, answer: None. Otherwise copy only the crossed-out words."
def draw(im, rng):
    """A shaky pen line through 3 to 5 neighbouring printed words. Returns (picture, words)."""
    im = im.copy(); B = [b for b in reader.tesseract(im)[1][1] if re.fullmatch(r"[A-Za-z]{3,}[,.]?", b[0]) and 14 < b[4] < 60]; L = {}
    for b in B: L.setdefault(round((b[2] + b[4] / 2) / 14), []).append(b)
    rows = [sorted(v, key=lambda b: b[1]) for v in L.values() if len(v) >= 6]
    if not rows: return im, []
    r = rng.choice(rows); k = rng.randint(3, 5); i = rng.randrange(len(r) - k + 1); w = r[i:i + k]; d = ImageDraw.Draw(im); a, b = w[0][1] - 4, w[-1][1] + w[-1][3] + 4; y0, y1 = [x[2] + x[4] / 2 for x in (w[0], w[-1])]
    P = [(x, y0 + (y1 - y0) * (x - a) / (b - a) + rng.uniform(-2.5, 2.5)) for x in range(a, b, 14)]; d.line(P, fill=rng.choice([(25, 25, 110), (30, 30, 30), (20, 40, 150)]), width=rng.choice([4, 5, 6]), joint="curve"); return im, [x[0].strip(",.") for x in w]
if __name__ == "__main__":
    OUT = pathlib.Path(sys.argv[1]); F = [f for d in sys.argv[2:4] for f in sorted(pathlib.Path(d).glob("*.jpg")) if f.stem not in ("x03",)]; M = reader.Patram(); D = {"question": Q, "clean": {}, "drawn": {}}
    save = lambda: OUT.write_text(json.dumps(D, ensure_ascii=False), encoding="utf-8"); ask = lambda im: M._run(im, Q, 200)[0]
    P = {f.stem: reader.open_pages(f.read_bytes())[0] for f in F}
    for n, im in P.items(): t = time.time(); D["clean"][n] = {"answer": ask(im), "s": round(time.time() - t, 1)}; save(); print(n, D["clean"][n], flush=True)
    D["x24_read"] = M.read(P["x24"])[0]; save(); print("x24", re.findall("<(?:del|s|strike)>.*?<", D["x24_read"]), flush=True)
    for n in random.Random(8).sample([n for n in P if n != "x24"], 20):
        im, w = draw(P[n], random.Random(n))
        if w: t = time.time(); D["drawn"][n] = {"words": w, "answer": ask(im), "s": round(time.time() - t, 1)}; save(); print(n, D["drawn"][n], flush=True)
    for n, d in D["drawn"].items(): d["read"] = M.read(draw(P[n], random.Random(n))[0])[0]; save(); print(n, "read", re.findall("<(?:del|s|strike)>.*?<", d["read"]), flush=True)
    print("CROSSED DONE")
