"""PDFs that hold real text, and the limit on files kept in memory. Run: python test_file_text.py"""
import io, reader, web
from PIL import Image, ImageDraw
from pypdf import PdfReader, PdfWriter
if reader.engine.gaps.FREQ is None: print("skipped: pyspellchecker is not installed"); raise SystemExit
from playwright.sync_api import sync_playwright
T = "The students are not eligible for the scholarship this year. The last date for the examination form is 12.03.2027 and the fee is Rs. 450 for every school."
im = Image.new("RGB", (1240, 1754), "white"); ImageDraw.Draw(im).text((80, 80), T); b = io.BytesIO(); im.save(b, "PNG"); import base64; pic = base64.b64encode(b.getvalue()).decode()
with sync_playwright() as p:
    g = p.chromium.launch().new_page(); g.set_content(f"<p>{T}</p>"); real = g.pdf(format="A4")
    g.set_content(f'<style>@page{{margin:0}}body{{margin:0}}</style><div style="position:relative"><p style="position:absolute;opacity:.01">{T}</p><img style="width:100%" src="data:image/png;base64,{pic}"></div>'); scanned = g.pdf(format="A4")
a = reader.open_pages(real)[0]; assert "12.03.2027" in a.info["text"] and a.info["real"]
s = reader.open_pages(scanned)[0]; assert "12.03.2027" in s.info["text"] and not s.info["real"]          # a scan with hidden text behind it
b = io.BytesIO(); im.save(b, "PDF"); assert not reader.open_pages(b.getvalue())[0].info["text"]
reader.tesseract = lambda im: (["one", "two"], [[], []], ["clean"])
t, _, m = reader.ocr(a); assert "12.03.2027" in t[0] and t[1:] == ["two"] and m == ["clean", "one"]
t, _, m = reader.ocr(s); assert t == ["one", "two"] and "12.03.2027" in m[1]
class Fake(reader.Patram):
    def __init__(self): pass
    def read(self, im, careful=False): return f"<p>{T.replace('are not', 'are').replace('450', '460')}</p>", False
    def part(self, im, near): return "Not on this page."
reader.tesseract = lambda im: ([T, T], [[], []], [])
h = reader.read_document([a], Fake())["html"]; assert "holds real text" in h and "second reading says are not eligible" in h and "second reading says ₹450" in h
assert "holds real text" not in reader.read_document([s], Fake())["html"]
c = web.app.test_client(); web.HOLD = len(real) + 10; up = lambda: c.post("/read", data={"file": (io.BytesIO(real), "a.pdf")}, content_type="multipart/form-data")
assert up().status_code == 303; r = up(); assert r.status_code == 400 and "Too many notices are kept" in r.get_data(as_text=True)
print("FILE TEXT PASSED")
