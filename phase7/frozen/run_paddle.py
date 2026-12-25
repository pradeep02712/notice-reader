import json, sys, time, os
from paddleocr import PPStructureV3
import paddle
t = time.time(); P = PPStructureV3(lang="en", use_doc_orientation_classify=False, use_doc_unwarping=False, use_textline_orientation=False, use_formula_recognition=False, use_chart_recognition=False, use_seal_recognition=False)
D = {"pages": {}, "seconds": {}, "device": paddle.device.get_device()}; F = sys.argv[2:]; list(P.predict(F[0])); D["load_s"] = round(time.time() - t, 1)
for f in F:
    n = os.path.basename(f)[:3]; t = time.time()
    try: D["pages"][n] = "\n\n".join(r.markdown["markdown_texts"] if isinstance(r.markdown["markdown_texts"], str) else "\n\n".join(r.markdown["markdown_texts"]) for r in P.predict(f))
    except Exception as e: D["pages"][n] = ""; D.setdefault("errors", {})[n] = repr(e)[:300]
    D["seconds"][n] = round(time.time() - t, 2); json.dump(D, open(sys.argv[1], "w"), ensure_ascii=False)
print("paddle", D["device"], len(F), "pages", sum(D["seconds"].values()), "s", D.get("errors"))
