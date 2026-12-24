"""Choose candidates for the Phase 4 test. Usage: python pick.py scratch_dir. Random page of each image-only document (seed 4040); no OCR or model is run here.
Left out before looking: every document used in Phases 1-3 and any CBSE file whose name starts like one of them (same 9 letters)."""
import json, random, re, csv, subprocess, sys, pathlib, io
from concurrent.futures import ThreadPoolExecutor
S = pathlib.Path(sys.argv[1]); H = pathlib.Path(__file__).resolve().parent.parent
used = {v["url"] for f in ("engine/unseen/sources.json", "phase1/notices/sources.json") for v in json.load(open(H / f, encoding="utf-8")).values()}
key = lambda u: u.rsplit("/", 1)[1].lower()[:9]; fam = {key(u) for u in used if "cbse.gov" in u}
C = [(u, S / "pool" / f"{i}.pdf", "cbse") for u, k, n, i in json.load(open(S / "pool.json")) if k == "image" and "HIND" not in u.upper()]
C += [(r["url"], None, r["sample"]) for r in csv.DictReader(open(H / "evidence/notice_survey.csv", encoding="utf-8")) if r["result"] == "image"]
rng = random.Random(4040); rng.shuffle(C); out = []; seen = set(used)
for u, p, s in C:
    if u in seen or ("cbse.gov" in u and key(u) in fam): continue
    seen.add(u); out.append([u, p, s, rng.random()])
    if "cbse.gov" in u: fam.add(key(u))
def go(a):
    i, (u, p, s, r) = a
    try:
        if p is None:
            p = S / "p4/pdf" / f"{i}.pdf"
            if not p.exists(): subprocess.run(["curl", "-skL", "-m", "40", "-A", "Mozilla/5.0", "--max-filesize", "20000000", u, "-o", str(p)], timeout=45)
        import pypdf; n = len(pypdf.PdfReader(str(p)).pages); pg = int(r * min(n, 20)) + 1
        subprocess.run(["pdftoppm", "-r", "60", "-f", str(pg), "-l", str(pg), "-jpeg", "-singlefile", str(p), str(S / "p4/pg" / f"{i:03d}")], capture_output=True, timeout=40)
        return {"i": i, "url": u, "page": pg, "pages": n, "pdf": str(p), "from": s}
    except Exception as e: return {"i": i, "url": u, "error": str(e)[:80], "from": s}
if __name__ == "__main__":
    with ThreadPoolExecutor(6) as e: R = list(e.map(go, enumerate(out)))
    json.dump(R, open(S / "p4/candidates.json", "w"), indent=0)
    for r in R: print(r["i"], r["from"], r.get("page"), "/", r.get("pages"), r["url"].rsplit("/", 1)[1][:70], r.get("error", ""))
