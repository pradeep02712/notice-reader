"""Builds the notebook that runs the whole product on a Kaggle GPU."""
import json, pathlib
A = pathlib.Path(__file__).resolve().parent; E = A.parent / "engine"; rd = lambda p: p.read_text(encoding="utf-8")
u = json.load(open(E / "unseen" / "sources.json", encoding="utf-8"))["u06"]["url"].rsplit("/", 1)[1]
C = [("markdown", "# Phase 3: the whole product\nNeeds GPU T4 x2, internet, the Hugging Face secret and the Phase 1 images. Then Run All."),
     ("code", "!pip -q install 'transformers==4.57.6' accelerate einops pytesseract beautifulsoup4 pypdfium2 'flask>=3' 2>&1 | tail -2\n!which tesseract || (apt-get -qq update && apt-get -qq install -y tesseract-ocr > /dev/null)")]
C += [("code", f"%%writefile {p.name}\n" + rd(p)) for p in (E / "engine.py", A / "reader.py", A / "web.py")] + [("code", rd(A / "kaggle_cell.py").replace("DATESHEET", json.dumps(u), 1))]
cells = [dict({"cell_type": t, "metadata": {}, "source": s, "id": f"c{i}"}, **({"execution_count": None, "outputs": []} if t == "code" else {})) for i, (t, s) in enumerate(C)]
(A / "phase3_patram.ipynb").write_text(json.dumps({"nbformat": 4, "nbformat_minor": 5, "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}, "language_info": {"name": "python"}}, "cells": cells}, indent=1), encoding="utf-8"); print("built", u)
