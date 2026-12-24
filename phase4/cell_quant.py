# How much does a 4-bit copy lose, and what does it save? One T4 only, same prompt, first reading only.
from transformers import AutoModelForImageTextToText, BitsAndBytesConfig
try:
    for g in range(torch.cuda.device_count()): torch.cuda.reset_peak_memory_stats(g)
    t = time.time(); M.model = AutoModelForImageTextToText.from_pretrained(reader.REPO, revision=reader.REV, trust_remote_code=True, torch_dtype=torch.float16, device_map={"": 0}, quantization_config=BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_compute_dtype=torch.float16, llm_int8_skip_modules=["lm_head", "visual", "vision_tower", "vision_model"])).eval()
    L["four_bit"] = {"pages": {}, "seconds": {}, "load_s": round(time.time() - t)}
    for f in F:
        n = os.path.basename(f)[:3]; t = time.time()
        try: L["four_bit"]["pages"][n] = real(reader.open_pages(open(f, "rb").read())[0])[0]
        except torch.cuda.OutOfMemoryError: L["four_bit"]["pages"][n] = ""; torch.cuda.empty_cache(); print(n, "out of memory")
        L["four_bit"]["seconds"][n] = round(time.time() - t, 1); L["four_bit"]["peak_gb"] = round(torch.cuda.max_memory_allocated(0) / 2**30, 2); save(); print(n, L["four_bit"]["seconds"][n], flush=True)
except Exception as e: L["four_bit_error"] = repr(e)[:1500]; save(); print("4-bit failed:", L["four_bit_error"])
print("PHASE 4 DONE")
