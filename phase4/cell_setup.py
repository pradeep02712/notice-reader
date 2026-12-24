import glob, os, subprocess, time
F = sorted(glob.glob("/kaggle/input/**/t[0-9][0-9].jpg", recursive=True)); print(len(F), "pages"); assert len(F) == 40
def sh(c, limit=1500):
    t = time.time(); r = subprocess.run(c, shell=True, capture_output=True, text=True, timeout=limit); print(("ok  " if r.returncode == 0 else "FAIL"), round(time.time() - t), "s |", c[:110], "|", (r.stdout + r.stderr)[-(200 if r.returncode == 0 else 1800):].strip(), flush=True); return r.returncode == 0
sh("pip -q install uv")
READY = {}
if sh("uv venv -q --python 3.11 /tmp/docl && uv pip install -q --python /tmp/docl/bin/python docling easyocr"): READY["docling"] = sh(f"/tmp/docl/bin/python run_docling.py /tmp/smoke_d.json {F[7]}")
if sh("uv venv -q --python 3.11 /tmp/padd && uv pip install -q --python /tmp/padd/bin/python 'paddleocr[doc-parser]' setuptools"):
    for w in ("uv pip install -q --python /tmp/padd/bin/python paddlepaddle-gpu --index-url https://www.paddlepaddle.org.cn/packages/stable/cu126/", "uv pip uninstall -q --python /tmp/padd/bin/python paddlepaddle-gpu; uv pip install -q --python /tmp/padd/bin/python paddlepaddle"):
        if sh(w) and sh(f"/tmp/padd/bin/python run_paddle.py /tmp/smoke_p.json {F[7]}"): READY["paddle"] = True; break
print("SETUP DONE", READY)
