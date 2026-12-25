"""Page x02, a dense poster, before and after the two repairs. No GPU. Run: python score_again.py"""
import json, pathlib, sys
H = pathlib.Path(__file__).resolve().parent; R = H.parent; sys.path[:0] = [str(R / "engine"), str(R / "phase4")]
sys.path.append(str(R / "phase7/frozen")); import key7_before_run as key7; sys.modules["key"] = key7; import score as S
rd = lambda f: json.loads((H / f).read_text(encoding="utf-8")); A = rd("run8.json")["altered"]; B, C = rd("again_first.json"), rd("again.json")
f = lambda d: f"{S.total({'x02': d['x02']['html']}, 'html', ['x02'])[0]['facts_right']} ({d['x02']['s']:.0f} s)"; size = lambda c: f"{c['way']} {c['size'][0]}x{c['size'][1]}{' stuck' if c['cut'] else ''}"
print("Page x02, facts right of", len(key7.K["x02"]["facts"]), "\n| Picture | Before | With a smaller picture as third try | With two halves as well | What was read in the last run |\n|---|---|---|---|---|")
for n in C: print(f"| {n} | {f(A[n])} | {f(B[n])} | {f(C[n])} | " + ", ".join(size(c) for c in C[n]["x02"]["calls"]) + " |")
if __name__ == "__main__":
    o = rd("live_4bit_first.json"); T, _ = S.total({n: v["html"] for n, v in o.items()}, "html", list(o)); print(f"All 30 pages, 4-bit, before the halves were added: facts {T['facts_right']}/{T['facts']}, rows {T['rows_right']}/{T['rows']}, titles {T['title_right']}/{T['title']}")
