"""Builds the Phase 6 Kaggle notebook: follows the public README on a fresh machine, then reads 5 new documents and one Hindi page."""
import json, pathlib
H = pathlib.Path(__file__).resolve().parent; rd = lambda p: (H / p).read_text(encoding="utf-8")
for cell, name in (("cell_clean.py", "phase6_clean.ipynb"), ("cell_rerun.py", "phase6_rerun.ipynb")):
    C = [("markdown", "# Phase 6: the public repository on a clean machine\nNeeds GPU T4 x2, internet and the Hugging Face secret. Then Run All."), ("code", "SRC = " + json.dumps(json.loads(rd("pages/sources.json")), indent=1) + "\n" + rd(cell))]
    cells = [dict({"cell_type": t, "metadata": {}, "source": s, "id": f"c{i}"}, **({"execution_count": None, "outputs": []} if t == "code" else {})) for i, (t, s) in enumerate(C)]
    (H / name).write_text(json.dumps({"nbformat": 4, "nbformat_minor": 5, "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}, "language_info": {"name": "python"}}, "cells": cells}, indent=1), encoding="utf-8"); print("built", len(cells), "cells")
