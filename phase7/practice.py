"""Practice run on pages we have already seen (n01-n10, u01-u10, w3-w5): which way of asking Patram is best? 4-bit, one T4 per copy. Usage: practice.py OUT GPU STEP..."""
import glob, json, os, sys, time, torch, re, traceback
OUT, G, STEPS = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
import reader
from transformers import AutoModelForImageTextToText, AutoProcessor, BitsAndBytesConfig
kw = dict(revision=reader.REV, trust_remote_code=True); t = time.time(); L = {"runs": {}}
P = AutoProcessor.from_pretrained(reader.REPO, **kw); K = P.tokenizer
M = AutoModelForImageTextToText.from_pretrained(reader.REPO, torch_dtype=torch.float16, device_map={"": 0}, quantization_config=BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_compute_dtype=torch.float16, llm_int8_skip_modules=["lm_head", "visual", "vision_tower", "vision_model"]), **kw).eval()
L["load_s"] = round(time.time() - t); print("loaded", L["load_s"], flush=True)
BAN = sorted({tuple(K(p + w, add_special_tokens=False)["input_ids"]) for p in ("", "\n", ">", " ") for w in ("<div", "<span", "<style", "<html", "<head", "<!DOCTYPE", "<img", "<section", "<header", "<footer")}); BAN = [list(b) for b in BAN if b]
def run(im, prompt, prefill="", limit=3000, ban=False):
    msg = [{"role": "user", "content": [{"type": "image"}, {"type": "text", "text": prompt}]}]
    x = P(text=K.apply_chat_template(msg, tokenize=False, add_generation_prompt=True) + prefill, images=[im], return_tensors="pt").to("cuda:0")
    for k, v in x.items():
        if torch.is_floating_point(v): x[k] = v.to(torch.float16)
    t = time.time()
    with torch.inference_mode(): o = M.generate(**x, max_new_tokens=limit, do_sample=False, **({"bad_words_ids": BAN} if ban else {}))
    new = o[:, x["input_ids"].shape[1]:]; return {"text": P.post_process_image_text_to_text(new)[0], "tokens": int(new.shape[1]), "cut": int(new.shape[1]) >= limit, "s": round(time.time() - t, 1), "in": int(x["input_ids"].shape[1])}
im = lambda f: reader.open_pages(open(f, "rb").read())[0]
F = {os.path.basename(f)[:3]: f for f in sorted(glob.glob("/kaggle/input/**/[nu][0-9][0-9].jpg", recursive=True))}; W = {os.path.basename(f)[:2]: f for f in sorted(glob.glob("/tmp/w/w*.png"))}
print(len(F), "practice pages", list(W), flush=True)
MD = "Convert this page to Markdown. Mark the title and section headings with #. Write every table as a plain HTML table with table, tr, th and td only. Copy all text exactly as printed, in reading order. Leave nothing out."
FIELDS = "what_it_is, from, for_whom, what_to_do, last_date, time, fee_or_amount, where_or_website, contact"
K1 = f"Read only what a reader must know to act on this notice. Reply with one flat JSON object with these keys: {FIELDS}. Copy each value exactly as printed on the page, as short as possible. If the page does not print it, write \"Not stated\". If it is printed but cannot be read, write \"Unreadable\". Do not guess."
K2 = f"From this notice, return one JSON object with these keys: {FIELDS}. For each key give an object with \"value\" (short, as printed) and \"line\" (the full printed line it comes from, copied exactly). If the page does not print it, use {{\"value\": \"Not stated\", \"line\": \"\"}}. If it is printed but unclear, use \"Unreadable\". Do not guess."
def step(name, files, f):
    R = L["runs"].setdefault(name, {})
    for n, p in files.items():
        try: R[n] = f(n, im(p))
        except Exception as e: R[n] = {"error": repr(e)[:600]}; torch.cuda.empty_cache(); traceback.print_exc()
        json.dump(L, open(OUT, "w"), ensure_ascii=False); r = R[n]; print(name, n, r.get("s"), "s", r.get("tokens"), "tokens", "CUT" if r.get("cut") else "", r.get("error", ""), flush=True)
ALL = {**F, **W}
def region(n, i):
    w, h = i.size; r = {}
    if n != "w4": return run(i, MD)
    a = i.crop((int(.22 * w), int(.38 * h), int(.33 * w), int(.5 * h))); b = i.crop((int(.13 * w), int(.58 * h), int(.33 * w), int(.83 * h)))
    r["crop_a"] = run(a, "Copy all text in this picture exactly as printed. Plain text only.", limit=400); r["crop_b"] = run(b, "Copy all text in this picture exactly as printed. Plain text only.", limit=400)
    r["words_a"] = run(i, "Read only the block of text that contains the words \"collateral\" and \"guarantor\". Copy that whole block exactly as printed. Plain text only.", limit=400)
    r["words_b"] = run(i, "Read only the block of text that contains the words \"moratorium\" and \"subvention\". Copy that whole block exactly as printed. Plain text only.", limit=400)
    r["left"] = run(i.crop((0, 0, w // 3, h)), "Copy all text in this picture exactly as printed, block by block. Plain text only.", limit=1200)
    r["absent"] = run(i, "Read only the block of text that contains the words \"wheat\" and \"tractor\". Copy that whole block exactly as printed. If there is no such block, reply: Not on this page.", limit=200); return r
S = {"plain": lambda: step("plain", ALL, lambda n, i: run(i, reader.PROMPT)), "ban": lambda: step("ban", ALL, lambda n, i: run(i, reader.PROMPT, ban=True)),
     "prefill_ban": lambda: step("prefill_ban", ALL, lambda n, i: run(i, reader.PROMPT, reader.PREFILL, ban=True)), "markdown": lambda: step("markdown", ALL, lambda n, i: run(i, MD)),
     "facts1": lambda: step("facts1", ALL, lambda n, i: run(i, K1, limit=500)), "facts2": lambda: step("facts2", ALL, lambda n, i: run(i, K2, limit=900)), "region": lambda: step("region", {k: v for k, v in W.items() if k == "w4"}, region)}
for s in STEPS: S[s]()
L["peak_gb"] = round(torch.cuda.max_memory_allocated(0) / 2**30, 2); json.dump(L, open(OUT, "w"), ensure_ascii=False); print("DONE", G, L["peak_gb"], flush=True)
