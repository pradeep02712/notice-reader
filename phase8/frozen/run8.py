"""The GPU part of Phase 8. Usage: run8.py OUT PAGES_X PAGES_Y. One process, one GPU, 4-bit Patram.
fields: the JSON question on the 17 new pages (y) and on the 30 pages of the final test (x, seen before by the app, never by this question).
cover: a value is painted over on the scan, and Patram is asked for it. altered: 10 pages of the final test tilted, photographed badly or stained, read by the whole app."""
import io, json, pathlib, random, re, sys, time
R = pathlib.Path(__file__).resolve().parent.parent; sys.path[:0] = [str(R / "app"), str(R / "engine"), str(R / "phase8")]
import reader, fields
from PIL import Image, ImageDraw, ImageFilter
OUT, X, Y = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3]); L = {"fields": {}, "cover": [], "altered": {}}
sys.path.append(str(R / "phase7/frozen")); import key7_before_run as key7, key8
M = reader.Patram(); save = lambda: OUT.write_text(json.dumps(L, ensure_ascii=False), encoding="utf-8")
load = lambda f: reader.open_pages(f.read_bytes())[0]; OCR = {}
P = [f for f in sorted(X.glob("x*.jpg")) if f.stem != "x03"] + sorted(Y.glob("y*.jpg"))
Q = {"last_date": "What is the last date by which the reader must act?", "time": "At what time?", "fee": "What is the fee or amount to be paid?"}
F = {n: {"last_date": f.get("last_date", []), "time": f.get("time", []), "fee": f.get("fee_or_amount", [])} for n, f in key7.F.items()} | {n: {q: f[q] for q in Q} for n, f in key8.K.items()}
for f in P:
    n = f.stem; im = load(f); t = time.time(); a, cut = M._run(im, fields.PROMPT, 300); s = round(time.time() - t, 1); o = OCR[n] = reader.tesseract(im)
    L["fields"][n] = {"answer": a, "s": s, "cut": cut, "readings": o[0] + o[2]}; save(); print("fields", n, s, a[:200].replace("\n", " "), flush=True)
def cover(im, boxes, wants):
    """Paints over every run of printed words that holds one of the wanted values. Returns the picture and how many places."""
    im = im.copy(); d = ImageDraw.Draw(im); k = 0
    for B in boxes:
        for w in {fields.flat(x) for x in wants}:
            for i in range(len(B)):
                run = ""
                for j in range(i, min(i + 6, len(B))):
                    run += fields.flat(B[j][0])
                    if w and w in run and w not in fields.flat("".join(b[0] for b in B[i + 1:j + 1])):
                        for _, l, t, wd, h in B[i:j + 1]: d.rectangle((l - 6, t - 5, l + wd + 6, t + h + 5), fill=(40, 40, 40))
                        k += 1; break
                    if len(run) > 40: break
    return im, k
for f in P:
    n = f.stem
    for q, want in F[n].items():
        if not want: continue
        im, k = cover(load(f), OCR[n][1], want)
        if not k: L["cover"].append({"page": n, "field": q, "covered": 0}); continue
        left = [t for t in reader.tesseract(im)[0]]; still = any(fields.flat(w) in fields.flat(t) for w in want for t in left)          # printed a second time where the first pass did not see it
        L["cover"].append({"page": n, "field": q, "covered": k, "still_there": still, "open": M.ask(load(f), Q[q]), "asked": M.ask(im, Q[q]), "json": M._run(im, fields.PROMPT, 300)[0]}); save(); print("cover", {a: str(b)[:90] for a, b in L["cover"][-1].items()}, flush=True)
def tilt(im, r): return im.rotate(r.choice((-3, 3)), expand=True, fillcolor="white", resample=Image.BICUBIC)
def photo(im, r):
    """A quick phone photo: seen from an angle, one side in shadow, slightly out of focus, strongly compressed."""
    w, h = im.size; a, b = int(.05 * w), int(.03 * h); im = im.transform((w, h), Image.QUAD, (-a, -b, 0, h, w, h + b, w + a, 0), resample=Image.BICUBIC, fillcolor=(120, 110, 100)).filter(ImageFilter.GaussianBlur(1.2))
    g = Image.linear_gradient("L").rotate(90).resize((w, h)).point(lambda v: 110 + v * 145 // 255); im = Image.composite(im, Image.new("RGB", (w, h), (30, 28, 25)), g); o = io.BytesIO(); im.save(o, "JPEG", quality=35); return Image.open(o).convert("RGB")
def stain(im, r):
    """Tea stains and a fold."""
    w, h = im.size; s = Image.new("L", (w, h), 0); d = ImageDraw.Draw(s)
    for _ in range(5): x, y, k = r.randrange(w), r.randrange(h), r.randrange(w // 10, w // 4); d.ellipse((x - k, y - k, x + k, y + k), fill=r.randrange(70, 130)); d.ellipse((x - k, y - k, x + k, y + k), outline=170, width=9)
    im = Image.composite(Image.new("RGB", (w, h), (120, 80, 40)), im, s.filter(ImageFilter.GaussianBlur(4))); ImageDraw.Draw(im).line((0, h // 2, w, h // 2 + 6), fill=(150, 150, 150), width=5); return im
S = sorted(random.Random(8).sample([f.stem for f in P if f.stem[0] == "x" and f.stem != "x22"], 10)); print("altered pages", S, flush=True)          # x22 alone would take 20 minutes
for n in S:
    for name, fn in (("as it is", lambda i, r: i), ("tilted 3 degrees", tilt), ("poor phone photo", photo), ("stained and folded", stain)):
        im = fn(load(X / f"{n}.jpg"), random.Random(n)); im.thumbnail((2400, 2400)); t = time.time(); r = reader.read_document([im], M); rep = r["pages"][0].get("report", {})
        L["altered"].setdefault(name, {})[n] = {"html": r["html"], "s": round(time.time() - t, 1), "marks": len(rep.get("unclear", [])), "checked": rep.get("checked")}; save(); print("altered", name, n, L["altered"][name][n]["s"], flush=True)
print("RUN8 DONE", flush=True)
