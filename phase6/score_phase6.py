"""python score_phase6.py: scores the clean-machine run from its saved outputs (no GPU). Written before the outputs were seen.
Changed afterwards, in two places only: results saved as "w3.pdf" are now found under "w3", and pages that could not be downloaded in the first run come from the second."""
import html, json, pathlib, re, sys, unicodedata
from bs4 import BeautifulSoup
H = pathlib.Path(__file__).resolve().parent; R = H.parent; sys.path[:0] = [str(H), str(R / "phase4")]
import key6; sys.modules["key"] = key6
import score as S
D = json.loads((H / "phase6_results.json").read_text(encoding="utf-8")); F2 = H / "phase6_rerun.json"; D2 = json.loads(F2.read_text(encoding="utf-8")) if F2.exists() else {"docs": {}, "asks": [], "steps": []}
short = lambda d: {n.removesuffix(".pdf"): x for n, x in d["docs"].items()}; D["docs"] = {**short(D), **{n: x for n, x in short(D2).items() if not short(D).get(n, {}).get("html")}}; D["asks"] += D2["asks"]
P = {n: d.get("html") or "" for n, d in D["docs"].items()}
print("STEPS FROM THE README ON A CLEAN MACHINE"); [print(f"  {'ok  ' if x['code'] == 0 else 'FAIL'} {x['s']:5} s  {x['cmd'][:110]}") for x in D["steps"] + [{"code": 0, "s": "", "cmd": "--- second run, after the repairs ---"}] * bool(D2["steps"]) + D2["steps"]]
T, L = S.total({n: P.get(n, "") for n in S.K}, "html"); print(f"\n5 NEW DOCUMENTS THROUGH THE WEB APP: facts {T['facts_right']}/{T['facts']}  rows {T['rows_right']}/{T['rows']}  titles {T.get('title_right', 0)}/{T.get('title', 0)}")
for n in S.K: print(f"  {n} {D['docs'].get(n, {}).get('seconds')} s, missed: {L[n]['lost'] + L[n]['bad']}, marks: {[BeautifulSoup(m, 'html.parser').get_text() for m in re.findall(r'<mark[^>]*>(.*?)</mark>', P.get(n, ''))]}")
sq = lambda t: re.sub(r"[\s\W_]", lambda m: m.group() if unicodedata.category(m.group()).startswith("M") else "", unicodedata.normalize("NFC", html.unescape(t))).lower()          # keeps Hindi vowel signs
for n, k in key6.HINDI.items():
    s = S.soup_of(P.get(n, "")); t = sq(S.UNCLEAR.sub("", s.get_text(" "))); rows = [sq(S.UNCLEAR.sub("", r.get_text(" "))) for r in s.find_all("tr")]
    print(f"  {n} (Hindi) {D['docs'].get(n, {}).get('seconds')} s: facts {sum(sq(f) in t for f in k['facts'])}/{len(k['facts'])}, rows {sum(any(all(sq(c) in r for c in w) for r in rows) for w in k['rows'])}/{len(k['rows'])}, title as heading {any(sq(k['title']) in sq(h.get_text()) for h in s.find_all(re.compile('^h[1-6]$')))}; missed: {[f for f in k['facts'] if sq(f) not in t]}")
print("\nQUESTIONS"); [print("  ", *a, sep=" | ") for a in D["asks"]]
