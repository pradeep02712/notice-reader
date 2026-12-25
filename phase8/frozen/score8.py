"""Scores the GPU part of Phase 8 from its saved output. No GPU. Run: python score8.py [--show]"""
import collections, json, pathlib, statistics as st, sys
H = pathlib.Path(__file__).resolve().parent; R = H.parent; sys.path[:0] = [str(H), str(R / "engine")]
import engine, fields, key8          # today's engine first: phase7/frozen holds an old one
sys.path.append(str(R / "phase7/frozen")); import key7_before_run as key7; sys.modules["key"] = key7; sys.path.insert(2, str(R / "phase4")); import score as S
D = json.loads((H / "run8.json").read_text(encoding="utf-8")); show = "--show" in sys.argv; C = collections.Counter
KX = {n: {"last_date": f.get("last_date", []), "time": f.get("time", []), "fee": f.get("fee_or_amount", [])} for n, f in key7.F.items()}
def fields_table(name, keys):
    print(f"\n{name}\n| Field | Right | Wrong | Missed | Rightly silent | Wrong after the check | Right but dropped by the check |\n|---|---|---|---|---|---|---|"); A = C()
    for q in fields.FIELDS:
        c = C()
        for n, k in keys.items():
            if q not in k or n not in D["fields"]: continue
            d = D["fields"][n]; p = fields.parse(d["answer"]); v = (p or {}).get(q, ""); s = fields.score(q, v, k[q]); ok = bool(v) and fields.grounded(q, v, d["readings"]); c[s] += 1; c["unparsed"] += p is None
            if s == "wrong" and ok: c["wrong shown"] += 1
            if s == "right" and not ok: c["right dropped"] += 1
            if show and s in ("wrong", "missed"): print("   ", n, q, s, repr(v[:80]), "shown" if ok else "dropped", "| key:", k[q][:2])
        if c: print(f"| {q} | " + " | ".join(str(c[x]) for x in ("right", "wrong", "missed", "rightly silent", "wrong shown", "right dropped")) + " |"); A += c
    sh = A["right"] - A["right dropped"] + A["wrong shown"]; print(f"After the check {sh} values are shown, {A['right'] - A['right dropped']} right ({100 * (A['right'] - A['right dropped']) / max(1, sh):.0f}%). Answers that were not JSON: {A['unparsed'] // len(fields.FIELDS) if A['unparsed'] else 0}")
if __name__ == "__main__":
    fields_table("17 new notices (all CBSE), the fair test of the JSON question", key8.K); fields_table("30 notices of the final test: pages known, question new", {n: k for n, k in KX.items()})
    print(f"\nSeconds for the JSON question: median {st.median(d['s'] for d in D['fields'].values()):.1f}")
    c = [x for x in D["cover"] if x["covered"] and not x["still_there"]]; none = lambda a: "not stated" in a.lower()
    print(f"\nPainted-over values: {len(c)} questions ({len(D['cover']) - len(c)} left out, because the value could not be covered everywhere)"); T = {"open": C(), "asked": C(), "json": C()}
    for x in c:
        want = ({**KX, **key8.K})[x["page"]][x["field"]]
        for k in T: v = (fields.parse(x[k]) or {}).get(x["field"], "") if k == "json" else "" if none(x[k]) else x[k]; r = "silent" if not v else "the printed value" if fields.score(x["field"], v, want) == "right" else "another value"; T[k][r] += 1; show and k != "open" and v and print("   ", x["page"], x["field"], k, repr(v[:110]), "| covered:", want[:1])
    for k, l in (("open", "nothing covered, question"), ("asked", "covered, question"), ("json", "covered, JSON")): print(f"  {l}: " + ", ".join(f"{a} {b}" for a, b in T[k].most_common()))
    print("\n| 10 pages of the final test, read by the whole app | Facts | Table rows | Titles | Seconds a page | Values marked |\n|---|---|---|---|---|---|")
    for name, d in D["altered"].items(): T2, _ = S.total({n: v["html"] for n, v in d.items()}, "html", list(d)); print(f"| {name} | {T2['facts_right']}/{T2['facts']} | {T2['rows_right']}/{T2['rows']} | {T2.get('title_right', 0)}/{T2.get('title', 0)} | {st.mean(v['s'] for v in d.values()):.0f} | {sum(v['marks'] for v in d.values())} of {sum(v['checked'] or 0 for v in d.values())} |")
    for f, l in (("live_4bit.json", "4-bit, one T4"), ("live_half.json", "half precision, two T4")):
        if (H / f).exists(): o = json.loads((H / f).read_text(encoding="utf-8")); T3, _ = S.total({n: v["html"] for n, v in o.items()}, "html", list(o)); s = [v["seconds"] for v in o.values()]; print(f"Today's app on the {len(o)} pages of the final test, {l}: facts {T3['facts_right']}/{T3['facts']}, rows {T3['rows_right']}/{T3['rows']}, titles {T3['title_right']}/{T3['title']}, seconds mean {st.mean(s):.1f} median {st.median(s):.1f}")
