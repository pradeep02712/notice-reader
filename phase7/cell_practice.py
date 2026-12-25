import glob, io, json, os, pathlib, ssl, subprocess, time, urllib.request
from kaggle_secrets import UserSecretsClient
for s in ("HF_TOKEN",):
    try: os.environ["HF_TOKEN"] = UserSecretsClient().get_secret(s); break
    except Exception as e: print(s, "not available")
assert os.environ.get("HF_TOKEN"), "no Hugging Face token"
import pypdfium2 as pdfium
os.makedirs("/tmp/w", exist_ok=True)
for n in ("w3", "w4", "w5"):
    try:
        b = urllib.request.urlopen(urllib.request.Request(SRC[n]["url"], headers={"User-Agent": "Mozilla/5.0"}), timeout=120).read(); p = pdfium.PdfDocument(b)[SRC[n]["page"] - 1]; w, h = p.get_size(); p.render(scale=min(200 / 72, 4000 / max(w, h))).to_pil().convert("RGB").save(f"/tmp/w/{n}.png")
    except Exception as e: print(n, repr(e))
from huggingface_hub import snapshot_download
import reader, shutil
d = snapshot_download(reader.REPO, revision=reader.REV); W = "/kaggle/working/"
for f in pathlib.Path(d).rglob("*"):          # how BharatGen serves the model, for the speed work
    if "vllm" in str(f.relative_to(d)).lower() and f.is_file() and f.stat().st_size < 200000: print("==", f.relative_to(d), f.stat().st_size)
if (pathlib.Path(d) / "vllm_patch").exists(): shutil.copytree(pathlib.Path(d) / "vllm_patch", W + "vllm_patch", dirs_exist_ok=True)
A = (("ban", "facts2", "region"), ("facts1", "prefill_ban", "plain"))
Q = [subprocess.Popen(f"CUDA_VISIBLE_DEVICES={g} python practice.py {W}practice_{g}.json {g} {' '.join(a)}", shell=True, stdout=open(f"{W}practice_{g}.log", "w"), stderr=subprocess.STDOUT) for g, a in enumerate(A)]
t = time.time(); seen = [0, 0]
while any(q.poll() is None for q in Q):
    time.sleep(60)
    for g in (0, 1):
        x = open(f"{W}practice_{g}.log").read(); y = [l for l in x[seen[g]:].split("\n") if " tokens" in l or "loaded" in l or "Error" in l]; seen[g] = len(x); print(g, *y, sep=" | ", flush=True)
for g in (0, 1): print(open(f"{W}practice_{g}.log").read()[-1200:])
print("PRACTICE DONE", round(time.time() - t), "s")
