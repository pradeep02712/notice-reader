"""Fresh notices for a small fair check of the frozen Phase 5 code. Usage: python pick_new.py scratch_dir. No OCR or model is run here.
Links are read from the public CBSE circular pages; every document used before, and any CBSE file whose name starts like one of them
(same 9 letters), is left out. Order: seed 5050. One random page of each picture-only document."""
import html, json, pathlib, random, re, subprocess, sys, urllib.parse
from concurrent.futures import ThreadPoolExecutor
import pypdfium2 as pdfium
S = pathlib.Path(sys.argv[1]); H = pathlib.Path(__file__).resolve().parent.parent
used = {v["url"] for f in ("engine/unseen/sources.json", "phase1/notices/sources.json", "phase4/pages/sources.json") for v in json.load(open(H / f, encoding="utf-8")).values()}
name = lambda u: urllib.parse.unquote(u.rsplit("/", 1)[1]).lower(); key = lambda u: name(u)[:9]; fam = {key(u) for u in used} | {"facilitie", "release_r", "revised_c"}
B = "https://www.cbse.gov.in/cbsenew/"
P = [B + x for x in ("cbse.html", "examination_Circular.html", "examination_circular.html", "circulars.html", "whatsnew.html", "affiliation_circular.html", "training_circular.html", "index.html")]
def curl(u, o, t=25): subprocess.run(["curl", "-skL", "-m", str(t), "-A", "Mozilla/5.0", "--max-filesize", "15000000", u, "-o", str(o)], timeout=t + 5); return pathlib.Path(o)
def links(a):
    i, u = a
    try: t = curl(u, S / f"pool/p{i}.html").read_bytes().decode("utf-8", "ignore")
    except Exception: return []
    return [urllib.parse.urljoin(u, html.unescape(x)).replace(" ", "%20") for x in re.findall(r'href=["\']([^"\']+?\.pdf)["\']', t, re.I)]
def look(a):
    i, u, r = a
    try:
        d = pdfium.PdfDocument(curl(u, S / f"pool/{i}.pdf").read_bytes()); n = len(d); m = min(n, 5)
        if sum(len(re.sub(r"\s", "", d[k].get_textpage().get_text_bounded())) for k in range(m)) / m >= 50: return None
        pg = int(r * min(n, 20)) + 1; return {"i": i, "url": u, "page": pg, "of": n}
    except Exception: return None
if __name__ == "__main__":
    with ThreadPoolExecutor(8) as e: L = sorted({x for l in e.map(links, enumerate(P)) for x in l if "HIND" not in x.upper()})
    print("links", len(L)); rng = random.Random(5050); rng.shuffle(L); C = []
    for u in L:
        if u in used or key(u) in fam: continue
        fam.add(key(u)); C.append((len(C), u, rng.random()))
    print("new families", len(C))
    with ThreadPoolExecutor(8) as e: R = [x for x in e.map(look, C[:60]) if x]
    for c in R:
        d = pdfium.PdfDocument((S / f"pool/{c['i']}.pdf").read_bytes()); d[c["page"] - 1].render(scale=.8).to_pil().convert("RGB").save(S / f"prev/{c['i']:03d}.jpg"); print(c["i"], c["page"], "/", c["of"], name(c["url"]))
    json.dump(R, open(S / "new_candidates.json", "w"), indent=0)
