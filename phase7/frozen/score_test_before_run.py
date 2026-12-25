"""The final test: 30 new notices from 15 issuers, read once after the code was frozen. Written and locked before any tool had read them. Run: python score_test.py [misses]
Same rules as Phase 4 (frozen/score.py). With "misses" every miss is listed, so that each can be checked by hand against the warnings on the page."""
import json, math, pathlib, re, statistics as st, sys
H = pathlib.Path(__file__).resolve().parent; Z = H / "frozen"; sys.path[:0] = [str(Z)]
import key7_before_run as key7; sys.modules["key"] = key7
import score as S
# the frozen scorer looks for the app two folders up; its fields are the same as in the frozen app
import facts, importlib.util
sp = importlib.util.spec_from_file_location("facts_score", Z / "facts_score.py"); FS = importlib.util.module_from_spec(sp); sp.loader.exec_module(FS)
D = [json.loads((H / f"test_{g}.json").read_text(encoding="utf-8")) for g in (0, 1)]; T = json.loads((H / "test_tools.json").read_text(encoding="utf-8")); P = list(key7.K)
app, alone = ({n: v for d in D for n, v in d[k].items()} for k in ("app", "alone"))
def wilson(k, n, z=1.96): p = k / n; d = 1 + z * z / n; c = p + z * z / 2 / n; h = z * math.sqrt((p * (1 - p) + z * z / 4 / n) / n); return f"{100 * (c - h) / d:.0f}-{100 * (c + h) / d:.0f}%"
heads = lambda h: re.sub(r"(?m)^(#{1,6}) +(.+)$", lambda m: f"<h{len(m[1])}>{m[2]}</h{len(m[1])}>", h)
SYS = [("Our app", {n: app[n].get("html", "") for n in P}, "html", [app[n]["s"] for n in P if "s" in app[n]]), ("Patram alone, asked plainly", {n: alone[n].get("html", "") for n in P}, "html", [alone[n]["s"] for n in P if "s" in alone[n]])]
if T.get("ppocr"): SYS.append(("PaddleOCR text", T["ppocr"]["pages"], "text", list(T["ppocr"]["seconds"].values())))
if T.get("paddle"): SYS.append(("PP-StructureV3", {n: heads(h) for n, h in T["paddle"]["pages"].items()}, "html", list(T["paddle"]["seconds"].values())))
SYS.append(("Tesseract", T["tesseract"]["pages"], "text", [T["tesseract"]["total_s"] / len(T["tesseract"]["pages"])]))
R = {}
if __name__ == "__main__":
    print("errors", T["errors"], {n: v["error"] for n, v in {**app}.items() if "error" in v}, {n: v["error"] for n, v in alone.items() if "error" in v})
    for name, o, kind, s in SYS:
        t, d = S.total(o, kind); R[name] = d
        print(f"{name:28} facts {t['facts_right']}/{t['facts']} ({wilson(t['facts_right'], t['facts'])})  rows {t['rows_right']}/{t['rows']}  titles {t['title_right']}/{t['title']} (text there {t['title_text']})  nothing missed {sum(not x['lost'] and not x['bad'] for x in d.values())}/{len(P)}  s/page mean {st.mean(s):.1f} median {st.median(s):.1f}")
        if "misses" in sys.argv: [print("     ", n, k, x) for n, r in d.items() for k in ("lost", "bad") for x in r[k]]
    print("Patram alone stuck:", [n for n in P if alone[n].get("cut")], "| pieces asked again by our app:", {n: [c["text"][:200] for c in app[n].get("calls", []) if c["for"] == "part"] for n in P if any(c["for"] == "part" for c in app[n].get("calls", []))}, "| read twice:", [n for n in P if sum(c["for"] == "page" for c in app[n].get("calls", [])) > 1])
    print("warned of missing text:", {n: {k: r.get(k) for k in ("gaps", "left_out") if r.get(k)} for n in P for r in app[n].get("reports", []) if r.get("gaps") or r.get("left_out")}); print("doubtful marks:", {n: len(re.findall("<mark", app[n].get("html", ""))) for n in P if "<mark" in app[n].get("html", "")})
    print("\nKey facts"); FS.total({n: [tuple(x) for x in app[n].get("facts", [])] for n in P}, key7.F)
