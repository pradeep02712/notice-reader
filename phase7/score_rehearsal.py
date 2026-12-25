"""Rehearsal of the finished app (one T4 a copy, 4-bit) on 26 pages we had already seen, so not a fair score. Run: python score_rehearsal.py"""
import json, pathlib, re, statistics as st, sys
H = pathlib.Path(__file__).resolve().parent; R = H.parent; sys.path[:0] = [str(H), str(R / "phase4"), str(R / "phase6"), str(R / "engine")]
import key as K4, key6, score as S
A = {}
for g in (0, 1): A.update(json.loads((H / f"rehearsal_{g}.json").read_text(encoding="utf-8"))["app"])
print(len(A), "pages; errors", [n for n, d in A.items() if "error" in d], "stuck", [n for n, d in A.items() for c in d["calls"] if c["cut"]]); s = [d["s"] for d in A.values()]; print(f"seconds a page: mean {st.mean(s):.1f}, median {st.median(s):.1f}, max {max(s)}")
print("read twice:", [n for n, d in A.items() if sum(c["for"] == "page" for c in d["calls"]) > 1], "pieces asked again:", {n: [c["text"] for c in d["calls"] if c["for"] == "part"] for n, d in A.items() if any(c["for"] == "part" for c in d["calls"])})
print("gaps left:", {n: r["gaps"] for n, d in A.items() for r in d["reports"] if r.get("gaps")}, "lines left out:", {n: r["left_out"] for n, d in A.items() for r in d["reports"] if r.get("left_out")})
for n in ("t21", "t23", "t37", "w3", "w4", "w5"):
    S.K.update({k: v for k, v in key6.K.items()}); r = S.score(n, A[n]["html"], "html"); print(n, f"facts {r['facts_right']}/{r['facts']} rows {r['rows_right']}/{r['rows']}", "missed:", r["lost"] + r["bad"])
print("marks on the page:", {n: len(re.findall("<mark", d["html"])) for n, d in A.items() if "<mark" in d["html"]})
