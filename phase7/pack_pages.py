"""Downloads the test notices again, checks each against its checksum and keeps the wanted page, exactly as cell_test.py does. For sites that do not answer Kaggle. Run: python pack_pages.py OUT_FOLDER"""
import concurrent.futures as C, hashlib, io, json, pathlib, sys, urllib.request as U, zipfile
from urllib.parse import quote
import pypdfium2 as pdfium
H = pathlib.Path(__file__).resolve().parent; O = pathlib.Path(sys.argv[1]); O.mkdir(parents=True, exist_ok=True); S = json.loads((H / "pages/sources.json").read_text(encoding="utf-8")); S.pop("x03")
def get(n):
    for k in range(4):
        try: return n, U.urlopen(U.Request(quote(S[n]["url"], safe="/:%?=&"), headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read()
        except Exception as e: err = e
    raise err
with C.ThreadPoolExecutor(6) as p: B = dict(p.map(get, S))
for n, b in B.items():
    assert hashlib.sha256(b).hexdigest() == S[n]["sha256"], n
    d = pdfium.PdfDocument.new(); d.import_pages(pdfium.PdfDocument(b), [S[n]["page"] - 1]); o = io.BytesIO(); d.save(o); (O / f"{n}.pdf").write_bytes(o.getvalue())
(O / "SHA256.json").write_text(json.dumps({f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(O.glob("x*.pdf"))}, indent=1)); print(len(B), "pages,", round(sum(f.stat().st_size for f in O.glob("*.pdf")) / 1e6, 1), "MB")
