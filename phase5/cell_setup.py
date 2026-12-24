import glob, io, json, os, subprocess, sys, time, urllib.request, pathlib
T0 = time.time(); OUT = "/kaggle/working/phase5_results.json"; L = {"new": {}, "bench": {}, "errors": []}
save = lambda: json.dump(L, open(OUT, "w"), ensure_ascii=False)
def sh(c, limit=1500):
    t = time.time(); r = subprocess.run(c, shell=True, capture_output=True, text=True, timeout=limit); print(("ok  " if r.returncode == 0 else "FAIL"), round(time.time() - t), "s |", c[:110], "|", (r.stdout + r.stderr)[-(200 if r.returncode == 0 else 1800):].strip(), flush=True); return r.returncode == 0
PY = "/tmp/padd/bin/python"
sh("pip -q install uv"); sh(f"uv venv -q --python 3.11 /tmp/padd && uv pip install -q --python {PY} 'paddleocr[doc-parser]==3.8.0' setuptools")
sh(f"uv pip install -q --python {PY} paddlepaddle-gpu==3.3.1 --index-url https://www.paddlepaddle.org.cn/packages/stable/cu126/")
# 100 random tables of the PubTabNet validation split (seed 6060). The pictures are about 72 dpi, so they are enlarged to 200 dpi, the size our app uses, with a white border.
import pandas as pd, random
from PIL import Image
sh("mkdir -p /tmp/b /tmp/n /tmp/pq && wget -q -O /tmp/pq/v.parquet https://huggingface.co/datasets/apoidea/pubtabnet-html/resolve/main/data/validation-00000-of-00001.parquet")
df = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob("/tmp/pq/*.parquet"))]).drop_duplicates("imgid").sort_values("imgid").reset_index(drop=True); print(len(df), "tables in the split")
pick = random.Random(6060).sample(range(len(df)), 100); B = []
for k, i in enumerate(pick):
    r = df.iloc[i]; im = Image.open(io.BytesIO(r["image"]["bytes"])).convert("RGB"); z = 200 / 72; im = im.resize((round(im.width * z), round(im.height * z)), Image.LANCZOS)
    p = Image.new("RGB", (im.width + 240, im.height + 240), "white"); p.paste(im, (120, 120)); f = f"/tmp/b/b{k:02d}.png"; p.save(f); B.append(f); L["bench"][f"b{k:02d}"] = {"imgid": int(r["imgid"]), "size": p.size, "truth": r["html_table"]}
save()
sh(f"{PY} run_paddle.py /tmp/pps.json {' '.join(B)}", 3000)
try: L["structure"] = json.load(open("/tmp/pps.json"))
except Exception as e: L["errors"].append(repr(e))
sh("ls ~/.paddlex/official_models > /tmp/models.txt"); L["structure_models"] = open("/tmp/models.txt").read().split(); save(); print("SETUP DONE", round(time.time() - T0), "s", L["structure_models"])
