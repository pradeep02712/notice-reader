import json, os, time, gc, platform
from kaggle_secrets import UserSecretsClient
def secret():
    for n in ("HF_TOKEN",):
        try: return UserSecretsClient().get_secret(n)
        except Exception as e: err = e
    raise RuntimeError("No Hugging Face token found in Add-ons > Secrets") from err
os.environ["HF_TOKEN"] = secret()
import torch, pytesseract, reader
from PIL import Image
OUT = "/kaggle/working/phase4_results.json"; L = {"ours": {}, "tesseract": {}, "tess_s": {}, "gpu": [torch.cuda.get_device_name(i) for i in range(torch.cuda.device_count())], "tesseract_version": str(pytesseract.get_tesseract_version()), "torch": torch.__version__}
save = lambda: json.dump(L, open(OUT, "w"), ensure_ascii=False)
t = time.time(); M = reader.Patram(); L["load_s"] = round(time.time() - t); print("loaded", L["load_s"], "s", flush=True)
reads = []; real = M.read
def logged(im, careful=False):
    t = time.time(); r = real(im, careful); reads.append({"html": r[0], "cut": r[1], "careful": careful, "s": round(time.time() - t, 1)}); return r
M.read = logged
for f in F:
    n = os.path.basename(f)[:3]; im = reader.open_pages(open(f, "rb").read())[0]
    t = time.time(); L["tesseract"][n] = pytesseract.image_to_string(im, config="--psm 3"); L["tess_s"][n] = round(time.time() - t, 1)
    reads.clear(); r = reader.read_document([im], M); d = next(iter(r["saved"].values()), None)
    L["ours"][n] = {"html": r["html"], "seconds": r["seconds"][0], "reads": list(reads), "raw": d}; save(); print(n, r["seconds"][0], "s", len(reads), "reads", flush=True)
L["peak_gb"] = [round(torch.cuda.max_memory_allocated(g) / 2**30, 2) for g in range(torch.cuda.device_count())]; save(); print("PATRAM DONE", L["peak_gb"])
del M.model; gc.collect(); torch.cuda.empty_cache()
