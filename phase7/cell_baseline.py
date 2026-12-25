# The fair baseline: Patram 1.5 alone, the same words asked, without our head start. 40 notices, half precision, 2 x T4.
import glob, json, os, time
from kaggle_secrets import UserSecretsClient
for s in ("HF_TOKEN",):
    try: os.environ["HF_TOKEN"] = UserSecretsClient().get_secret(s); break
    except Exception as e: print(s, "not available")
import torch, reader
F = sorted(glob.glob("/kaggle/input/**/t[0-9][0-9].jpg", recursive=True)); print(len(F), "pages"); assert len(F) == 40
OUT = "/kaggle/working/baseline_plain.json"; t = time.time(); M = reader.Patram(); L = {"load_s": round(time.time() - t), "prompt": reader.PROMPT, "pages": {}}; print("loaded", L["load_s"], flush=True)
for f in F:
    n = os.path.basename(f)[:3]; im = reader.open_pages(open(f, "rb").read())[0]; t = time.time()
    try: h, cut = M.read(im, careful=True); L["pages"][n] = {"html": h, "cut": cut, "s": round(time.time() - t, 1)}
    except Exception as e: L["pages"][n] = {"html": "", "error": repr(e)[:500], "s": round(time.time() - t, 1)}; torch.cuda.empty_cache()
    json.dump(L, open(OUT, "w"), ensure_ascii=False); print(n, L["pages"][n]["s"], "s", len(L["pages"][n]["html"]), "CUT" if L["pages"][n].get("cut") else "", L["pages"][n].get("error", ""), flush=True)
L["peak_gb"] = [round(torch.cuda.max_memory_allocated(g) / 2**30, 2) for g in range(torch.cuda.device_count())]; json.dump(L, open(OUT, "w"), ensure_ascii=False); print("BASELINE DONE", L["peak_gb"])
