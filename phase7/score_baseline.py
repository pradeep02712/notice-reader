"""The fair baseline: Patram 1.5 asked in plain words, without our shortcut, on the 40 Phase 4 pages. Same key and scorer as Phase 4. Run: python score_baseline.py"""
import io, json, pathlib, re, statistics as st, sys, contextlib
H = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(H.parent / "phase4")]
with contextlib.redirect_stdout(io.StringIO()): import report as R4
B = json.loads((H / "baseline_plain.json").read_text(encoding="utf-8"))["pages"]; outs = {n: d["html"] for n, d in B.items()}
S = R4.S; first = R4.first; ours = {n: d["html"] for n, d in R4.R["ours"].items()}
for name, o, sec in (("Our system (Phase 4)", ours, None), ("Patram, with our shortcut", first, None), ("Patram, asked plainly", outs, [d["s"] for d in B.values()])):
    T, D = S.total(o, "html"); print(f"{name:26} facts {T['facts_right']}/{T['facts']} ({R4.wilson(T['facts_right'], T['facts'])})  rows {T['rows_right']}/{T['rows']} (without serial numbers {R4.soft_rows(o, 'html')})  titles {T['title_right']}/{T['title']}  pages with nothing missed {sum(not d['lost'] and not d['bad'] for d in D.values())}/40" + (f"  s/page {st.mean(sec):.1f} (median {st.median(sec):.1f})" if sec else ""))
print("got stuck:", [n for n, d in B.items() if d.get("cut")])
for n in ("t21", "t37"): print(n, S.score(n, outs[n], "html")["facts_right"], "of", S.score(n, outs[n], "html")["facts"], "facts when asked plainly")
