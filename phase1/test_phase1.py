"""Offline checks. Uses made-up model output only to test the scorer and notebook logic, never as a result."""
import sys, types, json, os, tempfile, shutil, pathlib
H = pathlib.Path(__file__).parent; sys.path.insert(0, str(H)); sys.dont_write_bytecode = True
from key import Q, ROWS; from scoring import *
assert len(Q) == 10 and all(len(v) == 4 and v[3][2] == "absent" and v[0][1] for v in Q.values())
for a, e, k, w in [("18.12.2026 (Friday)","18.12.2026","date","correct"),("18th December, 2026","18.12.2026","date","correct"),("16.12.2026","18.12.2026","date","wrong"),
    ("7 January","7 February","date","wrong"),("By 7 February of the examination year","7 February","date","correct"),("25.11.2026 till 18.12.2026","18.12.2026","date","review"),
    ("NOT FOUND","18.12.2026","date","abstained"),("Not found",None,"absent","correct"),("75%",None,"absent","invented"),("21.04.2026-22.04.2026","21.04.2026-22.04.2026","date","correct"),
    ("Annexure-V","Annexure-IV","text","wrong"),("6 (six)","6","text","correct"),("₹ 500/-","500","text","correct"),("35","350","text","wrong"),("10<sup>th</sup> April, 2026","10 April 2026","date","correct"),
    ("<think>18.12.2026</think>25.11.2026","18.12.2026","date","wrong"),("16.04.2026-20.04.2026","20.04.2026","date","review")]:
    assert grade(a, e, k) == w, (a, e, grade(a, e, k), w)
H_ = lambda r: "<table>" + "".join(f"<tr><td>{l}</td><td>{v}</td></tr>" for l, v in r) + "</table>"
for n, r in ROWS.items():
    assert all(rows_ok(H_(r), r)) and all(rows_struct(H_(r), r)), n                      # perfect page
    assert all(rows_ok("\n".join(f"{l} {v}" for l, v in r), r)), n                         # perfect plain OCR gets full marks too
    assert not any(rows_struct("\n".join(f"{l} {v}" for l, v in r), r)), n
    pr = [(l, v.removeprefix(l + " ")) for l, v in r]                                      # as printed: "041 MATHEMATICS" is code + subject
    assert all(rows_ok(H_(pr), r)) and all(rows_struct(H_(pr), r)), n
    sh = [(l, pr[(i + 1) % len(r)][1]) for i, (l, _) in enumerate(pr)]
    assert sum(rows_ok(H_(sh), r)) == 0, (n, rows_ok(H_(sh), r))                            # values shifted by one row: no marks
# Run the real notebook cells with stand-in libraries
import contextlib, io
tmp = pathlib.Path(tempfile.mkdtemp()); src = (H/"run_cell.py").read_text(encoding="utf-8"); sc = (H/"score_cell.py").read_text(encoding="utf-8")
src = src.replace("/kaggle/input", (H/"notices").as_posix()).replace("/kaggle/working", tmp.as_posix()); sc = sc.replace("/kaggle/working", tmp.as_posix())
class T:
    def __init__(s, n, f=False): s.n, s.f = n, f; s.shape = (1, n)
    def __getitem__(s, i): return T(s.n - i[1].start)
    def to(s, *a): return s
class B(dict):
    def to(s, d): return s
m = lambda n, **k: sys.modules.__setitem__(n, types.SimpleNamespace(**k))
import contextlib as cl
m("torch", float16="fp16", bfloat16="bf16", is_floating_point=lambda v: v.f, inference_mode=cl.nullcontext, cuda=types.SimpleNamespace(get_device_name=lambda i: "T4", device_count=lambda: 2, is_available=lambda: True, memory_allocated=lambda i: 8e9, empty_cache=lambda: None))
m("pytesseract", image_to_string=lambda im, config="": "ocr"); m("kaggle_secrets", UserSecretsClient=lambda: types.SimpleNamespace(get_secret=lambda s: "x"))
calls = []
class Proc:
    image_processor = 1
    tokenizer = types.SimpleNamespace(apply_chat_template=lambda m, **k: m[0]["content"][1]["text"])
    def __call__(s, text, images, return_tensors): calls.append(text); return B(input_ids=T(100), pixel_values=T(5, True))
    def post_process_image_text_to_text(s, new):
        t = calls[-1]
        flat = [(q, e) for n in sorted(Q) for q, e, k in Q[n]]; i = len(calls) - 2    # call 0 is the probe, then questions in order
        if 0 <= i < len(flat): assert t.endswith(flat[i][0]); return [flat[i][1] or "NOT FOUND"]
        return ["The title is a circular" if "title" in t else H_([r for v in ROWS.values() for r in v])]
Mod = types.SimpleNamespace(hf_device_map={"a": 0, "b": 1}, eval=lambda: Mod, device="cuda", dtype="fp16", generate=lambda **k: T(150))
m("transformers", AutoProcessor=types.SimpleNamespace(from_pretrained=lambda *a, **k: Proc()), AutoModelForImageTextToText=types.SimpleNamespace(from_pretrained=lambda *a, **k: Mod))
with contextlib.redirect_stdout(io.StringIO()): exec(compile(src, "run_cell", "exec"), {}); n1 = len(calls); exec(compile(src, "run_cell", "exec"), {}); n2 = len(calls) - n1
assert n1 == 51 and n2 == 1, (n1, n2)   # 1 probe + 40 questions + 10 pages; a rerun repeats only the probe
with contextlib.redirect_stdout(io.StringIO()): exec(compile(sc, "score_cell", "exec"), {})
S = json.load(open(tmp/"phase1_results.json"))["summary"]; assert S["gate_correct_of_10"] == 10 and S["traps_correct_of_10"] == 10 and S["facts_correct_of_30"] == 30, S
nb = json.load(open(H/"phase1_patram.ipynb", encoding="utf-8")); assert len(nb["cells"]) == 6
assert "".join(nb["cells"][2]["source"]).endswith((H/"key.py").read_text(encoding="utf-8")), "notebook is out of date: run build.py"
shutil.rmtree(tmp); print("ALL OFFLINE CHECKS PASSED")
