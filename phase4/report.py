"""python report.py: scores the saved GPU outputs with the fixed key and prints every number used in RESULTS.md. Add --misses to list each miss."""
import json, sys, pathlib, re, statistics as st
import score as S
from key import K
H = pathlib.Path(__file__).resolve().parent; R = json.loads((H / "phase4_results.json").read_text(encoding="utf-8")); P = list(K)
# second GPU run: 4-bit Patram (half the pages on each of two T4s) and PaddleOCR plain text
part = [json.loads(f.read_text(encoding="utf-8")) for f in (H / "phase4_4bit_0.json", H / "phase4_4bit_1.json") if f.exists()]
if part: R["four_bit"] = {"pages": {n: h for p in part for n, h in p["pages"].items()}, "seconds": {n: x for p in part for n, x in p["seconds"].items()}, "peak_gb": [p["peak_gb"] for p in part], "load_s": [p["load_s"] for p in part], "errors": [p.get("errors") for p in part], "loaded_4bit": [p["loaded_4bit"] for p in part]}
if (H / "phase4_ppocr.json").exists(): R["paddle_text"] = json.loads((H / "phase4_ppocr.json").read_text(encoding="utf-8"))
first = {n: R["ours"][n]["reads"][0]["html"] for n in R["ours"]}
SYS = [("Our system", {n: d["html"] for n, d in R["ours"].items()}, "html", {n: d["seconds"] for n, d in R["ours"].items()}), ("Patram alone", first, "html", {n: d["reads"][0]["s"] for n, d in R["ours"].items()}), ("Tesseract (default)", R["tesseract"], "text", R["tess_s"]), ("Tesseract (psm 6)", {n: d["raw"]["ocr"][1] for n, d in R["ours"].items()}, "text", R["tess_s"])]
SYS += [(a, R[k]["pages"], "html", R[k]["seconds"]) for a, k in (("Docling + EasyOCR", "docling"), ("PP-StructureV3", "paddle"), ("Patram 4-bit alone", "four_bit")) if R.get(k, {}).get("pages")]
# PP-StructureV3 marks headings with '#'. Turned into real headings here, so that it is judged like the others.
if R.get("paddle", {}).get("pages"): R["paddle"]["pages"].update({n: re.sub(r"(?m)^(#{1,6}) +(.+)$", lambda m: f"<h{len(m[1])}>{m[2]}</h{len(m[1])}>", h) for n, h in R["paddle"]["pages"].items()})
def wilson(k, n, z=1.96):
    p = k / n; d = 1 + z * z / n; c = p + z * z / 2 / n; h = z * ((p * (1 - p) + z * z / 4 / n) / n) ** .5; return f"{100 * (c - h) / d:.0f}-{100 * (c + h) / d:.0f}%"
OUT = {}
if R.get("paddle_text"): SYS.append(("PaddleOCR plain text", R["paddle_text"]["pages"], "text", R["paddle_text"]["seconds"]))
def soft_rows(outs, kind):
    """The same rows without their serial number or letter. Added after the first look, because the strict rule was hard on plain OCR."""
    keep = {n: dict(k) for n, k in K.items()}
    for n in K:
        rows = []
        for r in K[n]["rows"]:
            own = S.own_cells(r); rows.append([c for c in r if c is not own[0]] if len(own) > 1 and len(S.chars(own[0])) <= 2 else r)
        K[n]["rows"] = rows
    T, _ = S.total(outs, kind)
    for n in K: K[n]["rows"] = keep[n]["rows"]
    return T["rows_right"]
for name, outs, kind, sec in SYS:
    T, D = S.total(outs, kind); s = [sec[n] for n in P if n in sec]
    whole = sum(not d["lost"] and not d["bad"] for d in D.values())
    print(f"{name:20} facts {T['facts_right']}/{T['facts']} ({wilson(T['facts_right'], T['facts'])})  rows {T['rows_right']}/{T['rows']} (without serial numbers {soft_rows(outs, kind)})  title is a heading {T['title_right']}/{T['title']} (text there {T['title_text']})  pages with nothing missed {whole}/{len(P)}  s/page mean {st.mean(s):.1f} median {st.median(s):.1f} max {max(s):.1f}  empty pages {[n for n in P if not (outs.get(n) or '').strip()]}")
    OUT[name] = D
    if "--misses" in sys.argv:
        for n, d in D.items():
            for x in d["lost"]: print("     ", n, "fact", x)
            for x in d["bad"]: print("     ", n, "row", x)
o = R["ours"]; print("pages read twice", [n for n in o if len(o[n]["reads"]) > 1]); m = {n: len(re.findall(S.UNCLEAR, d["html"])) for n, d in o.items()}; print("marks", sum(m.values()), {n: v for n, v in m.items() if v})
print({k: R.get(k) for k in ("gpu", "load_s", "peak_gb", "tesseract_version", "docling_versions", "paddle_versions", "four_bit_error")}, {k: {a: b for a, b in R.get(k, {}).items() if a not in ("pages", "seconds")} for k in ("docling", "paddle", "four_bit")})
