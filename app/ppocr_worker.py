"""Runs PaddleOCR in its own Python environment. Reads one picture path (JSON) a line, answers {"text": ...} or {"error": ...} a line.
The first line it writes is {"ready": true}, or the reason why it could not start."""
import json, os, sys
out = os.fdopen(os.dup(1), "w", encoding="utf-8"); os.dup2(2, 1)           # PaddleOCR prints its own messages, which must not mix with the answers
say = lambda d: (out.write(json.dumps(d) + "\n"), out.flush())
def lines(found):
    """Words -> printed lines from top to bottom, left to right (the same way as in the Phase 4 test)."""
    rows = []
    for x, b in sorted(found, key=lambda z: (z[1][1] + z[1][3]) / 2):
        c = (b[1] + b[3]) / 2
        if rows and abs(c - rows[-1][0]) < (b[3] - b[1]) * .5: rows[-1][1].append((b[0], x))
        else: rows.append([c, [(b[0], x)]])
    return "\n".join("  ".join(x for _, x in sorted(w)) for _, w in rows)
if __name__ == "__main__":
    try:
        from paddleocr import PaddleOCR
        # MKL-DNN is off because it stops with an error on some CPUs; it makes no difference on a GPU
        M = PaddleOCR(lang="en", use_doc_orientation_classify=False, use_doc_unwarping=False, use_textline_orientation=False, enable_mkldnn=False)
        say({"ready": True})
    except Exception as e: say({"error": f"{type(e).__name__}: {e}"}); raise SystemExit(1)
    def give_back():
        """Lets Patram have the GPU memory that is not in use between two pages."""
        try: import paddle; paddle.device.cuda.empty_cache()
        except Exception: pass
    for l in sys.stdin:
        try: r = next(iter(M.predict(json.loads(l)))); say({"text": lines([(x, [int(v) for v in b]) for x, b in zip(r["rec_texts"], r["rec_boxes"].tolist() if len(r["rec_texts"]) else [])])})
        except Exception as e: say({"error": f"{type(e).__name__}: {e}"})
        give_back()
