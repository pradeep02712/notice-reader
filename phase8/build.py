"""Builds notice_reader.ipynb, the notebook that runs today's app on a free GPU, and phase8/batch.ipynb, the same cells followed by the GPU part of Phase 8. Run: python phase8/build.py"""
import json, pathlib
H = pathlib.Path(__file__).resolve().parent; R = H.parent
INTRO = """# Notice Reader: read a scanned notice on a free GPU

Turns a scanned notice into a page a screen reader can use, with today's version of the app and Patram 1.5.

**Before you start**
1. Accept Patram's terms once on [its model page](https://huggingface.co/bharatgenai/Patram1.5-7B) (free Hugging Face account).
2. Choose a GPU. Kaggle: *Settings > Accelerator > GPU T4 x2*, and turn *Internet* on. Colab: *Runtime > Change runtime type > T4 GPU*.
3. Save your Hugging Face token as a secret called `HF_TOKEN` (Kaggle: *Add-ons > Secrets*; Colab: the key symbol on the left). Without a secret, the first cell asks for it.

Then run all cells. Setting up takes about 5 minutes, a page one to two minutes. Do not use identity cards, bank papers or medical records.

*Tested on Kaggle. The Colab steps are written from its documentation and have not been tried by us.*"""
C1 = """# 1. The app, what it needs, and your Hugging Face token
import os, pathlib, shutil, subprocess, sys
HOME = pathlib.Path(os.environ.get("NOTICE_HOME", "notice-reader")).resolve()
if not (HOME / "app").exists(): subprocess.run(["git", "clone", "-q", "--depth", "1", "https://github.com/pradeep02712/notice-reader.git", str(HOME)], check=True)
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-r", str(HOME / "requirements-gpu.txt")], check=True)
if not shutil.which("tesseract"): subprocess.run("apt-get -qq update && apt-get -qq install -y tesseract-ocr", shell=True, check=True)
subprocess.run([sys.executable, str(HOME / "fetch_pages.py"), "samples"], check=False)          # three real CBSE notices to try
def token():
    if os.environ.get("HF_TOKEN"): return os.environ["HF_TOKEN"]
    try:
        from kaggle_secrets import UserSecretsClient; return UserSecretsClient().get_secret("HF_TOKEN")
    except Exception: pass
    try:
        from google.colab import userdata; return userdata.get("HF_TOKEN")
    except Exception: pass
    from getpass import getpass; return getpass("Hugging Face token: ")
os.environ["HF_TOKEN"] = token(); print("ready")"""
C2 = """# 2. Patram 1.5 in 4-bit (about 3 minutes, download included)
sys.path[:0] = [str(HOME / "app"), str(HOME / "engine")]
import reader
model = reader.Patram(); print("Patram is ready")"""
C3 = """# 3. Read a notice. Put a file path or a web address here, or leave it empty to choose a file (Colab only). The sample is a real CBSE circular.
FILE = str(HOME / "app/samples/payment_circular.pdf")
import html as H, time, urllib.request
from IPython.display import HTML, display
def get(f):
    if not f:
        from google.colab import files; return next(iter(files.upload().values()))
    if f.startswith("http"): return urllib.request.urlopen(urllib.request.Request(f, headers={"User-Agent": "Mozilla/5.0"}), timeout=90).read()
    return pathlib.Path(f).read_bytes()
t = time.time(); pages = reader.open_pages(get(FILE)); result = reader.read_document(pages, model, lambda done, total: print(f"{done} of {total} pages done"))
pathlib.Path("notice.html").write_text(result["html"], encoding="utf-8"); print(f"{time.time() - t:.0f} seconds. Saved as notice.html, which you can download and open with a screen reader.")
display(HTML(f'<iframe title="The notice as an accessible page" style="width:100%;height:700px;border:1px solid #555" srcdoc="{H.escape(result["html"])}"></iframe>'))"""
C4 = """# 4. Ask Patram a question about a page (1 is the first)
QUESTION, PAGE = "What is the last date?", 1
a = reader.answer(pages[PAGE - 1], QUESTION, model); print(a["text"]); print("Please confirm: " + ", ".join(a["unclear"]) if a["unclear"] else "Dates and numbers in this answer were found on the page by a second reading." if a["checked"] else "This answer was not double-checked.")"""
C5 = """# 5. Optional: make the final test again, 30 notices, about 50 minutes. Set to True and run this cell.
# It needs a GPU of its own: with two (Kaggle, T4 x2) it takes the second one. With one GPU, restart the session, then run only cell 1 and this cell.
# It downloads the notices from the sites that published them. Some of these sites do not answer cloud machines; the test then runs on the pages that arrived and says how many.
FINAL_TEST = False
if FINAL_TEST:
    import torch
    last = str(torch.cuda.device_count() - 1); subprocess.run([sys.executable, "fetch_pages.py", "phase7"], cwd=HOME)
    subprocess.run([sys.executable, "phase5/live.py", "--set", "phase7"], cwd=HOME, env=dict(os.environ, CUDA_VISIBLE_DEVICES=last))"""
