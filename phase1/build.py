"""Builds the Kaggle notebook and the image zip."""
import json, zipfile, pathlib, subprocess, sys
H = pathlib.Path(__file__).parent
md = lambda s: {"cell_type":"markdown","metadata":{},"source":s}
co = lambda s: {"cell_type":"code","metadata":{},"execution_count":None,"outputs":[],"source":s}
C = [md("# Phase 1: can Patram read scanned education notices?\nBefore running: **Accelerator = GPU T4 x2**, **Internet = On**, secret **HF_TOKEN** attached, and `phase1_images.zip` added as input.\n\nThen **Run All**. When it ends, download `phase1_results.json` from the Output panel."),
co("!pip -q install 'transformers==4.57.6' accelerate einops pytesseract 2>&1 | tail -2\n!which tesseract || (apt-get -qq update && apt-get -qq install -y tesseract-ocr > /dev/null)\n!nvidia-smi --query-gpu=name,memory.total --format=csv"),
co("%%writefile key.py\n" + (H/"key.py").read_text(encoding="utf-8")),
co("%%writefile scoring.py\n" + (H/"scoring.py").read_text(encoding="utf-8")),
co((H/"run_cell.py").read_text(encoding="utf-8")),
co((H/"score_cell.py").read_text(encoding="utf-8"))]
nb = {"nbformat":4,"nbformat_minor":5,"metadata":{"kernelspec":{"name":"python3","display_name":"Python 3","language":"python"},"language_info":{"name":"python"}},"cells":[dict(c, id=f"c{i}") for i, c in enumerate(C)]}
(H/"phase1_patram.ipynb").write_text(json.dumps(nb, indent=1), encoding="utf-8")
with zipfile.ZipFile(H/"phase1_images.zip","w") as z:
    for p in sorted((H/"notices").glob("n*.jpg")): z.write(p, p.name)
