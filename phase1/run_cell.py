import glob, json, os, time, torch, pytesseract
from PIL import Image
from kaggle_secrets import UserSecretsClient
from transformers import AutoModelForImageTextToText, AutoProcessor
from key import Q
REPO, REV = "bharatgenai/Patram1.5-7B", "02bef1fe7f87ee19288aacca852a7314567e3d96"
OUT = "/kaggle/working/phase1_results.json"
IM = {os.path.basename(p)[:-4]: p for p in glob.glob("/kaggle/input/**/n[0-9][0-9].jpg", recursive=True)}
assert len(IM) == 10, f"Found {len(IM)} of 10 images. Add phase1_images.zip as an input."
R = json.load(open(OUT)) if os.path.exists(OUT) else {"parse": {}, "qa": {}, "ocr": {}, "meta": {}}
save = lambda: json.dump(R, open(OUT, "w"), ensure_ascii=False, indent=1)
for n, p in sorted(IM.items()):
    if n not in R["ocr"]:
        t = time.time(); R["ocr"][n] = {f"psm{m}": pytesseract.image_to_string(Image.open(p), config=f"--psm {m}") for m in (3, 6)}
        R["ocr"][n]["sec"] = round(time.time() - t, 1)
save(); print("Tesseract done")
def secret():   # the token may be saved under either name
    for name in ("HF_TOKEN",):
        try: return UserSecretsClient().get_secret(name)
        except Exception as e: err = e
    raise RuntimeError("No Hugging Face token found in Add-ons > Secrets") from err
os.environ["HF_TOKEN"] = tok = secret()   # AutoProcessor ignores token= on gated models, so set it for the session
assert torch.cuda.is_available(), "No GPU visible: set Accelerator to GPU T4 x2"
t = time.time()
kw = dict(revision=REV, trust_remote_code=True, token=tok)
proc = AutoProcessor.from_pretrained(REPO, **kw)
assert hasattr(proc, "image_processor"), f"Got {type(proc).__name__} instead of the Patram processor"
def load(dt): return AutoModelForImageTextToText.from_pretrained(REPO, torch_dtype=dt, device_map="auto", **kw).eval()
model = load(torch.float16); print("loaded in", round(time.time() - t), "s | GPU memory GB:", [round(torch.cuda.memory_allocated(i) / 1e9, 1) for i in range(torch.cuda.device_count())])
assert not {"cpu", "disk"} & {str(v) for v in model.hf_device_map.values()}, "Part of the model is not on the GPU"
def ask(path, prompt, mx):
    img = Image.open(path).convert("RGB")
    msg = [{"role": "user", "content": [{"type": "image"}, {"type": "text", "text": prompt}]}]
    x = proc(text=proc.tokenizer.apply_chat_template(msg, tokenize=False, add_generation_prompt=True), images=[img], return_tensors="pt").to(model.device)
    for k, v in x.items():
        if torch.is_floating_point(v): x[k] = v.to(model.dtype)
    t = time.time()
    with torch.inference_mode(): o = model.generate(**x, max_new_tokens=mx, do_sample=False)
    new = o[:, x["input_ids"].shape[1]:]
    return {"text": proc.post_process_image_text_to_text(new)[0], "sec": round(time.time() - t, 1), "out_tokens": int(new.shape[1]), "in_tokens": int(x["input_ids"].shape[1]), "cut": int(new.shape[1]) >= mx}
probe = ask(IM["n05"], "What is the title of this document?", 40); print("probe:", probe)
if len(set(probe["text"].strip())) < 4:   # half precision can overflow and give empty or repeated output
    print("float16 output looks broken, reloading in bfloat16"); del model; torch.cuda.empty_cache(); model = load(torch.bfloat16)
R["meta"] = {"model": REPO, "revision": REV, "dtype": str(model.dtype), "gpus": [torch.cuda.get_device_name(i) for i in range(torch.cuda.device_count())]}
ASK = "Answer from this page only. Reply with the answer alone, copied exactly as printed. If the page does not state it, reply NOT FOUND.\nQuestion: "
for n in sorted(IM):
    for i, (q, _, _) in enumerate(Q[n]):
        k = f"{n}.{i}"
        if k not in R["qa"]: R["qa"][k] = ask(IM[n], ASK + q, 200); save(); print(k, R["qa"][k]["sec"], "s |", R["qa"][k]["text"][:90])
for n in sorted(IM):
    if n not in R["parse"]:
        R["parse"][n] = ask(IM[n], "Convert this page to HTML. Use headings, lists, and <table> with <tr>, <th> and <td>. Copy all text exactly as printed.", 3000)
        save(); print(n, R["parse"][n]["sec"], "s", R["parse"][n]["out_tokens"], "tokens")
