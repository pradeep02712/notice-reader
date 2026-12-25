"""Reads files with the finished app, exactly as a user's file is read. Usage: run_app.py OUT app|alone FILE...
app: Notice Reader. alone: Patram 1.5 with the same words asked, the same 4-bit copy and no help from us."""
import json, os, sys, time, torch, reader
OUT, MODE, FILES = sys.argv[1], sys.argv[2].split("+"), sys.argv[3:]; L = {"app": {}, "alone": {}, "saved": {}}
t = time.time(); M = reader.Patram(); L["load_s"] = round(time.time() - t); print("loaded", L["load_s"], flush=True); calls = []
real = M._run
def logged(im, prompt, limit, ban=False):
    t = time.time(); a, cut = real(im, prompt, limit, ban); calls.append({"for": "page" if prompt == reader.PROMPT else "facts" if hasattr(reader, "facts") and prompt == reader.facts.PROMPT else "part", "ban": ban, "cut": cut, "s": round(time.time() - t, 1), "text": a}); return a, cut
M._run = logged; real_ocr = reader.ocr; real_pad = reader.PADDLE.text
def ocr(im): t = time.time(); r = real_ocr(im); calls.append({"for": "ocr", "cut": False, "s": round(time.time() - t, 1), "text": ""}); return r
def pad(im, *a, **k): t = time.time(); r = real_pad(im, *a, **k); calls.append({"for": "paddle " + ("ok" if r else "NONE"), "cut": False, "s": round(time.time() - t, 1), "text": ""}); return r
reader.ocr, reader.PADDLE.text = ocr, pad
for mode in MODE:
    for f in FILES:
        n = os.path.splitext(os.path.basename(f))[0]; calls.clear(); t = time.time()
        try:
            ims = reader.open_pages(open(f, "rb").read())
            if mode == "app":
                r = reader.read_document(ims, M); L["saved"].update(r["saved"]); L["app"][n] = {"html": r["html"], "facts": r.get("facts", []), "reports": [{k: p["report"].get(k) for k in ("gaps", "left_out", "added", "unclear", "checked")} if "report" in p else p for p in r["pages"]], "calls": list(calls)}
            else: h, cut = M.read(ims[0], careful=True); L["alone"][n] = {"html": h, "cut": cut}
            L[mode][n]["s"] = round(time.time() - t, 1); x = L[mode][n]; print(mode, n, x["s"], "s", [(c["for"], c["s"], "CUT" if c["cut"] else "") for c in calls], [p.get("gaps") for p in x.get("reports", [])], flush=True)
        except Exception as e: L[mode][n] = {"error": repr(e)[:500]}; print(mode, n, "ERROR", repr(e)[:300], flush=True)
        L["peak_gb"] = round(torch.cuda.max_memory_allocated(0) / 2**30, 2); json.dump(L, open(OUT, "w"), ensure_ascii=False, default=str)
print("DONE", L["peak_gb"], flush=True)
