"""Builds the Phase 7 Kaggle notebooks. The frozen Phase 5 reader is used, so the baseline asks Patram in exactly the words of the main test."""
import json, pathlib
H = pathlib.Path(__file__).resolve().parent; R = H.parent; rd = lambda p: (R / p).read_text(encoding="utf-8")
PIP = "!pip -q install 'transformers==4.57.6' accelerate einops pytesseract beautifulsoup4 pypdfium2==5.16.0 bitsandbytes pyspellchecker==0.9.1 2>&1 | tail -2"
FILES = [("code", f"%%writefile {p.split('/')[-1]}\n" + rd(p)) for p in ("phase5/frozen/engine.py", "phase5/frozen/reader.py")]
SRC = "SRC = " + json.dumps(json.loads(rd("phase6/pages/sources.json")), indent=1) + "\n"
def build(name, title, C):
    C = [("markdown", title), ("code", PIP)] + FILES + C
    cells = [dict({"cell_type": t, "metadata": {}, "source": s, "id": f"c{i}"}, **({"execution_count": None, "outputs": []} if t == "code" else {})) for i, (t, s) in enumerate(C)]
    (H / name).write_text(json.dumps({"nbformat": 4, "nbformat_minor": 5, "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}, "language_info": {"name": "python"}}, "cells": cells}, indent=1), encoding="utf-8"); print(name, len(cells), "cells")
build("practice.ipynb", "# Phase 7: practice run on pages already seen", [("code", "%%writefile practice.py\n" + rd("phase7/practice.py")), ("code", SRC + rd("phase7/cell_practice.py"))])
build("baseline.ipynb", "# Phase 7: Patram 1.5 alone, without our head start", [("code", rd("phase7/cell_baseline.py"))])
build("vllm.ipynb", "# Phase 7: Patram 1.5 on vLLM, speed and cost", [("code", rd("phase7/cell_vllm.py"))])

def app(name, title, folder, src):
    """The finished app on Kaggle: the files of `folder` as they are."""
    global FILES; keep = FILES; R2 = {"engine.py": "engine", "gaps.py": "engine", "reader.py": "app", "ppocr_worker.py": "app"}
    FILES = [("code", f"%%writefile {f}\n" + rd(f"{folder or d}/{f}")) for f, d in (R2 | ({"facts.py": ""} if folder else {})).items()] + [("code", f"%%writefile {f}\n" + rd(f)) for f in ()]
    more = [("code", "%%writefile run_app.py\n" + rd((folder or "phase7") + "/run_app.py"))] + [("code", f"%%writefile {f}\n" + rd(f"phase4/{f}")) for f in ("run_ppocr.py", "run_paddle.py")]
    build(name + ".ipynb", title, more + [("code", f"NAME = {name!r}\nSRC = json.loads(r\"\"\"{json.dumps(src)}\"\"\")\n".replace("NAME", "import json\nNAME", 1) + rd("phase7/cell_test.py"))]); FILES = keep
W6 = json.loads(rd("phase6/pages/sources.json"))
app("rehearsal", "# Phase 7: rehearsal of the finished app on pages already seen", "", {k: {"url": W6[k]["url"], "page": W6[k]["page"]} for k in ("w3", "w4", "w5")})
def test():
    """The final test, built only from the files in phase7/frozen."""
    X = json.loads(rd("phase7/pages/sources.json")); X.pop("x03")          # x03 is the same notice as practice page n06
    import re; f = (R / "fetch_pages.py").read_text(encoding="utf-8"); L = dict(re.findall(r'"(\w+)(?:\.pdf)?": "([^"]+\.pdf)"', f))
    from urllib.parse import quote; src = {n: {"url": quote(s["url"], safe="/:%?=&"), "page": s["page"], "page_sha256": json.loads(rd("phase7/pages/page_sha256.json"))[n + ".pdf"]} for n, s in X.items()} | {n: {"url": "https://www.cbse.gov.in/cbsenew/documents/" + L[n], "page": None} for n in ("date_sheet", "diabetes_circular", "payment_circular")}
    for f in ("run_ppocr.py", "run_paddle.py"): assert rd(f"phase4/{f}") == rd(f"phase7/frozen/{f}")
    app("recheck", "# Phase 7: the repaired app on the 30 notices of the final test, which are no longer new", "", {n: s for n, s in src.items() if n[0] == "x"})
    app("recheck2", "# Phase 7: the page that filled the GPU and the pages after it, already seen", "", {n: src[n] for n in ("x21", "x22", "x23", "x24", "x25", "x26")})
    app("test", "# Phase 7: the final test, 30 new notices read once with the frozen code", "phase7/frozen", src)
test()
