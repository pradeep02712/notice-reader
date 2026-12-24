import glob, os, subprocess, time, json
F = sorted(glob.glob("/kaggle/input/**/t[0-9][0-9].jpg", recursive=True)); print(len(F), "pages"); assert len(F) == 40
from kaggle_secrets import UserSecretsClient
for s in ("HF_TOKEN",):
    try: os.environ["HF_TOKEN"] = UserSecretsClient().get_secret(s); break
    except Exception as e: print(s, "not available")
assert os.environ.get("HF_TOKEN"), "no Hugging Face token"
W = "/kaggle/working/"
def sh(c, limit=1500):
    t = time.time(); r = subprocess.run(c, shell=True, capture_output=True, text=True, timeout=limit); print(("ok  " if r.returncode == 0 else "FAIL"), round(time.time() - t), "s |", c[:90], "|", (r.stdout + r.stderr)[-(200 if r.returncode == 0 else 1800):].strip(), flush=True); return r.returncode == 0
A = " ".join(F)
# PaddleOCR plain text first (short), then 4-bit Patram on both GPUs, half the pages each
from huggingface_hub import snapshot_download
import reader; snapshot_download(reader.REPO, revision=reader.REV, token=os.environ["HF_TOKEN"])
sh("pip -q install uv") and sh("uv venv -q --python 3.11 /tmp/padd && uv pip install -q --python /tmp/padd/bin/python 'paddleocr==3.8.0' setuptools") and sh("uv pip install -q --python /tmp/padd/bin/python paddlepaddle-gpu==3.3.1 --index-url https://www.paddlepaddle.org.cn/packages/stable/cu126/")
sh(f"/tmp/padd/bin/python run_ppocr.py {W}phase4_ppocr.json {A}", 3000)
P = [subprocess.Popen(f"python run_quant.py {W}phase4_4bit_{g}.json {g} {' '.join(F[g::2])}", shell=True, stdout=open(f"{W}quant_{g}.log", "w"), stderr=subprocess.STDOUT) for g in (0, 1)]
for p in P: p.wait()
for g in (0, 1): print(open(f"{W}quant_{g}.log").read()[-1500:])
print("EXTRA DONE")
