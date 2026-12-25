# NAME: "rehearsal" (pages seen before) or "test" (the 31 new notices, read once, after the code was frozen). SRC: where each page comes from.
import glob, hashlib, io, json, os, pathlib, subprocess, time, urllib.request
from kaggle_secrets import UserSecretsClient
T0 = time.time(); W = "/kaggle/working/"; L = {"errors": []}; PY = "/tmp/padd/bin/python"
for s in ("HF_TOKEN",):
    try: os.environ["HF_TOKEN"] = UserSecretsClient().get_secret(s); break
    except Exception: print(s, "not available")
assert os.environ.get("HF_TOKEN"), "no Hugging Face token"
def sh(c, limit=1500):
    t = time.time(); r = subprocess.run(c, shell=True, capture_output=True, text=True, timeout=limit); print("ok  " if r.returncode == 0 else "FAIL", round(time.time() - t), "s |", c[:110], "|", (r.stdout + r.stderr)[-(200 if r.returncode == 0 else 1800):].strip(), flush=True); return r.returncode == 0
sh("pip -q install uv"); sh(f"uv venv -q --python 3.11 /tmp/padd && uv pip install -q --python {PY} 'paddleocr[doc-parser]==3.8.0' setuptools && uv pip install -q --python {PY} paddlepaddle-gpu==3.3.1 --index-url https://www.paddlepaddle.org.cn/packages/stable/cu126/")
os.environ["NOTICE_PADDLE_PYTHON"] = PY; os.makedirs("/tmp/p", exist_ok=True); import reader, pypdfium2 as pdfium
F = {}
def get(u):
    for k in range(3):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=120).read()
        except Exception as e: err = e; time.sleep(5)
    raise err
for n, s in SRC.items():          # only the wanted page of each document; page None keeps the whole document
    try:
        k = glob.glob(f"/kaggle/input/**/{n}.pdf", recursive=True)          # the same page, cut and checked by pack_pages.py: these websites do not answer Kaggle
        if k and s.get("page_sha256"):
            if hashlib.sha256(open(k[0], "rb").read()).hexdigest() != s["page_sha256"]: raise ValueError("the uploaded page is not the one we checked")
            F[n] = k[0]; continue
        if s.get("page_sha256"): raise ValueError("the page was not uploaded")
        b = get(s["url"])
        if s.get("sha256") and hashlib.sha256(b).hexdigest() != s["sha256"]: L["errors"].append(f"{n}: the file on the website has changed")
        if s["page"]: d = pdfium.PdfDocument.new(); d.import_pages(pdfium.PdfDocument(b), [s["page"] - 1]); o = io.BytesIO(); d.save(o); b = o.getvalue()
        F[n] = f"/tmp/p/{n}.pdf"; open(F[n], "wb").write(b)
    except Exception as e: L["errors"].append(f"{n}: {e!r}")
if NAME == "rehearsal": F.update({os.path.basename(f)[:3]: f for f in sorted(glob.glob("/kaggle/input/**/[nu][0-9][0-9].jpg", recursive=True)) + [f for k in ("t21", "t23", "t37") for f in glob.glob(f"/kaggle/input/**/{k}.jpg", recursive=True)]})
print(len(F), "files", L["errors"], flush=True); N = sorted(F)
def both(mode):
    Q = [subprocess.Popen(f"CUDA_VISIBLE_DEVICES={g} python run_app.py {W}{NAME}_{g}.json {mode} {' '.join(F[n] for n in N[g::2])}", shell=True, stdout=open(f"{W}{NAME}_{g}.log", "w"), stderr=subprocess.STDOUT) for g in (0, 1)]; seen = [0, 0]
    while any(q.poll() is None for q in Q):
        time.sleep(60)
        for g in (0, 1): x = open(f"{W}{NAME}_{g}.log").read(); y = [l for l in x[seen[g]:].split("\n") if l.startswith(("app ", "alone ", "loaded", "DONE")) or "Error" in l]; seen[g] = len(x); print(g, *y, sep=" | ", flush=True)
    for g in (0, 1): print(open(f"{W}{NAME}_{g}.log").read()[-700:])
both("app+alone" if NAME == "test" else "app")
if NAME == "test":          # the other free tools, on the same pictures
    im = {}
    for n in N: im[n] = f"/tmp/p/{n}.png"; reader.open_pages(open(F[n], "rb").read())[0].save(im[n])
    X = " ".join(im[n] for n in N if n[0] == "x"); import pytesseract; t = time.time()
    L["tesseract"] = {"pages": {n: pytesseract.image_to_string(im[n], config="--psm 3") for n in N if n[0] == "x"}}; L["tesseract"]["total_s"] = round(time.time() - t, 1)
    for k in ("ppocr", "paddle"):
        sh(f"{PY} run_{k}.py /tmp/{k}.json {X}", 3000)
        try: L[k] = json.load(open(f"/tmp/{k}.json"))
        except Exception as e: L["errors"].append(f"{k}: {e!r}")
L["total_s"] = round(time.time() - T0); json.dump(L, open(f"{W}{NAME}_tools.json", "w"), ensure_ascii=False); print(NAME.upper(), "DONE", L["total_s"], "s", L["errors"])