B0 = """# Private test run of Phase 8: the files come from our dataset, not from GitHub
import os, pathlib, shutil, subprocess, sys, glob, zipfile, time
T0 = time.time(); W = pathlib.Path("/kaggle/working"); A = pathlib.Path("/tmp/nr"); print(*glob.glob("/kaggle/input/**/*", recursive=True)[:60], sep="\\n")
src = next(pathlib.Path("/kaggle/input").rglob("make_code_marker.txt"), None)
shutil.copytree(src.parent, A, dirs_exist_ok=True); (A / "app/samples").mkdir(parents=True, exist_ok=True); os.environ["NOTICE_HOME"] = str(A)
import base64, io; zipfile.ZipFile(io.BytesIO(base64.b64decode("NEWER_FILES"))).extractall(A)          # files changed since the dataset was made
for f in pathlib.Path("/kaggle/input").rglob("[xy][0-9][0-9].jpg"): d = A / ("phase7" if f.name[0] == "x" else "phase8") / "pages"; d.mkdir(parents=True, exist_ok=True); shutil.copy(f, d)
print(len(list((A / "phase7/pages").glob("*.jpg"))), len(list((A / "phase8/pages").glob("*.jpg"))))
from kaggle_secrets import UserSecretsClient
for n in ("HF_TOKEN",):
    try: os.environ["HF_TOKEN"] = UserSecretsClient().get_secret(n); break
    except Exception as e: print(n, type(e).__name__)
os.chdir(W)"""
B1 = """# The GPU jobs run before this notebook loads Patram itself, because a notebook keeps its GPU memory
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-r", str(A / "requirements-gpu.txt")], check=True); print(subprocess.run("pip freeze | grep -iE '^(torch|transformers|accelerate|bitsandbytes|pillow|pypdfium2)=='; which tesseract || (apt-get -qq update && apt-get -qq install -y tesseract-ocr)", shell=True, capture_output=True, text=True).stdout)
pad = "pip install -q uv && uv venv --python 3.11 app/paddle-env && uv pip install -q --python app/paddle-env/bin/python -r requirements-paddle.txt && uv pip install -q --python app/paddle-env/bin/python paddlepaddle-gpu==3.3.1 --index-url https://www.paddlepaddle.org.cn/packages/stable/cu126/"
print("paddle", subprocess.run(pad, shell=True, cwd=A).returncode)
def go(cmd, gpu, log): return subprocess.Popen(cmd, shell=True, cwd=A, env=dict(os.environ, CUDA_VISIBLE_DEVICES=gpu, PYTHONUNBUFFERED="1"), stdout=open(W / log, "w"), stderr=subprocess.STDOUT)
P = [go("python phase5/live.py --set phase7", "0", "live4.log"), go(f"python phase8/crossed.py {W}/crossed.json phase7/pages phase8/pages", "1", "crossed.log")]
while any(p.poll() is None for p in P): time.sleep(20)
print("exit codes", [p.returncode for p in P], round(time.time() - T0)); shutil.copy(A / "phase5/live_phase7.json", W / "live_4bit.json")
if HALF: p = go("NOTICE_FULL=1 python phase5/live.py --set phase7", "0,1", "live_half.log"); p.wait(); print("half precision", p.returncode, round(time.time() - T0)); shutil.copy(A / "phase5/live_phase7.json", W / "live_half.json")
for f in W.glob("*.log"): print("=" * 20, f); print((W / f).read_text()[-2500:])"""
B2 = """import json; json.dump({"seconds": round(time.time() - T0), "html": result["html"], "answer": a}, open(W / "notebook.json", "w"), ensure_ascii=False, default=str)
shutil.rmtree(A, ignore_errors=True); print("BATCH DONE")"""
FULL = "full" in __import__("sys").argv          # python build.py full: also half precision and the cells of the public notebook, as in the second run
NEWER = ["app/reader.py", "requirements.txt", "phase5/live.py", "fetch_pages.py", "phase8/again.py", "phase8/crossed.py", "engine/engine.py", "engine/meaning.py", "engine/gaps.py"]
def newer():
    import base64, io, zipfile; b = io.BytesIO()
    with zipfile.ZipFile(b, "w", zipfile.ZIP_DEFLATED) as z: [z.write(R / f, f) for f in NEWER]
    return base64.b64encode(b.getvalue()).decode()
def write(path, cells):
    N = [dict({"cell_type": t, "metadata": {}, "source": s, "id": f"c{i}"}, **({"execution_count": None, "outputs": []} if t == "code" else {})) for i, (t, s) in enumerate(cells)]
    path.write_text(json.dumps({"nbformat": 4, "nbformat_minor": 5, "metadata": {"accelerator": "GPU", "kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}, "language_info": {"name": "python"}}, "cells": N}, indent=1, ensure_ascii=False), encoding="utf-8"); print(path.name, len(N), "cells")
if __name__ == "__main__":
    M = [("markdown", INTRO)] + [("code", c) for c in (C1, C2, C3, C4, C5)]; write(R / "notice_reader.ipynb", M); T = [(k, c.replace("FINAL_TEST = False", "FINAL_TEST = True").replace('"--set", "phase7"]', '"--set", "phase7", "--limit", "2"]')) for k, c in M]          # the optional cell too, on two pages
    write(H / "batch.ipynb", [("code", B0.replace("NEWER_FILES", newer())), ("code", f"HALF = {FULL}\n" + B1)] + (T + [("code", B2)] if FULL else [("code", "print('BATCH DONE')")]))
