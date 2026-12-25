"""The re-read when lines are skipped, and a rehearsal of the Kaggle cell with a stand-in for Patram. Run: python test_rescue.py"""
import json, pathlib, re, sys, tempfile, types, urllib.request
from bs4 import BeautifulSoup
import reader
from pictures import picture
A = pathlib.Path(__file__).resolve().parent; P1 = A.parent / "phase1"; R = json.load(open(P1 / "phase1_results.json", encoding="utf-8"))
T = pathlib.Path(tempfile.mkdtemp()); [picture(n).save(T / f"{n}.png") for n in ("n06", "n01")]; load = lambda n: reader.open_pages((T / f"{n}.png").read_bytes())[0]
KEY = {reader.page_key(load(n)): n for n in ("n06", "n01")}; calls = []
def short(h):       # what the fast prompt did on n06: only the start of the page
    ps = BeautifulSoup(h, "html.parser").find_all(["p", "div", "h1", "h2"]); return "".join(f"<p>{p.get_text(' ')}</p>" for p in ps[:3])[:500]
class Fake(reader.Patram):
    def __init__(s): pass
    def read(s, im, careful=False):
        n = KEY.get(reader.page_key(im), "n01"); calls.append((n, careful)); h = R["parse"][n]["text"]
        return (short(h) if n == "n06" and not careful else h), False
    def ask(s, im, q): return "18.12.2026"
def fake_ocr(im): n = KEY.get(reader.page_key(im), "n01"); return [v for k, v in R["ocr"][n].items() if k.startswith("psm")], [], []
reader.ocr = fake_ocr
d = reader.read_document([load("n06")], Fake()); assert calls == [("n06", False), ("n06", True)], calls
assert "13th April" in d["html"].replace(" ", " ") or "13" in d["html"]; assert d["pages"][0]["report"]["left_out"] == []
calls.clear(); d = reader.read_document([load("n01")], Fake()); assert calls == [("n01", False)], "a complete page must not be read twice"
fast = reader.engine.convert(short(R["parse"]["n06"]["text"]), fake_ocr(load("n06"))[0]); assert len(fast["report"]["left_out"]) >= 5 and "may be missing" in fast["html"]
# rehearsal
tmp = tempfile.mkdtemp().replace("\\", "/"); sys.modules["kaggle_secrets"] = types.SimpleNamespace(UserSecretsClient=lambda: types.SimpleNamespace(get_secret=lambda n: "t"))
sys.modules["torch"] = types.SimpleNamespace(cuda=types.SimpleNamespace(device_count=lambda: 2, max_memory_allocated=lambda g: 2**33)); reader.Patram = Fake
import logging; logging.getLogger("werkzeug").setLevel(40)
src = (A / "kaggle_cell.py").read_text(encoding="utf-8").replace("DATESHEET", '"x.pdf"', 1).replace("/kaggle/working", tmp)
src = src.replace("reader.pytext(", "str(")
import socket; k = socket.socket(); k.bind(("127.0.0.1", 0)); port = k.getsockname()[1]; k.close(); assert src.count("7860") == 2; src = src.replace("7860", str(port))          # a free port, so that an app already open on 7860 is not asked instead
src = src.replace('glob.glob(f"/kaggle/input/**/{n}.jpg", recursive=True)[0]', f'"{T.as_posix()}/" + n + ".png"').replace("one(f, fetch(B + f), asks)", 'one(f, im("n01"), [(1, q) for _, q in asks])')
exec(src, {}); D = json.load(open(tmp + "/phase3_results.json", encoding="utf-8")); assert len(D["docs"]) == 5 and all(x["state"] == "done" for x in D["docs"].values()) and len(D["asks"]) == 6 and "NO ANSWER" not in str(D["asks"])
print("RESCUE AND REHEARSAL PASSED")
