"""Picks new scanned notices for the Phase 8 test: the image-only PDFs of our survey in a fixed random order, without any used before. Run: python pick.py FOLDER (downloads there)"""
import csv, hashlib, json, pathlib, random, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import quote
R = pathlib.Path(__file__).resolve().parent.parent; D = pathlib.Path(sys.argv[1])
used = {u for f in R.glob("*/**/sources.json") if "release" not in f.parts and "phase8" not in f.parts for s in json.loads(f.read_text(encoding="utf-8")).values() if isinstance(s, dict) for u in [s.get("url")]}
rows = sorted({(r["url"], r["sample"]) for r in csv.DictReader(open(R / "evidence/notice_survey.csv", encoding="utf-8")) if r["result"] == "image"} ); rows = [r for r in rows if r[0] not in used and "HINDI" not in r[0].upper() and not (r[1].startswith("cbse") and False)]
random.Random(8).shuffle(rows); print(len(rows), "unused scanned PDFs,", len(used), "used before")
def get(a):
    i, (u, s) = a
    try:
        b = urllib.request.urlopen(urllib.request.Request(quote(u, safe="/:%?=&"), headers={"User-Agent": "Mozilla/5.0"}), timeout=30).read(); assert b[:1024].lstrip()[:4] == b"%PDF", b[:20]
        (D / f"{i:02d}.pdf").write_bytes(b); return i, s, u, hashlib.sha256(b).hexdigest()
    except Exception as e: return i, s, u, "FAILED " + repr(e)[:60]
if __name__ == "__main__":
    with ThreadPoolExecutor(12) as ex: L = list(ex.map(get, enumerate(rows[:60])))
    (D / "list.json").write_text(json.dumps(L, indent=0)); print(sum("FAILED" not in x[3] for x in L), "downloaded", __import__("collections").Counter(x[1] for x in L if "FAILED" not in x[3]))
