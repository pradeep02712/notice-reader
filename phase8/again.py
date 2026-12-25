"""The third try, checked on a GPU: page x02 as it is, tilted, photographed and stained (the same altered pictures as in run8.py), read by the app after the repair. Usage: again.py OUT PAGES_X
In the first run (run8.json) x02 lost 18 of 27 facts as it is and 20 when stained. The repair was made after seeing that, so this is a check, not a test score."""
import io, json, pathlib, random, re, sys, time
H = pathlib.Path(__file__).resolve().parent; R = H.parent; sys.path[:0] = [str(R / "app"), str(R / "engine")]
import reader
from PIL import Image, ImageDraw, ImageFilter
s = (H / "run8.py").read_text(encoding="utf-8"); exec(s[s.index("def tilt("):s.index("S = sorted(")])          # tilt, photo and stain, letter for letter
OUT, X = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]); L = {}; M = reader.Patram(); calls = []; real = M._run
def logged(im, prompt, limit, ban=False): t = time.time(); r = real(im, prompt, limit, ban); calls.append({"size": im.size, "way": "part" if prompt != reader.PROMPT else "fast" if ban else "careful", "cut": r[1], "s": round(time.time() - t, 1), "text": r[0]}); return r
M._run = logged
for name, fn in (("as it is", lambda i, r: i), ("tilted 3 degrees", tilt), ("poor phone photo", photo), ("stained and folded", stain)):
    im = fn(reader.open_pages((X / "x02.jpg").read_bytes())[0], random.Random("x02")); im.thumbnail((2400, 2400)); t = time.time(); r = reader.read_document([im], M); rep = r["pages"][0].get("report", {})
    L[name] = {"x02": {"html": r["html"], "s": round(time.time() - t, 1), "marks": len(rep.get("unclear", [])), "checked": rep.get("checked"), "calls": list(calls)}}; calls.clear(); OUT.write_text(json.dumps(L, ensure_ascii=False), encoding="utf-8"); print(name, L[name]["x02"]["s"], [(c["way"], c["size"], c["cut"], c["s"]) for c in L[name]["x02"]["calls"]], flush=True)
print("AGAIN DONE")
