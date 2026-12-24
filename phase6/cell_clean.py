import io, json, os, pathlib, re, subprocess, sys, threading, time, urllib.parse, urllib.request
T0 = time.time(); W = pathlib.Path("/kaggle/working"); R = W / "notice-reader"; L = {"steps": [], "docs": {}, "asks": []}
save = lambda: (W / "phase6_results.json").write_text(json.dumps(L, ensure_ascii=False), encoding="utf-8")
def sh(c, cwd=R, limit=2400, keep=3000):
    """One command, run as it stands in the README. Its result is kept, good or bad."""
    t = time.time()
    try: r = subprocess.run(c, shell=True, cwd=cwd, capture_output=True, text=True, timeout=limit); code, out = r.returncode, r.stdout + r.stderr
    except subprocess.TimeoutExpired as e: code, out = "timeout", str(e.stdout or "")[-keep:]
    L["steps"].append({"cmd": c, "code": code, "s": round(time.time() - t), "out": out[-keep:]}); save(); print("ok  " if code == 0 else f"FAIL {code}", round(time.time() - t), "s |", c[:120], "\n     " + out.strip()[-(250 if code == 0 else 2500):].replace("\n", "\n     "), flush=True); return code == 0
from kaggle_secrets import UserSecretsClient
def secret():
    for n in ("HF_TOKEN",):
        try: return UserSecretsClient().get_secret(n)
        except Exception as e: err = e
    raise RuntimeError("No Hugging Face token found in Add-ons > Secrets") from err
sh("git clone -q https://github.com/pradeep02712/notice-reader.git && cd notice-reader && git rev-parse HEAD && python --version && nvidia-smi -L && which tesseract; tesseract --version | head -1", cwd=W)
# 1. "Try it without a GPU"
sh("pip install -q -r requirements.txt"); sh("python fetch_pages.py samples")
def serve(args, port, log):
    p = subprocess.Popen(f"exec python web.py {args} --port {port}", shell=True, cwd=R / "app", stdout=open(log, "w"), stderr=subprocess.STDOUT); time.sleep(6); return p
def upload(port, name, data):
    b = "XX7"; body = f'--{b}\r\nContent-Disposition: form-data; name="file"; filename="{name}"\r\n\r\n'.encode() + data + f"\r\n--{b}--\r\n".encode()
    return urllib.request.urlopen(urllib.request.Request(f"http://127.0.0.1:{port}/read", body, {"Content-Type": "multipart/form-data; boundary=" + b})).geturl()
def read(port, name, data, limit=1500):
    t = time.time(); u = upload(port, name, data)
    while (s := json.load(urllib.request.urlopen(u + "/state")))["state"] not in ("done", "failed") and time.time() - t < limit: time.sleep(1)
    d = {"state": s["state"], "text": s["text"], "seconds": round(time.time() - t, 1), "html": urllib.request.urlopen(u + "/page").read().decode() if s["state"] == "done" else None}
    L["docs"][name] = d; save(); print(name, d["state"], d["seconds"], "s", d["text"] if s["state"] != "done" else "", flush=True); return u
p = serve("--saved samples/readings.json", 7861, "/tmp/w0.log")
for n in ("date_sheet", "diabetes_circular", "payment_circular"):
    try: read(7861, n + ".pdf", (R / f"app/samples/{n}.pdf").read_bytes())
    except Exception as e: print(n, repr(e)); L["docs"][n] = {"error": repr(e)}
p.kill()
# 2. "Reproduce the results" and the tests
sh("python evaluate.py", keep=12000); sh("python fetch_pages.py"); [sh(f"cd {k}/frozen && sha256sum -c SHA256.txt") for k in ("phase4", "phase5")]
sh("pip install -q -r requirements-dev.txt")
if sh("python -m playwright install chromium") and not sh("python run_tests.py", keep=6000): sh("python -m playwright install --with-deps chromium"); sh("python run_tests.py", keep=6000)
# 3. "Read a new notice"
sh("pip install -q -r requirements-gpu.txt"); sh("pip freeze | grep -iE '^(torch|transformers|accelerate|einops|numpy|pillow|pypdfium2|flask)=='")
if not (sh("python -m venv app/paddle-env") and sh("app/paddle-env/bin/python -m pip install -q -r requirements-paddle.txt") and sh("app/paddle-env/bin/python -m pip install -q paddlepaddle-gpu==3.3.1 --index-url https://www.paddlepaddle.org.cn/packages/stable/cu126/")):
    print("THE README STEPS FOR PADDLEOCR FAILED HERE. Second way, with uv and Python 3.11:"); sh("rm -rf app/paddle-env; pip install -q uv && uv venv -q --python 3.11 app/paddle-env && uv pip install -q --python app/paddle-env/bin/python -r requirements-paddle.txt && uv pip install -q --python app/paddle-env/bin/python paddlepaddle-gpu==3.3.1 --index-url https://www.paddlepaddle.org.cn/packages/stable/cu126/")
