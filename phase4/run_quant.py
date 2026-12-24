# 4-bit Patram on ONE T4: same prompt, first reading only. Usage: run_quant.py out.json gpu page...
import sys, os; os.environ["CUDA_VISIBLE_DEVICES"] = sys.argv[2]
import json, time, torch, reader
from transformers import AutoModelForImageTextToText, BitsAndBytesConfig
real = AutoModelForImageTextToText.from_pretrained
def four_bit(repo, **k):
    k.pop("device_map", None)
    return real(repo, device_map={"": 0}, quantization_config=BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_compute_dtype=torch.float16, llm_int8_skip_modules=["lm_head", "visual", "vision_tower", "vision_model"]), **k)
AutoModelForImageTextToText.from_pretrained = four_bit
if hasattr(reader, "AutoModelForImageTextToText"): reader.AutoModelForImageTextToText.from_pretrained = four_bit
t = time.time(); M = reader.Patram(); D = {"pages": {}, "seconds": {}, "load_s": round(time.time() - t), "loaded_4bit": bool(getattr(M.model, "is_loaded_in_4bit", False))}; print("loaded", D["load_s"], D["loaded_4bit"], flush=True)
for f in sys.argv[3:]:
    n = os.path.basename(f)[:3]; t = time.time()
    try: D["pages"][n] = M.read(reader.open_pages(open(f, "rb").read())[0])[0]
    except torch.cuda.OutOfMemoryError: D["pages"][n] = ""; D.setdefault("errors", {})[n] = "out of memory"; torch.cuda.empty_cache()
    D["seconds"][n] = round(time.time() - t, 1); D["peak_gb"] = round(torch.cuda.max_memory_allocated(0) / 2**30, 2); json.dump(D, open(sys.argv[1], "w"), ensure_ascii=False); print(n, D["seconds"][n], flush=True)
