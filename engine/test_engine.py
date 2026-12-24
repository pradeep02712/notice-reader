"""Offline checks. Run: python test_engine.py"""
import re, sys, types, json, pathlib, tempfile
from engine import convert, values
v = lambda s: [(k, x) for _, _, k, x in values(s)]
assert v("till 18.12.2026 (Friday)") == [("date", (18, 12, 2026))]
assert v("30th March, 2026 to 7 January") == [("date", (30, 3, 2026)), ("date", (7, 1, None))]
assert v("24thFEBRUARY, 2026") == [("date", (24, 2, 2026))] and v("5 Sept. 2026") == [("date", (5, 9, 2026))]
assert not any(k == "date" for k, _ in v("20 marks, 12 separate sheets, 10 mayors, F.No. 4-1/2025"))
assert v("10:30 AM - 01:30 PM") == [("time", (10, 30, "a")), ("time", (1, 30, "p"))]
assert v("₹ 1,500/- and 700/-") == [("amount", 1500), ("amount", 700)]
assert v("within 15 days, 3 subjects, code 028") == [("number", "15"), ("number", "3"), ("number", "028")]
T = "<table><tr><th>Item</th><th>Date</th></tr><tr><td>Fee payment</td><td>01.02.2027</td></tr><tr><td>Form submission</td><td>05.02.2027</td></tr></table>"
ok = "Item Date\nFee payment 01.02.2027\nForm submission 05.02.2027"
r = convert(T, [ok, ok])["report"]; assert r["confirmed"] == r["checked"] == 2 and not r["rows"] and not r["missing"]
r = convert(T.replace("01.02", "07.02"), [ok, ok]); assert [f["text"] for f in r["report"]["unclear"]] == ["07.02.2027"] and "second reading says 01.02.2027" in r["html"]
r = convert(T.replace("01.02", "X").replace("05.02", "01.02").replace("X", "05.02"), [ok, ok])["report"]; assert len(r["rows"]) == 2, "swapped dates must be marked"
r = convert(T.replace("<tr><td>Form submission</td><td>05.02.2027</td></tr>", ""), [ok, ok])["report"]; assert r["missing"] == [("date", (5, 2, 2027))]
r = convert(T, []); assert "nothing on this page has been double-checked" in r["html"], "no second reading must be stated, not hidden"
r = convert("<p>A &lt;script&gt;alert(1)&lt;/script&gt; text here.</p><script>x</script><img alt='guess' src=x>", ["A text here"])["html"]; assert "<script" not in r and "guess" not in r and "<img" not in r
assert convert("", [""])["html"] and convert("<table></table><table><tr><td rowspan='x'>a</td></tr>", ["a"])["html"]
m = convert("<table><tr><th>D</th><th>S</th><th>C</th></tr><tr><td rowspan=2>01.01.2027</td><td>Art</td><td>011</td></tr><tr><td>Music</td><td>012</td></tr></table>", ["x"])["html"]; assert "rowspan" not in m and m.count("01.01.2027") >= 2
g = "<table><tr><th colspan=3>Day 1</th></tr><tr><td rowspan=2>10:30 AM</td><td>401</td><td>Retail trade</td></tr><tr><td>403</td><td>Security work</td></tr><tr><td>404</td><td>Automotive work</td></tr></table>"
r = convert(g, ["10:30 AM 401 Retail trade\n403 Security work\n404 Automotive work"] * 2); assert r["blocks"][0]["grid"][-1][0]["text"] == "10:30 AM" and [f.get("merged") for f in r["report"]["rows"]] == ["10:30 AM"] and "copied from the row above" in r["html"], "a merged cell that ends early must be completed and marked"
assert convert("<p>To</p><p>-2-</p>", ["To x", "To x"])["report"]["handwriting"] == []
r = convert("<p>Last date 05.02.2027 for form</p>", ["Last date for form"] * 2, extra=["Last date 05.02.2027 for form"])["report"]; assert not r["unclear"] and r["confirmed"] == 1
L = "<ol><li>First thing to do now</li><li>Second thing to do then</li></ol>"
h = lambda a, b: convert(L, [f"{a} First thing to do now\n{b} Second thing to do then"] * 2)["html"]
assert '<ol start="4">' in h("4.", "5.") and "<li>(iv) First" in h("(iv)", "(v)") and "<ul><li>First" in h("*", "*") and "<ol><li>First" in h("1.", "2.") and "<ol><li>First" in convert(L, [])["html"]
r = convert("<p>Write to help@board.gov.in for more</p>", ["Write to helpp@board.gov.in for more"] * 2)["report"]; assert [(f["text"], f["other"]) for f in r["unclear"]] == [("help@board.gov.in", "helpp@board.gov.in")]
r = convert("<p>The results will be declared later today</p>", ["The results will be declared later today\nController of Examinations"] * 2)["report"]; assert r["left_out"] == ["Controller of Examinations"]
assert "SOCIAL SCIENCE" in convert("<p>087 SOCIAL SCIENCE and NCP CR</p>", ["SOCIALSCIENCE NCPCR"] * 2)["html"] and "NCPCR" in convert("<p>NCP CR</p>", ["NCPCR"] * 2)["html"]
# a label merged over a row it does not belong to: warned about, never replaced
F = "<table><tr><th>Slab</th><th>Fee</th><th>When</th></tr><tr><td rowspan=2>Normal fee</td><td>Rs. 320 per subject</td><td>before the last date</td></tr><tr><td>{}</td><td>till the last date</td></tr></table>"
r = convert(F.format("Late Fee of Rs. 2000 per candidate"), ["Slab Fee When Normal fee Rs. 320 per subject before the last date Late Fee of Rs. 2000 per candidate till the last date"] * 2); L1 = r["report"]["labels"]
assert [(f["row"], f["text"], f["says"]) for f in L1] == [(2, "Normal fee", "Late Fee")] and "<mark id=\"label-1\">Normal fee (unclear" in r["html"] and r["html"].count("Normal fee (unclear") == 1 and 'href="#label-1"' in r["html"]
r = convert(F.format("Rs. 500 per practical"), ["Slab Fee When Rs. 320 per subject before the last date Rs. 500 per practical till the last date"] * 2)["report"]["labels"]; assert [(f["row"], f["says"]) for f in r] == [(2, "")], "a label no second reading saw must be marked"
assert convert(F.format("Rs. 500 per practical"), ["Slab Fee When Normal\nRs. 320 per subject\nfee before the last date Rs. 500 per practical till the last date"] * 2)["report"]["labels"] == [], "a label that was read must stay quiet"
g2 = "<table><tr><td rowspan=2>10:30 AM - 01:30 PM</td><td>401</td><td>Retail trade</td></tr><tr><td>403</td><td>Security work</td></tr><tr><td>404</td><td>Automotive work</td></tr><tr><td rowspan=2>10:30 AM - 12:30 PM</td><td>303</td><td>Urdu course</td></tr><tr><td>165</td><td>Computer work</td></tr></table>"
r = convert(g2, [re.sub("<[^>]*>", " ", g2.replace("</tr>", "\n"))] * 2); assert [(f["row"], f.get("merged"), f.get("edge")) for f in r["report"]["rows"]] == [(2, "10:30 AM - 01:30 PM", None), (3, None, "10:30 AM - 01:30 PM")] and r["html"].count("10:30 AM - 12:30 PM (unclear") == 1, r["report"]["rows"]
r = convert("<p>Write to callcentre@cbsehiksha.in or help desk</p>", ["Write to mediapr@cbseshiksha.in or help desk"] * 2)["report"]["unclear"]; assert [f["other"] for f in r] == [""], "a neighbouring address must not be suggested"
r = convert("<table><tr><th>S. No</th><th>Section</th><th>Issue</th></tr><tr><td></td><td></td><td></td></tr></table>", ["S. No Section Issue"] * 2)["html"]; assert r.count('<th scope="col">') == 3 and "[Blank, to be filled in]" in r
from engine import _occ
assert [v for _, v, _ in _occ("WEDNESDAY 25‘*FEBRUARY, 2026 and 21*FEBRUARY, 2026 and 30% March, 2026")] == [(25, 2, 2026), (21, 2, 2026), (30, 3, 2026)]
import evaluate
P = pathlib.Path(__file__).parent; R = json.load(open(P.parent / "phase1" / "phase1_results.json", encoding="utf-8"))
s = evaluate.run(R, R["parse"], False); assert s["right"] == 68 and s["wrong_marked"] == 1 and s["wrong_silent"] == 0 and s["heads_found"] == 16, s
# the Kaggle cell, run with stand-ins for the GPU model and OCR
src = (P / "run_cell.py").read_text(encoding="utf-8"); tmp = tempfile.mkdtemp().replace("\\", "/")
class Arr(list):
    shape = (1, 5)
    def __getitem__(s, k): return s if isinstance(k, tuple) else list.__getitem__(s, k)
