from kaggle_secrets import UserSecretsClient
def secret():
    for n in ("HF_TOKEN",):
        try: return UserSecretsClient().get_secret(n)
        except Exception as e: err = e
    raise RuntimeError("No Hugging Face token found in Add-ons > Secrets") from err
os.environ["HF_TOKEN"] = secret(); os.environ["NOTICE_PADDLE_PYTHON"] = PY
import torch, reader
t = time.time(); M = reader.Patram(); L["load_s"] = round(time.time() - t); print("loaded", L["load_s"], "s", flush=True)
reads = []; real = M.read
def logged(im, careful=False):
    t = time.time(); r = real(im, careful); reads.append({"html": r[0], "cut": r[1], "careful": careful, "s": round(time.time() - t, 1)}); return r
M.read = logged; po = []; realp = reader.PADDLE.text
def timed(im, *a, **k): t = time.time(); r = realp(im, *a, **k); po.append(round(time.time() - t, 2)); return r
reader.PADDLE.text = timed
def one(im, d):
    reads.clear(); po.clear(); r = reader.read_document([im], M); d.update(html=r["html"], seconds=r["seconds"][0], reads=list(reads), paddle_s=list(po), raw=next(iter(r["saved"].values()), None)); save()
for n, s in SRC.items():          # the 12 fresh notices, from their public links
    try: q = urllib.request.Request(s["url"], headers={"User-Agent": "Mozilla/5.0"}); im = reader.open_pages(urllib.request.urlopen(q, timeout=90).read())[s["page"] - 1]
    except Exception as e: L["errors"].append([n, repr(e)]); print(n, repr(e), flush=True); continue
    im.save(f"/tmp/n/{n}.png"); L["new"][n] = {}; one(im, L["new"][n]); print(n, L["new"][n]["seconds"], "s", len(reads), "reads, paddle", po, flush=True)
L["peak_gb_notices"] = [round(torch.cuda.max_memory_allocated(g) / 2**30, 2) for g in range(torch.cuda.device_count())]
L["smi"] = subprocess.run("nvidia-smi --query-gpu=name,memory.used --format=csv,noheader", shell=True, capture_output=True, text=True).stdout.strip().split("\n"); print(L["smi"])
for f in B:
    n = os.path.basename(f)[:3]
    if time.time() - T0 > 6 * 3600: L["errors"].append("time limit before " + n); break
    one(Image.open(f).convert("RGB"), L["bench"][n]); print(n, L["bench"][n]["seconds"], "s", len(reads), "reads", flush=True)
L["models"] = sorted(os.listdir(os.path.expanduser("~/.paddlex/official_models"))); save(); print("PHASE 5 DONE", round(time.time() - T0), "s", L["errors"])
