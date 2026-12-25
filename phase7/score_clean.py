"""python score_clean.py: today's README on a clean Kaggle machine, scored from the saved outputs. All these pages had been seen before, so this checks the installation and is not a test score."""
import json, pathlib, re, statistics as st, sys, unicodedata, html
H = pathlib.Path(__file__).resolve().parent; R = H.parent; sys.path[:0] = [str(R / "phase6"), str(R / "phase5"), str(R / "phase4")]
import key6, key_new; sys.modules["key"] = key6
import score as S
A, B = (json.loads((H / f).read_text(encoding="utf-8")) for f in ("clean_results.json", "clean_rerun.json"))
for name, d in (("FIRST RUN, as published", A), ("SECOND RUN, with fetch_pages.py repaired", B)):
    print(name); [print(f"  {'ok  ' if x['code'] == 0 else 'FAIL'} {x['s']:4} s  {x['cmd'][:100]}") for x in d["steps"]]
D = {n.removesuffix(".pdf"): x for n, x in A["docs"].items() if x.get("html")}
T, L = S.total({n: D[n]["html"] for n in S.K}, "html"); print(f"\n5 documents through the web app: facts {T['facts_right']}/{T['facts']}  rows {T['rows_right']}/{T['rows']}  titles {T['title_right']}/{T['title']}")
for n in S.K: print(" ", n, D[n]["seconds"], "s, missed:", L[n]["lost"] + L[n]["bad"])
sq = lambda t: re.sub(r"[\s\W_]", lambda m: m.group() if unicodedata.category(m.group()).startswith("M") else "", unicodedata.normalize("NFC", html.unescape(t))).lower()
for n, k in key6.HINDI.items(): t = sq(S.soup_of(D[n]["html"]).get_text(" ")); print(f"  {n} (Hindi) {D[n]['seconds']} s: facts {sum(sq(f) in t for f in k['facts'])}/{len(k['facts'])}")
S.K = key_new.K; V = B["live"]; T, L = S.total({n: d["html"] for n, d in V.items()}, "html", list(V)); s = [d["seconds"] for d in V.values()]
print(f"\n12 notices of Phase 5: facts {T['facts_right']}/{T['facts']}  rows {T['rows_right']}/{T['rows']}  titles {T['title_right']}/{T['title']}  s/page mean {st.mean(s):.1f} median {st.median(s):.1f}  missed {[(n, x['lost'] + x['bad']) for n, x in L.items() if x['lost'] or x['bad']]}")
for a in A["asks"]: print("  asked", a[0], a[1], "->", a[2].split("Answer:")[-1][:70], a[3], "s")
