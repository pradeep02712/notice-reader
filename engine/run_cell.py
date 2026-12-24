import glob, json, os, time, torch, pytesseract
from PIL import Image
from kaggle_secrets import UserSecretsClient
from transformers import AutoModelForImageTextToText, AutoProcessor
REPO, REV = "bharatgenai/Patram1.5-7B", "02bef1fe7f87ee19288aacca852a7314567e3d96"
OUT = "/kaggle/working/phase2_results.json"
IM = {os.path.basename(p)[:-4]: p for p in glob.glob("/kaggle/input/**/[nu][0-9][0-9].jpg", recursive=True)}
DEV, NEW = sorted(k for k in IM if k[0] == "n"), sorted(k for k in IM if k[0] == "u")
assert (len(DEV), len(NEW)) == (10, 10), f"Found {len(DEV)} + {len(NEW)} images, expected 10 + 10. Attach both datasets."
R = json.load(open(OUT)) if os.path.exists(OUT) else {"parse": {"short": {}, "short_prefill": {}}, "ocr": {}, "boxes": {}, "meta": {}}
save = lambda: json.dump(R, open(OUT, "w"), ensure_ascii=False)
def boxes(im, psm):
    d = pytesseract.image_to_data(im, config=f"--psm {psm}", output_type=pytesseract.Output.DICT)
    return [[t, d["left"][i], d["top"][i], d["width"][i], d["height"][i]] for i, t in enumerate(d["text"]) if t.strip()]
for n in DEV + NEW:
    if n in R["ocr"]: continue
    im = Image.open(IM[n]); t = time.time()
    R["ocr"][n] = {f"psm{m}": pytesseract.image_to_string(im, config=f"--psm {m}") for m in (3, 6)}
    R["ocr"][n]["sec"] = round(time.time() - t, 1)
    R["boxes"][n] = {f"psm{m}": boxes(im, m) for m in (3, 6)}; save()
print("OCR done")
def secret():
    for name in ("HF_TOKEN",):
        try: return UserSecretsClient().get_secret(name)
        except Exception as e: err = e
    raise RuntimeError("No Hugging Face token found in Add-ons > Secrets") from err
os.environ["HF_TOKEN"] = tok = secret()
assert torch.cuda.is_available(), "No GPU visible: set Accelerator to GPU T4 x2"
kw = dict(revision=REV, trust_remote_code=True, token=tok); t = time.time()
proc = AutoProcessor.from_pretrained(REPO, **kw)
assert hasattr(proc, "image_processor"), "Patram's image processor did not load"
model = AutoModelForImageTextToText.from_pretrained(REPO, torch_dtype=torch.float16, device_map="auto", **kw).eval()
assert not {"cpu", "disk"} & {str(v) for v in model.hf_device_map.values()}, "Part of the model is not on the GPU"
print("loaded in", round(time.time() - t), "s"); R["meta"] = {"model": REPO, "revision": REV, "dtype": "float16", "gpu": "2x " + torch.cuda.get_device_name(0)}
PROMPT = "Convert this page to plain HTML. Use only h1, h2, p, ol, ul, li, table, tr, th and td. No CSS, no attributes except rowspan and colspan, no images. Copy all text exactly as printed."
R["meta"]["prompt"] = PROMPT
def parse(path, prefill="", mx=3000):
    img = Image.open(path).convert("RGB")
    msg = [{"role": "user", "content": [{"type": "image"}, {"type": "text", "text": PROMPT}]}]
    x = proc(text=proc.tokenizer.apply_chat_template(msg, tokenize=False, add_generation_prompt=True) + prefill, images=[img], return_tensors="pt").to(model.device)
    for k, v in x.items():
        if torch.is_floating_point(v): x[k] = v.to(model.dtype)
    t = time.time()
    with torch.inference_mode(): o = model.generate(**x, max_new_tokens=mx, do_sample=False)
    new = o[:, x["input_ids"].shape[1]:]
    return {"text": proc.post_process_image_text_to_text(new)[0], "sec": round(time.time() - t, 1), "out_tokens": int(new.shape[1]), "cut": int(new.shape[1]) >= mx}
def go(v, names):
    for n in names:
        if n not in R["parse"][v]:
            R["parse"][v][n] = parse(IM[n], "<body>\n" if v == "short_prefill" else ""); save(); print(v, n, R["parse"][v][n]["sec"], "s", R["parse"][v][n]["out_tokens"], "tokens", flush=True)
for v in ("short_prefill", "short"): go(v, DEV)
from evaluate import run
S = {v: dict(run(R, R["parse"][v], False), seconds=round(sum(x["sec"] for x in R["parse"][v].values()))) for v in ("short_prefill", "short")}
best = max(S, key=lambda v: (S[v]["right"], -S[v]["seconds"]))      # rule fixed before the run: most rows right, then fastest
R["dev_scores"], R["best"] = S, best; save(); print(json.dumps(S, indent=1)); print("chosen:", best)
go(best, NEW); print("ALL DONE")
