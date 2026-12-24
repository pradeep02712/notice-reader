"""Does the cleaned-up reading hide real errors? Changes one digit at a time, three rounds, on all pages with saved readings."""
import json, sys
sys.path[:0] = ["../engine"]
import evaluate
p2 = json.load(open("../engine/phase2_results.json", encoding="utf-8")); p3 = json.load(open("phase3_results.json", encoding="utf-8"))
P = [(n, p2["parse"]["short_prefill"][n]["text"], [p2["ocr"][n]["psm3"], p2["ocr"][n]["psm6"]], [t]) for n, t in p3["extra"].items()]
P += [(f"{f[:8]}{i}", r["html"], r["ocr"], r["extra"]) for f, rs in p3["raw"].items() if f.endswith(".pdf") for i, r in enumerate(rs, 1)]
for name, use in (("without", False), ("with", True)):
    t = h = n = 0; q = []
    for seed in range(3):
        for k, src, o, e in P:
            a = evaluate.injected(src, o, seed, e if use else ()); t += a[0]; h += a[1]; n += a[2]; q += [(k, *x) for x in a[3]]
    print(f"{name} clean-up reading: {t} errors put in, {h} marked exactly, {n} noticed on the page"); print("  missed:", q[:14])