class In(dict):
    def to(s, d): return s
seen = {}
class Proc:
    image_processor = 1; tokenizer = types.SimpleNamespace(apply_chat_template=lambda m, **k: "T:")
    def __call__(s, text, images, return_tensors): seen["n"] = pathlib.Path(images[0].filename).stem; seen["t"] = text; return In(input_ids=Arr())
    def post_process_image_text_to_text(s, new): return [R["parse"].get(seen["n"], {"text": "<p>x</p>"})["text"]]
class Ctx:
    def __enter__(s): pass
    def __exit__(s, *a): pass
torch = types.SimpleNamespace(cuda=types.SimpleNamespace(is_available=lambda: True, get_device_name=lambda i: "T4"), float16=1, is_floating_point=lambda v: False, inference_mode=Ctx)
Mod = types.SimpleNamespace(device=0, dtype=1, hf_device_map={"a": 0}, generate=lambda **k: Arr()); Mod.eval = lambda: Mod
def psm(im, config): n = pathlib.Path(im.filename).stem; return R["ocr"].get(n, {}).get("psm" + config[-1], "x")
sys.modules.update(torch=torch, pytesseract=types.SimpleNamespace(image_to_string=psm, Output=types.SimpleNamespace(DICT=0), image_to_data=lambda *a, **k: {"text": ["a", ""], "left": [1, 1], "top": [1, 1], "width": [1, 1], "height": [1, 1]}),
    kaggle_secrets=types.SimpleNamespace(UserSecretsClient=lambda: types.SimpleNamespace(get_secret=lambda n: "t")),
    transformers=types.SimpleNamespace(AutoProcessor=types.SimpleNamespace(from_pretrained=lambda *a, **k: Proc()), AutoModelForImageTextToText=types.SimpleNamespace(from_pretrained=lambda *a, **k: Mod)))
from PIL import Image
class Im:
    def __init__(s, p): s.filename = p
    def convert(s, m): return s
Image.open = Im
root = str(P.parent).replace("\\", "/")
src = src.replace('glob.glob("/kaggle/input/**/[nu][0-9][0-9].jpg", recursive=True)', f'glob.glob("{root}/phase1/notices/n*.jpg") + glob.glob("{root}/engine/unseen/u*.jpg")').replace("/kaggle/working", tmp)
g = {}; exec(src, g); D = json.load(open(tmp + "/phase2_results.json", encoding="utf-8"))
assert len(D["parse"][D["best"]]) == 20 and len(D["boxes"]) == 20 and seen["t"].startswith("T:")
print("ALL OFFLINE CHECKS PASSED")
