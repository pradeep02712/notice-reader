# Fairness check: PaddleOCR's plain text lines (nothing dropped as a picture), read line by line. Results go to a second file.
open("run_ppocr.py", "w").write('''
import json, sys, time, os
from paddleocr import PaddleOCR
P = PaddleOCR(lang="en", use_doc_orientation_classify=False, use_doc_unwarping=False, use_textline_orientation=False)
D = {"pages": {}, "seconds": {}, "boxes": {}}; F = sys.argv[2:]; list(P.predict(F[0]))
for f in F:
    n = os.path.basename(f)[:3]; t = time.time(); r = next(iter(P.predict(f))); D["seconds"][n] = round(time.time() - t, 2)
    L = [(x, [int(v) for v in b]) for x, b in zip(r["rec_texts"], r["rec_boxes"].tolist())]; D["boxes"][n] = L
    rows = []
    for x, b in sorted(L, key=lambda z: (z[1][1] + z[1][3]) / 2):
        c = (b[1] + b[3]) / 2
        if rows and abs(c - rows[-1][0]) < (b[3] - b[1]) * .5: rows[-1][1].append((b[0], x))
        else: rows.append([c, [(b[0], x)]])
    D["pages"][n] = "\\n".join("  ".join(x for _, x in sorted(w)) for _, w in rows)
json.dump(D, open(sys.argv[1], "w"), ensure_ascii=False); print("ppocr", len(D["pages"]), sum(D["seconds"].values()))
''')
sh(f"/tmp/padd/bin/python run_ppocr.py /kaggle/working/phase4_ppocr.json {A}", 3000)
