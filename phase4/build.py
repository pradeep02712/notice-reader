"""Builds the Phase 4 Kaggle notebook (frozen engine and reader) and the zip of the 40 pages."""
import json, pathlib, zipfile
H = pathlib.Path(__file__).resolve().parent; rd = lambda p: (H / p).read_text(encoding="utf-8")
C = [("markdown", "# Phase 4: 40 new notices, our system against OCR tools\nNeeds GPU T4 x2, internet, the Hugging Face secret and the 40 page images. Then Run All."),
     ("code", "!pip -q install 'transformers==4.57.6' accelerate einops pytesseract beautifulsoup4 pypdfium2 bitsandbytes 2>&1 | tail -2\n!which tesseract || (apt-get -qq update && apt-get -qq install -y tesseract-ocr > /dev/null)")]
C += [("code", f"%%writefile {p.split('/')[-1]}\n" + rd(p)) for p in ("frozen/engine.py", "frozen/reader.py", "run_docling.py", "run_paddle.py")] + [("code", rd(p)) for p in ("cell_setup.py", "cell_run.py", "cell_tools.py", "cell_quant.py", "cell_ppocr.py")]
cells = [dict({"cell_type": t, "metadata": {}, "source": s, "id": f"c{i}"}, **({"execution_count": None, "outputs": []} if t == "code" else {})) for i, (t, s) in enumerate(C)]
(H / "phase4_patram.ipynb").write_text(json.dumps({"nbformat": 4, "nbformat_minor": 5, "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}, "language_info": {"name": "python"}}, "cells": cells}, indent=1), encoding="utf-8")
# the pages are uploaded as phase4_pages_1..4.zip (10 MB limit per upload)
