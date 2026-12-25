# Follows the README of 25 December 2026 on a fresh machine, from a new download of the public repository. Each copy of the app sees one GPU only.
from concurrent.futures import ThreadPoolExecutor
import io, json, os, pathlib, re, subprocess, sys, threading, time, urllib.parse, urllib.request
T0 = time.time(); W = pathlib.Path("/kaggle/working"); R = W / "notice-reader"; L = {"steps": [], "docs": {}, "asks": []}
save = lambda: (W / "clean_results.json").write_text(json.dumps(L, ensure_ascii=False), encoding="utf-8")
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
    p = subprocess.Popen(f"exec python web.py {args} --port {port}", shell=True, cwd=R / "app", env=dict(os.environ, CUDA_VISIBLE_DEVICES="0"), stdout=open(log, "w"), stderr=subprocess.STDOUT); time.sleep(6); return p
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
sh("python evaluate.py", keep=12000); sh("python fetch_pages.py"); [sh(f"cd {k}/frozen && sha256sum -c SHA256.txt") for k in ("phase4", "phase5")]; sh("cd phase7/frozen && tail -n +2 CODE_SHA256.txt | sha256sum -c; tail -n +2 KEY_SHA256.txt | sha256sum -c")          # two files are expected to fail here
sh("pip install -q -r requirements-dev.txt")
if sh("python -m playwright install chromium") and not sh("python run_tests.py", keep=6000): sh("python -m playwright install --with-deps chromium"); sh("python run_tests.py", keep=6000)
# 3. "Read a new notice"
sh("pip install -q -r requirements-gpu.txt"); sh("pip freeze | grep -iE '^(torch|transformers|accelerate|einops|bitsandbytes|numpy|pillow|pypdfium2|flask)=='")
if not (sh("pip install -q uv") and sh("uv venv --python 3.11 app/paddle-env") and sh("uv pip install -q --python app/paddle-env/bin/python -r requirements-paddle.txt") and sh("uv pip install -q --python app/paddle-env/bin/python paddlepaddle-gpu==3.3.1 --index-url https://www.paddlepaddle.org.cn/packages/stable/cu126/")):
    print("THE README STEPS FOR PADDLEOCR FAILED")
os.environ["HF_TOKEN"] = secret()          # in place of `hf auth login`, which needs a person
# 4. Five new documents and one Hindi page through the web app, as a visitor would send them
import hashlib, ssl, pypdfium2 as pdfium
def one_page(s):
    for k in range(3):
        try: b = urllib.request.urlopen(urllib.request.Request(s["url"], headers={"User-Agent": "Mozilla/5.0"}), timeout=120, context=ssl._create_unverified_context() if "sha256" in s else None).read(); assert hashlib.sha256(b).hexdigest() == s.get("sha256", hashlib.sha256(b).hexdigest()), "not the file we chose"; break
        except Exception as e: err = e; time.sleep(5)
    else: raise err
    d = pdfium.PdfDocument.new(); d.import_pages(pdfium.PdfDocument(b), [s["page"] - 1]); o = io.BytesIO(); d.save(o); return o.getvalue()
ASK = {"w1": ["What is the last date to send objections?", "What is the application fee?"], "w4": ["Up to what family income is 3% interest subvention given?"], "w6": ["What is the last date to send objections?"]}
bg = ThreadPoolExecutor(2)          # the second GPU reads the 12 notices again, at the same time
live = bg.submit(sh, "CUDA_VISIBLE_DEVICES=1 python phase5/live.py --set new", R, 5400, 5000); far = bg.submit(sh, "python fetch_pages.py phase7", R, 900)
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
sh("cd app && CUDA_VISIBLE_DEVICES=0 python reader.py /tmp/w2.pdf -o /tmp/w2.html && wc -c /tmp/w2.html")
live.result(); far.result()
try: L["live"] = json.loads((R / "phase5/live_new.json").read_text(encoding="utf-8"))
except Exception as e: print(repr(e))
save(); print("CLEAN RUN DONE", round(time.time() - T0), "s; failed steps:", [x["cmd"][:80] for x in L["steps"] if x["code"] != 0])
sh("rm -rf notice-reader", cwd=W)          # keeps the notebook's output small
