"""python fetch_pages.py [phase4 phase5 ...]: downloads the original public notices and makes the page pictures (200 dpi) the tests used.
The scans are not copied into this repository; sources.json in each folder holds their public links. A link that has died is reported, not skipped silently."""
import hashlib, json, pathlib, ssl, sys, time, urllib.request
from urllib.parse import quote
from concurrent.futures import ThreadPoolExecutor
R = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(R / "app")]
SETS = {"phase1": "phase1/notices", "phase2": "engine/unseen", "phase4": "phase4/pages", "phase5": "phase5/pages", "phase7": "phase7/pages", "phase8": "phase8/pages"}
SAMPLES = {"date_sheet": "Revised_Class_X_Date_Sheet_31122025.pdf", "diabetes_circular": "Facilities_Type_1_Diabetic_2024_07022024.pdf", "payment_circular": "Release_remaining_payment_2022_27032023.pdf"}
# wcd.gov.in sends an incomplete certificate, which Python refuses. For these two files we accept it, but only if the content is exactly the file we tested.
SHA = {"https://wcd.gov.in/images/uploaded/1798005072_uAHpnk6iX0.pdf": "d01c5d28d9b3e38847c35f4f87bd979566f74014aee95b626292fcbb53d94b2f", "https://wcd.gov.in/images/uploaded/1796814755_EuuCK8YkHZ.pdf": "b8efa07679caf9b6814dc6b70735538f3148a3f32e9b5ba3b77ea81cf5b2995e"}
def get(u):
    """Three tries, because some sites now and then send a web page or half a file instead of the document."""
    for k in range(3):
        try:
            b = load(u)
            if b[:1024].lstrip()[:4] == b"%PDF" and b"%%EOF" in b[-2048:]: return b
            err = ValueError(f"the site did not send the whole PDF, but {len(b)} bytes starting with {b[:40]!r}")
        except Exception as e: err = e
        time.sleep(2 * k + 1)
    raise err
def load(u):
    q = urllib.request.Request(quote(u, safe="/:%?=&"), headers={"User-Agent": "Mozilla/5.0"})
    if u not in SHA: return urllib.request.urlopen(q, timeout=90).read()
    b = urllib.request.urlopen(q, timeout=90, context=ssl._create_unverified_context()).read()
    if hashlib.sha256(b).hexdigest() != SHA[u]: raise ValueError("the file is not the one we tested")
    return b
def page(a):
    d, n, s = a; f = R / d / f"{n}.jpg"
    if f.exists(): return None
    try:
        import pypdfium2 as pdfium, reader
        data = get(s["url"])
        with LOCK:          # the PDF library is not safe to use from several threads
            p = pdfium.PdfDocument(data)[s["page"] - 1]; w, h = p.get_size(); im = p.render(scale=min(reader.DPI / 72, 4000 / max(w, h))).to_pil().convert("RGB")
        im.thumbnail((2400, 2400)); im.save(f, quality=92)
    except Exception as e: return f"{d}/{n}: {type(e).__name__} {e} | {s['url']}"
def sample(a):
    n, u = a; f = R / "app/samples" / f"{n}.pdf"; f.parent.mkdir(parents=True, exist_ok=True)
    if f.exists(): return None
    try: f.write_bytes(get("https://www.cbse.gov.in/cbsenew/documents/" + u))
    except Exception as e: return f"sample {n}: {type(e).__name__} {e}"
if __name__ == "__main__":
    from threading import Lock
    LOCK = Lock(); want = sys.argv[1:] or [*(k for k in SETS if k not in ("phase7", "phase8")), "samples"]; J = []          # the tests do not need the final test's pages
    for k in want:
        if k in SETS: J += [(SETS[k], n, s) for n, s in json.loads((R / SETS[k] / "sources.json").read_text(encoding="utf-8")).items()]
        elif k != "samples": sys.exit(f"Unknown set {k}. Choose from {', '.join([*SETS, 'samples'])}.")
    with ThreadPoolExecutor(6) as ex: bad = [x for x in ex.map(page, J) if x] + ([x for x in ex.map(sample, SAMPLES.items()) if x] if "samples" in want else [])
    print(len(J) + 3 * ("samples" in want) - len(bad), "files ready"); [print("FAILED", x) for x in bad]; sys.exit(1 if bad else 0)
