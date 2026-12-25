"""Tries the check for a lost column (gaps.find_repeats) on every saved page: which pages does it mark? No GPU. Run: python repeats_check.py"""
import json, pathlib, re, sys
H = pathlib.Path(__file__).resolve().parent; R = H.parent; sys.path[:0] = [str(R / "engine")]
import engine, gaps
def pages():
    for f, k in (("phase4/phase4_results.json", "ours"), ("phase5/phase5_results.json", "new")):
        for n, d in json.loads((R / f).read_text(encoding="utf-8"))[k].items(): yield n, d["raw"]["html"], d["raw"]["ocr"], d["raw"].get("extra", [])
    for f in ("rehearsal", "test"):
        for g in (0, 1):
            for i, v in enumerate(json.loads((H / f"{f}_{g}.json").read_text(encoding="utf-8"))["saved"].values()): yield f"{f}_{g}_{i}", v["html"], v["ocr"], v["extra"]
if __name__ == "__main__":
    N = 0
    for n, h, o, x in pages():
        N += 1; g = gaps.find_repeats(" ".join(t for _, t in engine.pieces(engine.to_blocks(h)[0])), o + x)
        if g: print(n, g, re.sub(r"\s+", " ", re.sub("<[^>]*>", " ", h))[:90])
    print(N, "saved pages")
