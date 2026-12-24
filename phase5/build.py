"""Builds the Phase 5 Kaggle notebook from the frozen code: 12 fresh notices and 100 PubTabNet tables."""
import json, pathlib
H = pathlib.Path(__file__).resolve().parent; rd = lambda p: (H / p).read_text(encoding="utf-8"); src = json.loads(rd("pages/sources.json"))
C = [("markdown", "# Phase 5: 12 fresh notices and 100 public benchmark tables (PubTabNet)\nNeeds GPU T4 x2, internet and the Hugging Face secret. Then Run All."),
     ("code", "!pip -q install 'transformers==4.57.6' accelerate einops pytesseract beautifulsoup4 pypdfium2 2>&1 | tail -2\n!which tesseract || (apt-get -qq update && apt-get -qq install -y tesseract-ocr > /dev/null)")]
C += [("code", f"%%writefile {p.split('/')[-1]}\n" + rd(p)) for p in ("frozen/engine.py", "frozen/reader.py", "frozen/ppocr_worker.py", "../phase4/run_paddle.py")]
C += [("code", rd("cell_setup.py")), ("code", "SRC = " + json.dumps({n: {k: s[k] for k in ("url", "page")} for n, s in src.items()}, indent=1) + "\n" + rd("cell_run.py"))]
cells = [dict({"cell_type": t, "metadata": {}, "source": s, "id": f"c{i}"}, **({"execution_count": None, "outputs": []} if t == "code" else {})) for i, (t, s) in enumerate(C)]
(H / "phase5_patram.ipynb").write_text(json.dumps({"nbformat": 4, "nbformat_minor": 5, "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}, "language_info": {"name": "python"}}, "cells": cells}, indent=1), encoding="utf-8"); print("built", len(cells), "cells")