os.environ["HF_TOKEN"] = secret()          # in place of `hf auth login`, which needs a person
# 4. Five new documents and one Hindi page through the web app, as a visitor would send them
import pypdfium2 as pdfium
def one_page(s):
    for k in range(3):
        try: b = urllib.request.urlopen(urllib.request.Request(s["url"], headers={"User-Agent": "Mozilla/5.0"}), timeout=120).read(); break
        except Exception as e: err = e; time.sleep(5)
    else: raise err
    d = pdfium.PdfDocument.new(); d.import_pages(pdfium.PdfDocument(b), [s["page"] - 1]); o = io.BytesIO(); d.save(o); return o.getvalue()
ASK = {"w1": ["What is the last date to send objections?", "What is the application fee?"], "w4": ["Up to what family income is 3% interest subvention given?"], "w6": ["What is the last date to send objections?"]}
p = serve("", 7860, "/tmp/w1.log")
for n, s in SRC.items():
    try:
        b = one_page(s); (pathlib.Path("/tmp") / f"{n}.pdf").write_bytes(b); u = read(7860, n + ".pdf", b)
        for q in ASK.get(n, []):
            t = time.time(); h = urllib.request.urlopen(u + "/ask", urllib.parse.urlencode({"q": q}).encode()).read().decode(); a = " ".join(re.sub(r"<[^>]+>", " ", h.split('<h2 id="a"', 1)[1].split("</section>")[0]).split()) if '<h2 id="a"' in h else "NO ANSWER"
            L["asks"].append([n, q, a, round(time.time() - t, 1)]); save(); print("  ", q, "->", a, flush=True)
    except Exception as e: L["docs"][n] = {"error": repr(e)}; save(); print(n, repr(e), flush=True)
sh("nvidia-smi --query-gpu=memory.used --format=csv,noheader; pgrep -af ppocr_worker"); p.kill(); time.sleep(8); L["web_log"] = open("/tmp/w1.log").read()[-4000:]; save()
# 5. One file on the command line, and our own repeat script
sh("cd app && python reader.py /tmp/w2.pdf -o /tmp/w2.html && wc -c /tmp/w2.html"); sh("python phase5/live.py --set new", limit=5400, keep=5000)
try: L["live"] = json.loads((R / "phase5/live_new.json").read_text(encoding="utf-8"))
except Exception as e: print(repr(e))
# 6. The released Kaggle notebook, with 2 notices and 3 tables instead of 12 and 100. Only the lookup of the secret is replaced.
D = pathlib.Path("/tmp/nb"); D.mkdir(exist_ok=True); code = []
for c in json.loads((R / "phase5/phase5_patram.ipynb").read_text(encoding="utf-8"))["cells"]:
    s = "".join(c["source"])
    if c["cell_type"] != "code": continue
    if s.startswith("%%writefile "): a, b = s.split("\n", 1); (D / a.split()[1]).write_text(b, encoding="utf-8")
    elif s.startswith("!"): [sh(x[1:], cwd=D) for x in s.split("\n") if x.startswith("!")]
    else: code.append(s)
full = "\n".join(code); short = full.replace("sample(range(len(df)), 100)", "sample(range(len(df)), 100)[:3]").replace("for n, s in SRC.items():", "for n, s in list(SRC.items())[:2]:"); assert short.count("[:3]; B") == 1 and short.count("[:2]:") == 1
(D / "kaggle_secrets.py").write_text('import os\nclass UserSecretsClient:\n    def get_secret(s, n):\n        if n == "HF_TOKEN": return os.environ["HF_TOKEN"]\n        raise KeyError(n)\n'); (D / "run.py").write_text(short, encoding="utf-8"); sh("python run.py", cwd=D, limit=3000, keep=5000)
save(); print("PHASE 6 DONE", round(time.time() - T0), "s; failed steps:", [x["cmd"][:80] for x in L["steps"] if x["code"] != 0])
sh("rm -rf notice-reader", cwd=W)          # keeps the notebook's output small
