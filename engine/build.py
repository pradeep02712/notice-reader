"""Builds the Phase 2 Kaggle notebook and the zip of unseen pages."""
import json, pathlib, zipfile
H = pathlib.Path(__file__).parent; rd = lambda n: (H / n).read_text(encoding="utf-8")
C = [("markdown", "# Phase 2: core engine test\nNeeds GPU T4 x2, internet, the Hugging Face secret, and both image datasets. Then Run All."),
     ("code", "!pip -q install 'transformers==4.57.6' accelerate einops pytesseract beautifulsoup4 2>&1 | tail -2\n!which tesseract || (apt-get -qq update && apt-get -qq install -y tesseract-ocr > /dev/null)")]
C += [("code", f"%%writefile {n}\n" + rd(n)) for n in ("engine.py", "truth.py", "evaluate.py")] + [("code", rd("run_cell.py"))]
cells = [dict({"cell_type": t, "metadata": {}, "source": s, "id": f"c{i}"}, **({"execution_count": None, "outputs": []} if t == "code" else {})) for i, (t, s) in enumerate(C)]
(H / "phase2_patram.ipynb").write_text(json.dumps({"nbformat": 4, "nbformat_minor": 5, "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}, "language_info": {"name": "python"}}, "cells": cells}, indent=1), encoding="utf-8")
with zipfile.ZipFile(H / "phase2_unseen.zip", "w") as z:
    for p in sorted((H / "unseen").glob("u*.jpg")): z.write(p, p.name)
