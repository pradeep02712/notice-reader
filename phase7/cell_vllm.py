# Can Patram read faster and cheaper? BharatGen's own vLLM patch, on Kaggle's T4s, many pages at once. First a small try, then 40 pages.
import glob, json, os, pathlib, shutil, subprocess, time, base64, io, urllib.request, sys
from concurrent.futures import ThreadPoolExecutor
from kaggle_secrets import UserSecretsClient
for s in ("HF_TOKEN",):
    try: os.environ["HF_TOKEN"] = UserSecretsClient().get_secret(s); break
    except Exception as e: print(s, "not available")
W = "/kaggle/working/"; V = "/tmp/vl/bin/"; LOG = {"tries": [], "runs": {}}
def save(): json.dump(LOG, open(W + "vllm_results.json", "w"), ensure_ascii=False)
def sh(c, limit=1500):
    t = time.time(); r = subprocess.run(c, shell=True, capture_output=True, text=True, timeout=limit); print("ok  " if r.returncode == 0 else "FAIL", round(time.time() - t), "s |", c[:120], "|", (r.stdout + r.stderr)[-(200 if r.returncode == 0 else 2500):].strip(), flush=True); return r.returncode == 0
sh("pip -q install uv"); sh("uv venv -q --python 3.12 /tmp/vl && uv pip install -q --python /tmp/vl/bin/python 'vllm==0.30.0' bitsandbytes")
from huggingface_hub import snapshot_download
import reader
CK = pathlib.Path(snapshot_download(reader.REPO, revision=reader.REV, local_dir="/tmp/patram")); P = CK / "vllm_patch"
SITE = subprocess.run([V + "python", "-c", "import vllm,os;print(os.path.dirname(vllm.__file__))"], capture_output=True, text=True).stdout.strip().split("\n")[-1]; print("vllm at", SITE)
shutil.copy(next(P.glob("patram15_vllm*.py")), SITE + "/model_executor/models/patram15.py")
r = subprocess.run([V + "python", str(P / "register_arch.py")], env=dict(os.environ, VLLM_SITE=SITE), capture_output=True, text=True); print("register", r.returncode, (r.stdout + r.stderr)[-800:])
BASE = f"--served-model-name patram --max-model-len 12288 --chat-template {P}/chat_template_trained.jinja --trust-remote-code --limit-mm-per-prompt '{{\"image\": 1, \"video\": 0}}' --dtype float16"
def up(name, gpus, args, port, wait=900):
    f = open(f"{W}vllm_{name}.log", "w"); p = subprocess.Popen(f"exec {V}vllm serve {CK} --port {port} {BASE} {args}", shell=True, stdout=f, stderr=subprocess.STDOUT, env=dict(os.environ, CUDA_VISIBLE_DEVICES=gpus, VLLM_WORKER_MULTIPROC_METHOD="spawn")); t = time.time()
    while time.time() - t < wait:
        if p.poll() is not None: break
        try: urllib.request.urlopen(f"http://127.0.0.1:{port}/health", timeout=3); LOG["tries"].append([name, args, "up", round(time.time() - t)]); save(); print(name, "up in", round(time.time() - t), "s", flush=True); return p
        except Exception: time.sleep(4)
    p.kill(); x = open(f"{W}vllm_{name}.log").read(); LOG["tries"].append([name, args, "failed", x[-3000:]]); save(); print(name, "FAILED\n", x[-3500:], flush=True); time.sleep(8); return None
def url(im): b = io.BytesIO(); im.save(b, "PNG"); return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()
def ask(port, im, prompt, limit=3000, **k):
    t = time.time(); body = {"model": "patram", "temperature": 0, "max_tokens": limit, "messages": [{"role": "user", "content": [{"type": "image_url", "image_url": {"url": url(im)}}, {"type": "text", "text": prompt}]}], **k}
    try: a = json.load(urllib.request.urlopen(urllib.request.Request(f"http://127.0.0.1:{port}/v1/chat/completions", json.dumps(body).encode(), {"Content-Type": "application/json"}), timeout=1200)); c = a["choices"][0]; return {"html": c["message"]["content"], "cut": c["finish_reason"] == "length", "tokens": a["usage"]["completion_tokens"], "in": a["usage"]["prompt_tokens"], "s": round(time.time() - t, 1)}
    except Exception as e: return {"html": "", "error": repr(e)[:300] + (e.read().decode()[:500] if hasattr(e, "read") else ""), "s": round(time.time() - t, 1)}
F = {os.path.basename(f)[:3]: reader.open_pages(open(f, "rb").read())[0] for f in sorted(glob.glob("/kaggle/input/**/[t][0-9][0-9].jpg", recursive=True))}; print(len(F), "pages")
def go(name, ports, each, pages, prompt=reader.PROMPT, **k):
    t = time.time(); N = list(pages)
    with ThreadPoolExecutor(each * len(ports)) as e: R = dict(zip(N, e.map(lambda a: ask(ports[a[0] % len(ports)], F[a[1]], prompt, **k), enumerate(N))))
    s = time.time() - t; g = subprocess.run("nvidia-smi --query-gpu=memory.used --format=csv,noheader", shell=True, capture_output=True, text=True).stdout.split("\n"); LOG["runs"][name] = {"pages": R, "wall_s": round(s, 1), "at_once": each * len(ports), "servers": len(ports), "gpu_mem": g}; save()
    print(name, round(s), "s for", len(N), "pages =", round(s / len(N), 1), "s a page; stuck", [n for n, r in R.items() if r.get("cut")], "errors", {n: r["error"] for n, r in R.items() if "error" in r}, g, flush=True); return R
T = list(F); BAN = dict(bad_words=["<div", "<span", "<style", "<html", "<head", "<!DOCTYPE", "<img", "<section", "<header", "<footer"])          # layout tags that Patram likes to write, and gets lost in
# A. full half precision, one server over both T4s
for i, a in enumerate(("--tensor-parallel-size 2 --gpu-memory-utilization 0.92 --max-num-seqs 6", "--tensor-parallel-size 2 --gpu-memory-utilization 0.95 --max-num-seqs 3 --enforce-eager --max-model-len 9000")):
    p = up(f"half{i}", "0,1", a, 8000)
    if p:
        R = go("half_try", [8000], 2, T[:2]); print({n: r["html"][:300] for n, r in R.items()})
        if all(r["html"] for r in R.values()): go("half_one", [8000], 1, T[2:6], **BAN); go("half_ban", [8000], 6, T, **BAN); go("half_plain", [8000], 6, T)
        p.kill(); time.sleep(12); break
# B. 4-bit, one server on each T4 (the cost of one T4 is half of the pair)
for i, a in enumerate(("--quantization bitsandbytes --gpu-memory-utilization 0.90 --max-num-seqs 6", "--quantization bitsandbytes --gpu-memory-utilization 0.90 --max-num-seqs 4 --enforce-eager")):
    p = up(f"four{i}", "0", a, 8001)
    if p:
        q = up(f"four{i}b", "1", a, 8002); R = go("four_try", [8001], 2, T[:2]); print({n: r["html"][:300] for n, r in R.items()})
        if all(r["html"] for r in R.values()): go("four_ban", [8001, 8002] if q else [8001], 6, T, **BAN); go("four_plain", [8001, 8002] if q else [8001], 6, T)
        p.kill(); q and q.kill(); break
sh("pkill -f 'vllm serve'"); print("VLLM DONE")
